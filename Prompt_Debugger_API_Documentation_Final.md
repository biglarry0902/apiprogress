# 提示词调试系统 - API 接口文档

## 📋 概述

提示词调试系统是一个完整的AI提示词管理和优化平台，提供模板管理、参数测试、AI调试建议和实时WebSocket通信功能。

**服务器地址**: `http://localhost:5000`
**API版本**: v1.0
**最后更新**: 2025年11月

---

## 🔗 API 总览

### 基础URL
```
http://localhost:5000
```

### 认证
目前系统无需认证，所有API均为开放接口。

### 响应格式
所有API响应均为JSON格式：
```json
{
  "success": true,
  "message": "操作成功",
  "data": { ... }
}
```

---

## 📚 模板管理 API

### 1. 获取模板列表
获取所有提示词模板列表，支持分类和标签筛选。

**接口地址**: `GET /api/prompt-templates`

**请求参数**:
| 参数 | 类型 | 必填 | 描述 | 示例 |
|------|------|------|------|------|
| category | string | 否 | 模板分类 | "API测试" |
| tags | string[] | 否 | 标签筛选 | ["request", "parsing"] |

**响应示例**:
```json
{
  "success": true,
  "templates": [
    {
      "id": "request_template",
      "name": "API请求解析模板",
      "category": "API测试",
      "description": "用于解析API请求信息，生成测试用例基础信息",
      "template_content": "你是一个专业的API测试工程师...",
      "parameters": [
        {
          "name": "request",
          "type": "string",
          "description": "API请求描述",
          "required": true,
          "example": "获取用户列表"
        }
      ],
      "tags": ["request", "parsing", "api"],
      "created_at": "2025-11-06T10:00:00",
      "updated_at": "2025-11-06T10:00:00"
    }
  ],
  "total": 3
}
```

---

### 2. 获取单个模板
根据模板ID获取详细信息。

**接口地址**: `GET /api/prompt-templates/{template_id}`

**路径参数**:
| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| template_id | string | 是 | 模板唯一标识 |

**响应示例**:
```json
{
  "success": true,
  "template": {
    "id": "request_template",
    "name": "API请求解析模板",
    "category": "API测试",
    "description": "用于解析API请求信息，生成测试用例基础信息",
    "template_content": "你是一个专业的API测试工程师...",
    "parameters": [
      {
        "name": "request",
        "type": "string",
        "description": "API请求描述",
        "required": true,
        "example": "获取用户列表"
      }
    ],
    "tags": ["request", "parsing", "api"],
    "created_at": "2025-11-06T10:00:00",
    "updated_at": "2025-11-06T10:00:00"
  }
}
```

---

### 3. 创建新模板
创建新的提示词模板。

**接口地址**: `POST /api/prompt-templates`

**请求体**:
```json
{
  "name": "测试模板",
  "category": "测试分类",
  "description": "模板描述信息",
  "template_content": "这是一个测试模板，参数：{{test_param}}",
  "parameters": [
    {
      "name": "test_param",
      "type": "string",
      "description": "测试参数",
      "required": true,
      "example": "示例值"
    }
  ],
  "tags": ["test", "demo"]
}
```

**字段说明**:
| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| name | string | 是 | 模板名称 |
| category | string | 是 | 模板分类 |
| description | string | 是 | 模板描述 |
| template_content | string | 是 | 模板内容（支持Jinja2语法） |
| parameters | object[] | 是 | 参数定义数组 |
| tags | string[] | 否 | 标签数组 |

**响应示例**:
```json
{
  "success": true,
  "message": "模板创建成功",
  "template": {
    "id": "uuid-generated-id",
    "name": "测试模板",
    "category": "测试分类",
    // ... 其他字段
  }
}
```

---

### 4. 更新模板
更新现有模板的信息。

**接口地址**: `PUT /api/prompt-templates/{template_id}`

**路径参数**:
| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| template_id | string | 是 | 模板唯一标识 |

**请求体**: 与创建模板相同的格式

**响应示例**:
```json
{
  "success": true,
  "message": "模板更新成功",
  "template": { /* 更新后的模板信息 */ }
}
```

---

### 5. 删除模板
删除指定的模板。

**接口地址**: `DELETE /api/prompt-templates/{template_id}`

**路径参数**:
| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| template_id | string | 是 | 模板唯一标识 |

**响应示例**:
```json
{
  "success": true,
  "message": "模板删除成功"
}
```

---

## 🎨 模板操作 API

### 1. 直接渲染模板
直接渲染模板内容，无需保存模板。

**接口地址**: `POST /api/prompt-templates/render`

**请求体**:
```json
{
  "template_content": "测试渲染模板，参数值：{{param1}}，{{param2}}",
  "parameters": {
    "param1": "值1",
    "param2": "值2"
  }
}
```

**响应示例**:
```json
{
  "success": true,
  "rendered": "测试渲染模板，参数值：值1，值2",
  "message": "模板渲染成功"
}
```

---

### 2. AI调试模板
使用AI分析和优化模板内容。

**接口地址**: `POST /api/prompt-templates/debug`

**请求体**:
```json
{
  "template_content": "请分析以下API：{{api_name}}，参数：{{params}}",
  "parameters": {
    "api_name": "用户登录API",
    "params": "username, password"
  }
}
```

**响应示例**:
```json
{
  "success": true,
  "session_id": "debug-session-uuid",
  "suggestions": [
    "建议：模板结构清晰，参数定义合理",
    "建议：可以添加更多的错误处理逻辑",
    "建议：考虑添加参数验证以提高健壮性"
  ],
  "message": "调试完成"
}
```

---

## 📊 调试历史 API

### 1. 获取所有调试会话
获取所有模板的调试历史记录。

**接口地址**: `GET /api/debug-sessions`

**请求参数**:
| 参数 | 类型 | 必填 | 描述 | 默认值 |
|------|------|------|------|--------|
| limit | integer | 否 | 返回记录数量限制 | 10 |

**响应示例**:
```json
{
  "success": true,
  "sessions": [
    {
      "id": "session-uuid",
      "template_id": "request_template",
      "session_name": "调试会话1",
      "parameters": {"api_name": "用户登录API"},
      "rendered_prompt": "渲染后的提示词内容",
      "ai_response": "AI分析结果",
      "model_used": "gpt-4",
      "provider": "openai",
      "execution_time": 2.5,
      "token_count": {"input": 100, "output": 200},
      "status": "completed",
      "rating": 5,
      "notes": "调试备注",
      "created_at": "2025-11-06T10:00:00"
    }
  ],
  "total": 1
}
```

---

### 2. 获取特定模板的调试历史
获取指定模板的调试会话记录。

**接口地址**: `GET /api/prompt-templates/{template_id}/debug-sessions`

**路径参数**:
| 参数 | 类型 | 必填 | 描述 |
|------|------|------|------|
| template_id | string | 是 | 模板唯一标识 |

**请求参数**:
| 参数 | 类型 | 必填 | 描述 | 默认值 |
|------|------|------|------|--------|
| limit | integer | 否 | 返回记录数量限制 | 10 |

**响应格式**: 与获取所有调试会话相同

---

## 🔌 WebSocket 实时通信

### 连接地址
```
ws://localhost:5000
```

或使用Socket.IO客户端:
```javascript
const socket = io('http://localhost:5000');
```

### 事件列表

#### 1. 调试开始事件
```javascript
socket.on('template_debug_started', (data) => {
  console.log('调试开始:', data.session_id);
  // data: { session_id, template_content }
});
```

#### 2. 调试进度事件
```javascript
socket.on('template_debug_progress', (data) => {
  console.log('调试进度:', data.progress + '%');
  // data: { session_id, progress, message }
});
```

#### 3. 调试完成事件
```javascript
socket.on('template_debug_completed', (data) => {
  console.log('调试完成:', data.suggestions);
  // data: { session_id, suggestions, improved_template }
});
```

#### 4. 调试错误事件
```javascript
socket.on('template_debug_error', (data) => {
  console.error('调试错误:', data.error);
  // data: { session_id, error }
});
```

---

## 🚀 快速开始示例

### 1. 获取预置模板
```bash
curl -X GET http://localhost:5000/api/prompt-templates
```

### 2. 渲染模板
```bash
curl -X POST http://localhost:5000/api/prompt-templates/render \
  -H "Content-Type: application/json" \
  -d '{
    "template_content": "API名称：{{api_name}}，参数：{{params}}",
    "parameters": {
      "api_name": "用户登录",
      "params": "username, password"
    }
  }'
```

### 3. AI调试模板
```bash
curl -X POST http://localhost:5000/api/prompt-templates/debug \
  -H "Content-Type: application/json" \
  -d '{
    "template_content": "请分析API：{{api_name}}",
    "parameters": {
      "api_name": "用户登录API"
    }
  }'
```

---

## 💻 前端集成示例

### React 组件示例
```jsx
import React, { useState, useEffect } from 'react';
import io from 'socket.io-client';

function PromptDebugger() {
  const [templates, setTemplates] = useState([]);
  const [socket, setSocket] = useState(null);

  useEffect(() => {
    // 获取模板列表
    fetch('/api/prompt-templates')
      .then(res => res.json())
      .then(data => setTemplates(data.templates));

    // 建立WebSocket连接
    const newSocket = io('http://localhost:5000');
    setSocket(newSocket);

    // 监听调试事件
    newSocket.on('template_debug_completed', (data) => {
      console.log('调试完成:', data.suggestions);
    });

    return () => newSocket.close();
  }, []);

  const handleDebug = (templateContent, parameters) => {
    fetch('/api/prompt-templates/debug', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        template_content: templateContent,
        parameters: parameters
      })
    });
  };

  return (
    <div>
      <h1>提示词调试器</h1>
      {/* 组件内容 */}
    </div>
  );
}
```

### Vue 组件示例
```vue
<template>
  <div>
    <h1>提示词调试器</h1>
    <div v-for="template in templates" :key="template.id">
      <h3>{{ template.name }}</h3>
      <p>{{ template.description }}</p>
    </div>
  </div>
</template>

<script>
import io from 'socket.io-client';

export default {
  data() {
    return {
      templates: [],
      socket: null
    };
  },
  async mounted() {
    // 获取模板列表
    const response = await fetch('/api/prompt-templates');
    const data = await response.json();
    this.templates = data.templates;

    // WebSocket连接
    this.socket = io('http://localhost:5000');
    this.socket.on('template_debug_completed', (data) => {
      console.log('调试完成:', data.suggestions);
    });
  },
  beforeDestroy() {
    if (this.socket) {
      this.socket.close();
    }
  }
};
</script>
```

---

## 📝 预置模板说明

系统预置了3个核心模板：

### 1. API请求解析模板 (`request_template`)
- **用途**: 解析API请求描述，生成测试用例基础信息
- **参数**: `request` (请求描述), `parameters` (请求参数)
- **输出**: JSON格式的name、request_url、method

### 2. API断言脚本生成模板 (`response_template`)
- **用途**: 根据API期待结果生成Postwoman断言脚本
- **参数**: `response` (接口期待结果)
- **输出**: JavaScript断言脚本

### 3. 测试用例验证模板 (`verify_template`)
- **用途**: 整合节点A和B结果，生成最终测试用例
- **参数**: `nodeA` (节点A结果), `nodeB` (节点B结果)
- **输出**: 完整的测试用例JSON数组

---

## ⚠️ 错误处理

### 常见错误码

| 状态码 | 描述 | 解决方案 |
|--------|------|----------|
| 400 | 请求参数错误 | 检查请求体格式和必需字段 |
| 404 | 资源不存在 | 确认模板ID是否正确 |
| 405 | HTTP方法不允许 | 检查请求方法是否正确 |
| 500 | 服务器内部错误 | 检查服务器日志，联系开发人员 |

### 错误响应格式
```json
{
  "success": false,
  "message": "具体错误描述"
}
```

---

## 🛠️ 开发工具

### API测试脚本
使用项目提供的测试脚本验证API功能：
```bash
python test_prompt_debug_api.py
```

### WebSocket测试
在浏览器控制台测试WebSocket连接：
```javascript
const socket = io();
socket.on('connect', () => {
  console.log('WebSocket连接成功');
});
```

---

## 📞 技术支持

如有开发问题或API使用疑问，请参考：

1. **API测试脚本**: `test_prompt_debug_api.py`
2. **服务器代码**: `prompt_debug_server.py`
3. **前端界面**: `prompt_debugger.html`

---

## 📄 更新日志

### v1.0 (2025-11-06)
- ✅ 完整的模板管理功能
- ✅ AI调试和优化建议
- ✅ WebSocket实时通信
- ✅ 预置3个核心提示词模板
- ✅ 完整的API文档和示例

---

**🎉 系统已完全就绪，可以开始前端开发工作！**