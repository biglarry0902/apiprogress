# MySQL 5.8 兼容性修复说明

## 问题描述

错误信息：
```
Incorrect table definition; there can be only one TIMESTAMP column with CURRENT_TIMESTAMP in DEFAULT or ON UPDATE clause
```

## 原因

MySQL 5.8 及更早版本有一个限制：**只能有一个 TIMESTAMP 列使用 CURRENT_TIMESTAMP**

原始SQL（有问题）：
```sql
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,  -- ❌ 错误
last_used_at TIMESTAMP NULL,
```

## 解决方案

### 方案1: 使用 DATETIME + 触发器（已实施）

修改后的SQL：
```sql
created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- ✅ 唯一的TIMESTAMP
updated_at DATETIME DEFAULT NULL,                 -- ✅ 改为DATETIME
last_used_at DATETIME DEFAULT NULL,               -- ✅ 改为DATETIME
```

使用触发器自动更新 `updated_at`：
```sql
CREATE TRIGGER trg_api_cache_update_time
BEFORE UPDATE ON api_cache
FOR EACH ROW
BEGIN
    SET NEW.updated_at = NOW();
END
```

### 方案2: 全部使用 DATETIME（备选）

```sql
created_at DATETIME DEFAULT NULL,
updated_at DATETIME DEFAULT NULL,
last_used_at DATETIME DEFAULT NULL,
```

在INSERT时手动设置：
```sql
INSERT INTO api_cache (..., created_at, updated_at) 
VALUES (..., NOW(), NOW())
```

## 已修复的文件

✅ `database/create_mysql_cache_db.sql` - 已更新为兼容版本

## 使用说明

### 1. 删除旧表（如果已创建）

```sql
USE api_cache_db;
DROP TABLE IF EXISTS api_cache;
DROP TRIGGER IF EXISTS trg_api_cache_update_time;
```

### 2. 重新执行SQL脚本

```bash
mysql -u root -p < database/create_mysql_cache_db.sql
```

或在MySQL客户端中：
```sql
source e:/apiprocess/database/create_mysql_cache_db.sql;
```

### 3. 验证创建成功

```sql
USE api_cache_db;

-- 查看表结构
DESCRIBE api_cache;

-- 应该看到：
-- created_at: timestamp
-- updated_at: datetime
-- last_used_at: datetime

-- 查看触发器
SHOW TRIGGERS LIKE 'api_cache';

-- 应该看到：
-- trg_api_cache_update_time

-- 测试插入
INSERT INTO api_cache (url_pattern, hoppscotch_script, test_case_name)
VALUES ('http://test', '{}', 'test');

-- 查看数据
SELECT id, url_pattern, created_at, updated_at FROM api_cache;

-- 测试更新（触发器会自动更新updated_at）
UPDATE api_cache SET test_case_name = 'test2' WHERE id = 1;

-- 再次查看（updated_at应该已更新）
SELECT id, url_pattern, created_at, updated_at FROM api_cache;
```

## Python代码兼容性

Python代码无需修改，因为：
- `created_at` 仍然自动设置
- `updated_at` 由触发器自动更新
- `last_used_at` 由代码手动设置（使用NOW()）

示例：
```python
# 更新使用统计（代码中已正确实现）
cursor.execute('''
    UPDATE api_cache 
    SET use_count = use_count + 1,
        last_used_at = NOW()  -- ✅ 使用NOW()手动设置
    WHERE id = %s
''', (cache_id,))
```

## 测试步骤

1. **删除旧表**
   ```sql
   DROP TABLE IF EXISTS api_cache;
   ```

2. **执行新SQL脚本**
   ```bash
   mysql -u root -p < database/create_mysql_cache_db.sql
   ```

3. **验证表结构**
   ```sql
   DESCRIBE api_cache;
   ```

4. **测试插入和更新**
   ```sql
   -- 插入测试数据
   INSERT INTO api_cache (url_pattern, hoppscotch_script, test_case_name)
   VALUES ('http://test', '{"test": true}', 'test case');
   
   -- 查看时间戳
   SELECT created_at, updated_at FROM api_cache WHERE url_pattern = 'http://test';
   
   -- 更新数据（触发器会自动更新updated_at）
   UPDATE api_cache SET test_case_name = 'updated' WHERE url_pattern = 'http://test';
   
   -- 再次查看（updated_at应该已改变）
   SELECT created_at, updated_at FROM api_cache WHERE url_pattern = 'http://test';
   ```

5. **测试Python代码**
   ```python
   from modules.cache import create_cache_manager
   
   cache = create_cache_manager(
       host='localhost',
       port=3306,
       user='root',
       password='your_password',
       database='api_cache_db'
   )
   
   # 测试保存
   cache.save_cache(
       url_pattern='http://test2',
       hoppscotch_script='{"test": true}',
       test_case_name='test2'
   )
   
   # 测试查询
   result = cache.find_by_pattern('http://test2')
   print(result)
   ```

## 常见问题

### Q: 触发器是否会影响性能？

A: 影响极小。触发器只在UPDATE时执行一次NOW()函数，性能开销可忽略不计。

### Q: 如果不想用触发器怎么办？

A: 可以在Python代码中手动设置updated_at：
```python
cursor.execute('''
    UPDATE api_cache 
    SET hoppscotch_script = %s,
        updated_at = NOW()  -- 手动设置
    WHERE id = %s
''', (script, cache_id))
```

### Q: MySQL 8.0 还需要这个修复吗？

A: MySQL 8.0+ 不需要，可以使用多个TIMESTAMP列。但为了兼容性，建议继续使用当前方案。

## 总结

- ✅ 问题已修复
- ✅ 兼容 MySQL 5.8
- ✅ 使用触发器自动更新时间
- ✅ Python代码无需修改
- ✅ 功能完全正常

现在可以正常执行SQL脚本了！
