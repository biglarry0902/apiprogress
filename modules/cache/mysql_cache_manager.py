"""
MySQL版本的API缓存管理器
支持MySQL 5.8+
"""

import pymysql
import json
import re
from typing import Optional, Dict, List
from datetime import datetime
from contextlib import contextmanager


class MySQLConfig:
    """MySQL数据库配置"""
    HOST = 'localhost'
    PORT = 3306
    USER = 'root'  # 请修改为你的MySQL用户名
    PASSWORD = ''  # 请修改为你的MySQL密码
    DATABASE = 'api_cache_db'
    CHARSET = 'utf8mb4'


class URLPatternMatcher:
    """URL模式匹配器"""
    
    @staticmethod
    def extract_pattern(url: str) -> str:
        """
        从具体URL提取模式
        
        示例:
        输入: http://localhost:8080/BLEDevice/4057f61643c94b6b81cfc360cfee427a/findBike
        输出: http://<<localhost>>/BLEDevice/{xxx_id}/findBike
        """
        pattern = url
        
        # 替换主机名和端口
        pattern = re.sub(r'localhost:\d+', '<<localhost>>', pattern)
        pattern = re.sub(r'127\.0\.0\.1:\d+', '<<localhost>>', pattern)
        
        # 替换32位哈希ID
        pattern = re.sub(r'[0-9a-f]{32}', '{xxx_id}', pattern)
        
        # 替换UUID
        pattern = re.sub(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', '{uuid}', pattern)
        
        # 替换纯数字ID（路径中的）
        pattern = re.sub(r'/\d+/', '/{id}/', pattern)
        
        # 替换时间戳
        pattern = re.sub(r'/\d{10,}/', '/{timestamp}/', pattern)
        
        return pattern
    
    @staticmethod
    def extract_params(concrete_url: str, pattern_url: str) -> Dict[str, str]:
        """
        从具体URL中提取参数值
        
        Args:
            concrete_url: http://localhost:8080/BLEDevice/4057f61643c94b6b81cfc360cfee427a/findBike
            pattern_url: http://<<localhost>>/BLEDevice/{xxx_id}/findBike
            
        Returns:
            {'xxx_id': '4057f61643c94b6b81cfc360cfee427a'}
        """
        params = {}
        
        # 简化实现：提取路径参数
        concrete_parts = concrete_url.split('/')
        pattern_parts = pattern_url.split('/')
        
        for i, pattern_part in enumerate(pattern_parts):
            if pattern_part.startswith('{') and pattern_part.endswith('}'):
                param_name = pattern_part[1:-1]
                if i < len(concrete_parts):
                    params[param_name] = concrete_parts[i]
        
        return params


class MySQLCacheManager:
    """MySQL版本的API缓存管理器"""
    
    def __init__(self, config: MySQLConfig = None):
        """
        初始化MySQL缓存管理器
        
        Args:
            config: MySQL配置对象，如果为None则使用默认配置
        """
        self.config = config or MySQLConfig()
        self._test_connection()
    
    def _test_connection(self):
        """测试数据库连接"""
        try:
            with self._get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT 1")
                    print(f"✅ MySQL连接成功: {self.config.HOST}:{self.config.PORT}/{self.config.DATABASE}")
        except Exception as e:
            print(f"❌ MySQL连接失败: {e}")
            print(f"请检查配置: {self.config.HOST}:{self.config.PORT}")
            raise
    
    @contextmanager
    def _get_connection(self):
        """获取数据库连接（上下文管理器）"""
        conn = pymysql.connect(
            host=self.config.HOST,
            port=self.config.PORT,
            user=self.config.USER,
            password=self.config.PASSWORD,
            database=self.config.DATABASE,
            charset=self.config.CHARSET,
            cursorclass=pymysql.cursors.DictCursor
        )
        try:
            yield conn
        finally:
            conn.close()
    
    def find_by_pattern(self, url_pattern: str, method: str = 'GET') -> Optional[Dict]:
        """
        根据URL模式查找缓存
        
        Args:
            url_pattern: URL模式
            method: HTTP方法
            
        Returns:
            缓存记录，如果不存在返回None
        """
        with self._get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    'SELECT * FROM api_cache WHERE url_pattern = %s AND method = %s',
                    (url_pattern, method)
                )
                row = cursor.fetchone()
                
                if row:
                    # 更新使用统计
                    self._update_usage_stats(row['id'])
                    return row
                
                return None
    
    def save_cache(self, url_pattern: str, hoppscotch_script: str, 
                   method: str = 'GET', **kwargs) -> int:
        """
        保存或更新缓存
        
        Args:
            url_pattern: URL模式
            hoppscotch_script: Hoppscotch脚本JSON字符串
            method: HTTP方法
            **kwargs: 其他字段
            
        Returns:
            缓存记录ID
        """
        with self._get_connection() as conn:
            with conn.cursor() as cursor:
                # 检查是否已存在
                existing = self.find_by_pattern(url_pattern, method)
                
                if existing:
                    # 更新现有记录
                    cursor.execute('''
                        UPDATE api_cache 
                        SET hoppscotch_script = %s,
                            updated_at = NOW(),
                            test_case_name = %s,
                            ai_model = %s,
                            quality_score = %s
                        WHERE id = %s
                    ''', (
                        hoppscotch_script,
                        kwargs.get('test_case_name'),
                        kwargs.get('ai_model'),
                        kwargs.get('quality_score', 0.0),
                        existing['id']
                    ))
                    conn.commit()
                    return existing['id']
                else:
                    # 插入新记录
                    cursor.execute('''
                        INSERT INTO api_cache (
                            url_pattern, method, hoppscotch_script,
                            test_case_name, ai_model, path_template,
                            path_params, query_params, tags, category
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ''', (
                        url_pattern,
                        method,
                        hoppscotch_script,
                        kwargs.get('test_case_name'),
                        kwargs.get('ai_model'),
                        kwargs.get('path_template'),
                        json.dumps(kwargs.get('path_params', {})),
                        json.dumps(kwargs.get('query_params', {})),
                        json.dumps(kwargs.get('tags', [])),
                        kwargs.get('category')
                    ))
                    conn.commit()
                    return cursor.lastrowid
    
    def _update_usage_stats(self, cache_id: int):
        """更新使用统计"""
        with self._get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                    UPDATE api_cache 
                    SET use_count = use_count + 1,
                        last_used_at = NOW()
                    WHERE id = %s
                ''', (cache_id,))
                conn.commit()
    
    def get_cache_stats(self) -> Dict:
        """获取缓存统计信息"""
        with self._get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute('SELECT * FROM v_cache_stats')
                return cursor.fetchone() or {}
    
    def list_all_caches(self, limit: int = 100) -> List[Dict]:
        """列出所有缓存条目"""
        with self._get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute('''
                    SELECT 
                        id, url_pattern, method, test_case_name,
                        use_count, quality_score, verified,
                        DATE_FORMAT(created_at, '%%Y-%%m-%%d %%H:%%i:%%s') as created_at,
                        DATE_FORMAT(last_used_at, '%%Y-%%m-%%d %%H:%%i:%%s') as last_used_at
                    FROM api_cache
                    ORDER BY use_count DESC
                    LIMIT %s
                ''', (limit,))
                return cursor.fetchall()
    
    def delete_cache(self, cache_id: int) -> bool:
        """删除缓存条目"""
        with self._get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute('DELETE FROM api_cache WHERE id = %s', (cache_id,))
                conn.commit()
                return cursor.rowcount > 0
    
    def clear_all_cache(self):
        """清空所有缓存（谨慎使用）"""
        with self._get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute('TRUNCATE TABLE api_cache')
                conn.commit()
                print("⚠️ 已清空所有缓存")


# 便捷函数
def create_cache_manager(host='localhost', port=3306, user='root', 
                        password='', database='api_cache_db') -> MySQLCacheManager:
    """
    创建MySQL缓存管理器的便捷函数
    
    Args:
        host: MySQL主机地址
        port: MySQL端口
        user: MySQL用户名
        password: MySQL密码
        database: 数据库名
        
    Returns:
        MySQLCacheManager实例
    """
    config = MySQLConfig()
    config.HOST = host
    config.PORT = port
    config.USER = user
    config.PASSWORD = password
    config.DATABASE = database
    
    return MySQLCacheManager(config)


if __name__ == '__main__':
    # 测试代码
    print("测试MySQL缓存管理器...\n")
    
    # 创建管理器（请修改为你的MySQL配置）
    cache = create_cache_manager(
        host='localhost',
        port=3306,
        user='root',
        password='your_password',  # 修改为你的密码
        database='api_cache_db'
    )
    
    # 测试URL模式提取
    matcher = URLPatternMatcher()
    test_url = "http://localhost:8080/BLEDevice/4057f61643c94b6b81cfc360cfee427a/findBike"
    pattern = matcher.extract_pattern(test_url)
    print(f"URL模式提取:")
    print(f"  原始: {test_url}")
    print(f"  模式: {pattern}\n")
    
    # 测试缓存保存
    cache.save_cache(
        url_pattern=pattern,
        hoppscotch_script='{"name":"测试","method":"GET","url":"..."}',
        test_case_name="测试用例",
        ai_model="zhipuai-glm-4",
        quality_score=0.95
    )
    print(f"✅ 已保存缓存: {pattern}\n")
    
    # 测试缓存查询
    result = cache.find_by_pattern(pattern)
    if result:
        print(f"✅ 查询成功:")
        print(f"  ID: {result['id']}")
        print(f"  使用次数: {result['use_count']}")
        print(f"  质量分: {result['quality_score']}\n")
    
    # 获取统计信息
    stats = cache.get_cache_stats()
    print(f"缓存统计:")
    print(f"  总缓存数: {stats.get('total_cached', 0)}")
    print(f"  总命中数: {stats.get('total_hits', 0)}")
    print(f"  平均质量: {stats.get('avg_quality', 0):.2f}")
