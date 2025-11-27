# MySQL数据库缓存功能 - 安装和配置指南

## 前置要求

1. ✅ MySQL 5.8+ 已安装并运行
2. ✅ Python 3.7+
3. ✅ 安装 pymysql 库

## 安装步骤

### 步骤1: 安装Python依赖

```bash
pip install pymysql
```

### 步骤2: 创建MySQL数据库

有两种方式创建数据库：

#### 方式1: 使用SQL脚本（推荐）

1. 打开MySQL客户端或工具（如MySQL Workbench、Navicat等）

2. 连接到你的MySQL服务器：
   ```
   主机: localhost
   端口: 3306
   用户: root
   密码: [你的密码]
   ```

3. 执行SQL脚本：
   - 打开文件: `database/create_mysql_cache_db.sql`
   - 全选并执行所有SQL语句

4. 验证创建成功：
   ```sql
   USE api_cache_db;
   SHOW TABLES;
   -- 应该看到 api_cache 表
   
   SELECT * FROM v_cache_stats;
   -- 应该看到统计信息
   ```

#### 方式2: 使用命令行

```bash
# 登录MySQL
mysql -u root -p

# 执行SQL脚本
source e:/apiprocess/database/create_mysql_cache_db.sql

# 或者直接执行
mysql -u root -p < e:/apiprocess/database/create_mysql_cache_db.sql
```

### 步骤3: 配置数据库连接

编辑文件: `config/mysql_config.py`

```python
# 修改为你的MySQL配置
MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_USER = 'root'              # 你的MySQL用户名
MYSQL_PASSWORD = 'your_password'  # 你的MySQL密码
MYSQL_DATABASE = 'api_cache_db'
```

### 步骤4: 测试连接

运行测试脚本：

```bash
cd e:/apiprocess
python modules/cache/mysql_cache_manager.py
```

如果看到以下输出，说明配置成功：
```
✅ MySQL连接成功: localhost:3306/api_cache_db
测试MySQL缓存管理器...

URL模式提取:
  原始: http://localhost:8080/BLEDevice/4057f61643c94b6b81cfc360cfee427a/findBike
  模式: http://<<localhost>>/BLEDevice/{xxx_id}/findBike

✅ 已保存缓存: http://<<localhost>>/BLEDevice/{xxx_id}/findBike
✅ 查询成功:
  ID: 1
  使用次数: 1
  质量分: 0.95
```

## 数据库结构说明

### 主表: api_cache

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INT | 主键ID |
| url_pattern | VARCHAR(500) | URL模式（唯一） |
| method | VARCHAR(10) | HTTP方法 |
| hoppscotch_script | TEXT | Hoppscotch脚本JSON |
| test_case_name | VARCHAR(200) | 测试用例名称 |
| use_count | INT | 使用次数 |
| last_used_at | TIMESTAMP | 最后使用时间 |
| quality_score | DECIMAL(3,2) | 质量评分 0.00-1.00 |
| verified | TINYINT(1) | 是否已验证 |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

### 统计视图: v_cache_stats

提供缓存统计信息：
- total_cached: 总缓存数
- total_hits: 总命中次数
- avg_quality: 平均质量分
- verified_count: 已验证数量

## 使用示例

### 1. 基本使用

```python
from modules.cache.mysql_cache_manager import create_cache_manager, URLPatternMatcher

# 创建缓存管理器
cache = create_cache_manager(
    host='localhost',
    port=3306,
    user='root',
    password='your_password',
    database='api_cache_db'
)

# URL模式匹配
matcher = URLPatternMatcher()
url = "http://localhost:8080/BLEDevice/abc123/findBike"
pattern = matcher.extract_pattern(url)
print(f"模式: {pattern}")
# 输出: http://<<localhost>>/BLEDevice/{xxx_id}/findBike

# 查询缓存
result = cache.find_by_pattern(pattern)
if result:
    print("缓存命中！")
    script = result['hoppscotch_script']
else:
    print("缓存未命中，需要AI处理")
```

### 2. 保存缓存

```python
# 保存新的缓存
cache.save_cache(
    url_pattern="http://<<localhost>>/BLEDevice/{xxx_id}/findBike",
    hoppscotch_script='{"name":"查找自行车","method":"GET","url":"..."}',
    test_case_name="查找自行车设备",
    ai_model="zhipuai-glm-4",
    quality_score=0.95
)
```

### 3. 查看统计

```python
# 获取缓存统计
stats = cache.get_cache_stats()
print(f"总缓存数: {stats['total_cached']}")
print(f"总命中数: {stats['total_hits']}")
print(f"平均质量: {stats['avg_quality']:.2f}")

# 列出所有缓存
caches = cache.list_all_caches(limit=10)
for c in caches:
    print(f"{c['url_pattern']} - 使用{c['use_count']}次")
```

## 常见问题

### Q1: 连接失败 "Access denied for user"

**解决方案**:
1. 检查用户名和密码是否正确
2. 确保MySQL用户有权限访问数据库
3. 尝试在MySQL中创建新用户：
   ```sql
   CREATE USER 'api_user'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON api_cache_db.* TO 'api_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

### Q2: 连接失败 "Can't connect to MySQL server"

**解决方案**:
1. 确认MySQL服务正在运行
2. 检查端口是否正确（默认3306）
3. 检查防火墙设置

### Q3: 数据库不存在

**解决方案**:
```sql
-- 手动创建数据库
CREATE DATABASE api_cache_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### Q4: 表不存在

**解决方案**:
重新执行 `database/create_mysql_cache_db.sql` 脚本

## 维护操作

### 查看缓存使用情况

```sql
USE api_cache_db;

-- 查看最常用的缓存
SELECT url_pattern, use_count, quality_score
FROM api_cache
ORDER BY use_count DESC
LIMIT 10;

-- 查看最近使用的缓存
SELECT url_pattern, last_used_at
FROM api_cache
WHERE last_used_at IS NOT NULL
ORDER BY last_used_at DESC
LIMIT 10;
```

### 清理过期缓存

```sql
-- 删除30天未使用的缓存
DELETE FROM api_cache
WHERE last_used_at < DATE_SUB(NOW(), INTERVAL 30 DAY);

-- 删除质量分低于0.5的缓存
DELETE FROM api_cache
WHERE quality_score < 0.5;
```

### 备份缓存数据

```bash
# 导出缓存数据
mysqldump -u root -p api_cache_db api_cache > cache_backup.sql

# 恢复缓存数据
mysql -u root -p api_cache_db < cache_backup.sql
```

## 性能优化建议

1. **定期清理**: 删除长期未使用的缓存
2. **索引优化**: 已创建必要索引，无需额外操作
3. **连接池**: 高并发场景下可使用连接池（如DBUtils）
4. **缓存预热**: 系统启动时预加载常用缓存

## 下一步

配置完成后，请参考 `数据库缓存功能_快速实施指南.md` 进行功能集成。

## 技术支持

如有问题，请检查：
1. MySQL服务是否运行
2. 用户权限是否正确
3. 网络连接是否正常
4. Python pymysql库是否已安装
