# 详细API接口规格说明

## 🌐 服务基础信息

### 服务地址
```
WebSocket: ws://localhost:5000/socket.io
HTTP API: http://localhost:5000/api
```

### 支持的域名 (Domain)
```
1. excel - Excel文件处理域 (当前开发)
2. chat - 聊天机器人域 (未来扩展)
3. knowledge - 知识库域 (未来扩展)
4. system - 系统管理域 (基础功能)
```

### 认证方式
```
当前版本：无需认证
未来版本：API Key / JWT Token
```

---

## 📡 WebSocket接口详细规格

### 连接端点
```
WebSocket: ws://localhost:5000/socket.io
```

### 连接参数
```javascript
const socket = io('http://localhost:5000', {
    // 基础配置
    transports: ['websocket'],
    upgrade: false,
    forceNew: true,
    autoConnect: true,

    // 超时设置
    timeout: 20000,
    reconnection: true,
    reconnectionAttempts: 5,
    reconnectionDelay: 1000,
    reconnectionDelayMax: 5000,

    // 连接认证 (未来)
    auth: {
        api_key: "your-api-key"  // 可选
    }
});
```

### 连接成功响应
```json
{
    "event": "connected",
    "data": {
        "client_id": "client-uuid-string",
        "session_id": "session-uuid-string",
        "server_time": "2025-11-05T15:30:45.123Z",
        "server_version": "1.0.0",
        "domains": ["excel", "system"],
        "capabilities": {
            "max_file_size": 52428800,
            "supported_formats": [".xlsx", ".xls"],
            "max_concurrent_tasks": 3
        }
    }
}
```

---

## 📊 Excel处理域详细接口

### 1. 文件上传请求

#### WebSocket事件
```javascript
// 客户端发送
socket.emit('upload_request', {
    "domain": "excel",
    "event": "upload_request",
    "data": {
        "file_name": "test_cases.xlsx",
        "file_size": 1048576,
        "file_type": "xlsx",
        "options": {
            "parallel": true,
            "priority": 1,
            "batch_size": 3,
            "timeout": 1800
        }
    },
    "request_id": "req-uuid-string"
});

// 服务器响应
{
    "event": "upload_response",
    "data": {
        "request_id": "req-uuid-string",
        "status": "success",
        "upload_url": "/api/upload-excel",
        "session_id": "upload-session-uuid",
        "upload_token": "upload-token-string",
        "expires_at": "2025-11-05T15:35:45Z"
    }
}
```

#### HTTP上传接口 (辅助)
```
POST /api/upload-excel
Content-Type: multipart/form-data

参数:
- file: Excel文件 (.xlsx, .xls)
- client_id: WebSocket客户端ID
- upload_token: 上传令牌 (可选)
- parallel: 是否并行处理 (boolean, 默认: true)
- priority: 任务优先级 (integer, 默认: 0)
- output_name: 输出文件名 (string, 默认: result.json)
- description: 任务描述 (string, 可选)
```

**请求示例:**
```bash
curl -X POST \
  http://localhost:5000/api/upload-excel \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test_cases.xlsx" \
  -F "client_id=client-uuid-string" \
  -F "parallel=true" \
  -F "priority=1" \
  -F "output_name=my_result.json"
```

**成功响应:**
```json
{
    "success": true,
    "message": "文件上传成功",
    "data": {
        "task_id": "task-uuid-string",
        "file_name": "test_cases.xlsx",
        "file_size": 1048576,
        "queue_position": 1,
        "estimated_wait_time": 120,
        "parallel": true,
        "priority": 1,
        "output_name": "my_result.json",
        "status": "pending",
        "created_at": "2025-11-05T15:30:45Z"
    }
}
```

### 2. 实时进度监控

#### 任务进度更新
```javascript
// 服务器推送
socket.on('task_progress', (data) => {
    // 数据格式详见下方
});
```

**推送格式:**
```json
{
    "domain": "excel",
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
            "eta": 30,
            "speed": "cases/min",
            "remaining_time": 30
        },
        "step_details": {
            "step_1": {
                "name": "Excel数据处理",
                "status": "completed",
                "time": 5,
                "items_processed": 12
            },
            "step_2": {
                "name": "加载Excel处理结果",
                "status": "completed",
                "time": 2,
                "items_processed": 12
            },
            "step_3": {
                "name": "并行处理测试用例",
                "status": "in_progress",
                "time": 45,
                "items_processed": 8,
                "total_items": 12
            },
            "step_4": {
                "name": "批量保存结果",
                "status": "pending",
                "time": 0
            }
        },
        "statistics": {
            "node_a_success": 7,
            "node_b_success": 6,
            "parallel_executions": 8,
            "cache_hits": 2,
            "errors": [],
            "performance": {
                "avg_response_time": 25.5,
                "success_rate": 0.95
            }
        },
        "timestamp": "2025-11-05T15:32:15Z"
    }
}
```

### 3. 任务状态查询

#### WebSocket查询请求
```javascript
socket.emit('get_status', {
    "domain": "excel",
    "event": "get_status",
    "data": {
        "task_id": "task-uuid-string"
    },
    "request_id": "req-uuid-string"
});
```

#### WebSocket查询响应
```json
{
    "event": "status_response",
    "data": {
        "request_id": "req-uuid-string",
        "task_id": "task-uuid-string",
        "status": "processing",
        "progress": {
            "current_step": "并行处理测试用例",
            "percentage": 60,
            "processed_cases": 8,
            "total_cases": 12
        },
        "created_at": "2025-11-05T15:30:45Z",
        "started_at": "2025-11-05T15:31:00Z",
        "estimated_completion": "2025-11-05T15:32:45Z"
    }
}
```

#### HTTP状态查询接口
```
GET /api/task-status/{task_id}
```

**响应格式:**
```json
{
    "success": true,
    "data": {
        "task_id": "task-uuid-string",
        "file_name": "test_cases.xlsx",
        "status": "processing",
        "progress": {
            "current_step": "并行处理测试用例",
            "current_step_index": 3,
            "total_steps": 5,
            "percentage": 60,
            "processed_cases": 8,
            "total_cases": 12,
            "eta": 30
        },
        "statistics": {
            "node_a_success": 7,
            "node_b_success": 6,
            "parallel_executions": 8
        },
        "created_at": "2025-11-05T15:30:45Z",
        "started_at": "2025-11-05T15:31:00Z",
        "estimated_completion": "2025-11-05T15:32:45Z",
        "system_info": {
            "active_tasks": 2,
            "queue_position": 1,
            "max_concurrent": 3
        }
    }
}
```

### 4. 任务完成通知

#### WebSocket完成通知
```json
{
    "domain": "excel",
    "event": "task_completed",
    "data": {
        "task_id": "task-uuid-string",
        "file_name": "test_cases.xlsx",
        "status": "completed",
        "result_file_url": "/api/download-result/task-uuid-string",
        "result_file_name": "my_result.json",
        "result_file_size": 524288,
        "processing_time": 118,
        "performance": {
            "total_cases": 12,
            "successful_cases": 11,
            "failed_cases": 1,
            "processing_speed": "0.10 cases/sec",
            "node_a_time": 45,
            "node_b_time": 42,
            "summary_time": 15,
            "save_time": 8
        },
        "statistics": {
            "total_cases": 12,
            "node_a_success": 12,
            "node_b_success": 11,
            "summary_success": 11,
            "parallel_executions": 8,
            "cache_hits": 2,
            "errors": []
        },
        "quality_metrics": {
            "data_integrity": "passed",
            "format_validation": "passed",
            "completeness": 100
        },
        "completed_at": "2025-11-05T15:32:45Z"
    }
}
```

### 5. 任务失败通知

#### WebSocket失败通知
```json
{
    "domain": "excel",
    "event": "task_failed",
    "data": {
        "task_id": "task-uuid-string",
        "file_name": "test_cases.xlsx",
        "status": "failed",
        "error": {
            "code": "EXCEL_PARSE_ERROR",
            "message": "Excel文件解析失败",
            "details": "文件格式不支持或文件损坏",
            "suggestion": "请检查文件格式是否为.xlsx或.xls"
        },
        "statistics": {
            "processed_cases": 0,
            "total_cases": 0,
            "node_a_success": 0,
            "node_b_success": 0,
            "errors": [
                {
                    "code": "EXCEL_PARSE_ERROR",
                    "message": "文件格式不支持",
                    "step": "excel_parsing",
                    "timestamp": "2025-11-05T15:31:15Z"
                }
            ]
        },
        "failed_at": "2025-11-05T15:31:15Z"
    }
}
```

### 6. 结果文件下载

#### HTTP下载接口
```
GET /api/download-result/{task_id}
```

**响应头:**
```
Content-Type: application/json
Content-Disposition: attachment; filename="result.json"
Content-Length: 524288
```

**响应体:**
```json
{
    "success": true,
    "message": "下载成功",
    "data": {
        "task_id": "task-uuid-string",
        "file_name": "result.json",
        "file_size": 524288,
        "content": [
            {
                "name": "getConnection",
                "request_url": "<<localHost>>/Connection/<<ConnectionId>>/connect",
                "method": "GET",
                "test_script": "export {};\npw.expect(pw.response.status).toBe(200);\n..."
            },
            {
                "name": "pairWirelessSwitchUnit",
                "request_url": "<<localHost>>/Device/<<DeviceId>>/pairWirelessSwitchUnit",
                "method": "POST",
                "test_script": "pw.expect(pw.response.status).toBe(200);\n..."
            }
        ]
    }
}
```

### 7. 任务控制接口

#### 暂停任务 (WebSocket)
```javascript
socket.emit('pause_task', {
    "domain": "excel",
    "event": "pause_task",
    "data": {
        "task_id": "task-uuid-string",
        "reason": "用户暂停"
    },
    "request_id": "req-uuid-string"
});
```

#### 暂停任务 (HTTP)
```
POST /api/pause-task/{task_id}

{
    "reason": "用户暂停"
}
```

#### 恢复任务 (WebSocket)
```javascript
socket.emit('resume_task', {
    "domain": "excel",
    "event": "resume_task",
    "data": {
        "task_id": "task-uuid-string"
    },
    "request_id": "req-uuid-string"
});
```

#### 恢复任务 (HTTP)
```
POST /api/resume-task/{task_id}
```

#### 取消任务 (WebSocket)
```javascript
socket.emit('cancel_task', {
    "domain": "excel",
    "event": "cancel_task",
    "data": {
        "task_id": "task-uuid-string",
        "reason": "用户取消"
    },
    "request_id": "req-uuid-string"
});
```

#### 取消任务 (HTTP)
```
POST /api/cancel-task/{task_id}

{
    "reason": "用户取消"
}
```

---

## 🔧 系统管理域接口

### 1. 健康检查
```
GET /api/health
```

**响应:**
```json
{
    "success": true,
    "message": "服务正常运行",
    "timestamp": "2025-11-05T15:30:45Z",
    "server_version": "1.0.0",
    "uptime": 3600,
    "status": "healthy",
    "domains": {
        "excel": {
            "enabled": true,
            "status": "operational"
        },
        "chat": {
            "enabled": false,
            "status": "configured"
        },
        "knowledge": {
            "enabled": false,
            "status": "configured"
        }
    }
}
```

### 2. 系统状态
```
GET /api/system-status
```

**响应:**
```json
{
    "success": true,
    "data": {
        "system_health": "healthy",
        "server": {
            "version": "1.0.0",
            "uptime": 3600,
            "websocket_clients": 3,
            "total_requests": 156,
            "requests_per_second": 1.2
        },
        "domains": {
            "excel": {
                "active_tasks": 2,
                "queued_tasks": 1,
                "completed_tasks": 25,
                "failed_tasks": 2,
                "total_processed": 27,
                "success_rate": 0.93
            },
            "chat": {
                "status": "configured",
                "active_conversations": 0
            },
            "knowledge": {
                "status": "configured",
                "index_size": 0
            }
        },
        "resources": {
            "cpu_usage": 45.2,
            "memory_usage": 67.8,
            "disk_space": {
                "total": 107374182400,
                "used": 42949672960,
                "available": 64424509440
            }
        },
        "configuration": {
            "max_file_size": 52428800,
            "max_concurrent_tasks": 3,
            "session_timeout": 3600
        }
    }
}
```

### 3. 清理任务
```
POST /api/cleanup

{
    "scope": "all",  // all | expired | failed
    "older_than": 24  // 小时
}
```

**响应:**
```json
{
    "success": true,
    "message": "清理完成",
    "data": {
        "cleaned_tasks": 15,
        "cleaned_files": 30,
        "freed_space": 52428800
    }
}
```

---

## 📋 响应状态码

### HTTP状态码
| 状态码 | 含义 | 描述 |
|--------|------|------|
| 200 | OK | 请求成功 |
| 201 | Created | 资源创建成功 |
| 400 | Bad Request | 请求参数错误 |
| 401 | Unauthorized | 认证失败 |
| 403 | Forbidden | 权限不足 |
| 404 | Not Found | 资源不存在 |
| 413 | Payload Too Large | 文件过大 |
| 422 | Unprocessable Entity | 文件格式错误 |
| 429 | Too Many Requests | 请求过于频繁 |
| 500 | Internal Server Error | 服务器内部错误 |

### WebSocket错误代码
```json
{
    "type": "error",
    "domain": "system",
    "event": "handler_error",
    "data": {
        "error_code": "UNKNOWN_DOMAIN",
        "message": "未知的域: xyz",
        "request_id": "req-uuid-string",
        "details": {},
        "timestamp": "2025-11-05T15:30:45Z"
    }
}
```

---

## 🔍 错误处理

### Excel处理域错误代码
| 错误代码 | 含义 | HTTP状态码 |
|---------|------|-------------|
| FILE_TOO_LARGE | 文件过大 | 413 |
| INVALID_FORMAT | 文件格式错误 | 422 |
| EXCEL_PARSE_ERROR | Excel解析失败 | 422 |
| TASK_NOT_FOUND | 任务不存在 | 404 |
| TASK_TIMEOUT | 任务超时 | 408 |
| TASK_CANCELLED | 任务已取消 | 409 |
| PROCESSING_FAILED | 处理失败 | 500 |
| RESULT_NOT_FOUND | 结果文件不存在 | 404 |
| DOWNLOAD_ERROR | 下载失败 | 500 |

### WebSocket错误格式
```json
{
    "event": "error",
    "domain": "excel",
    "error": {
        "code": "EXCEL_PARSE_ERROR",
        "message": "Excel文件解析失败",
        "details": {
            "step": "excel_parsing",
            "error_details": "文件格式不支持或文件损坏",
            "suggestion": "请检查文件格式是否为.xlsx或.xls"
        }
    },
    "request_id": "req-uuid-string",
    "timestamp": "2025-11-05T15:30:45Z"
}
```

---

## 📊 配置参数

### 服务器配置
```json
{
    "server": {
        "host": "0.0.0.0",
        "port": 5000,
        "debug": false,
        "threaded": true
    },
    "websocket": {
        "max_clients": 100,
        "ping_interval": 25000,
        "ping_timeout": 60000,
        "compression": true
    },
    "excel": {
        "max_file_size": 52428800,
        "allowed_extensions": [".xlsx", ".xls"],
        "max_concurrent": 3,
        "queue_size": 50,
        "task_timeout": 1800,
        "file_retention": 24
    },
    "system": {
        "cleanup_interval": 3600,
        "log_level": "info",
        "metrics_enabled": true
    }
}
```

### 客户端配置
```javascript
const config = {
    websocket: {
        url: 'ws://localhost:5000/socket.io',
        transports: ['websocket'],
        reconnect: true,
        reconnectAttempts: 5,
        reconnectDelay: 1000,
        timeout: 20000
    },
    excel: {
        max_file_size: 50 * 1024 * 1024,
        allowed_types: ['.xlsx', '.xls'],
        upload_timeout: 30000,
        progress_update_interval: 1000
    },
    ui: {
        max_log_entries: 100,
        auto_scroll_logs: true,
        refresh_interval: 5000
    }
};
```

---

## 📝 开发和测试

### 开发环境
```bash
# 安装依赖
pip install -r requirements_websocket.txt

# 启动开发服务器
python flask_websocket.py --debug

# 前端开发服务器
python -m http.server 8080
```

### 测试用例
```javascript
// 连接测试
const socket = io('http://localhost:5000');

// 上传测试
const result = await uploadExcel(file, {
    parallel: true,
    priority: 1
});

// 监控测试
socket.on('task_progress', (data) => {
    console.log('任务进度:', data.progress.percentage + '%');
});

// 错误测试
socket.on('error', (error) => {
    console.error('错误:', error);
});
```

### 性能测试
```javascript
// 并发上传测试
const files = [file1, file2, file3, file4, file5];
const promises = files.map(file => uploadExcel(file));
const results = await Promise.all(promises);

// 内存泄漏测试
setInterval(() => {
    // 发送心跳
    socket.emit('ping');
    // 检查连接状态
    if (!socket.connected) {
        console.log('连接断开');
    }
}, 30000);
```

---

## 📋 接口使用示例

### 前端JavaScript示例
```javascript
class ExcelProcessor {
    constructor() {
        this.socket = io('http://localhost:5000');
        this.setupEventHandlers();
    }

    async uploadFile(file, options = {}) {
        // 1. 上传文件
        const response = await this.uploadFileViaHTTP(file, options);

        // 2. 监控进度
        this.monitorTask(response.task_id);

        return response.task_id;
    }

    async uploadFileViaHTTP(file, options) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('client_id', this.socket.id);
        formData.append('parallel', options.parallel || true);
        formData.append('priority', options.priority || 0);
        formData.append('output_name', options.output_name || 'result.json');

        const response = await fetch('/api/upload-excel', {
            method: 'POST',
            body: formData
        });

        return await response.json();
    }

    monitorTask(taskId) {
        // 监听任务进度
        this.socket.on('task_progress', (data) => {
            if (data.task_id === taskId) {
                this.updateProgressBar(data.progress.percentage);
                this.updateStatus(data.status);
                this.updateStatistics(data.statistics);
            }
        });

        // 监听任务完成
        this.socket.on('task_completed', (data) => {
            if (data.task_id === taskId) {
                this.showCompletion(data);
                this.enableDownload(data.result_file_url);
            }
        });

        // 监听任务失败
        this.socket.on('task_failed', (data) => {
            if (data.task_id === taskId) {
                this.showError(data.error);
            }
        });
    }
}
```

### Python客户端示例
```python
import socketio
import requests

class ExcelProcessor:
    def __init__(self, server_url="http://localhost:5000"):
        self.server_url = server_url
        self.sio = socketio.Client()
        self.setup_handlers()

    def upload_file(self, file_path, options=None):
        # 上传文件
        with open(file_path, 'rb') as f:
            files = {'file': (os.path.basename(file_path), f)}
            data = {
                'client_id': self.get_client_id(),
                'parallel': options.get('parallel', True) if options else True,
                'priority': options.get('priority', 0) if options else 0
            }

            response = requests.post(
                f"{self.server_url}/api/upload-excel",
                files=files,
                data=data
            )

        result = response.json()
        return result['data']['task_id']

    def monitor_task(self, task_id):
        # 监听任务状态
        @self.sio.on('task_progress')
        def on_progress(data):
            if data['task_id'] == task_id:
                print(f"进度: {data['progress']['percentage']}%")
                print(f"步骤: {data['progress']['current_step']}")
```

### curl命令示例
```bash
# 上传文件
curl -X POST \
  -F "file=@test_cases.xlsx" \
  -F "client_id=test-client" \
  -F "parallel=true" \
  -F "priority=1" \
  -F "output_name=custom_result.json" \
  http://localhost:5000/api/upload-excel

# 查询状态
curl -X GET \
  http://localhost:5000/api/task-status/task-uuid-string

# 下载结果
curl -X GET \
  http://localhost:5000/api/download-result/task-uuid-string \
  -o result.json

# 系统状态
curl -X GET \
  http://localhost:5000/api/system-status

# 健康检查
curl -X GET \
  http://localhost:5000/api/health
```

这份详细的接口规格说明涵盖了所有Excel处理域的WebSocket和HTTP接口，包括请求格式、响应格式、错误处理和完整的使用示例！📋✨