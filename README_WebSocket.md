# Flask + WebSocket API 服务说明

## 🚀 WebSocket增强版特性

### 核心优势
- **实时通信**: WebSocket实现实时任务状态推送
- **进度监控**: 实时获取处理进度和日志
- **双向通信**: 支持前后端双向消息传递
- **房间管理**: 客户端可加入特定任务房间
- **心跳检测**: 自动检测连接状态

---

## 📋 WebSocket事件列表

### 连接管理事件
- `connect` - 客户端连接
- `disconnect` - 客户端断开连接
- `ping/pong` - 心跳检测

### 任务相关事件
- `task_update` - 任务状态更新通知
- `task_started` - 任务开始处理
- `progress_update` - 进度更新通知
- `task_completed` - 任务完成通知
- `task_failed` - 任务失败通知
- `task_error` - 任务异常通知

### 客户端控制事件
- `join_task_room` - 加入任务房间
- `get_task_status` - 查询任务状态

---

## 🔄 WebSocket vs HTTP 轮询对比

| 特性 | HTTP轮询 | WebSocket |
|------|---------|-----------|
| 实时性 | 延迟较高 | 实时推送 |
| 服务器负载 | 高（频繁请求） | 低（长连接） |
| 网络开销 | 大（重复请求头） | 小（轻量消息） |
| 连接管理 | 无状态 | 有状态 |
| 双向通信 | 单向 | 双向 |

---

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install -r requirements_websocket.txt
```

### 2. 启动WebSocket服务
```bash
python flask_websocket.py
```

### 3. 打开前端页面
```bash
# 在浏览器中打开
open websocket_client_example.html
# 或
start http://localhost:5000/websocket_client_example.html
```

### 4. 测试实时通信
- 上传Excel文件
- 观察实时进度更新
- 查看任务完成通知

---

## 📡 WebSocket API 使用方法

### JavaScript客户端
```javascript
// 连接WebSocket
const socket = io('http://localhost:5000');

// 监听连接
socket.on('connect', function(data) {
    console.log('WebSocket连接成功:', data.client_id);
});

// 监听任务更新
socket.on('task_update', function(data) {
    console.log('任务状态更新:', data);
    // 处理进度、状态、日志等
    updateUI(data);
});

// 加入任务房间
socket.emit('join_task_room', { task_id: 'your-task-id' });

// 查询任务状态
socket.emit('get_task_status', { task_id: 'your-task-id' });

// 心跳检测
setInterval(() => {
    socket.emit('ping');
}, 30000);
```

### Python客户端
```python
import socketio

# 创建客户端
sio = socketio.Client()

@sio.event
def connect():
    print('WebSocket连接成功')

@sio.event
def task_update(data):
    print('任务状态更新:', data)
    # 处理任务更新

# 连接服务器
sio.connect('http://localhost:5000')
```

---

## 🎯 完整使用流程

### 1. 前端连接WebSocket
```javascript
const socket = io('http://localhost:5000');

socket.on('connect', (data) => {
    console.log('连接成功，Client ID:', data.client_id);
    // 保存client_id用于上传文件
    window.clientId = data.client_id;
});
```

### 2. 上传文件（带client_id）
```javascript
const formData = new FormData();
formData.append('file', file);
formData.append('client_id', window.clientId);  // 关键：传递client_id

const response = await fetch('/api/upload-excel', {
    method: 'POST',
    body: formData
});

const { task_id } = await response.json();
```

### 3. 自动接收实时更新
```javascript
socket.on('task_update', (data) => {
    if (data.task_id === task_id) {
        // 更新进度条
        updateProgressBar(data.progress.percentage);

        // 更新当前步骤
        updateCurrentStep(data.progress.current_step);

        // 显示日志
        if (data.logs) {
            data.logs.forEach(log => {
                addLog(log.message, log.timestamp);
            });
        }

        // 处理完成状态
        if (data.event === 'task_completed') {
            showSuccess(data.result_file);
        }
    }
});
```

### 4. 下载结果文件
```javascript
if (status === 'completed') {
    // 方法1: 直接下载
    window.location.href = `/api/download-result/${task_id}`;

    // 方法2: 获取文件内容
    const response = await fetch(`/api/download-result/${task_id}`);
    const blob = await response.blob();
    saveAs(blob, 'result.json');
}
```

---

## 📊 实时数据推送

### 进度更新
```javascript
socket.on('task_update', (data) => {
    // 数据格式
    {
        "event": "progress_update",
        "task_id": "abc123",
        "status": "processing",
        "progress": {
            "current_step": "并行处理所有测试用例",
            "current_step_index": 3,
            "total_steps": 5,
            "percentage": 60,
            "processed_cases": 8,
            "total_cases": 12
        },
        "logs": [
            {
                "timestamp": "2025-11-05T15:30:45.123Z",
                "message": "开始处理第8个测试用例"
            }
        ],
        "timestamp": "2025-11-05T15:30:45.456Z"
    }

    // 更新UI
    updateProgressBar(data.progress.percentage);
    updateStatus(data.progress.current_step);
    updateCaseProgress(data.progress.processed_cases, data.progress.total_cases);
});
```

### 任务完成通知
```javascript
socket.on('task_update', (data) => {
    if (data.event === 'task_completed') {
        // 任务完成
        showCompletionMessage();
        enableDownloadButton(data.task_id, data.result_file_size);

        // 显示完成统计
        const stats = data.statistics;
        console.log(`处理完成: ${stats.node_a_success}个节点A成功, ${stats.node_b_success}个节点B成功`);
    }
});
```

### 错误处理
```javascript
socket.on('task_update', (data) => {
    if (data.event === 'task_failed') {
        // 任务失败
        showErrorMessage(data.error_message);

        // 显示错误日志
        if (data.logs) {
            data.logs.forEach(log => {
                addErrorLog(log.message);
            });
        }
    }
});
```

---

## 🛠️ 房间管理

### 加入任务房间
```javascript
// 上传文件后加入房间
socket.emit('join_task_room', { task_id: taskId });

// 服务器确认
socket.on('joined_room', (data) => {
    console.log('已加入房间:', data.task_id);
});
```

### 多客户端监控同一任务
```javascript
// 多个客户端可以同时监控同一个任务
// 所有客户端都会收到更新通知
socket.on('task_update', (data) => {
    // 所有连接的客户端都会收到此消息
    updateSharedProgress(data);
});
```

---

## 🔧 配置选项

### WebSocket配置
```python
# 在 flask_websocket.py 中
socketio = SocketIO(
    app,
    cors_allowed_origins="*",           # 允许跨域
    async_mode='threading',            # 线程模式
    ping_timeout=60,                    # ping超时
    ping_interval=25,                   # ping间隔
    max_http_buffer_size=1e8            # HTTP缓冲区大小
)
```

### 客户端配置
```javascript
const socket = io('http://localhost:5000', {
    transports: ['websocket'],          // 强制使用WebSocket
    upgrade: false,                     // 禁用升级
    rememberUpgrade: false,             // 不记住升级
    timeout: 20000,                     // 连接超时
    autoConnect: true,                  // 自动连接
    reconnection: true,                  // 自动重连
    reconnectionAttempts: 5,            // 重连次数
    reconnectionDelay: 1000             // 重连延迟
});
```

---

## 📈 性能优化

### 1. 消息压缩
```python
# 启用消息压缩
socketio = SocketIO(
    app,
    engineio_logger=True,
    compression=True
)
```

### 2. 消息过滤
```javascript
// 只订阅相关的任务更新
socket.on('task_update', (data) => {
    if (data.task_id === currentTaskId) {
        // 处理相关任务更新
        handleTaskUpdate(data);
    }
});
```

### 3. 批量更新
```javascript
// 批量收集日志，减少频繁更新
let logBuffer = [];
let logTimer = null;

socket.on('task_update', (data) => {
    if (data.logs) {
        logBuffer.push(...data.logs);

        clearTimeout(logTimer);
        logTimer = setTimeout(() => {
            flushLogs();
        }, 1000);  // 1秒后批量更新
    }
});
```

---

## 🧪 测试方法

### 1. 打开测试页面
```bash
python flask_websocket.py
# 浏览器打开: http://localhost:5000/websocket_client_example.html
```

### 2. 测试功能
1. 上传Excel文件
2. 观察实时进度更新
3. 查看WebSocket连接状态
4. 测试多客户端同时监控

### 3. 开发者工具调试
```javascript
// 在浏览器开发者工具中查看WebSocket消息
// Network -> WS 标签页 -> 查看消息流
```

---

## 🔍 故障排除

### 常见问题

1. **WebSocket连接失败**
   - 检查端口5000是否开放
   - 确认防火墙设置
   - 检查服务器是否正常启动

2. **消息接收不到**
   - 确认事件名称正确
   - 检查客户端ID是否匹配
   - 验证房间加入是否成功

3. **连接断开频繁**
   - 调整ping间隔
   - 检查网络稳定性
   - 启用自动重连

### 调试模式
```javascript
// 开启调试模式
const socket = io('http://localhost:5000', {
    transports: ['websocket'],
    forceNew: true,
    reconnection: true
});

// 监听所有事件
socket.onAny((eventName, ...args) => {
    console.log(`收到事件: ${eventName}`, args);
});
```

---

## 📝 最佳实践

### 1. 错误处理
```javascript
socket.on('connect_error', (error) => {
    console.error('WebSocket连接失败:', error);
    // 显示友好错误信息
    showConnectionError();
});
```

### 2. 状态管理
```javascript
class TaskManager {
    constructor() {
        this.tasks = new Map();
        this.setupWebSocket();
    }

    setupWebSocket() {
        this.socket = io('http://localhost:5000');
        this.setupEventHandlers();
    }

    setupEventHandlers() {
        this.socket.on('task_update', (data) => {
            const task = this.tasks.get(data.task_id);
            if (task) {
                task.update(data);
                this.render(task);
            }
        });
    }
}
```

### 3. 资源清理
```javascript
// 组件卸载时清理WebSocket
window.addEventListener('beforeunload', () => {
    if (socket) {
        socket.disconnect();
    }
});
```

WebSocket增强版API提供了完整的实时通信能力，大幅提升了用户体验和系统响应性！🚀