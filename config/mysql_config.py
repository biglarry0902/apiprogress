# MySQL数据库配置文件
# 请根据你的实际MySQL配置修改以下参数

# MySQL连接配置
MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_USER = 'root'          # 修改为你的MySQL用户名
MYSQL_PASSWORD = 'root我已'          # 修改为你的MySQL密码
MYSQL_DATABASE = 'api_cache_db'
MYSQL_CHARSET = 'utf8mb4'

# 缓存策略配置
CACHE_ENABLED = True                    # 是否启用缓存
CACHE_MIN_QUALITY_SCORE = 0.5          # 最低质量分数（低于此分数的缓存不使用）
CACHE_VERIFIED_ONLY = False            # 是否只使用已验证的缓存
CACHE_EXPIRY_DAYS = 365                # 缓存过期天数

# URL模式识别规则
URL_PATTERN_RULES = {
    # ID模式规则
    'hash_32': (r'[0-9a-f]{32}', '{xxx_id}'),                    # 32位哈希
    'uuid': (r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', '{uuid}'),  # UUID
    'timestamp': (r'\d{10,}', '{timestamp}'),                    # 时间戳
    'numeric_id': (r'\d+', '{id}'),                              # 数字ID
    
    # 主机名模式规则
    'localhost': (r'localhost:\d+', '<<localhost>>'),
    'localhost_ip': (r'127\.0\.0\.1:\d+', '<<localhost>>'),
}

# 日志配置
LOG_CACHE_HITS = True          # 是否记录缓存命中日志
LOG_CACHE_MISSES = True        # 是否记录缓存未命中日志
LOG_CACHE_SAVES = True         # 是否记录缓存保存日志
