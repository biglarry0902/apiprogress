# AI驱动的API测试用例生成系统 - 详细设计文档

## 📋 目录

1. [系统概述](#系统概述)
2. [架构设计](#架构设计)
3. [核心模块](#核心模块)
4. [数据流程](#数据流程)
5. [技术栈](#技术栈)
6. [配置管理](#配置管理)
7. [API接口规范](#api接口规范)
8. [WebSocket通信协议](#websocket通信协议)
9. [部署与运维](#部署与运维)
10. [扩展与维护](#扩展与维护)

---

## 📖 系统概述

### 项目背景
本项目是一个基于AI的API测试用例自动生成系统，能够通过分析Excel文档中的API描述信息，自动生成完整的Postman Collection测试用例，包括请求参数、响应验证和测试脚本。

### 核心功能
- 📊 **Excel文件解析**: 支持包含['リクエスト', 'パラメータ', 'レスポンス']列的Excel文档
- 🤖 **AI智能分析**: 使用ollama gemma3:27b模型进行智能分析和测试用例生成
- 🔄 **并行处理**: 支持多线程并行处理，提高处理效率
- 📡 **实时通信**: WebSocket实时推送任务进度和状态更新
- 📦 **结果导出**: 生成标准Postman Collection格式JSON文件
- 🛡️ **房间隔离**: WebSocket房间机制确保消息定向推送

### 技术特色
- **微服务架构**: 模块化设计，易于扩展和维护
- **异步处理**: 基于线程池的任务队列系统
- **实时反馈**: WebSocket提供实时进度监控
- **错误处理**: 完善的异常处理和错误恢复机制
- **配置驱动**: 灵活的配置管理系统

---

## 🏗️ 架构设计

### 系统架构图
```
┌─────────────────────────────────────────────────────────────┐
│                    前端界面层                                 │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  Web客户端   │  │  移动端App   │  │   第三方集成        │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP/WebSocket
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                  API网关层 (Flask + Socket.IO)                │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │         unified_server_simple.py                      │  │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────────────┐ │  │
│  │  │  HTTP路由    │ │ WebSocket   │ │   任务管理器        │ │  │
│  │  │  处理模块     │ │ 事件处理模块 │ │   (TaskManager)    │ │  │
│  │  └─────────────┘ └─────────────┘ └─────────────────────┘ │  │
│  └─────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ 任务分发
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     AI工作流处理层                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  数据预处理  │  │  并行AI处理  │  │   结果整合与保存     │  │
│  │             │  │             │ │                     │  │
│  │ Excel解析   │  │ 节点A:请求   │  │ Postman Collection  │  │
│  │ 数据验证    │  │ 节点B:响应   │  │ 格式化输出          │  │
│  │ 格式转换    │  │ 汇总节点    │  │ 文件存储            │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ 模型调用
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     AI模型服务层                             │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │              Ollama AI模型服务                           │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐  │  │
│  │  │ gemma3:27b   │  │  模型管理    │  │  请求路由       │  │  │
│  │  │ (主模型)     │  │  负载均衡    │  │  结果缓存       │  │  │
│  │  └─────────────┘  └─────────────┘  └─────────────────┘  │  │
│  └─────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ 数据存储
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     存储层                                   │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  文件系统    │  │  任务状态    │  │   配置文件          │  │
│  │  输入/输出   │  │  缓存存储    │  │  模板管理           │  │
│  │  结果归档    │  │  会话管理    │  │  日志记录           │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 核心设计原则

#### 1. 模块化设计
- **单一职责**: 每个模块专注于特定功能
- **松耦合**: 模块间通过接口交互，降低依赖
- **高内聚**: 相关功能集中在同一模块内

#### 2. 异步处理
- **任务队列**: 基于ThreadPoolExecutor的异步任务处理
- **非阻塞**: WebSocket提供实时状态反馈
- **并发控制**: 合理的并发数量控制资源使用

#### 3. 错误恢复
- **异常捕获**: 完善的try-catch机制
- **状态追踪**: 详细的任务状态记录
- **失败重试**: 支持任务失败后的重试机制

#### 4. 可扩展性
- **插件架构**: 支持AI模型的插拔式替换
- **配置驱动**: 通过配置文件控制行为
- **API标准化**: RESTful API设计规范

---

## 🔧 核心模块

### 1. 服务器核心模块 (unified_server_simple.py)

#### 1.1 Flask应用框架
```python
class UnifiedServer:
    """统一API服务器核心类"""
    def __init__(self, port=5000):
        self.app = Flask(__name__)
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        self.task_manager = SimpleTaskManager(self.socketio)
```

**核心功能**:
- HTTP API路由管理
- WebSocket事件处理
- 文件上传处理
- 任务状态查询
- 结果文件下载

#### 1.2 任务管理器 (SimpleTaskManager)
```python
class SimpleTaskManager:
    """简化的任务管理器"""
    def __init__(self, socketio=None):
        self.task_queue = queue.Queue(maxsize=100)
        self.active_tasks = {}
        self.task_results = {}
        self.max_workers = 2
        self.socketio = socketio
```

**主要职责**:
- 任务队列管理
- 并发任务执行
- 任务状态跟踪
- WebSocket进度推送

### 2. AI工作流处理模块

#### 2.1 完整工作流处理器 (CompleteWorkflowTest)
```python
class CompleteWorkflowTest:
    """完整的AI工作流测试处理器"""
    def __init__(self, excel_file: str, output_file: str):
        self.excel_file = excel_file
        self.output_file = output_file
        self.config = self._load_config()
```

**处理阶段**:
1. **Excel数据处理** (`_process_excel_data`)
2. **并行AI处理** (`_parallel_process_all_test_cases`)
3. **结果整合保存** (`_batch_process_and_save`)

#### 2.2 并行处理器
- **节点A处理器** (parallel_processor_a.py): 请求分析和生成
- **节点B处理器** (parallel_processor_b.py): 响应分析和验证
- **汇总处理器** (summary_processor.py): 结果整合和格式化
- **模板保存器** (template_save_processor.py): Postman格式输出

### 3. 配置管理模块

#### 3.1 配置文件结构 (config.json)
```json
{
    "ai_model": {
        "provider": "ollama",
        "ollama": {
            "base_url": "http://192.168.235.59:11434",
            "model": "gemma3:27b",
            "timeout": 120
        }
    },
    "prompt_template": {
        "request_template_path": "prompt/request_prompt.txt",
        "response_template_path": "prompt/response_prompt.txt"
    },
    "parallel_processing": {
        "enable_parallel": true,
        "max_workers": 2
    }
}
```

#### 3.2 提示词模板
- **请求处理模板** (prompt/request_prompt.txt)
- **响应处理模板** (prompt/response_prompt.txt)

---

## 📊 数据流程

### 处理流程图
```
┌─────────────────┐
│  Excel文件上传   │
└─────────────────┘
          │
          ▼
┌─────────────────┐     ┌─────────────────┐
│   文件验证      │────▶│   任务创建      │
└─────────────────┘     └─────────────────┘
          │                       │
          ▼                       ▼
┌─────────────────┐     ┌─────────────────┐
│  Excel数据解析   │     │   任务入队      │
│  - 读取Excel     │     │   - 生成TaskID  │
│  - 数据验证      │     │   - 状态设置    │
│  - 格式转换      │     │   - WebSocket通知│
└─────────────────┘     └─────────────────┘
          │                       │
          ▼                       ▼
┌─────────────────────────────────────────────────────────────┐
│                      并行AI处理阶段                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │  节点A处理    │  │  节点B处理    │  │    汇总处理          │  │
│  │  - 请求分析  │  │  - 响应分析  │  │  - 结果整合          │  │
│  │  - 参数生成  │  │  - 验证规则  │  │  - 格式化          │  │
│  │  - 基础脚本  │  │  - 测试断言  │  │  - 数据验证          │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────┐
│  结果保存        │
│  - JSON格式化    │
│  - Postman格式   │
│  - 文件存储      │
└─────────────────┘
          │
          ▼
┌─────────────────┐
│  任务完成        │
│  - 状态更新      │
│  - WebSocket通知 │
│  - 结果可用      │
└─────────────────┘
```

### 数据模型

#### 任务信息模型
```python
class SimpleTaskInfo:
    """任务信息数据类"""
    task_id: str
    file_name: str
    file_path: str
    result_file: str
    status: str  # "queued", "processing", "completed", "failed"
    progress: Dict[str, Any]
    created_at: str
    error_message: Optional[str]
    queue_position: int
    estimated_wait_time: int
```

#### 处理结果模型
```python
{
    "task_id": "uuid",
    "status": "completed",
    "progress": {
        "percentage": 100,
        "current_step": "处理完成",
        "processed_cases": 25,
        "total_cases": 25
    },
    "result_file": "results/filename.json",
    "result_file_size": 45678,
    "timestamp": "2025-11-17T03:15:00.000Z"
}
```

---

## 🛠️ 技术栈

### 后端技术
- **Python 3.8+**: 主要开发语言
- **Flask**: Web框架，提供HTTP API服务
- **Flask-SocketIO**: WebSocket支持，实现实时通信
- **pandas**: Excel数据处理
- **openpyxl**: Excel文件读写
- **ThreadPoolExecutor**: 并发任务处理
- **requests**: HTTP客户端，AI模型调用

### AI模型服务
- **Ollama**: 本地AI模型服务
- **gemma3:27b**: 主要使用的AI模型
- **API调用**: RESTful API接口调用

### 数据处理
- **Excel解析**: pandas + openpyxl
- **JSON处理**: 内置json模块
- **Postman Collection**: 标准JSON格式输出

### 通信协议
- **HTTP/HTTPS**: RESTful API
- **WebSocket (Socket.IO)**: 实时双向通信
- **Room机制**: 消息定向推送

---

## ⚙️ 配置管理

### 环境配置
```python
# 服务器配置
HOST = '0.0.0.0'
PORT = 5000
DEBUG = False

# 文件上传配置
UPLOAD_FOLDER = 'uploads'
RESULTS_FOLDER = 'results'
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
ALLOWED_EXTENSIONS = {'xlsx', 'xls'}

# 任务处理配置
MAX_WORKERS = 2
QUEUE_MAX_SIZE = 100
TASK_TIMEOUT = 3600  # 1小时

# AI模型配置
AI_MODEL_PROVIDER = 'ollama'
AI_MODEL_URL = 'http://192.168.235.59:11434'
AI_MODEL_NAME = 'gemma3:27b'
AI_MODEL_TIMEOUT = 120
```

### 动态配置
- **AI模型切换**: 通过config.json动态配置AI模型
- **并行度调整**: 可配置最大并发工作线程数
- **提示词模板**: 支持自定义AI提示词模板

---

## 🌐 API接口规范

### HTTP RESTful API

#### 1. 文件上传接口
```http
POST /api/upload-excel
Content-Type: multipart/form-data

file: [Excel文件]
output_name: result.json (可选)
parallel: true (可选)
client_id: abc123def456 (可选)
```

**响应示例**:
```json
{
    "success": true,
    "message": "文件上传成功，已加入处理队列",
    "data": {
        "task_id": "12345678-1234-1234-1234-123456789abc",
        "file_name": "api.xlsx",
        "file_size": 15678,
        "queue_position": 1,
        "estimated_wait_time": 30,
        "parallel": true,
        "websocket_events": ["task_started", "progress_update", "task_completed"]
    }
}
```

#### 2. 任务状态查询
```http
GET /api/task-status/{task_id}
```

#### 3. 结果文件下载
```http
GET /api/download-result/{task_id}
```

#### 4. 系统健康检查
```http
GET /api/health
```

#### 5. 系统状态查询
```http
GET /api/system-status
```

### WebSocket事件协议

#### 连接管理
- `connect`: 客户端连接
- `disconnect`: 客户端断开
- `connected`: 连接确认

#### 房间管理
- `join_task_room`: 加入任务房间
- `joined_room`: 房间加入确认

#### 任务监控
- `get_task_status`: 查询任务状态
- `task_status_update`: 状态查询响应
- `task_update`: 任务状态更新推送
  - `task_started`: 任务开始
  - `progress_update`: 进度更新
  - `task_completed`: 任务完成
  - `task_failed`: 任务失败

#### 心跳检测
- `ping`: 心跳请求
- `pong`: 心跳响应

---

## 🚀 部署与运维

### 部署要求

#### 系统要求
- **操作系统**: Linux/Windows/macOS
- **Python版本**: 3.8+
- **内存**: 最低4GB，推荐8GB+
- **存储**: 最低10GB可用空间
- **网络**: 稳定的互联网连接

#### 依赖服务
- **Ollama AI服务**: http://192.168.235.59:11434
- **gemma3:27b模型**: 已下载并可用

### 安装步骤

#### 1. 环境准备
```bash
# 创建虚拟环境
python -m venv apiprocess_env
source apiprocess_env/bin/activate  # Linux/macOS
# 或 apiprocess_env\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

#### 2. 配置检查
```bash
# 检查配置文件
python -c "import json; print(json.load(open('config.json'))"

# 检查AI模型连接
curl http://192.168.235.59:11434/api/tags
```

#### 3. 启动服务
```bash
# 启动主服务器
python unified_server_simple.py

# 或使用生产配置
gunicorn --bind 0.0.0.0:5000 --workers 4 unified_server_simple:app
```

### 运维监控

#### 日志管理
- **应用日志**: 控制台输出，支持重定向到文件
- **访问日志**: Flask访问日志
- **错误日志**: 异常堆栈信息

#### 性能监控
- **任务队列状态**: 活跃任务数、队列长度
- **系统资源**: CPU、内存、磁盘使用
- **AI模型状态**: 响应时间、成功率

#### 健康检查
```bash
# 检查服务状态
curl http://localhost:5000/api/health

# 检查系统状态
curl http://localhost:5000/api/system-status
```

---

## 🔧 扩展与维护

### 扩展指南

#### 1. 添加新的AI模型
1. 在`config.json`中添加模型配置
2. 实现模型调用接口
3. 更新模型选择逻辑

#### 2. 自定义处理节点
1. 继承基础处理器类
2. 实现具体的处理逻辑
3. 在工作流中注册新节点

#### 3. 扩展输出格式
1. 创建新的格式化器
2. 实现输出接口
3. 添加API端点支持

### 维护建议

#### 1. 定期维护
- **日志清理**: 定期清理历史日志文件
- **结果归档**: 将处理结果归档到长期存储
- **配置备份**: 定期备份配置文件

#### 2. 性能优化
- **并发调优**: 根据系统资源调整并发数量
- **缓存优化**: 实现AI模型响应缓存
- **数据库优化**: 如使用数据库，进行索引优化

#### 3. 安全加固
- **输入验证**: 加强文件上传安全检查
- **访问控制**: 实现API访问权限控制
- **数据加密**: 敏感数据加密存储

### 故障排除

#### 常见问题
1. **AI模型连接失败**: 检查Ollama服务状态和网络连接
2. **内存不足**: 调整并发工作线程数量
3. **文件处理错误**: 检查Excel文件格式和权限

#### 调试工具
- **健康检查**: `/api/health`
- **系统状态**: `/api/system-status`
- **任务监控**: WebSocket实时状态
- **日志分析**: 详细错误堆栈信息

---

## 📚 相关文档

### API文档
- [WebSocket_API_Documentation.md](./WebSocket_API_Documentation.md) - 完整WebSocket API规范
- [README.md](./README.md) - 项目说明和快速开始

### 配置文件
- [config.json](./config.json) - 系统配置文件
- [prompt/request_prompt.txt](./prompt/request_prompt.txt) - 请求处理提示词
- [prompt/response_prompt.txt](./prompt/response_prompt.txt) - 响应处理提示词

### 归档目录
- [archive/](./archive/) - 历史代码文件归档

---

## 📞 技术支持

### 联系方式
- **项目仓库**: 代码版本控制仓库
- **问题反馈**: 通过Issue系统提交问题
- **文档更新**: 定期更新技术文档

### 版本信息
- **当前版本**: v1.0.0
- **更新日期**: 2025-11-17
- **Python版本**: 3.8+
- **依赖版本**: 详见requirements.txt

---

*本文档最后更新时间: 2025-11-17 03:15:00*