# MySQL缓存功能 - 完整实施清单

## 📦 已创建的文件

### 1. 数据库相关
- ✅ `database/create_mysql_cache_db.sql` - MySQL数据库创建脚本
- ✅ `config/mysql_config.py` - MySQL配置文件

### 2. 代码文件
- ✅ `modules/cache/mysql_cache_manager.py` - MySQL缓存管理器
- ✅ `modules/cache/__init__.py` - 模块初始化文件

### 3. 文档文件
- ✅ `MySQL数据库安装配置指南.md` - 详细的安装配置指南
- ✅ `数据库缓存匹配功能设计方案.md` - 完整的设计方案
- ✅ `数据库缓存功能_快速实施指南.md` - 快速实施步骤

## 🚀 快速开始（3步）

### 第1步: 安装依赖

```bash
pip install pymysql
```

### 第2步: 创建MySQL数据库

**方式1: 使用MySQL客户端工具**
1. 打开MySQL Workbench / Navicat / phpMyAdmin
2. 连接到 `localhost:3306`
3. 打开并执行 `database/create_mysql_cache_db.sql`

**方式2: 使用命令行**
```bash
mysql -u root -p -h localhost -P 3306 < database/create_mysql_cache_db.sql
```

执行后应该看到：
- 数据库 `api_cache_db` 已创建
- 表 `api_cache` 已创建
- 视图 `v_cache_stats` 已创建
- 2条示例数据已插入

### 第3步: 配置数据库连接

编辑 `config/mysql_config.py`:

```python
MYSQL_HOST = 'localhost'
MYSQL_PORT = 3306
MYSQL_USER = 'root'              # 改为你的用户名
MYSQL_PASSWORD = 'your_password'  # 改为你的密码
MYSQL_DATABASE = 'api_cache_db'
```

## ✅ 验证安装

### 方法1: 使用Python测试

创建测试文件 `test_connection.py`:

```python
from modules.cache.mysql_cache_manager import create_cache_manager

# 修改为你的配置
cache = create_cache_manager(
    host='localhost',
    port=3306,
    user='root',
    password='your_password',
    database='api_cache_db'
)

# 如果看到这行输出，说明连接成功
# ✅ MySQL连接成功: localhost:3306/api_cache_db

# 测试查询
stats = cache.get_cache_stats()
print(f"总缓存数: {stats['total_cached']}")
```

运行:
```bash
python test_connection.py
```

### 方法2: 使用MySQL客户端

```sql
USE api_cache_db;

-- 查看表结构
DESCRIBE api_cache;

-- 查看示例数据
SELECT * FROM api_cache;

-- 查看统计信息
SELECT * FROM v_cache_stats;
```

## 📝 使用示例

### 基本用法

```python
from modules.cache import create_cache_manager, URLPatternMatcher

# 1. 创建缓存管理器
cache = create_cache_manager(
    host='localhost',
    port=3306,
    user='root',
    password='your_password',
    database='api_cache_db'
)

# 2. URL模式匹配
matcher = URLPatternMatcher()

# 具体URL
url = "http://localhost:8080/BLEDevice/4057f61643c94b6b81cfc360cfee427a/findBike"

# 提取模式
pattern = matcher.extract_pattern(url)
print(pattern)
# 输出: http://<<localhost>>/BLEDevice/{xxx_id}/findBike

# 3. 查询缓存
result = cache.find_by_pattern(pattern)

if result:
    print("✅ 缓存命中！")
    script = result['hoppscotch_script']
    # 使用缓存的脚本，跳过AI处理
else:
    print("❌ 缓存未命中")
    # 需要AI处理
    # ... AI处理代码 ...
    
    # 处理完成后保存到缓存
    cache.save_cache(
        url_pattern=pattern,
        hoppscotch_script='{"name":"...","method":"GET"}',
        test_case_name="测试用例名称",
        ai_model="zhipuai-glm-4",
        quality_score=0.95
    )
```

### 集成到工作流

在 `complete_workflow_test.py` 中添加:

```python
from modules.cache import create_cache_manager, URLPatternMatcher

class CompleteWorkflowTest:
    def __init__(self, excel_file: str, output_file: str):
        # ... 现有代码 ...
        
        # 新增：缓存管理器
        self.cache = create_cache_manager(
            host='localhost',
            port=3306,
            user='root',
            password='your_password',
            database='api_cache_db'
        )
        self.matcher = URLPatternMatcher()
    
    def run_complete_workflow(self) -> bool:
        # 步骤1-2: Excel处理和加载
        test_cases = self._load_excel_results()
        
        # 【新增】步骤2.5: 缓存匹配
        cached, needs_ai = [], []
        
        for case in test_cases:
            url = case.get('request', '')
            pattern = self.matcher.extract_pattern(url)
            
            # 查询缓存
            cached_data = self.cache.find_by_pattern(pattern)
            
            if cached_data:
                # 缓存命中
                case['hoppscotch_script'] = cached_data['hoppscotch_script']
                cached.append(case)
                print(f"✅ 缓存命中: {pattern}")
            else:
                # 需要AI处理
                case['url_pattern'] = pattern
                needs_ai.append(case)
                print(f"❌ 缓存未命中: {pattern}")
        
        print(f"\n缓存命中: {len(cached)}/{len(test_cases)}")
        
        # 步骤3: 仅处理未缓存的用例
        if needs_ai:
            ai_results = self._parallel_process_all_cases(needs_ai)
            
            # 保存AI结果到缓存
            for result in ai_results:
                self.cache.save_cache(
                    url_pattern=result['url_pattern'],
                    hoppscotch_script=result['hoppscotch_script'],
                    test_case_name=result.get('name')
                )
        
        # 合并结果
        all_results = cached + ai_results
        
        # 步骤4-5: 保存和报告
        # ... 现有代码 ...
```

## 🔧 常见问题

### Q: 如何修改MySQL密码？

A: 编辑 `config/mysql_config.py`:
```python
MYSQL_PASSWORD = 'your_new_password'
```

### Q: 如何查看所有缓存？

A: 使用Python:
```python
caches = cache.list_all_caches()
for c in caches:
    print(f"{c['url_pattern']} - 使用{c['use_count']}次")
```

或使用SQL:
```sql
SELECT url_pattern, use_count FROM api_cache ORDER BY use_count DESC;
```

### Q: 如何清空缓存？

A: 使用Python:
```python
cache.clear_all_cache()  # 谨慎使用！
```

或使用SQL:
```sql
TRUNCATE TABLE api_cache;
```

### Q: 如何备份缓存？

A: 使用mysqldump:
```bash
mysqldump -u root -p api_cache_db api_cache > cache_backup.sql
```

恢复:
```bash
mysql -u root -p api_cache_db < cache_backup.sql
```

## 📊 预期效果

假设有100个测试用例：

**第一次运行**:
- 缓存命中: 0
- AI处理: 100个
- 耗时: ~200秒

**第二次运行（相同URL模式）**:
- 缓存命中: 100
- AI处理: 0个
- 耗时: ~2秒
- **提升: 100倍！**

## 📚 相关文档

1. **MySQL数据库安装配置指南.md** - 详细的安装步骤
2. **数据库缓存匹配功能设计方案.md** - 完整的架构设计
3. **数据库缓存功能_快速实施指南.md** - 快速实施步骤

## 🎯 下一步

1. ✅ 安装pymysql: `pip install pymysql`
2. ✅ 执行SQL脚本创建数据库
3. ✅ 修改配置文件中的密码
4. ✅ 运行测试验证连接
5. ✅ 集成到工作流中

需要帮助？请查看 `MySQL数据库安装配置指南.md`
