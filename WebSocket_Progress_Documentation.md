# WebSocket进度更新功能文档

## 功能概述

系统现在支持通过WebSocket实时推送每个测试用例的处理进度，包括：
- 当前处理的用例数
- 总用例数
- 处理状态（成功/失败）
- 详细的进度消息

## WebSocket事件

### 1. 任务开始事件 (`task_started`)

当任务开始处理时发送：

```json
{
  "event": "task_started",
  "task_id": "任务ID",
  "status": "processing",
  "progress": {
    "current_step": "开始完整工作流处理",
    "percentage": 10,
    "processed_cases": 0,
    "total_cases": 0
  },
  "timestamp": "2025-11-26T08:56:18"
}
```

### 2. 用例进度事件 (`case_progress`) ⭐ 新增

每处理完一个用例后发送：

```json
{
  "event": "case_progress",
  "task_id": "任务ID",
  "status": "processing",
  "progress": {
    "current_step": "处理用例 1/3",
    "message": "处理中/用例跳过：两个节点都失败/用例成功",
    "percentage": 36,
    "processed_cases": 1,
    "total_cases": 3,
    "success": true
  },
  "timestamp": "2025-11-26T08:56:30"
}
```

**字段说明：**
- `processed_cases`: 当前已处理的用例数（从0开始）
- `total_cases`: 总用例数
- `percentage`: 进度百分比（10%-90%之间）
- `success`: 当前用例是否处理成功
- `message`: 详细的处理消息

### 3. 任务完成事件 (`task_completed`)

任务完成时发送：

```json
{
  "event": "task_completed",
  "task_id": "任务ID",
  "status": "completed",
  "progress": {
    "current_step": "处理完成",
    "percentage": 100,
    "processed_cases": 3,
    "total_cases": 3
  },
  "result_file": "results/xxx.json",
  "result_file_size": 3556,
  "timestamp": "2025-11-26T08:57:00"
}
```

### 4. 任务失败事件 (`task_failed`)

任务失败时发送：

```json
{
  "event": "task_failed",
  "task_id": "任务ID",
  "status": "failed",
  "error": "错误信息",
  "timestamp": "2025-11-26T08:57:00"
}
```

## 使用示例

### Python客户端示例

```python
import socketio
import requests

# 创建Socket.IO客户端
sio = socketio.Client()

@sio.on('task_update')
def on_task_update(data):
    event_type = data.get('event')
    progress = data.get('progress', {})
    
    if event_type == 'case_progress':
        current = progress.get('processed_cases', 0)
        total = progress.get('total_cases', 0)
        message = progress.get('message', '')
        print(f"进度: {current}/{total} - {message}")

# 连接WebSocket
sio.connect('http://localhost:5000')

# 上传文件
response = requests.post(
    'http://localhost:5000/api/upload-excel',
    files={'file': open('api.xlsx', 'rb')},
    data={'parallel': 'true'}
)

if response.status_code == 200:
    task_id = response.json()['data']['task_id']
    
    # 加入任务房间
    sio.emit('join_task', {'task_id': task_id})
    
    # 等待任务完成...
    sio.wait()
```

### JavaScript客户端示例

```javascript
import io from 'socket.io-client';

// 连接WebSocket
const socket = io('http://localhost:5000');

socket.on('connect', () => {
  console.log('WebSocket连接成功');
});

socket.on('task_update', (data) => {
  const { event, progress } = data;
  
  if (event === 'case_progress') {
    const { processed_cases, total_cases, message } = progress;
    console.log(`进度: ${processed_cases}/${total_cases} - ${message}`);
    
    // 更新UI进度条
    updateProgressBar(processed_cases, total_cases);
  }
});

// 上传文件
async function uploadFile(file) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('parallel', 'true');
  
  const response = await fetch('http://localhost:5000/api/upload-excel', {
    method: 'POST',
    body: formData
  });
  
  const result = await response.json();
  const taskId = result.data.task_id;
  
  // 加入任务房间
  socket.emit('join_task', { task_id: taskId });
}
```

## 进度计算

进度百分比的计算方式：

```python
# 10%-90%之间线性分布
if total_cases > 0:
    percentage = 10 + int((current_case / total_cases) * 80)
else:
    percentage = 50

# 示例：
# 0/3 用例 -> 10%
# 1/3 用例 -> 36%
# 2/3 用例 -> 63%
# 3/3 用例 -> 90%
# 任务完成 -> 100%
```

## 服务器日志

服务器会在控制台输出进度更新日志：

```
📊 进度更新: 0/3 - 用例跳过：两个节点都失败
📊 进度更新: 1/3 - 处理中
📊 进度更新: 2/3 - 用例成功
📊 进度更新: 3/3 - 处理中
```

## 注意事项

1. **房间加入**：客户端需要使用 `join_task` 事件加入特定任务的房间才能接收该任务的更新
2. **实时性**：进度更新是实时的，每处理完一个用例就会立即发送
3. **错误处理**：即使用例处理失败，也会发送进度更新，`success` 字段会标记为 `false`
4. **并行处理**：系统支持并行处理多个用例，进度更新会按处理完成的顺序发送

## 测试方法

1. 启动服务器：
   ```bash
   python unified_server_simple.py
   ```

2. 查看服务器日志中的进度更新消息（带 📊 图标）

3. 使用WebSocket客户端连接并监听 `task_update` 事件

4. 上传Excel文件并观察进度更新

## 更新日志

- **2025-11-26**: 添加用例级别的进度更新功能
  - 新增 `case_progress` 事件
  - 支持实时显示 当前用例数/总用例数
  - 包含每个用例的处理状态和消息
