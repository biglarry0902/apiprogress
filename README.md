# API测试用例生成器

基于Python和LangGraph框架的API测试用例生成工具，从Excel文件读取API用例并生成标准化的测试用例。

## 功能特性

- 📊 **Excel读取**: 从指定Excel文件和工作表读取API用例数据
- 🔄 **智能解析**: 自动解析请求、参数、响应信息
- 📝 **标准化生成**: 生成结构化的API测试用例
- ⚡ **LangGraph流程**: 使用状态机处理复杂的工作流程
- 🛡️ **错误处理**: 完善的错误处理和恢复机制
- 📈 **处理统计**: 详细的处理时间和结果统计

## 项目结构

```
apiprocess/
├── main.py                           # 主程序入口
├── requirements.txt                  # Python依赖
├── .env.example                     # 环境变量模板
├── .gitignore                       # Git忽略文件
├── README.md                        # 项目说明
├── api.xlsx                         # 输入Excel文件（测试数据）
├── result.json                      # 输出JSON文件（生成的测试用例）
├── analyze_excel.py                 # Excel分析工具（调试用）
└── src/
    ├── __init__.py
    ├── state.py                     # 应用状态管理
    ├── nodes.py                     # LangGraph节点实现
    ├── graph.py                     # 图配置和创建
    ├── excel_reader.py              # Excel读取模块
    └── test_case_generator.py       # 测试用例生成模块
```

## 输入输出格式

### 输入 (Excel文件)
- **文件**: `api.xlsx`
- **工作表**: `pairWirelessSwitchUnit`
- **关心列**:
  - `リクエスト` (Request) - API请求信息
  - `パラメータ` (Parameters) - API参数
  - `レスポンス` (Response) - API响应期望

### 输出 (JSON文件)
- **文件**: `result.json`
- **格式**: 标准化的API测试用例，包含请求方法、端点、参数、期望响应、验证规则等

## 安装和使用

1. **创建虚拟环境**:
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

2. **安装依赖**:
```bash
pip install -r requirements.txt
```

3. **运行程序**:
```bash
# 使用LangGraph模式（推荐）
python main.py

# 使用简单模式（不使用LangGraph）
python main.py --simple
```

## 工作流程

使用LangGraph实现的处理流程：

1. **初始化** (initialize)
   - 检查输入文件存在性
   - 设置处理参数

2. **Excel读取** (excel_reader)
   - 加载Excel文件
   - 提取目标列数据
   - 生成数据摘要

3. **测试用例生成** (test_generator)
   - 解析请求数据
   - 解析参数信息
   - 解析响应期望
   - 生成验证规则

4. **输出生成** (output_generator)
   - 格式化测试用例
   - 保存到JSON文件
   - 生成处理统计

5. **验证** (validator)
   - 验证输出文件
   - 检查结果完整性

## 示例输出

```json
{
  "metadata": {
    "total_test_cases": 10,
    "generated_at": "2025-01-05T10:30:00",
    "generator": "API TestCase Generator",
    "version": "1.0"
  },
  "test_cases": [
    {
      "id": 1,
      "name": "API测试用例_1",
      "description": "GET /api/wireless/switch",
      "method": "GET",
      "endpoint": "/api/wireless/switch",
      "parameters": {
        "query_params": {"param1": "value1"},
        "body_params": {},
        "headers": {},
        "path_params": {}
      },
      "expected_response": {
        "status_code": 200,
        "body": {"status": "success"}
      },
      "validation_rules": [
        {
          "type": "status_code",
          "expected": 200,
          "description": "验证状态码为 200"
        }
      ]
    }
  ]
}
```

## 开发

- **代码格式化**: `black .`
- **代码检查**: `flake8 .`
- **测试**: `pytest`

## 扩展

可以通过修改以下模块来自定义功能：
- `src/excel_reader.py`: 自定义Excel读取逻辑
- `src/test_case_generator.py`: 自定义测试用例生成规则
- `src/nodes.py`: 自定义LangGraph节点处理逻辑