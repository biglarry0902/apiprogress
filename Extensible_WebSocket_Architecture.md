# 可扩展WebSocket API架构设计

## 🎯 总体架构概述

### 设计原则
- **模块化**: 每个功能域独立，便于扩展
- **统一协议**: 所有功能使用相同的WebSocket通信协议
- **路由机制**: 基于事件类型的路由分发
- **插件化**: 新功能可以作为插件动态加载

### 功能域划分
```
WebSocket API
├── Excel处理域 (当前开发)
│   ├── 文件上传处理
│   ├── 实时进度监控
│   └── 结果下载
├── 聊天机器人域 (未来扩展)
│   ├── 消息处理
│   ├── 对话管理
│   └── 上下文维护
├── 知识库域 (未来扩展)
│   ├── 知识检索
│   ├── 语义搜索
│   └── 结果排序
└── 数据管理域 (基础功能)
    ├── 用户会话
    ├── 权限控制
    └── 资源管理
```

---

## 📡 统一WebSocket协议

### 连接端点
```
ws://localhost:5000/socket.io
```

### 统一消息格式
```json
{
  "type": "domain_event",
  "domain": "excel|chat|knowledge",
  "event": "event_name",
  "data": {},
  "timestamp": "2025-11-05T15:30:45Z",
  "request_id": "uuid-string",
  "session_id": "session-uuid"
}
```

### 消息类型设计
```json
{
  "types": {
    "request": "客户端请求消息",
    "response": "服务器响应消息",
    "notification": "服务器推送通知",
    "error": "错误消息",
    "heartbeat": "心跳消息"
  }
}
```

---

## 🔧 Excel处理域接口设计

### 核心事件
```json
{
  "domain": "excel",
  "events": {
    "upload_request": "请求上传Excel文件",
    "upload_progress": "上传进度通知",
    "upload_complete": "上传完成通知",
    "task_created": "任务创建成功",
    "task_progress": "任务进度更新",
    "task_step": "处理步骤变化",
    "task_completed": "任务完成",
    "task_failed": "任务失败",
    "result_ready": "结果文件准备就绪",
    "download_request": "请求下载结果"
  }
}
```

### 详细事件定义

#### 1. 文件上传请求
```json
{
  "type": "request",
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
    },
    "request_id": "req-uuid-string",
  "timestamp": "2025-11-05T15:30:45Z"
}
```

#### 2. 任务进度更新
```json
{
  "type": "notification",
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
    "statistics": {
      "node_a_success": 7,
      "node_b_success": 6,
      "parallel_executions": 8,
      "cache_hits": 2,
      "errors": []
    },
    "timestamp": "2025-11-05T15:30:45Z"
}
```

#### 3. 任务完成通知
```json
{
  "type": "notification",
  "domain": "excel",
  "event": "task_completed",
  "data": {
    "task_id": "task-uuid-string",
    "result_file_url": "/api/download-result/task-uuid-string",
    "result_file_size": 524288,
    "total_time": 118,
    "performance": {
      "total_cases": 12,
      "successful_cases": 11,
      "failed_cases": 1,
      "processing_speed": "0.10 cases/sec",
      "node_a_success": 12,
      "node_b_success": 11,
      "summary_success": 11
    },
    "metrics": {
      "excel_parse_time": 5,
      "node_a_time": 35,
      "node_b_time": 32,
      "summary_time": 10,
      "save_time": 3
    },
    "timestamp": "2025-11-05T15:30:45Z"
  }
}
```

---

## 🤖 未来扩展：聊天机器人域设计

### 预留接口结构
```json
{
  "domain": "chat",
  "events": {
    "message_send": "发送消息",
    "message_receive": "接收消息",
    "typing_start": "开始输入",
    "typing_stop": "停止输入",
    "conversation_start": "开始对话",
    "conversation_end": "结束对话",
    "context_update": "上下文更新",
    "knowledge_search": "知识库检索"
  }
}
```

### 消息处理示例
```json
{
  "type": "request",
  "domain": "chat",
  "event": "message_send",
  "data": {
    "message": "如何处理API测试？",
    "conversation_id": "conv-uuid-string",
    "user_id": "user-uuid-string",
    "message_type": "text",
    "options": {
      "search_knowledge": true,
      "use_context": true,
      "model": "gpt-4"
    }
  },
  "request_id": "req-uuid-string",
  "timestamp": "2025-11-05T15:30:45Z"
}
```

---

## 📚 未来扩展：知识库域设计

### 预留接口结构
```json
{
  "domain": "knowledge",
  "events": {
    "search_request": "知识检索请求",
    "search_results": "检索结果",
    "index_add": "添加知识索引",
    "index_update": "更新知识索引",
    "index_delete": "删除知识索引",
    "query_suggest": "查询建议"
  }
}
```

### 知识检索示例
```json
{
  "type": "request",
  "domain": "knowledge",
  "event": "search_request",
  "data": {
    "query": "API测试用例生成",
    "search_type": "semantic",
    "filters": {
      "category": "testing",
      "difficulty": "intermediate",
      "date_range": "2024-01-01,2024-12-31"
    },
    "options": {
      "max_results": 10,
      "include_context": true,
      "ranking_method": "similarity"
    }
  },
  "request_id": "req-uuid-string",
  "timestamp": "2025-11-05T15:30:45Z"
}
```

---

## 🔧 路由和分发机制

### 事件路由器设计
```javascript
class WebSocketRouter {
    constructor() {
        this.routes = new Map();
        this.handlers = new Map();
        this.setupRoutes();
    }

    setupRoutes() {
        // 注册域路由
        this.registerDomain('excel', new ExcelHandler());
        this.registerDomain('chat', new ChatHandler());
        this.registerDomain('knowledge', new KnowledgeHandler());
        this.registerDomain('system', new SystemHandler());
    }

    handleMessage(socket, message) {
        try {
            const parsed = JSON.parse(message);
            const { domain, event, type } = parsed;

            // 路由到对应域的处理器
            const handler = this.getHandler(domain);
            if (handler) {
                return handler.handle(socket, parsed);
            } else {
                throw new Error(`未知的域: ${domain}`);
            }
        } catch (error) {
            return this.handleError(socket, error);
        }
    }

    registerDomain(domain, handler) {
        this.routes.set(domain, handler);
        this.handlers.set(domain, handler);
    }

    getHandler(domain) {
        return this.handlers.get(domain);
    }
}
```

### 处理器接口
```javascript
class BaseHandler {
    async handle(socket, message) {
        const { event, data, request_id } = message;

        // 验证消息格式
        if (!this.validateMessage(message)) {
            throw new Error('消息格式无效');
        }

        // 检查权限
        if (!this.checkPermission(socket, message)) {
            throw new Error('权限不足');
        }

        // 路由到具体事件处理
        const method = `handle_${event}`;
        if (typeof this[method] === 'function') {
            return await this[method](socket, message);
        } else {
            throw new Error(`未知事件: ${event}`);
        }
    }

    validateMessage(message) {
        // 基础验证
        return message.domain && message.event && message.data;
    }

    checkPermission(socket, message) {
        // 权限检查逻辑
        return true;
    }

    handleError(socket, error) {
        socket.emit('error', {
            type: 'error',
            domain: 'system',
            event: 'handler_error',
            data: {
                message: error.message,
                request_id: message?.request_id,
                timestamp: new Date().toISOString()
            }
        });
    }
}
```

---

## 🏗️ 系统架构图

```mermaid
graph TB
    A[客户端] --> B[WebSocket连接层]
    B --> C[消息路由器]
    C --> D[Excel处理域]
    C --> E[聊天机器人域]
    C --> F[知识库域]
    C --> G[系统管理域]

    D --> H[文件处理]
    D --> I[任务管理]
    D --> J[进度监控]

    E --> K[对话管理]
    E --> L[消息处理]
    E --> M[上下文管理]

    F --> N[知识检索]
    F --> O[索引管理]
    F --> P[语义搜索]

    G --> Q[用户管理]
    G --> R[权限控制]
    G --> S[资源监控]

    H --> T[文件存储]
    I --> U[任务队列]
    J --> V[实时通知]

    K --> W[消息历史]
    L --> X[AI接口]
    M --> Y[会话存储]

    N --> Z[向量数据库]
    O --> Z
    P --> Z
```

---

## 📊 扩展性设计要点

### 1. 模块化架构
- 每个域独立开发和部署
- 统一的消息协议和路由
- 插件化处理器加载

### 2. 统一错误处理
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

### 3. 配置驱动的功能开关
```json
{
  "domains": {
    "excel": {
      "enabled": true,
      "max_concurrent": 3,
      "file_size_limit": 52428800
    },
    "chat": {
      "enabled": false,
      "model": "gpt-4",
      "max_history": 50
    },
    "knowledge": {
      "enabled": false,
      "index_size": 10000,
      "search_limit": 20
    }
  }
}
```

### 4. 版本兼容性
```json
{
  "protocol_version": "1.0",
  "supported_versions": ["1.0"],
  "deprecated_events": [],
  "new_events": []
}
```

---

## 🔄 开发阶段规划

### Phase 1: Excel处理域 (当前)
- ✅ 消息协议定义
- ✅ 事件路由框架
- ✅ Excel处理接口
- ✅ 实时进度监控
- ✅ 结果下载功能

### Phase 2: 基础设施 (未来)
- ✅ 用户会话管理
- ✅ 权限控制系统
- ✅ 监控和日志
- ✅ 错误处理统一

### Phase 3: 聊天机器人域 (未来)
- 🔄 消息处理接口
- 🔄 对话管理功能
- 🔄 上下文维护
- 🔄 AI模型集成

### Phase 4: 知识库域 (未来)
- 🔄 知识检索接口
- 🔄 向量搜索功能
- 🔄 索引管理系统
- 🔄 语义搜索优化

### Phase 5: 高级功能 (未来)
- 🔄 插件系统
- 🔄 工作流编排
- 🔄 API网关
- 🔄 微服务架构

---

## 📋 接口开发检查清单

### Excel处理域开发清单
- [x] 消息协议设计
- [x] 事件路由器实现
- [x] 文件上传处理
- [x] 任务管理器
- [x] 实时进度推送
- [x] 错误处理机制
- [x] 配置管理
- [ ] 单元测试
- [ ] 集成测试
- [ ] 性能测试

### 扩展性检查清单
- [x] 域路由机制
- [x] 统一消息格式
- [x] 插件接口设计
- [ ] 配置驱动的功能开关
- [ ] 版本兼容性
- [ ] 权限控制框架
- [ ] 监控和日志系统
- [ ] 错误处理标准
- [ ] 性能监控指标
- [ ] 安全机制

---

## 🎯 当前开发重点

虽然设计了完整的扩展架构，但当前开发专注于：

### 1. Excel处理接口实现
- 文件上传和验证
- 异步任务处理
- 实时进度监控
- 结果文件管理

### 2. 基础设施实现
- WebSocket连接管理
- 消息路由框架
- 错误处理统一
- 配置管理

### 3. 扩展性准备
- 为未来功能预留接口
- 模块化代码结构
- 统一的协议标准

这个架构设计既满足了当前的Excel处理需求，又为未来的聊天机器人和知识库功能提供了坚实的扩展基础！🚀