# WebSocket API 完整接口文档

## 📋 概述

本项目提供完整的WebSocket API服务，支持实时文件上传、任务处理、进度监控和结果下载。服务基于Flask + SocketIO构建，具备企业级的稳定性和扩展性。

## 🌐 连接信息

### 服务地址
- **HTTP服务**: `http://localhost:5000`
- **WebSocket服务**: `ws://localhost:5000` (Socket.IO协议)
- **Socket.IO端点**: `http://localhost:5000/socket.io`

### 连接库支持
- **JavaScript**: `socket.io-client`
- **Python**: `python-socketio`
- **其他语言**: 支持Socket.IO协议的所有语言

---

## 📡 WebSocket事件接口

### 🔌 连接管理事件

#### 1. 客户端连接
```javascript
// 客户端发起连接
const socket = io('http://localhost:5000');

// 连接成功事件
socket.on('connect', () => {
    console.log('连接成功，Client ID:', socket.id);
});
```

**服务器响应**:
```json
{
    "client_id": "abc123def456",
    "message": "WebSocket连接成功",
    "timestamp": "2025-01-05T10:30:00.000Z"
}
```

#### 2. 连接确认
```javascript
// 服务器确认连接
socket.on('connected', (data) => {
    console.log('服务器确认:', data);
});
```

**响应格式**:
```json
{
    "client_id": "abc123def456",
    "message": "WebSocket连接成功",
    "timestamp": "2025-01-05T10:30:00.000Z"
}
```

#### 3. 断开连接
```javascript
// 连接断开事件
socket.on('disconnect', () => {
    console.log('连接已断开');
});
```

### 🏠 任务房间管理

#### 1. 加入任务房间
```javascript
// 加入特定任务的房间
socket.emit('join_task_room', {
    task_id: '12345678-1234-1234-1234-123456789abc'
});

// 房间加入成功
socket.on('joined_room', (data) => {
    console.log('已加入任务房间:', data);
});
```

**请求参数**:
```json
{
    "task_id": "string"  // 任务ID
}
```

**响应格式**:
```json
{
    "task_id": "12345678-1234-1234-1234-123456789abc",
    "message": "已加入任务 12345678-1234-1234-1234-123456789abc 的房间"
}
```

### 📊 任务状态查询

#### 1. 查询任务状态
```javascript
// 查询任务状态
socket.emit('get_task_status', {
    task_id: '12345678-1234-1234-1234-123456789abc'
});

// 接收状态查询结果
socket.on('task_status_update', (data) => {
    console.log('任务状态:', data);
});
```

**请求参数**:
```json
{
    "task_id": "string"  // 任务ID
}
```

**成功响应**:
```json
{
    "event": "status_query",
    "task_id": "12345678-1234-1234-1234-123456789abc",
    "data": {
        "task_id": "12345678-1234-1234-1234-123456789abc",
        "file_name": "api.xlsx",
        "status": "processing",
        "progress": {
            "current_step": "并行处理所有测试用例",
            "percentage": 60,
            "processed_cases": 15,
            "total_cases": 25,
            "workflow_node": "节点A/B",
            "step_description": "正在通过节点A和B并行处理测试用例 (15/25)...",
            "workflow_stage": "测试用例生成阶段",
            "next_stage": "批量保存"
        },
        "detailed_info": {
            "workflow_node": "节点A/B",
            "processed_cases": 15,
            "total_cases": 25,
            "step_description": "正在通过节点A和B并行处理测试用例 (15/25)...",
            "estimated_remaining_time": 60
        },
        "created_at": "2025-01-05T10:30:00.000Z"
    },
    "timestamp": "2025-01-05T10:30:30.000Z"
}
```

**任务不存在响应**:
```json
{
    "event": "task_not_found",
    "task_id": "12345678-1234-1234-1234-123456789abc",
    "message": "任务不存在或已过期",
    "timestamp": "2025-01-05T10:30:30.000Z"
}
```

### 📈 实时任务更新

#### 1. 任务状态更新推送
```javascript
// 接收任务状态更新
socket.on('task_update', (data) => {
    console.log('任务更新:', data);

    switch(data.event) {
        case 'task_started':
            console.log('任务开始');
            break;
        case 'progress_update':
            console.log('进度更新:', data.progress.percentage + '%');
            break;
        case 'task_completed':
            console.log('任务完成');
            break;
        case 'task_failed':
            console.log('任务失败:', data.error_message);
            break;
    }
});
```

**任务开始事件**:
```json
{
    "event": "task_started",
    "task_id": "12345678-1234-1234-1234-123456789abc",
    "status": "processing",
    "progress": {
        "current_step": "Excel数据处理",
        "percentage": 20,
        "processed_cases": 0,
        "total_cases": 0
    },
    "timestamp": "2025-01-05T10:30:05.000Z"
}
```

**进度更新事件**:
```json
{
    "event": "progress_update",
    "task_id": "12345678-1234-1234-1234-123456789abc",
    "status": "processing",
    "progress": {
        "current_step": "并行处理所有测试用例",
        "percentage": 60,
        "processed_cases": 15,
        "total_cases": 25,
        "workflow_node": "节点A/B",
        "step_description": "正在通过节点A和B并行处理测试用例 (15/25)...",
        "workflow_stage": "测试用例生成阶段"
    },
    "timestamp": "2025-01-05T10:30:30.000Z"
}
```

**任务完成事件**:
```json
{
    "event": "task_completed",
    "task_id": "12345678-1234-1234-1234-123456789abc",
    "status": "completed",
    "progress": {
        "current_step": "处理完成",
        "percentage": 100,
        "processed_cases": 25,
        "total_cases": 25
    },
    "result_file": "results/20250105_103000_api.xlsx_result.json",
    "result_file_size": 45678,
    "timestamp": "2025-01-05T10:32:15.000Z"
}
```

**任务失败事件**:
```json
{
    "event": "task_failed",
    "task_id": "12345678-1234-1234-1234-123456789abc",
    "status": "failed",
    "error_message": "Excel数据处理失败: 文件格式不支持",
    "timestamp": "2025-01-05T10:31:00.000Z"
}
```

### 💓 心跳检测

#### 1. Ping/Pong
```javascript
// 发送心跳
socket.emit('ping');

// 接收心跳响应
socket.on('pong', (data) => {
    console.log('心跳响应:', data.timestamp);
});
```

**Ping请求**: 无参数

**Pong响应**:
```json
{
    "timestamp": "2025-01-05T10:30:45.000Z"
}
```

---

## 🌐 HTTP API接口

WebSocket服务同时提供完整的HTTP API，用于文件上传和结果下载。

### 📤 文件上传

#### 上传Excel文件
```http
POST /api/upload-excel
Content-Type: multipart/form-data

file: [Excel文件]
output_name: result.json (可选)
parallel: true (可选)
client_id: abc123def456 (可选)
```

**成功响应 (201)**:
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
        "priority": 1,
        "client_id": "abc123def456",
        "websocket_enabled": true,
        "status_url": "/api/task-status/12345678-1234-1234-1234-123456789abc",
        "download_url": "/api/download-result/12345678-1234-1234-1234-123456789abc",
        "websocket_events": [
            "task_started",
            "progress_update",
            "task_completed",
            "task_failed",
            "task_error"
        ]
    }
}
```

### 📊 任务状态查询

#### 查询任务状态
```http
GET /api/task-status/{task_id}
```

**成功响应 (200)**:
```json
{
    "success": true,
    "data": {
        "task_id": "12345678-1234-1234-1234-123456789abc",
        "file_name": "api.xlsx",
        "status": "processing",
        "progress": {
            "current_step": "并行处理所有测试用例",
            "percentage": 60,
            "processed_cases": 15,
            "total_cases": 25,
            "workflow_stage": "测试用例生成阶段"
        },
        "detailed_info": {
            "workflow_node": "节点A/B",
            "processed_cases": 15,
            "total_cases": 25,
            "step_description": "正在通过节点A和B并行处理测试用例...",
            "estimated_remaining_time": 60
        },
        "system_info": {
            "active_tasks": 2,
            "queue_position": 1,
            "max_concurrent": 3,
            "websocket_clients": 2
        }
    }
}
```

### 📥 结果下载

#### 下载结果文件
```http
GET /api/download-result/{task_id}
```

**成功响应**: 文件下载 (application/json)

**文件不存在 (404)**:
```json
{
    "success": false,
    "message": "结果文件不存在或任务未完成",
    "error_code": "RESULT_FILE_NOT_FOUND"
}
```

### 🔍 系统状态

#### 健康检查
```http
GET /api/health
```

**响应**:
```json
{
    "success": true,
    "message": "API服务正常运行",
    "timestamp": "2025-01-05T10:30:00.000Z",
    "system_stats": {
        "active_tasks": 2,
        "queued_tasks": 1,
        "max_concurrent": 3,
        "cached_results": 5,
        "websocket_clients": 3
    },
    "websocket_clients": 3,
    "port": 5000
}
```

#### 系统详细状态
```http
GET /api/system-status
```

**响应**:
```json
{
    "success": true,
    "data": {
        "system_health": "healthy",
        "task_statistics": {
            "active_tasks": 2,
            "queued_tasks": 1,
            "cached_results": 5,
            "max_concurrent": 3
        },
        "websocket_statistics": {
            "connected_clients": 3,
            "clients": [
                {
                    "client_id": "abc123def456",
                    "connected_at": "2025-01-05T10:25:00.000Z",
                    "duration_seconds": 300
                }
            ]
        },
        "worker_status": {
            "active_workers": 2,
            "total_workers": 3
        },
        "resource_usage": {
            "disk_space": {
                "total": 107374182400,
                "used": 1073741824,
                "available": 106300444672
            }
        }
    }
}
```

---

## 📝 任务进度说明

### 🔄 工作流阶段

1. **Excel数据处理** (0-20%)
   - 解析Excel文件
   - 提取API用例信息
   - 验证数据格式

2. **加载Excel处理结果** (20-40%)
   - 加载预处理数据
   - 准备生成测试用例

3. **并行处理所有测试用例** (40-80%)
   - 节点A/B并行处理
   - AI生成测试用例
   - 数据验证和清理

4. **批量保存到最终文件** (80-90%)
   - 格式化结果数据
   - 生成JSON文件

5. **处理完成** (90-100%)
   - 文件保存完成
   - 统计信息汇总

### 🏗️ 工作流节点

- **预处理节点** (0-40%): 数据准备阶段
- **节点A/B** (40-80%): 并行处理阶段
- **汇总节点** (80-100%): 结果整合阶段

### 📊 进度信息字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `current_step` | string | 当前步骤名称 |
| `percentage` | number | 完成百分比 (0-100) |
| `processed_cases` | number | 已处理用例数 |
| `total_cases` | number | 总用例数 |
| `workflow_node` | string | 当前工作流节点 |
| `step_description` | string | 详细步骤描述 |
| `workflow_stage` | string | 工作流阶段 |
| `next_stage` | string | 下一阶段 |

---

## 💻 客户端示例

### JavaScript/HTML客户端

```html
<!DOCTYPE html>
<html>
<head>
    <title>WebSocket API 客户端示例</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.7.2/socket.io.js"></script>
</head>
<body>
    <div id="status">连接状态: 未连接</div>
    <div id="progress">进度: 0%</div>
    <div id="logs"></div>

    <script>
        const socket = io('http://localhost:5000');

        // 连接管理
        socket.on('connect', () => {
            document.getElementById('status').textContent = '连接状态: 已连接';
            console.log('连接成功, Client ID:', socket.id);
        });

        socket.on('disconnect', () => {
            document.getElementById('status').textContent = '连接状态: 已断开';
        });

        // 任务状态更新
        socket.on('task_update', (data) => {
            console.log('任务更新:', data);

            if (data.event === 'progress_update') {
                const progress = data.progress.percentage;
                document.getElementById('progress').textContent = `进度: ${progress}%`;

                addLog(`进度更新: ${progress}% - ${data.progress.current_step}`);
            } else if (data.event === 'task_completed') {
                addLog('任务完成! 文件大小: ' + formatFileSize(data.result_file_size));
            } else if (data.event === 'task_failed') {
                addLog('任务失败: ' + data.error_message, 'error');
            }
        });

        // 工具函数
        function addLog(message, type = 'info') {
            const logs = document.getElementById('logs');
            const entry = document.createElement('div');
            entry.textContent = `[${new Date().toLocaleTimeString()}] ${message}`;
            entry.className = `log-${type}`;
            logs.appendChild(entry);
            logs.scrollTop = logs.scrollHeight;
        }

        function formatFileSize(bytes) {
            if (bytes === 0) return '0 B';
            const k = 1024;
            const sizes = ['B', 'KB', 'MB', 'GB'];
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
        }

        // 上传文件示例
        async function uploadFile(file) {
            const formData = new FormData();
            formData.append('file', file);
            formData.append('output_name', 'result.json');
            formData.append('parallel', 'true');
            formData.append('client_id', socket.id);

            try {
                const response = await fetch('http://localhost:5000/api/upload-excel', {
                    method: 'POST',
                    body: formData
                });

                const result = await response.json();
                if (result.success) {
                    addLog(`文件上传成功, 任务ID: ${result.data.task_id}`);

                    // 加入任务房间
                    socket.emit('join_task_room', { task_id: result.data.task_id });
                } else {
                    addLog(`上传失败: ${result.message}`, 'error');
                }
            } catch (error) {
                addLog(`上传异常: ${error.message}`, 'error');
            }
        }
    </script>
</body>
</html>
```

### Python客户端

```python
import socketio
import requests
import json

# 创建Socket.IO客户端
sio = socketio.Client()

class WebSocketClient:
    def __init__(self, base_url="http://localhost:5000"):
        self.base_url = base_url
        self.task_id = None

        # 设置事件处理
        sio.on('connect', self.on_connect)
        sio.on('disconnect', self.on_disconnect)
        sio.on('task_update', self.on_task_update)
        sio.on('task_status_update', self.on_task_status_update)
        sio.on('joined_room', self.on_joined_room)

    def on_connect(self):
        print(f"✅ 连接成功: {sio.sid}")

    def on_disconnect(self):
        print("❌ 连接断开")

    def on_task_update(self, data):
        event = data.get('event', 'unknown')
        task_id = data.get('task_id', 'unknown')[:8] + "..."

        if event == 'progress_update':
            progress = data.get('progress', {})
            percentage = progress.get('percentage', 0)
            step = progress.get('current_step', 'N/A')
            print(f"📊 任务进度 [{task_id}]: {percentage}% - {step}")

        elif event == 'task_completed':
            file_size = data.get('result_file_size', 0)
            print(f"🎉 任务完成 [{task_id}]: 文件大小 {self._format_file_size(file_size)}")

        elif event == 'task_failed':
            error = data.get('error_message', '未知错误')
            print(f"❌ 任务失败 [{task_id}]: {error}")

    def on_task_status_update(self, data):
        if data.get('event') == 'status_query':
            task_data = data.get('data', {})
            progress = task_data.get('progress', {})
            print(f"🔍 状态查询: {progress.get('percentage', 0)}% - {progress.get('current_step', 'N/A')}")

    def on_joined_room(self, data):
        print(f"🏠 已加入任务房间: {data.get('task_id', 'unknown')[:8]}...")

    def connect(self):
        """连接到WebSocket服务器"""
        try:
            sio.connect(self.base_url)
            print("🔌 WebSocket连接成功")
            return True
        except Exception as e:
            print(f"❌ WebSocket连接失败: {e}")
            return False

    def upload_file(self, file_path, output_name="result.json"):
        """上传文件并监控处理进度"""
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                data = {
                    'output_name': output_name,
                    'parallel': 'true',
                    'client_id': sio.sid
                }

                response = requests.post(
                    f"{self.base_url}/api/upload-excel",
                    files=files,
                    data=data
                )

            if response.status_code == 201:
                result = response.json()
                if result.get('success'):
                    task_data = result.get('data', {})
                    self.task_id = task_data.get('task_id')

                    print(f"📤 文件上传成功")
                    print(f"   任务ID: {self.task_id}")
                    print(f"   队列位置: {task_data.get('queue_position', 'N/A')}")

                    # 加入任务房间
                    sio.emit('join_task_room', {'task_id': self.task_id})

                    return self.task_id
                else:
                    print(f"❌ 上传失败: {result.get('message')}")
            else:
                print(f"❌ 上传请求失败: HTTP {response.status_code}")

        except Exception as e:
            print(f"❌ 上传异常: {e}")

        return None

    def query_task_status(self):
        """查询任务状态"""
        if self.task_id:
            sio.emit('get_task_status', {'task_id': self.task_id})

    def download_result(self, save_path=None):
        """下载结果文件"""
        if not self.task_id:
            print("❌ 没有任务ID")
            return None

        try:
            response = requests.get(f"{self.base_url}/api/download-result/{self.task_id}")

            if response.status_code == 200:
                if not save_path:
                    import time
                    save_path = f"downloaded_result_{int(time.time())}.json"

                with open(save_path, 'wb') as f:
                    f.write(response.content)

                file_size = len(response.content)
                print(f"📥 结果下载成功: {save_path} ({self._format_file_size(file_size)})")
                return save_path
            else:
                print(f"❌ 下载失败: HTTP {response.status_code}")

        except Exception as e:
            print(f"❌ 下载异常: {e}")

        return None

    def disconnect(self):
        """断开连接"""
        if sio.connected:
            sio.disconnect()

    def _format_file_size(self, size):
        """格式化文件大小"""
        if size == 0:
            return "0 B"
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} TB"

# 使用示例
if __name__ == "__main__":
    client = WebSocketClient()

    if client.connect():
        # 上传文件
        task_id = client.upload_file("api.xlsx")

        if task_id:
            # 监控进度 (在实际应用中可以设置定时器)
            import time
            for i in range(30):  # 监控30次，每次间隔2秒
                client.query_task_status()
                time.sleep(2)

            # 下载结果
            client.download_result()

    client.disconnect()
```

---

## 🔧 错误处理

### 常见错误码

| 错误码 | 说明 | 解决方案 |
|--------|------|----------|
| `MISSING_FILE` | 没有找到文件 | 确保请求中包含file字段 |
| `EMPTY_FILENAME` | 文件名为空 | 检查上传的文件名 |
| `INVALID_FILE_FORMAT` | 文件格式不支持 | 仅支持.xlsx和.xls文件 |
| `TASK_NOT_FOUND` | 任务不存在或已过期 | 检查任务ID或重新上传 |
| `TASK_NOT_COMPLETED` | 任务未完成 | 等待任务完成后再下载 |
| `RESULT_FILE_NOT_FOUND` | 结果文件不存在 | 检查任务状态或重新处理 |
| `UPLOAD_FAILED` | 上传失败 | 检查文件大小和网络连接 |
| `STATUS_QUERY_FAILED` | 状态查询失败 | 检查任务ID是否正确 |
| `DOWNLOAD_FAILED` | 下载失败 | 检查网络连接和权限 |

### WebSocket错误处理

```javascript
socket.on('connect_error', (error) => {
    console.error('连接错误:', error);
    // 可以尝试重连
    setTimeout(() => {
        socket.connect();
    }, 5000);
});
```

---

## 📚 相关文档

- [README_Flask_API.md](./README_Flask_API.md) - Flask HTTP API文档
- [README_WebSocket_Test.md](./README_WebSocket_Test.md) - WebSocket测试指南
- [Extensible_WebSocket_Architecture.md](./Extensible_WebSocket_Architecture.md) - WebSocket架构设计
- [flask_websocket_fixed.py](./flask_websocket_fixed.py) - 服务器实现代码
- [test_websocket_complete.py](./test_websocket_complete.py) - 完整测试客户端

---

## 🚀 快速开始

1. **启动服务器**:
   ```bash
   python flask_websocket_fixed.py
   ```

2. **使用HTML客户端**:
   打开 `websocket_client_example.html`

3. **使用Python客户端**:
   ```bash
   python test_websocket_complete.py
   ```

4. **运行诊断**:
   ```bash
   python diagnose_workflow_error.py
   ```

---

## 📞 技术支持

如有问题，请检查：
1. 服务器是否正常启动
2. 网络连接是否正常
3. 文件格式是否正确
4. WebSocket连接状态

更多技术细节请参考相关源代码和测试文件。