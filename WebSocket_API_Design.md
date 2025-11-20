# WebSocket API 接口设计方案

## 🎯 整体架构

### 核心功能
- **上传Excel文件** → 启动异步处理任务
- **实时进度监控** → WebSocket推送任务状态和进度
- **结果下载** → 处理完成后返回最终结果文件

---

## 📡 WebSocket 通信协议

### 连接端点
```
ws://localhost:5000/socket.io
```

### 连接认证
```javascript
// 前端连接
const socket = io('http://localhost:5000', {
    auth: {
        client_id: 'uuid-string'  // 可选客户端标识
    }
});
```

---

## 🚀 核心WebSocket事件

### 1. 连接管理

#### 客户端 → 服务器
- `connect` - 建立连接
- `disconnect` - 断开连接
- `ping` - 心跳检测

#### 服务器 → 客户端
- `connected` - 连接成功确认
- `client_id` - 分配客户端ID
- `pong` - 心跳响应

### 2. 任务管理

#### 客户端 → 服务器
- `upload_excel` - 上传Excel文件
- `join_task_room` - 加入任务监控房间
- `get_task_status` - 查询任务状态
- `pause_task` - 暂停任务
- `resume_task` - 恢复任务
- `cancel_task` - 取消任务

#### 服务器 → 客户端
- `task_created` - 任务创建成功
- `task_started` - 任务开始处理
- `task_progress` - 实时进度更新
- `task_step` - 处理步骤变化
- `task_completed` - 任务完成
- `task_failed` - 任务失败
- `task_cancelled` - 任务取消
- `task_error` - 任务错误

---

## 📋 详细事件设计

### 1. 文件上传事件

#### 客户端发送
```json
{
  "event": "upload_excel",
  "data": {
    "file_name": "test_cases.xlsx",
    "file_size": 1048576,
    "options": {
      "parallel": true,
      "priority": 1
    }
  }
}
```

#### 服务器响应
```json
{
  "event": "task_created",
  "data": {
    "task_id": "task-uuid-string",
    "queue_position": 1,
    "estimated_time": 120,
    "status": "queued"
  }
}
```

### 2. 实时进度更新

#### 服务器推送格式
```json
{
  "event": "task_progress",
  "data": {
    "task_id": "task-uuid-string",
    "status": "processing",
    "progress": {
      "current_step": "并行处理测试用例",
      "current_step_index": 3,
      "total_steps": 5,
      "percentage": 60,
      "processed_cases": 8,
      "total_cases": 12,
      "eta": 30  // 预估剩余时间(秒)
    },
    "statistics": {
      "node_a_success": 7,
      "node_b_success": 6,
      "parallel_executions": 8
    }
  }
}
```

### 3. 处理步骤通知

#### 服务器推送
```json
{
  "event": "task_step",
  "data": {
    "task_id": "task-uuid-string",
    "step_name": "Excel数据处理",
    "step_index": 1,
    "step_status": "started",
    "message": "开始处理Excel文件"
  }
}
```

### 4. 任务完成通知

#### 服务器推送
```json
{
  "event": "task_completed",
  "data": {
    "task_id": "task-uuid-string",
    "result_file_url": "/api/download-result/task-uuid-string",
    "result_file_size": 524288,
    "total_time": 118,
    "statistics": {
      "total_cases": 12,
      "node_a_success": 12,
      "node_b_success": 11,
      "summary_success": 11,
      "failed_cases": 1
    }
  }
}
```

### 5. 日志通知

#### 服务器推送
```json
{
  "event": "task_log",
  "data": {
    "task_id": "task-uuid-string",
    "log_level": "info",  // info, warning, error
    "message": "成功加载12个测试用例",
    "timestamp": "2025-11-05T15:30:45Z"
  }
}
```

---

## 🔄 完整工作流程

### 阶段1: 建立连接
```mermaid
sequenceDiagram
    participant C as 前端
    participant S as 服务器

    C->>S: connect
    S->>C: connected
    Note over C: 建立 WebSocket 连接
```

### 阶段2: 文件上传
```mermaid
sequenceDiagram
    participant C as 前端
    participant S as 服务器
    participant W as 工作流

    C->>S: upload_excel (文件信息)
    S->>S: 创建任务ID
    S->>C: task_created (任务ID, 队列位置)
    S->>W: 提交任务到队列
```

### 阶段3: 实时进度监控
```mermaid
sequenceDiagram
    participant C as 前端
    participant S as 服务器
    participant W as 工作流

    W->>W: 处理任务
    W->>S: task_started
    S->>C: task_started
    W->>S: task_progress (60%)
    S->>C: task_progress
    W->>S: task_step (Excel处理完成)
    S->>C: task_step
```

### 阶段4: 任务完成
```mermaid
sequenceDiagram
    participant C as 前端
    participant S as 服务器
    participant W as 工作流

    W->>S: task_completed (结果文件)
    S->>C: task_completed (下载URL)
    C->>S: download_result
    S->>C: 返回 result.json 文件
```

---

## 📊 前端界面状态管理

### 状态枚举
```javascript
const TaskStatus = {
    QUEUED: 'queued',        // 排队中
    PROCESSING: 'processing', // 处理中
    COMPLETED: 'completed',   // 已完成
    FAILED: 'failed',         // 失败
    CANCELLED: 'cancelled'    // 已取消
};

const StepNames = {
    0: '等待处理',
    1: 'Excel数据处理',
    2: '加载Excel结果',
    3: '并行处理测试用例',
    4: '批量保存结果',
    5: '处理完成'
};
```

### UI状态更新流程
```javascript
class TaskManager {
    constructor() {
        this.tasks = new Map();
        this.setupWebSocket();
    }

    handleTaskProgress(data) {
        const task = this.tasks.get(data.task_id);
        if (task) {
            // 更新进度条
            this.updateProgressBar(data.progress.percentage);

            // 更新步骤文字
            this.updateStep(data.progress.current_step);

            // 更新统计信息
            this.updateStatistics(data.statistics);

            // 更新UI状态
            this.updateStatus(data.status);
        }
    }

    handleTaskCompleted(data) {
        const task = this.tasks.get(data.task_id);
        if (task) {
            // 显示完成状态
            this.showCompleted();

            // 提供下载按钮
            this.enableDownload(data.result_file_url);

            // 显示统计信息
            this.showStatistics(data.statistics);
        }
    }
}
```

---

## 🎯 API端点设计

### WebSocket连接
```
WebSocket: ws://localhost:5000/socket.io
```

### HTTP上传接口 (用于文件传输)
```
POST /api/upload-excel
Content-Type: multipart/form-data

参数:
- file: Excel文件
- client_id: WebSocket客户端ID
- parallel: 是否并行处理 (可选)
- priority: 任务优先级 (可选)
```

### HTTP下载接口
```
GET /api/download-result/{task_id}
Content-Type: application/json

返回: result.json 文件下载
```

### HTTP状态查询接口 (备用)
```
GET /api/task-status/{task_id}

返回: 任务状态和进度信息
```

---

## 📱 前端实现要点

### WebSocket连接管理
```javascript
class WebSocketManager {
    constructor(url) {
        this.url = url;
        this.socket = null;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
    }

    connect() {
        this.socket = io(this.url, {
            reconnection: true,
            reconnectionAttempts: this.maxReconnectAttempts,
            reconnectionDelay: 1000,
            timeout: 10000
        });

        this.setupEventHandlers();
    }

    setupEventHandlers() {
        this.socket.on('connect', (data) => {
            console.log('WebSocket连接成功:', data.client_id);
            this.onConnected(data);
        });

        this.socket.on('task_progress', (data) => {
            this.onTaskProgress(data);
        });

        this.socket.on('task_completed', (data) => {
            this.onTaskCompleted(data);
        });
    }
}
```

### 文件上传实现
```javascript
async function uploadExcel(file, options = {}) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('client_id', wsManager.getClientId());
    formData.append('parallel', options.parallel || true);
    formData.append('priority', options.priority || 0);

    try {
        const response = await fetch('/api/upload-excel', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();
        return result;
    } catch (error) {
        console.error('上传失败:', error);
        throw error;
    }
}
```

### 进度显示组件
```html
<!-- 进度条组件 -->
<div class="task-progress" data-task-id="">
    <div class="progress-header">
        <span class="task-name">test_cases.xlsx</span>
        <span class="task-status">处理中...</span>
    </div>

    <div class="progress-bar">
        <div class="progress-fill" style="width: 0%"></div>
    </div>

    <div class="progress-details">
        <span class="current-step">等待处理</span>
        <span class="progress-percentage">0%</span>
    </div>

    <div class="progress-stats">
        <span>节点A成功: <span class="node-a-success">0</span></span>
        <span>节点B成功: <span class="node-b-success">0</span></span>
        <span>处理用例: <span class="processed">0</span>/<span class="total">0</span></span>
    </div>
</div>
```

---

## 🔧 配置参数

### 服务器配置
```json
{
  "websocket": {
    "max_clients": 100,
    "ping_interval": 25000,
    "ping_timeout": 60000,
    "compression": true
  },
  "task": {
    "max_concurrent": 3,
    "queue_size": 50,
    "timeout": 1800,
    "cleanup_interval": 3600
  },
  "file": {
    "max_size": "50MB",
    "allowed_types": [".xlsx", ".xls"],
    "retention_time": 24
  }
}
```

### 前端配置
```javascript
const config = {
    websocket: {
        url: 'ws://localhost:5000',
        reconnectAttempts: 5,
        reconnectDelay: 1000,
        timeout: 10000
    },
    upload: {
        maxFileSize: 50 * 1024 * 1024,
        allowedTypes: ['.xlsx', '.xls'],
        timeout: 30000
    },
    ui: {
        progressUpdateInterval: 100,
        logMaxEntries: 100,
        autoScrollLogs: true
    }
};
```

---

## 📈 性能考虑

### 1. 消息频率控制
- **进度更新**: 每秒最多1次
- **日志推送**: 每秒最多5条
- **统计更新**: 每10秒1次

### 2. 内存管理
- **日志缓冲**: 最大100条
- **任务缓存**: 24小时后自动清理
- **连接管理**: 最大100个并发连接

### 3. 错误处理
- **断线重连**: 自动重连机制
- **消息确认**: 重要消息需确认
- **异常恢复**: 异常状态自动恢复

---

## 🧪 测试用例

### 1. 基本功能测试
- 连接建立和断开
- 文件上传和下载
- 进度实时更新
- 任务完成通知

### 2. 并发测试
- 多个客户端同时连接
- 多任务并发处理
- 消息传递可靠性

### 3. 异常测试
- 网络中断恢复
- 服务器重启重连
- 大文件处理超时

### 4. 性能测试
- 大量并发连接
- 高频消息传递
- 内存使用情况

---

## 📝 前端使用示例

### 基础使用
```javascript
// 1. 连接WebSocket
const socket = io('http://localhost:5000');

// 2. 监听任务更新
socket.on('task_progress', (data) => {
    updateProgressBar(data.progress.percentage);
});

// 3. 上传文件
const result = await uploadExcel(file);

// 4. 监听完成通知
socket.on('task_completed', (data) => {
    showDownloadButton(data.result_file_url);
});
```

### 高级使用
```javascript
// 任务管理类
class ExcelTaskManager {
    constructor() {
        this.socket = io('http://localhost:5000');
        this.tasks = new Map();
        this.setupEventHandlers();
    }

    async uploadFile(file, options = {}) {
        const result = await this.uploadExcel(file, options);

        // 保存任务信息
        this.tasks.set(result.task_id, {
            file: file.name,
            status: 'queued',
            progress: 0
        });

        // 创建UI组件
        this.createTaskUI(result.task_id);

        return result.task_id;
    }

    setupEventHandlers() {
        this.socket.on('task_progress', (data) => {
            this.updateTaskUI(data.task_id, data);
        });

        this.socket.on('task_completed', (data) => {
            this.handleTaskCompletion(data.task_id, data);
        });
    }
}

// 使用
const taskManager = new ExcelTaskManager();
const taskId = await taskManager.uploadFile(file);
```

---

## 🎯 总结

WebSocket API方案提供了：
- **实时性**: 毫秒级进度更新
- **效率**: 长连接避免重复请求
- **用户体验**: 流畅的实时反馈
- **可靠性**: 自动重连和错误恢复
- **扩展性**: 支持多客户端和并发任务

整个设计专注于核心功能：**上传Excel → 实时进度监控 → 结果下载**，通过WebSocket实现完美的实时用户体验。