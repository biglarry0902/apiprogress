# Hoppscotch ID 映射功能 - 修改完成报告

## ✅ 修改完成

已在 `unified_server_simple.py` 中实现了从 Excel 读取 ID 并映射到 Hoppscotch 集合名称的逻辑。

---

## 📝 修改内容

**文件**: `unified_server_simple.py` 第487行附近

**新增逻辑**:
```python
# 尝试读取 Excel 获取 ID
case_ids = []
try:
    if os.path.exists(task_info.file_path):
        df = pd.read_excel(task_info.file_path)
        # 尝试查找 ID 列
        id_col = None
        for col in df.columns:
            col_str = str(col).strip()
            if 'テストNo' in col_str or 'TestNo' in col_str or 'CaseID' in col_str:
                id_col = col
                break
        
        # 如果没找到特定列名，尝试使用第一列
        if id_col is None and len(df.columns) > 0:
            id_col = df.columns[0]
            
        if id_col is not None:
            # 过滤掉空行
            case_ids = df[id_col].dropna().astype(str).tolist()
            print(f"从 Excel 读取到 {len(case_ids)} 个 ID: {case_ids}")
except Exception as e:
    print(f"读取 Excel ID 失败: {e}")

# ... 分组逻辑 ...

# 使用读取到的 ID 更新集合名称
for i, collection in enumerate(collections):
    if i < len(case_ids):
        collection["name"] = case_ids[i]
```

---

## 🎯 功能特性

### 1. 智能 ID 提取
系统会自动扫描 Excel 文件的列名，优先查找以下列：
- `テストNo`
- `TestNo`
- `CaseID`

如果都找不到，默认使用**第一列**作为 ID 列。

### 2. 自动映射
提取到的 ID 会按顺序赋值给生成的 Hoppscotch 集合名称。

**Excel 内容**:
| テストNo. | 描述 | ... |
|-----------|------|-----|
| TC_001 | 测试1 | ... |
| TC_002 | 测试2 | ... |

**生成的 Hoppscotch 集合**:
```json
[
  {
    "v": 9,
    "name": "TC_001",  // 对应第一行
    "requests": [...]
  },
  {
    "v": 9,
    "name": "TC_002",  // 对应第二行
    "requests": [...]
  }
]
```

### 3. 容错处理
- 如果 Excel 读取失败，或者 ID 数量少于集合数量，未匹配的集合将使用默认命名 `Test_Case_N`。
- 自动过滤空行。

---

## 🚀 验证方法

1. **重启服务器**
   ```powershell
   d:\conda\python.exe e:\apiprocess\unified_server_simple.py
   ```

2. **上传包含 `テストNo.` 列的 Excel**

3. **检查结果**
   - 下载生成的 JSON 文件。
   - 确认集合名称（`name` 字段）与 Excel 中的 ID 一致。

---

## ✨ 总结

现在生成的测试用例集合名称将直接对应 Excel 中的测试编号，完美解决了 ID 追踪问题！
