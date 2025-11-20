# API测试用例生成器 (模块化版本)

基于Python和LangGraph框架的模块化API测试用例生成工具，采用三大核心模块架构：Excel处理模块、工作流模块、结果返回模块。

## 🏗️ 架构设计

### 核心模块

```
apiprocess/
├── modules/                          # 核心模块包
│   ├── excel_processor/             # Excel处理模块
│   │   ├── __init__.py
│   │   ├── reader.py               # Excel文件读取器
│   │   ├── parser.py               # 数据解析器
│   │   └── validator.py            # 数据验证器
│   ├── workflow/                    # 工作流模块
│   │   ├── __init__.py
│   │   ├── state.py                # 状态管理
│   │   ├── nodes.py                # LangGraph节点
│   │   ├── graph.py                # 工作流图
│   │   └── orchestrator.py         # 工作流编排器
│   └── result_processor/            # 结果处理模块
│       ├── __init__.py
│       ├── formatter.py            # 结果格式化器
│       ├── exporter.py             # 结果导出器
│       ├── validator.py            # 结果验证器
│       └── analyzer.py             # 结果分析器
├── main_modular.py                  # 模块化主程序
├── example_modular.py               # 模块化示例
├── requirements.txt                 # 依赖包
└── README_MODULAR.md               # 本文档
```

## 🎯 功能特性

### Excel处理模块
- 📊 **智能读取**: 支持多工作表Excel文件读取
- 🔍 **数据验证**: 全面的文件和数据有效性验证
- 📝 **智能解析**: 自动解析API请求、参数、响应信息
- ⚡ **性能优化**: 高效的大文件处理能力

### 工作流模块
- 🔄 **状态机驱动**: 基于LangGraph的可视化工作流
- 🛡️ **错误恢复**: 完善的异常处理和恢复机制
- 📊 **进度跟踪**: 实时执行进度和状态监控
- 🔧 **可扩展性**: 易于添加新的处理节点

### 结果处理模块
- 📄 **多格式导出**: JSON、XML、CSV、Markdown等格式
- 🔍 **结果验证**: 全面的测试用例质量验证
- 📈 **智能分析**: 深度的测试用例统计分析
- 🏆 **质量评估**: 自动化质量评分和改进建议

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 基础使用
```bash
# 使用模块化主程序
python main_modular.py

# 导出所有格式
python main_modular.py --all-formats

# 生成分析报告
python main_modular.py --analysis

# 同时导出所有格式并生成分析报告
python main_modular.py --all-formats --analysis
```

### 3. 运行示例
```bash
# 运行模块化演示
python example_modular.py
```

## 📖 使用指南

### 输入格式

**Excel文件**: `api.xlsx`
- **工作表**: `pairWirelessSwitchUnit`
- **目标列**:
  - `リクエスト` - API请求信息
  - `パラメータ` - API参数
  - `レスポンス` - API响应期望

### 输出格式

**主要输出**: `result.json`
```json
{
  "metadata": {
    "total_test_cases": 10,
    "generated_at": "2025-01-05T10:30:00",
    "generator": "API TestCase Generator (Modular)",
    "version": "2.0"
  },
  "test_cases": [...]
}
```

**其他格式**:
- `result.xml` - XML格式
- `result.csv` - CSV格式
- `result.md` - Markdown报告
- `result_analysis.json` - 分析报告

## 🔧 高级用法

### 1. 单独使用Excel处理模块
```python
from modules.excel_processor import ExcelReader, DataParser, ExcelValidator

# 读取和验证Excel
reader = ExcelReader("api.xlsx")
validator = ExcelValidator(reader)
validation_report = validator.get_full_validation_report("sheet", columns)

# 解析数据
parser = DataParser(reader)
raw_data = parser.extract_raw_data()
```

### 2. 单独使用工作流模块
```python
from modules.workflow import WorkflowOrchestrator

orchestrator = WorkflowOrchestrator()
result = await orchestrator.execute_workflow(
    input_file="api.xlsx",
    output_file="result.json"
)
```

### 3. 单独使用结果处理模块
```python
from modules.result_processor import ResultFormatter, ResultExporter, ResultAnalyzer

# 格式化结果
formatter = ResultFormatter(test_cases, metadata)
json_content = formatter.format_json()

# 导出多种格式
exporter = ResultExporter(test_cases, metadata)
exporter.export_all_formats("result")

# 分析结果
analyzer = ResultAnalyzer(test_cases, metadata)
analysis = analyzer.analyze_comprehensive()
```

## 📊 工作流程

```mermaid
graph TD
    A[初始化] --> B[Excel验证]
    B --> C[数据提取]
    C --> D[测试用例生成]
    D --> E[结果输出]
    E --> F[结果验证]

    B --> G[错误处理]
    C --> G
    D --> G
    E --> G
    F --> H[完成]
    G --> H
```

## 📈 质量保证

### 验证机制
- ✅ 文件存在性和格式验证
- ✅ 数据完整性和一致性检查
- ✅ 测试用例结构和内容验证
- ✅ 输出文件有效性验证

### 质量指标
- 📊 描述完整性覆盖率
- 🔧 参数完整性覆盖率
- ✅ 验证规则覆盖率
- 🎯 端点清晰度评分

### 分析功能
- 📈 HTTP方法分布分析
- 🔗 端点模式分析
- 📋 参数类型统计
- 📊 响应状态码分布
- 🏆 复杂度评估
- 📋 覆盖度分析

## 🔍 示例输出

### 执行摘要
```
🎯 API测试用例生成器 (模块化版本)
📁 输入文件: api.xlsx
📋 目标工作表: pairWirelessSwitchUnitsheet
🎯 目标列: ['リクエスト', 'パラメータ', 'レスポンス']
📤 输出文件: result.json
📄 导出格式: ['json', 'xml', 'csv', 'markdown']

✅ 工作流执行成功! 生成 15 个测试用例
🔍 结果验证: 通过
📄 导出完成: 4/4 种格式成功
📊 分析报告已生成: result_analysis.json

==================================================
📊 执行摘要
==================================================
✅ 状态: 成功
⏱️  执行时间: 0:00:03
📋 生成用例: 15 个
📄 导出格式: 4 种
🏆 质量评分: 92.5%
📈 分析报告: result_analysis.json
```

## 🛠️ 开发指南

### 添加新的Excel解析功能
在 `modules/excel_processor/parser.py` 中添加新的解析方法。

### 扩展工作流节点
在 `modules/workflow/nodes.py` 中定义新的节点函数，并在 `modules/workflow/graph.py` 中连接。

### 增加输出格式
在 `modules/result_processor/formatter.py` 中添加新的格式化方法。

### 自定义验证规则
在 `modules/result_processor/validator.py` 中添加新的验证逻辑。

## 🔧 配置选项

### 工作流配置
```python
config = {
    "target_sheet": "pairWirelessSwitchUnit",
    "target_columns": ["リクエスト", "パラメータ", "レスポンス"],
    "enable_validation": True,
    "enable_analysis": True
}
```

### 导出配置
```python
export_options = {
    "formats": ["json", "xml", "csv", "markdown"],
    "include_metadata": True,
    "pretty_print": True,
    "ensure_ascii": False
}
```

## 🐛 故障排除

### 常见问题

1. **Excel文件无法读取**
   - 检查文件是否被其他程序占用
   - 确认文件格式为.xlsx或.xls
   - 验证工作表名称是否正确

2. **目标列找不到**
   - 检查列名是否包含特殊字符
   - 确认列名完全匹配（包括空格）
   - 查看验证报告中的列名列表

3. **生成的测试用例为空**
   - 检查Excel数据是否包含有效内容
   - 确认目标列中至少有一列有数据
   - 查看执行日志中的详细信息

### 调试模式
```bash
# 运行详细调试版本
python example_modular.py
```

## 📄 许可证

本项目采用MIT许可证，详见LICENSE文件。

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这个项目！

## 📞 支持

如有问题或建议，请通过以下方式联系：
- 提交GitHub Issue
- 发送邮件至开发团队