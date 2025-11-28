import json
import re
import logging
import hashlib
from typing import List, Dict, Any, Optional
from datetime import datetime

# 尝试导入 pymysql
try:
    import pymysql
    import pymysql.cursors
except ImportError:
    pymysql = None

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("CacheManager")

class CacheManager:
    """API 缓存管理器 (MySQL 版)"""

    def __init__(self, config_path: str = "config.json"):
        if not pymysql:
            raise ImportError("pymysql module not found. Please install it using 'pip install pymysql'")
            
        self.config_path = config_path
        self.mysql_config = self._load_config()
        self.init_db()

    def _load_config(self) -> Dict[str, Any]:
        """加载 MySQL 配置"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                # 支持 'mysql' 或 'database' 键
                mysql_config = config.get('mysql') or config.get('database')
                if not mysql_config:
                    raise ValueError("config.json 中未找到 'mysql' 或 'database' 配置项")
                return mysql_config
        except Exception as e:
            logger.error(f"加载配置失败: {e}")
            raise

    def get_connection(self):
        """获取数据库连接"""
        return pymysql.connect(
            host=self.mysql_config.get('host', 'localhost'),
            port=int(self.mysql_config.get('port', 3306)),
            user=self.mysql_config.get('user', 'root'),
            password=self.mysql_config.get('password', ''),
            database=self.mysql_config.get('database', 'api_test_db'),
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True
        )

    def init_db(self):
        """初始化数据库表"""
        conn = None
        try:
            conn = self.get_connection()
            with conn.cursor() as cursor:
                # 1. 检查表是否存在
                cursor.execute("SHOW TABLES LIKE 'api_cache'")
                table_exists = cursor.fetchone()

                if not table_exists:
                    # 创建新表
                    # url_pattern 是核心匹配字段，例如 /BLEDevice/{id}/findBike
                    # 注意：为了兼容旧版 MySQL，updated_at 不使用 ON UPDATE CURRENT_TIMESTAMP
                    # 注意：为了解决索引长度限制，增加 url_hash 字段作为唯一索引
                    sql = """
                    CREATE TABLE api_cache (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        url_pattern VARCHAR(500) NOT NULL,
                        url_hash CHAR(32) NOT NULL,
                        method VARCHAR(20) NOT NULL,
                        name VARCHAR(255),
                        endpoint TEXT,
                        body TEXT,
                        test_script TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP NULL,
                        UNIQUE KEY unique_pattern (url_hash, method)
                    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
                    """
                    cursor.execute(sql)
                    logger.info("数据库表 api_cache 创建成功")
                else:
                    # 2. 检查字段是否存在
                    cursor.execute("SHOW COLUMNS FROM api_cache LIKE 'url_hash'")
                    hash_column = cursor.fetchone()
                    
                    if not hash_column:
                        logger.info("检测到旧版表结构，正在迁移...")
                        # 添加 url_hash 字段
                        cursor.execute("ALTER TABLE api_cache ADD COLUMN url_hash CHAR(32) NOT NULL AFTER url_pattern")
                        
                        # 重新计算现有数据的 hash
                        cursor.execute("SELECT id, url_pattern FROM api_cache")
                        rows = cursor.fetchall()
                        for row in rows:
                            url_hash = self._calculate_hash(row['url_pattern'])
                            cursor.execute("UPDATE api_cache SET url_hash = %s WHERE id = %s", (url_hash, row['id']))
                        
                        # 尝试删除旧索引（如果存在）
                        try:
                            cursor.execute("DROP INDEX unique_pattern ON api_cache")
                        except:
                            pass

                        # 添加新唯一索引
                        try:
                            cursor.execute("ALTER TABLE api_cache ADD UNIQUE KEY unique_pattern (url_hash, method)")
                        except Exception as e:
                            logger.warning(f"无法添加唯一索引 (可能存在重复数据): {e}")
                            
                        logger.info("表结构迁移完成")
                    else:
                        logger.info("数据库表 api_cache 结构正常")

        except Exception as e:
            logger.error(f"数据库初始化失败: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def _calculate_hash(self, text: str) -> str:
        """计算 MD5 哈希"""
        return hashlib.md5(text.encode('utf-8')).hexdigest()

    def normalize_url(self, url: str) -> str:
        """
        URL 标准化/归一化
        将具体 URL 转换为模板模式，用于匹配
        例如: http://localhost:8080/BLEDevice/4057.../findBike -> /BLEDevice/{id}/findBike
        """
        if not url:
            return ""

        # 1. 移除 Host (http/https 或 变量前缀)
        # 移除 http://localhost:8080 等
        url = re.sub(r'^https?://[^/]+', '', url)
        # 移除 ((localHost)) 或 <<localHost>>
        url = re.sub(r'^(\(\(|<<)[^)>]+(\)\)|>>)', '', url)
        
        # 确保以 / 开头
        if not url.startswith('/'):
            url = '/' + url

        # 2. 统一变量占位符
        # 将 32位 UUID (hex) 替换为 {id}
        url = re.sub(r'/[0-9a-fA-F]{32}', '/{id}', url)
        # 将 ((...)) 或 <<...>> 变量替换为 {id}
        url = re.sub(r'/(\(\(|<<)[^)>]+(\)\)|>>)', '/{id}', url)
        
        return url

    def import_hoppscotch_json(self, json_data: Dict[str, Any]) -> Dict[str, int]:
        """
        导入 Hoppscotch JSON 数据到缓存
        """
        stats = {"total": 0, "imported": 0, "skipped": 0, "errors": 0}
        conn = None
        
        try:
            conn = self.get_connection()
            
            # 递归查找所有请求
            requests = self._extract_requests(json_data)
            stats["total"] = len(requests)
            
            with conn.cursor() as cursor:
                for req in requests:
                    try:
                        # 提取关键信息
                        name = req.get("name", "Unknown")
                        method = req.get("method", "GET")
                        endpoint = req.get("endpoint", "")
                        
                        # 处理 body
                        body = ""
                        if "body" in req and "body" in req["body"]:
                            body = req["body"]["body"]
                        
                        test_script = req.get("testScript", "")
                        
                        # 生成 url_pattern
                        url_pattern = self.normalize_url(endpoint)
                        
                        if not url_pattern or url_pattern == "/":
                            logger.warning(f"跳过无效 URL: {name}")
                            stats["skipped"] += 1
                            continue

                        # 计算哈希
                        url_hash = self._calculate_hash(url_pattern)

                        # 插入或更新，手动更新 updated_at
                        sql = """
                        INSERT INTO api_cache (url_pattern, url_hash, method, name, endpoint, body, test_script, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
                        ON DUPLICATE KEY UPDATE
                            url_pattern = VALUES(url_pattern),
                            name = VALUES(name),
                            endpoint = VALUES(endpoint),
                            body = VALUES(body),
                            test_script = VALUES(test_script),
                            updated_at = NOW()
                        """
                        cursor.execute(sql, (url_pattern, url_hash, method, name, endpoint, body, test_script))
                        stats["imported"] += 1
                        
                    except Exception as e:
                        logger.error(f"导入请求失败 {req.get('name')}: {e}")
                        stats["errors"] += 1
            
            conn.commit()
            return stats
            
        except Exception as e:
            logger.error(f"导入过程发生错误: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def _extract_requests(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """递归提取所有请求对象"""
        requests = []
        
        # 如果是直接的请求对象
        if "method" in data and "endpoint" in data:
            requests.append(data)
            return requests
            
        # 遍历 folders
        if "folders" in data and isinstance(data["folders"], list):
            for folder in data["folders"]:
                requests.extend(self._extract_requests(folder))
                
        # 遍历 requests 列表
        if "requests" in data and isinstance(data["requests"], list):
            for req in data["requests"]:
                requests.extend(self._extract_requests(req))
                
        return requests

    def find_match(self, raw_url: str, method: str = None) -> Optional[Dict[str, Any]]:
        """
        根据原始 URL 查找缓存
        如果 method 为 None，则忽略方法匹配（返回第一个匹配项）
        """
        conn = None
        try:
            # 标准化输入的 URL
            url_pattern = self.normalize_url(raw_url)
            url_hash = self._calculate_hash(url_pattern)
            
            conn = self.get_connection()
            with conn.cursor() as cursor:
                if method:
                    sql = "SELECT * FROM api_cache WHERE url_hash = %s AND method = %s"
                    cursor.execute(sql, (url_hash, method))
                else:
                    sql = "SELECT * FROM api_cache WHERE url_hash = %s LIMIT 1"
                    cursor.execute(sql, (url_hash,))
                    
                result = cursor.fetchone()
                
                if result:
                    logger.info(f"缓存命中: {raw_url} -> {result['name']}")
                    return result
                else:
                    logger.debug(f"缓存未命中: {raw_url} (Pattern: {url_pattern})")
                    return None
                    
        except Exception as e:
            logger.error(f"查询缓存失败: {e}")
            return None
        finally:
            if conn:
                conn.close()
