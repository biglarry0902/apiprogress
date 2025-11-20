# WebSocket API 完整测试指南

## 📋 概述

`test_websocket_complete.py` 是一个完整的WebSocket API测试脚本，用于测试从建立WebSocket连接到文件上传、进度监控、结果下载的完整工作流程。

## 🚀 快速开始

### 1. 启动WebSocket服务

```bash
# 启动WebSocket增强的Flask服务
python flask_websocket.py
```

服务将在 `http://localhost:5000` 启动，WebSocket地址为 `ws://localhost:5000`

### 2. 运行测试脚本

```bash
# 使用默认配置测试
python test_websocket_complete.py

# 指定Excel文件
python test_websocket_complete.py api.xlsx

# 指定Excel文件和服务地址
python test_websocket_complete.py api.xlsx http://localhost:5000
```

## 📊 测试流程

### 完整测试步骤

1. **WebSocket连接测试**
   - 建立WebSocket连接到服务器
   - 验证连接状态和获取客户端ID
   - 设置心跳检测机制

2. **文件上传测试**
   - 上传指定的Excel文件（默认: `api.xlsx`）
   - 获取任务ID和队列信息
   - 自动加入任务房间以接收实时更新

3. **进度监控测试**
   - 实时接收WebSocket任务状态更新
   - 监控5个处理阶段的进度
   - 显示处理日志和错误信息
   - 支持超时控制（默认5分钟）

4. **结果下载测试**
   - 任务完成后自动下载结果文件
   - 保存为时间戳命名的JSON文件
   - 预览文件内容和统计信息

## 🔧 配置选项

### 脚本参数

```bash
python test_websocket_complete.py [excel_file] [base_url]
```

- `excel_file`: 要测试的Excel文件路径（默认: `api.xlsx`）
- `base_url`: WebSocket服务地址（默认: `http://localhost:5000`）

### 内置配置

```python
# 默认超时设置
UPLOAD_TIMEOUT = 30秒        # 文件上传超时
MONITOR_TIMEOUT = 300秒      # 进度监控超时
DOWNLOAD_TIMEOUT = 30秒      # 文件下载超时

# 默认上传参数
OUTPUT_NAME = "test_result.json"  # 输出文件名
PARALLEL = True                    # 启用并行处理
PRIORITY = 1                       # 任务优先级
```

## 📡 WebSocket事件处理

### 连接管理事件

```python
@socketio.on('connect')
def handle_connect():
    # WebSocket连接建立成功

@socketio.on('disconnect')
def handle_disconnect():
    # WebSocket连接断开

@socketio.on('connected')
def handle_connected(data):
    # 服务器确认连接
```

### 任务相关事件

```python
@socketio.on('task_update')
def handle_task_update(data):
    # 实时任务状态更新
    # 包括: task_started, progress_update, task_completed, task_failed

@socketio.on('task_status_update')
def handle_task_status_update(data):
    # 任务状态查询结果

@socketio.on('joined_room')
def handle_joined_room(data):
    # 成功加入任务房间
```

## 📈 输出示例

### 连接成功
```
🔌 正在建立WebSocket连接...
✅ WebSocket连接成功!
   Client ID: abc123def456
📡 服务器确认连接: {'client_id': 'abc123def456', 'timestamp': '2025-01-05T10:30:00'}
```

### 文件上传
```
📤 正在上传文件: api.xlsx
✅ 文件上传成功!
   任务ID: 12345678-1234-1234-1234-123456789abc
   文件名: api.xlsx
   文件大小: 15.23 KB
   队列位置: 1
   预估等待: 30秒
   并行处理: True
🏠 已加入任务房间: 12345678...
```

### 进度监控
```
📊 任务状态更新 [task_started]
   任务ID: 12345678...
   状态: processing
   进度: 20%
   当前步骤: Excel数据处理

📊 任务状态更新 [progress_update]
   任务ID: 12345678...
   状态: processing
   进度: 60%
   当前步骤: 并行处理所有测试用例(25个)
   处理进度: 15/25

🎉 任务完成!
   结果文件: results/20250105_103000_api.xlsx_test_result.json
   文件大小: 45.67 KB
```

### 结果下载
```
📥 正在下载结果文件...
   任务ID: 12345678...
✅ 结果文件下载成功!
   文件名: downloaded_result_20250105_103005.json
   文件大小: 45.67 KB

📋 文件内容预览:
   总测试用例: 25
   生成时间: 2025-01-05T10:30:05
   生成器: API TestCase Generator
   测试用例数量: 25
   第一个用例: API测试用例_1
   方法: GET
   端点: /api/wireless/switch
```

## 🛠️ 故障排除

### 常见问题

#### 1. WebSocket连接失败
```
❌ WebSocket连接失败: Connection refused
```
**解决方案**: 确保WebSocket服务已启动
```bash
python flask_websocket.py
```

#### 2. 文件不存在
```
❌ 文件不存在: api.xlsx
```
**解决方案**: 确保Excel文件存在于当前目录，或指定正确的文件路径

#### 3. 服务不可用
```
❌ 无法连接到服务: ConnectionError
```
**解决方案**: 检查服务是否在指定地址运行，或更改服务地址
```bash
python test_websocket_complete.py api.xlsx http://localhost:8080
```

#### 4. 任务超时
```
⏰ 监控超时
```
**解决方案**: 增加超时时间或检查服务器负载情况

### 调试模式

在脚本中添加调试输出：
```python
# 启用详细日志
import logging
logging.basicConfig(level=logging.DEBUG)

# 查看Socket.IO详细日志
sio = socketio.Client(logger=True, engineio_logger=True)
```

## 📊 测试结果解读

### 成功状态
```
📊 测试结果摘要
==================================================
WebSocket连接: ✅ 成功
文件上传: ✅ 成功
进度监控: ✅ 成功
结果下载: ✅ 成功

🎉 所有测试通过!
```

### 失败状态
```
📊 测试结果摘要
==================================================
WebSocket连接: ✅ 成功
文件上传: ✅ 成功
进度监控: ❌ 失败
结果下载: ❌ 失败

❌ 错误列表:
   1. 任务失败: Excel数据处理异常
   2. 结果文件不存在或任务未完成

💥 测试失败!
```

## 🔗 相关文件

- `flask_websocket.py` - WebSocket服务器实现
- `websocket_client_example.html` - Web客户端示例
- `requirements_websocket.txt` - WebSocket相关依赖
- `complete_workflow_test.py` - 完整工作流处理器

## 📝 注意事项

1. **文件格式**: 仅支持 `.xlsx` 和 `.xls` 格式的Excel文件
2. **文件大小**: 默认限制最大50MB
3. **并发限制**: 默认最大3个并发任务
4. **结果缓存**: 下载结果文件保存24小时后自动清理
5. **网络要求**: 确保客户端能访问服务器地址

## 🎯 高级用法

### 自定义测试参数

```python
# 创建自定义测试实例
tester = WebSocketAPITester(
    base_url="http://localhost:5000",
    api_file="custom_api.xlsx"
)

# 自定义监控超时
success = tester.monitor_task_progress(timeout=600)  # 10分钟超时
```

### 批量测试

```python
import glob

# 测试多个Excel文件
excel_files = glob.glob("test_*.xlsx")
for file in excel_files:
    print(f"\n🧪 测试文件: {file}")
    tester = WebSocketAPITester(api_file=file)
    tester.run_complete_test()
```

### 集成到CI/CD

```bash
#!/bin/bash
# CI/CD测试脚本

# 启动服务
python flask_websocket.py &
SERVER_PID=$!

# 等待服务启动
sleep 10

# 运行测试
python test_websocket_complete.py

# 清理
kill $SERVER_PID
```

通过这个完整的测试脚本，你可以全面验证WebSocket服务的所有核心功能，确保系统稳定可靠。