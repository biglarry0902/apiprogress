# Flask API 接口设计文档

## 📋 接口概览

### 核心功能
- Excel文件上传
- 异步工作流处理（Excel → 四个节点 → result.json）
- 任务状态跟踪
- 结果文件下载

### 技术栈
- **框架**: Flask + Flask-RESTful
- **异步处理**: Celery + Redis
- **文件存储**: 本地文件系统
- **并发控制**: 任务队列

---

## 🚀 接口详情

### 1. 文件上传接口

#### 接口信息
```
POST /api/upload-excel
Content-Type: multipart/form-data
```

#### 请求参数
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| file | File | 是 | Excel文件（.xlsx, .xls） |
| output_name | String | 否 | 输出文件名（默认: result.json） |
| parallel | Boolean | 否 | 是否并行执行（默认: true） |

#### 请求示例
```bash
curl -X POST \
  http://localhost:5000/api/upload-excel \
  -H 'Content-Type: multipart/form-data' \
  -F 'file=@api.xlsx' \
  -F 'output_name=test_result.json' \
  -F 'parallel=true'
```

#### 响应格式
```json
{
  "success": true,
  "message": "文件上传成功，开始处理",
  "data": {
    "task_id": "abc123-def456-ghi789",
    "file_name": "api.xlsx",
    "file_size": 1024000,
    "estimated_time": 120,
    "status_url": "/api/task-status/abc123-def456-ghi789",
    "download_url": "/api/download-result/abc123-def456-ghi789"
  }
}
```

#### 错误响应
```json
{
  "success": false,
  "message": "文件格式错误",
  "error_code": "INVALID_FILE_FORMAT"
}
```

---

### 2. 任务状态查询接口

#### 接口信息
```
GET /api/task-status/{task_id}
```

#### 路径参数
| 参数名 | 类型 | 说明 |
|--------|------|------|
| task_id | String | 任务唯一标识符 |

#### 响应格式
```json
{
  "success": true,
  "data": {
    "task_id": "abc123-def456-ghi789",
    "status": "processing",
    "progress": {
      "current_step": "并行处理节点",
      "current_step_index": 3,
      "total_steps": 5,
      "percentage": 60,
      "processed_cases": 8,
      "total_cases": 12
    },
    "statistics": {
      "node_a_success": 8,
      "node_b_success": 7,
      "summary_success": 6,
      "start_time": "2025-11-05T15:30:45Z",
      "estimated_completion": "2025-11-05T15:32:30Z"
    },
    "logs": [
      "开始处理Excel文件",
      "成功加载12个测试用例",
      "正在并行处理节点A和节点B..."
    ]
  }
}
```

#### 状态值说明
| 状态值 | 说明 |
|--------|------|
| `pending` | 任务等待中 |
| `processing` | 正在处理 |
| `completed` | 处理完成 |
| `failed` | 处理失败 |
| `cancelled` | 任务取消 |

---

### 3. 结果下载接口

#### 接口信息
```
GET /api/download-result/{task_id}
```

#### 路径参数
| 参数名 | 类型 | 说明 |
|--------|------|------|
| task_id | String | 任务唯一标识符 |

#### 响应格式
- **成功**: 直接返回result.json文件
- **失败**: JSON错误信息

#### 请求头
```
Content-Type: application/json
Content-Disposition: attachment; filename="result.json"
```

---

### 4. 系统状态接口

#### 接口信息
```
GET /api/system-status
```

#### 响应格式
```json
{
  "success": true,
  "data": {
    "system_health": "healthy",
    "active_tasks": 2,
    "completed_tasks": 15,
    "failed_tasks": 1,
    "queue_length": 3,
    "worker_status": {
      "active_workers": 2,
      "total_workers": 4
    },
    "resource_usage": {
      "cpu_usage": 45.2,
      "memory_usage": 62.8,
      "disk_space": {
        "total": 1000000000,
        "used": 500000000,
        "available": 500000000
      }
    }
  }
}
```

---

## 📊 响应状态码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 201 | 创建成功 |
| 400 | 请求参数错误 |
| 401 | 未授权 |
| 404 | 资源不存在 |
| 413 | 文件过大 |
| 422 | 文件格式错误 |
| 429 | 请求过于频繁 |
| 500 | 服务器内部错误 |

---

## 🔧 错误码定义

| 错误码 | 说明 |
|--------|------|
| `INVALID_FILE_FORMAT` | 文件格式不支持 |
| `FILE_TOO_LARGE` | 文件大小超过限制 |
| `PROCESSING_FAILED` | 工作流处理失败 |
| `TASK_NOT_FOUND` | 任务不存在 |
| `QUEUE_FULL` | 任务队列已满 |
| `WORKER_UNAVAILABLE` | 处理器不可用 |

---

## 🛡️ 安全考虑

### 文件上传限制
- **文件大小**: 最大 50MB
- **文件格式**: 仅支持 .xlsx, .xls
- **文件名检查**: 防止路径遍历攻击
- **病毒扫描**: 可选文件安全检查

### 访问控制
- **速率限制**: 每IP每分钟最多10次请求
- **任务限制**: 每用户最多同时3个任务
- **认证**: 支持API Key或JWT认证

### 数据清理
- **临时文件**: 处理完成后自动清理
- **任务历史**: 保留24小时后清理
- **结果文件**: 保留7天后清理

---

## 📈 性能优化

### 并发处理
- **异步任务**: 使用Celery异步处理
- **工作池**: 多个worker并行处理
- **队列管理**: Redis作为消息队列

### 缓存策略
- **结果缓存**: 相同输入文件缓存结果
- **状态缓存**: Redis缓存任务状态
- **文件缓存**: 临时文件缓存

### 监控指标
- **处理时间**: 平均处理时间统计
- **成功率**: 任务成功失败比例
- **资源使用**: CPU、内存、磁盘监控

---

## 🔄 API使用流程

1. **上传文件**
   ```bash
   POST /api/upload-excel
   ```

2. **获取任务ID**
   ```json
   {"data": {"task_id": "abc123"}}
   ```

3. **查询状态**
   ```bash
   GET /api/task-status/abc123
   ```

4. **下载结果**
   ```bash
   GET /api/download-result/abc123
   ```

---

## 📝 开发计划

### Phase 1: 基础接口
- [x] 接口设计文档
- [ ] Flask应用框架
- [ ] 文件上传功能
- [ ] 基础错误处理

### Phase 2: 异步处理
- [ ] Celery任务队列
- [ ] 工作流集成
- [ ] 状态管理
- [ ] 结果下载

### Phase 3: 优化增强
- [ ] 性能监控
- [ ] 安全加固
- [ ] 缓存优化
- [ ] 日志完善