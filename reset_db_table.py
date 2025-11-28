import json
import pymysql

def reset_table():
    print("正在重置 api_cache 表...")
    
    # 读取配置
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
            mysql_config = config.get('mysql') or config.get('database')
    except Exception as e:
        print(f"读取配置失败: {e}")
        return

    conn = None
    try:
        conn = pymysql.connect(
            host=mysql_config.get('host', 'localhost'),
            port=int(mysql_config.get('port', 3306)),
            user=mysql_config.get('user', 'root'),
            password=mysql_config.get('password', ''),
            database=mysql_config.get('database', 'api_test_db'),
            charset='utf8mb4',
            autocommit=True
        )
        
        with conn.cursor() as cursor:
            # 1. 删除旧表
            cursor.execute("DROP TABLE IF EXISTS api_cache")
            print("旧表已删除")
            
            # 2. 创建新表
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
            print("新表 api_cache 创建成功！")
            
    except Exception as e:
        print(f"操作失败: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    reset_table()
