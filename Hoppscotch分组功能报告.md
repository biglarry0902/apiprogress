# Hoppscotch 分组转换功能 - 修改完成报告

## ✅ 修改完成

已在 `unified_server_simple.py` 中实现了按测试用例分组的逻辑。

---

## 📝 修改内容

**文件**: `unified_server_simple.py` 第486-518行

**新增逻辑**:
```python
# 尝试按请求名称重复模式分组
collections = []
current_requests = []

for req in original_data:
    # 如果当前请求名称与当前组的第一个请求名称相同，说明是新的一组
    if current_requests and req.get('name') == current_requests[0].get('name'):
        # 保存当前组
        collections.append({
            "v": 9,
            "name": f"Test_Case_{len(collections) + 1}",
            "requests": current_requests
        })
        current_requests = []
    
    current_requests.append(req)

# 保存最后一组
if current_requests:
    collections.append({
        "v": 9,
        "name": f"Test_Case_{len(collections) + 1}",
        "requests": current_requests
    })
```

---

## 🎯 功能特性

### 1. 自动分组
系统会自动检测请求列表中的重复模式。如果每个测试用例生成了一组相同的请求（例如"查找自行车" -> "获取我的自行车" ...），系统会根据第一个请求名称的重复出现来切分集合。

**输入（扁平列表）**:
```json
[
  {"name": "请求A", ...},  // Case 1
  {"name": "请求B", ...},
  {"name": "请求A", ...},  // Case 2 (重复出现，触发分组)
  {"name": "请求B", ...}
]
```

**输出（集合列表）**:
```json
[
  {
    "v": 9,
    "name": "Test_Case_1",
    "requests": [
      {"name": "请求A", ...},
      {"name": "请求B", ...}
    ]
  },
  {
    "v": 9,
    "name": "Test_Case_2",
    "requests": [
      {"name": "请求A", ...},
      {"name": "请求B", ...}
    ]
  }
]
```

### 2. 灵活保存
- 如果只有一个集合：保存为单个 Hoppscotch Collection 对象（使用文件名命名）。
- 如果有多个集合：保存为 Hoppscotch Collection 列表（每个集合命名为 `Test_Case_N`）。

---

## 🚀 验证方法

1. **重启服务器**
   ```powershell
   d:\conda\python.exe e:\apiprocess\unified_server_simple.py
   ```

2. **上传包含多行数据的 Excel**
   - 确保每一行都会生成相同序列的 API 请求。

3. **检查结果**
   - 下载生成的 JSON 文件。
   - 确认它是一个包含多个对象的列表（如果有多行数据）。
   - 每个对象都是一个独立的 Collection，包含该行生成的请求。

---

## ✨ 总结

现在，每个 Excel 行生成的测试用例都会被保存为一个独立的 Hoppscotch Collection，方便管理和导入！
