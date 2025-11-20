# 统一服务器应用

## 概述

统一服务器应用将原本分散的三个服务整合到一个启动文件中：
- **Excel处理API服务** (原 `flask_app.py`)
- **WebSocket实时通信服务** (原 `flask_websocket_fixed.py`)
- **提示词调试服务** (原 `prompt_debug_server.py`)

## 文件结构

```
unified_server.py          - 统一服务器主文件
start_unified_server.py    - 启动脚本（带依赖检查）
test_unified_server.py     - 测试脚本
UNIFIED_SERVER_README.md   - 本文档
```

## 功能特性

### 核心功能
✅ **Excel文件处理**: 上传Excel文件，自动生成API测试用例
✅ **实时通信**: WebSocket支持实时任务进度推送
✅ **模板管理**: 提示词模板的创建、编辑、渲染和调试
✅ **AI集成**: 支持多种AI模型的调用和调试
✅ **任务管理**: 异步任务处理，支持并发和队列管理

### 技术特性
- **端口自动检测**: 自动查找可用端口（5000-5100）
- **模块化设计**: 清晰的类结构，易于维护和扩展
- **异常处理**: 完善的错误处理和降级机制
- **资源管理**: 自动清理过期任务和文件

## API接口文档

### 系统管理接口
- `GET /api/health` - 健康检查
- `GET /api/system-status` - 系统状态和统计信息

### Excel处理接口
- `POST /api/upload-excel` - 上传Excel文件
- `GET /api/task-status/{task_id}` - 查询任务状态
- `GET /api/download-result/{task_id}` - 下载结果文件

### 模板管理接口
- `GET /api/prompt-templates` - 获取模板列表
- `POST /api/prompt-templates` - 创建新模板
- `GET /api/prompt-templates/{template_id}` - 获取单个模板
- `POST /api/prompt-templates/{template_id}/render` - 渲染模板
- `POST /api/prompt-templates/{template_id}/debug` - 调试模板

### WebSocket事件
- `connect/disconnect` - 连接管理
- `join_task_room` - 加入任务房间
- `join_debug_room` - 加入调试房间
- `ping/pong` - 心跳检测

## 安装和运行

### 1. 安装依赖

```bash
# 基础依赖
pip install flask flask-cors flask-socketio jinja2

# Excel处理依赖
pip install pandas openpyxl xlrd

# 可选：WebSocket客户端（用于测试）
pip install websocket-client
```

### 2. 启动服务器

#### 方法一：使用启动脚本（推荐）
```bash
python3 start_unified_server.py
```

#### 方法二：直接运行
```bash
python3 unified_server.py
```

### 3. 访问服务

启动成功后，服务将在自动选择的端口上运行（默认5000）。

**HTTP API**: `http://localhost:5000`
**WebSocket**: `ws://localhost:5000`

## 使用示例

### 1. 健康检查
```bash
curl http://localhost:5000/api/health
```

### 2. 上传Excel文件
```bash
curl -X POST \
  -F "file=@api.xlsx" \
  -F "output_name=result.json" \
  -F "parallel=true" \
  http://localhost:5000/api/upload-excel
```

### 3. 查询任务状态
```bash
curl http://localhost:5000/api/task-status/{task_id}
```

### 4. 下载结果
```bash
curl http://localhost:5000/api/download-result/{task_id} -o result.json
```

### 5. 管理提示词模板

#### 获取模板列表
```bash
curl http://localhost:5000/api/prompt-templates
```

#### 创建新模板
```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{
    "name": "测试模板",
    "category": "API测试",
    "description": "用于测试的模板",
    "template_content": "这是一个测试模板：{{test_param}}",
    "parameters": [
      {
        "name": "test_param",
        "type": "string",
        "description": "测试参数",
        "required": true,
        "example": "测试值"
      }
    ]
  }' \
  http://localhost:5000/api/prompt-templates
```

## 测试

运行测试脚本验证服务器功能：

```bash
# 等待服务器启动后运行
python3 test_unified_server.py
```

测试脚本会自动验证：
- 健康检查接口
- 模板管理功能
- 系统状态接口
- Excel上传功能（如果有Excel文件）

## 配置

### 环境变量
- `MAX_CONTENT_LENGTH`: 最大上传文件大小（默认50MB）
- `MAX_CONCURRENT_TASKS`: 最大并发任务数（默认2）
- `TASK_TIMEOUT`: 任务超时时间（默认30分钟）

### 配置文件
- `config.json`: AI模型配置
- `prompt_templates.json`: 模板数据存储

## 故障排除

### 常见问题

1. **端口被占用**
   - 服务器会自动查找可用端口
   - 检查启动日志中的实际端口号

2. **依赖缺失**
   - 使用 `start_unified_server.py` 会自动检查依赖
   - 根据提示安装缺失的包

3. **工作流不可用**
   - 检查 `complete_workflow_test.py` 文件是否存在
   - 如果不可用，会自动切换到模拟模式

4. **AI客户端不可用**
   - 检查 `fixed_parallel_processor_a.py` 文件是否存在
   - 检查 `config.json` 配置文件

### 日志分析

服务器启动时会显示详细的状态信息：
```
🚀 启动统一API服务器...
✅ 服务器配置完成
   端口: 5000
   WebSocket: 启用
   工作流: 启用
   AI客户端: 启用
```

## 架构说明

### 主要类结构

1. **UnifiedApp**: 统一应用主类
   - 负责Flask应用初始化和路由注册
   - 整合所有功能模块

2. **PromptTemplateManager**: 模板管理器
   - 提示词模板的CRUD操作
   - 模板数据持久化

3. **SimpleTaskManager**: 任务管理器
   - 异步任务处理
   - 任务队列和并发控制

4. **SimpleTaskInfo**: 任务信息类
   - 任务状态和进度跟踪

### 设计原则

- **单一职责**: 每个类专注于特定功能
- **松耦合**: 模块间依赖最小化
- **可扩展**: 易于添加新功能和接口
- **容错性**: 完善的异常处理和降级机制

## 开发和扩展

### 添加新接口

1. 在 `UnifiedApp._register_routes()` 中注册新路由
2. 实现对应的处理函数
3. 更新API文档

### 添加新功能模块

1. 创建新的管理器类
2. 在 `UnifiedApp.__init__()` 中初始化
3. 注册相应的路由和WebSocket事件

### 自定义配置

修改 `unified_server.py` 中的配置参数：
- 文件上传限制
- 并发任务数量
- 端口范围
- 超时设置

## 版本历史

### v1.0.0
- 整合三个独立服务到统一应用
- 支持Excel处理、模板管理、WebSocket通信
- 自动端口检测和依赖检查
- 完整的测试和文档

## 许可证

本项目采用 MIT 许可证。