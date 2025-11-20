# 🎯 提示词优化接口文档

## 📋 概述

本文档为前端开发人员提供完整的提示词优化系统API接口说明，包括请求格式、响应格式、错误处理和使用示例。

**API基础信息**:
- **基础URL**: `http://localhost:5000`
- **协议**: HTTP + WebSocket
- **数据格式**: JSON
- **字符编码**: UTF-8

---

## 🔧 快速开始

### 1. 请求基础配置

```javascript
const API_BASE_URL = 'http://localhost:5000';

// 请求头配置
const headers = {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
};
```

### 2. 响应格式说明

#### 成功响应格式
```json
{
    "success": true,
    "data": {
        // 具体数据内容
    },
    "message": "操作成功"
}
```

#### 错误响应格式
```json
{
    "success": false,
    "message": "错误描述",
    "error_code": "ERROR_CODE",
    "details": {}
}
```

---

## 📝 模板管理接口

### 1. 获取模板列表

**接口地址**: `GET /api/prompt-templates`

**请求参数**:
```javascript
// Query Parameters
{
    "category": "node_a",        // 可选，模板分类
    "tags": ["api", "testing"], // 可选，标签数组
    "is_active": true,           // 可选，是否激活
    "page": 1,                    // 可选，页码
    "limit": 20                   // 可选，每页数量
}
```

**请求示例**:
```javascript
// 获取所有激活的节点A模板
const response = await fetch(`${API_BASE_URL}/api/prompt-templates?category=node_a&is_active=true`);

// 带分页的请求
const response = await fetch(`${API_BASE_URL}/api/prompt-templates?page=1&limit=10`);
```

**响应示例**:
```json
{
    "success": true,
    "data": {
        "templates": [
            {
                "id": "node_a_request_template",
                "name": "节点A-请求解析模板",
                "category": "node_a",
                "description": "用于解析API请求信息的提示词模板",
                "template_content": "请分析以下API请求信息：\n{{request}}",
                "parameters": [
                    {
                        "name": "request",
                        "type": "string",
                        "description": "API请求信息",
                        "required": true,
                        "example": "GET /api/users"
                    }
                ],
                "version": "1.0.0",
                "created_at": "2025-01-05T10:30:00Z",
                "updated_at": "2025-01-05T10:30:00Z",
                "author": "system",
                "tags": ["request", "parsing", "api"],
                "is_active": true,
                "usage_count": 25,
                "success_rate": 0.92
            }
        ],
        "total": 50,
        "page": 1,
        "limit": 20
    }
}
```

### 2. 获取单个模板详情

**接口地址**: `GET /api/prompt-templates/{template_id}`

**路径参数**:
- `template_id` (string, 必需): 模板ID

**请求示例**:
```javascript
const templateId = 'node_a_request_template';
const response = await fetch(`${API_BASE_URL}/api/prompt-templates/${templateId}`);
```

**响应示例**:
```json
{
    "success": true,
    "data": {
        "id": "node_a_request_template",
        "name": "节点A-请求解析模板",
        "category": "node_a",
        "description": "用于解析API请求信息的提示词模板",
        "template_content": "请分析以下API请求信息：\n请求：{{request}}\n参数：{{parameters}}",
        "parameters": [
            {
                "name": "request",
                "type": "string",
                "description": "API请求信息",
                "required": true,
                "example": "GET /api/users"
            },
            {
                "name": "parameters",
                "type": "object",
                "description": "API参数信息",
                "required": true,
                "example": "{\"page\": 1, \"limit\": 10}"
            }
        ],
        "version": "1.0.0",
        "created_at": "2025-01-05T10:30:00Z",
        "updated_at": "2025-01-05T10:30:00Z",
        "author": "system",
        "tags": ["request", "parsing", "api"],
        "is_active": true,
        "usage_count": 25,
        "success_rate": 0.92
    }
}
```

### 3. 创建新模板

**接口地址**: `POST /api/prompt-templates`

**请求体**:
```json
{
    "name": "新模板名称",
    "category": "node_a",
    "description": "模板描述",
    "template_content": "模板内容 {{param1}} {{param2}}",
    "parameters": [
        {
            "name": "param1",
            "type": "string",
            "description": "参数1描述",
            "required": true,
            "example": "示例值1"
        },
        {
            "name": "param2",
            "type": "object",
            "description": "参数2描述",
            "required": false,
            "example": "{\"key\": \"value\"}"
        }
    ],
    "tags": ["tag1", "tag2"]
}
```

**请求示例**:
```javascript
const templateData = {
    name: "自定义请求解析模板",
    category: "node_a",
    description: "用于特定场景的API请求解析",
    template_content: "请分析以下请求：\n{{request}}\n参数：{{parameters}}\n请返回标准JSON格式。",
    parameters: [
        {
            name: "request",
            type: "string",
            description: "API请求信息",
            required: true,
            example: "GET /api/users"
        }
    ],
    tags: ["custom", "api"]
};

const response = await fetch(`${API_BASE_URL}/api/prompt-templates`, {
    method: 'POST',
    headers: headers,
    body: JSON.stringify(templateData)
});
```

**响应示例**:
```json
{
    "success": true,
    "data": {
        "id": "custom_template_uuid",
        "name": "自定义请求解析模板",
        "category": "node_a",
        "description": "用于特定场景的API请求解析",
        "template_content": "请分析以下请求：\n{{request}}\n参数：{{parameters}}\n请返回标准JSON格式。",
        "parameters": [...],
        "version": "1.0.0",
        "created_at": "2025-01-05T11:00:00Z",
        "updated_at": "2025-01-05T11:00:00Z",
        "author": "user",
        "tags": ["custom", "api"],
        "is_active": true,
        "usage_count": 0,
        "success_rate": 0.0
    }
}
```

### 4. 更新模板

**接口地址**: `PUT /api/prompt-templates/{template_id}`

**路径参数**:
- `template_id` (string, 必需): 模板ID

**请求体**:
```json
{
    "name": "更新后的模板名称",
    "template_content": "更新后的模板内容",
    "parameters": [
        {
            "name": "updated_param",
            "type": "string",
            "description": "更新后的参数描述",
            "required": true,
            "example": "更新后的示例值"
        }
    ],
    "description": "更新后的描述",
    "tags": ["updated_tag"]
}
```

**请求示例**:
```javascript
const templateId = 'node_a_request_template';
const updateData = {
    template_content: "更新后的模板内容：\n请详细分析以下API请求：\n{{request}}\n\n参数：\n{{parameters}}\n\n请返回标准JSON格式，包含所有必要字段。",
    description: "更新后的模板描述"
};

const response = await fetch(`${API_BASE_URL}/api/prompt-templates/${templateId}`, {
    method: 'PUT',
    headers: headers,
    body: JSON.stringify(updateData)
});
```

**响应示例**:
```json
{
    "success": true,
    "data": {
        "id": "node_a_request_template",
        "name": "更新后的模板名称",
        "template_content": "更新后的模板内容：\n请详细分析以下API请求：\n{{request}}\n\n参数：\n{{parameters}}\n\n请返回标准JSON格式，包含所有必要字段。",
        "updated_at": "2025-01-05T11:30:00Z",
        // ... 其他字段保持不变
    }
}
```

### 5. 删除模板

**接口地址**: `DELETE /api/prompt-templates/{template_id}`

**路径参数**:
- `template_id` (string, 必需): 模板ID

**请求示例**:
```javascript
const templateId = 'custom_template_uuid';
const response = await fetch(`${API_BASE_URL}/api/prompt-templates/${templateId}`, {
    method: 'DELETE'
});
```

**响应示例**:
```json
{
    "success": true,
    "message": "模板删除成功"
}
```

---

## 🔍 调试功能接口

### 1. 渲染提示词模板

**接口地址**: `POST /api/prompt-templates/{template_id}/render`

**路径参数**:
- `template_id` (string, 必需): 模板ID

**请求体**:
```json
{
    "parameters": {
        "request": "GET /api/users?page=1",
        "parameters": "{\"page\": 1, \"limit\": 10}"
    }
}
```

**请求示例**:
```javascript
const templateId = 'node_a_request_template';
const renderData = {
    parameters: {
        request: "GET /api/users?page=1&limit=10",
        parameters: JSON.stringify({
            page: 1,
            limit: 10
        })
    }
};

const response = await fetch(`${API_BASE_URL}/api/prompt-templates/${templateId}/render`, {
    method: 'POST',
    headers: headers,
    body: JSON.stringify(renderData)
});
```

**响应示例**:
```json
{
    "success": true,
    "data": {
        "rendered_prompt": "请分析以下API请求信息：\n请求：GET /api/users?page=1&limit=10\n参数：{\"page\": 1, \"limit\": 10}\n\n请以JSON格式返回，包含以下字段：...",
        "parameter_validation": {
            "valid": true,
            "missing_vars": [],
            "extra_vars": [],
            "template_vars": ["request", "parameters"],
            "provided_vars": ["request", "parameters"]
        },
        "template_info": {
            "name": "节点A-请求解析模板",
            "category": "node_a"
        }
    }
}
```

**错误响应示例**:
```json
{
    "success": false,
    "message": "参数验证失败",
    "validation": {
        "valid": false,
        "missing_vars": ["required_param"],
        "extra_vars": ["unexpected_param"],
        "error": "缺少必需参数: required_param"
    }
}
```

### 2. 执行AI调试

**接口地址**: `POST /api/prompt-templates/{template_id}/debug`

**路径参数**:
- `template_id` (string, 必需): 模板ID

**请求体**:
```json
{
    "parameters": {
        "request": "GET /api/users?page=1",
        "parameters": "{\"page\": 1, \"limit\": 10}"
    },
    "model_config": {
        "provider": "zhipuai",        // 可选，AI提供商
        "model": "GLM-4.6",            // 可选，模型名称
        "temperature": 0.7,            // 可选，创造性参数 0-1
        "max_tokens": 1000              // 可选，最大Token数
    }
}
```

**请求示例**:
```javascript
const templateId = 'node_a_request_template';
const debugData = {
    parameters: {
        request: "GET /api/users?page=1&limit=10",
        parameters: JSON.stringify({
            page: 1,
            limit: 10
        })
    },
    model_config: {
        provider: "zhipuai",
        model: "GLM-4.6",
        temperature: 0.7,
        max_tokens: 1000
    }
};

const response = await fetch(`${API_BASE_URL}/api/prompt-templates/${templateId}/debug`, {
    method: 'POST',
    headers: headers,
    body: JSON.stringify(debugData)
});
```

**响应示例**:
```json
{
    "success": true,
    "message": "调试任务已启动",
    "template_id": "node_a_request_template"
}
```

### 3. 获取调试历史

**接口地址**: `GET /api/prompt-templates/{template_id}/debug-sessions`

**路径参数**:
- `template_id` (string, 必需): 模板ID

**查询参数**:
```javascript
{
    "limit": 10,                   // 可选，返回记录数
    "start_date": "2025-01-01",    // 可选，开始日期
    "end_date": "2025-01-31"      // 可选，结束日期
}
```

**请求示例**:
```javascript
const templateId = 'node_a_request_template';
const response = await fetch(`${API_BASE_URL}/api/prompt-templates/${templateId}/debug-sessions?limit=10`);
```

**响应示例**:
```json
{
    "success": true,
    "data": {
        "sessions": [
            {
                "id": "session_uuid_1",
                "template_id": "node_a_request_template",
                "session_name": "节点A-请求解析模板-20250105110000",
                "parameters": {
                    "request": "GET /api/users?page=1",
                    "parameters": "{\"page\": 1, \"limit\": 10}"
                },
                "rendered_prompt": "请分析以下API请求信息：\n请求：GET /api/users?page=1\n参数：{\"page\": 1, \"limit\": 10}",
                "ai_response": "根据请求信息，这是一个获取用户列表的API调用...",
                "model_used": "GLM-4.6",
                "provider": "zhipuai",
                "execution_time": 2.3,
                "token_count": {
                    "prompt_tokens": 150,
                    "completion_tokens": 200,
                    "total_tokens": 350
                },
                "status": "completed",
                "rating": 4,
                "notes": "响应质量良好",
                "created_at": "2025-01-05T11:00:00Z"
            }
        ],
        "total": 25
    }
}
```

---

## 📡 WebSocket实时通信

### 连接建立

```javascript
import { io } from 'socket.io-client';

// 建立WebSocket连接
const socket = io('http://localhost:5000');

socket.on('connect', () => {
    console.log('WebSocket连接成功');
});

socket.on('disconnect', () => {
    console.log('WebSocket连接断开');
});
```

### 调试房间管理

#### 加入调试房间
```javascript
// 加入特定模板的调试房间
socket.emit('join_debug_room', {
    template_id: 'template_uuid'
});

// 监听加入房间成功
socket.on('joined_room', (data) => {
    console.log('已加入调试房间:', data.room);
});
```

### 实时调试更新

#### 监听调试进度
```javascript
// 监听调试更新
socket.on('debug_update', (data) => {
    console.log('调试进度:', data);
    // data 格式：
    // {
    //     "progress": 50,
    //     "message": "正在调用AI模型...",
    //     "template_id": "template_uuid"
    // }
});
```

#### 监听调试完成
```javascript
// 监听调试完成
socket.on('debug_completed', (data) => {
    console.log('调试完成:', data);

    // data 格式：
    // {
    //     "session_id": "session_uuid",
    //     "template_id": "template_uuid",
    //     "rendered_prompt": "渲染后的完整提示词",
    //     "ai_response": "AI模型响应",
    //     "model_used": "GLM-4.6",
    //     "execution_time": 2.3,
    //     "token_count": {...},
    //     "status": "completed"
    // }

    // 更新UI显示
    updateDebugResult(data);
});
```

#### 监听调试错误
```javascript
// 监听调试错误
socket.on('debug_error', (data) => {
    console.error('调试错误:', data);

    // data 格式：
    // {
    //     "error_type": "debug_error",
    //     "error_message": "AI模型调用失败",
    //     "template_id": "template_uuid",
    //     "session_id": "session_uuid"
    // }

    // 显示错误信息
    showErrorMessage(data.error_message);
});
```

### 离开房间
```javascript
// 离开调试房间
socket.emit('leave_debug_room', {
    template_id: 'template_uuid'
});
```

---

## 🛠️ 错误处理

### 常见错误码

| 错误码 | HTTP状态码 | 描述 | 解决方案 |
|--------|------------|------|----------|
| `MISSING_FIELD` | 400 | 缺少必需字段 | 检查请求体格式 |
| `INVALID_FORMAT` | 400 | 数据格式无效 | 验证JSON格式 |
| `TEMPLATE_NOT_FOUND` | 404 | 模板不存在 | 检查模板ID |
| `VALIDATION_FAILED` | 400 | 参数验证失败 | 检查参数配置 |
| `AI_CALL_FAILED` | 500 | AI调用失败 | 检查API配置 |
| `RENDER_ERROR` | 500 | 模板渲染失败 | 检查模板语法 |

### 错误响应处理

```javascript
async function handleApiCall(url, options = {}) {
    try {
        const response = await fetch(url, {
            headers,
            ...options
        });

        const result = await response.json();

        if (!result.success) {
            // 处理业务错误
            throw new Error(result.message || '请求失败');
        }

        return result.data;
    } catch (error) {
        console.error('API调用失败:', error.message);

        // 显示用户友好的错误信息
        showNotification(`操作失败: ${error.message}`, 'error');
        throw error;
    }
}

// 使用示例
try {
    const templates = await handleApiCall(`${API_BASE_URL}/api/prompt-templates`);
    console.log('模板列表:', templates);
} catch (error) {
    console.error('获取模板失败:', error);
}
```

### 重试机制

```javascript
async function apiCallWithRetry(url, options = {}, maxRetries = 3) {
    let lastError;

    for (let i = 0; i < maxRetries; i++) {
        try {
            const response = await fetch(url, {
                headers,
                ...options
            });

            const result = await response.json();

            if (result.success) {
                return result.data;
            }

            // 某些错误不需要重试
            if (result.error_code && ['INVALID_FORMAT', 'MISSING_FIELD'].includes(result.error_code)) {
                throw new Error(result.message);
            }

            lastError = new Error(result.message);

        } catch (error) {
            lastError = error;

            if (i < maxRetries - 1) {
                console.log(`请求失败，${1 + maxRetries - i}秒后重试...`);
                await new Promise(resolve => setTimeout(resolve, 1000 * (i + 1)));
            }
        }
    }

    throw lastError;
}

// 使用示例
try {
    const result = await apiCallWithRetry(
        `${API_BASE_URL}/api/prompt-templates/template_id/debug`,
        {
            method: 'POST',
            body: JSON.stringify({parameters: {}})
        }
    );
    console.log('调试结果:', result);
} catch (error) {
    console.error('调试失败:', error);
}
```

---

## 📱 前端集成示例

### React组件示例

```jsx
import React, { useState, useEffect } from 'react';
import { io } from 'socket.io-client';

const PromptDebugger = () => {
    const [templates, setTemplates] = useState([]);
    const [selectedTemplate, setSelectedTemplate] = useState(null);
    const [parameters, setParameters] = useState({});
    const [debugResult, setDebugResult] = useState(null);
    const [socket, setSocket] = useState(null);
    const [isDebugging, setIsDebugging] = useState(false);

    // 初始化WebSocket连接
    useEffect(() => {
        const newSocket = io('http://localhost:5000');
        setSocket(newSocket);

        newSocket.on('connect', () => {
            console.log('WebSocket连接成功');
        });

        newSocket.on('debug_completed', (data) => {
            setDebugResult(data);
            setIsDebugging(false);
        });

        newSocket.on('debug_error', (data) => {
            console.error('调试错误:', data);
            setIsDebugging(false);
            showNotification(`调试失败: ${data.error_message}`, 'error');
        });

        return () => {
            newSocket.disconnect();
        };
    }, []);

    // 加载模板列表
    useEffect(() => {
        loadTemplates();
    }, []);

    const loadTemplates = async () => {
        try {
            const response = await fetch('http://localhost:5000/api/prompt-templates');
            const result = await response.json();
            if (result.success) {
                setTemplates(result.data.templates);
            }
        } catch (error) {
            console.error('加载模板失败:', error);
        }
    };

    const selectTemplate = (template) => {
        setSelectedTemplate(template);
        // 初始化参数
        const initialParams = {};
        template.parameters.forEach(param => {
            initialParams[param.name] = param.example || '';
        });
        setParameters(initialParams);
    };

    const renderPreview = async () => {
        if (!selectedTemplate) return;

        try {
            const response = await fetch(
                `http://localhost:5000/api/prompt-templates/${selectedTemplate.id}/render`,
                {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ parameters })
                }
            );

            const result = await response.json();
            if (result.success) {
                console.log('渲染结果:', result.data.rendered_prompt);
            }
        } catch (error) {
            console.error('渲染失败:', error);
        }
    };

    const startDebug = async () => {
        if (!selectedTemplate || isDebugging) return;

        setIsDebugging(true);
        setDebugResult(null);

        try {
            const response = await fetch(
                `http://localhost:5000/api/prompt-templates/${selectedTemplate.id}/debug`,
                {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        parameters,
                        model_config: {
                            provider: 'zhipuai',
                            model: 'GLM-4.6',
                            temperature: 0.7,
                            max_tokens: 1000
                        }
                    })
                }
            );

            const result = await response.json();
            if (!result.success) {
                throw new Error(result.message);
            }

            // 加入WebSocket房间接收实时更新
            socket.emit('join_debug_room', {
                template_id: selectedTemplate.id
            });

        } catch (error) {
            console.error('启动调试失败:', error);
            setIsDebugging(false);
            showNotification(`启动调试失败: ${error.message}`, 'error');
        }
    };

    const showNotification = (message, type = 'info') => {
        // 实现通知显示逻辑
        console.log(`[${type.toUpperCase()}] ${message}`);
    };

    return (
        <div className="prompt-debugger">
            <div className="template-list">
                <h2>模板列表</h2>
                <ul>
                    {templates.map(template => (
                        <li
                            key={template.id}
                            className={selectedTemplate?.id === template.id ? 'selected' : ''}
                            onClick={() => selectTemplate(template)}
                        >
                            {template.name}
                        </li>
                    ))}
                </ul>
            </div>

            <div className="debug-panel">
                {selectedTemplate && (
                    <>
                        <h2>调试面板 - {selectedTemplate.name}</h2>

                        <div className="parameter-input">
                            <h3>参数配置</h3>
                            {selectedTemplate.parameters.map(param => (
                                <div key={param.name} className="parameter-item">
                                    <label>{param.description || param.name}</label>
                                    <textarea
                                        value={parameters[param.name] || ''}
                                        onChange={(e) => setParameters({
                                            ...parameters,
                                            [param.name]: e.target.value
                                        })}
                                        placeholder={param.example}
                                    />
                                </div>
                            ))}
                        </div>

                        <div className="debug-controls">
                            <button onClick={renderPreview}>
                                预览渲染
                            </button>
                            <button
                                onClick={startDebug}
                                disabled={isDebugging}
                            >
                                {isDebugging ? '调试中...' : '开始调试'}
                            </button>
                        </div>

                        {debugResult && (
                            <div className="debug-result">
                                <h3>AI响应</h3>
                                <div className="response-content">
                                    <pre>{debugResult.ai_response}</pre>
                                </div>
                                <div className="debug-stats">
                                    <p>模型: {debugResult.model_used}</p>
                                    <p>耗时: {debugResult.execution_time}秒</p>
                                    <p>Token数: {debugResult.token_count.total_tokens}</p>
                                </div>
                            </div>
                        )}
                    </>
                )}
            </div>
        </div>
    );
};

export default PromptDebugger;
```

### Vue组件示例

```vue
<template>
  <div class="prompt-debugger">
    <div class="template-sidebar">
      <h2>模板列表</h2>
      <div class="template-list">
        <div
          v-for="template in templates"
          :key="template.id"
          :class="['template-item', { active: selectedTemplate?.id === template.id }]"
          @click="selectTemplate(template)"
        >
          <h3>{{ template.name }}</h3>
          <p>{{ template.description }}</p>
        </div>
      </div>
    </div>

    <div class="debug-main">
      <div v-if="selectedTemplate" class="debug-panel">
        <h2>{{ selectedTemplate.name }}</h2>

        <div class="parameter-section">
          <h3>参数配置</h3>
          <div
            v-for="param in selectedTemplate.parameters"
            :key="param.name"
            class="parameter-item"
          >
            <label>{{ param.description || param.name }}</label>
            <textarea
              v-model="parameters[param.name]"
              :placeholder="param.example"
            ></textarea>
          </div>
        </div>

        <div class="debug-controls">
          <button @click="renderPreview" :disabled="!selectedTemplate">
            预览渲染
          </button>
          <button
            @click="startDebug"
            :disabled="!selectedTemplate || isDebugging"
            :class="{ 'debugging': isDebugging }"
          >
            {{ isDebugging ? '调试中...' : '开始调试' }}
          </button>
        </div>

        <div v-if="debugResult" class="debug-result">
          <h3>AI响应</h3>
          <div class="response-content">
            <pre>{{ debugResult.ai_response }}</pre>
          </div>
          <div class="debug-stats">
            <p><strong>模型:</strong> {{ debugResult.model_used }}</p>
            <p><strong>耗时:</strong> {{ debugResult.execution_time }}秒</p>
            <p><strong>Token数:</strong> {{ debugResult.token_count.total_tokens }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { io } from 'socket.io-client';

export default {
  name: 'PromptDebugger',
  data() {
    return {
      templates: [],
      selectedTemplate: null,
      parameters: {},
      debugResult: null,
      socket: null,
      isDebugging: false
    };
  },
  mounted() {
    this.initWebSocket();
    this.loadTemplates();
  },
  methods: {
    initWebSocket() {
      this.socket = io('http://localhost:5000');

      this.socket.on('connect', () => {
        console.log('WebSocket连接成功');
      });

      this.socket.on('debug_completed', (data) => {
        this.debugResult = data;
        this.isDebugging = false;
        this.$emit('debug-completed', data);
      });

      this.socket.on('debug_error', (data) => {
        console.error('调试错误:', data);
        this.isDebugging = false;
        this.$emit('debug-error', data);
      });
    },

    async loadTemplates() {
      try {
        const response = await fetch('http://localhost:5000/api/prompt-templates');
        const result = await response.json();

        if (result.success) {
          this.templates = result.data.templates;
        }
      } catch (error) {
        console.error('加载模板失败:', error);
        this.$emit('error', '加载模板失败');
      }
    },

    selectTemplate(template) {
      this.selectedTemplate = template;
      this.parameters = {};

      // 初始化参数
      template.parameters.forEach(param => {
        this.$set(this.parameters, param.name, param.example || '');
      });
    },

    async renderPreview() {
      if (!this.selectedTemplate) return;

      try {
        const response = await fetch(
          `http://localhost:5000/api/prompt-templates/${this.selectedTemplate.id}/render`,
          {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ parameters: this.parameters })
          }
        );

        const result = await response.json();

        if (result.success) {
          console.log('渲染结果:', result.data.rendered_prompt);
          this.$emit('render-success', result.data);
        }
      } catch (error) {
        console.error('渲染失败:', error);
        this.$emit('error', '渲染失败');
      }
    },

    async startDebug() {
      if (!this.selectedTemplate || this.isDebugging) return;

      this.isDebugging = true;
      this.debugResult = null;

      try {
        const response = await fetch(
          `http://localhost:5000/api/prompt-templates/${this.selectedTemplate.id}/debug`,
          {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              parameters: this.parameters,
              model_config: {
                provider: 'zhipuai',
                model: 'GLM-4.6',
                temperature: 0.7,
                max_tokens: 1000
              }
            })
          }
        );

        const result = await response.json();

        if (!result.success) {
          throw new Error(result.message);
        }

        // 加入WebSocket房间
        this.socket.emit('join_debug_room', {
          template_id: this.selectedTemplate.id
        });

      } catch (error) {
        console.error('启动调试失败:', error);
        this.isDebugging = false;
        this.$emit('error', `启动调试失败: ${error.message}`);
      }
    }
  }
};
</script>
```

### Angular服务示例

```typescript
import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { io, Socket } from 'socket.io-client';
import { Observable, Subject } from 'rxjs';

export interface PromptTemplate {
  id: string;
  name: string;
  category: string;
  description: string;
  template_content: string;
  parameters: Parameter[];
  tags: string[];
  is_active: boolean;
}

export interface Parameter {
  name: string;
  type: string;
  description: string;
  required: boolean;
  example: string;
}

export interface DebugSession {
  id: string;
  template_id: string;
  parameters: any;
  rendered_prompt: string;
  ai_response: string;
  model_used: string;
  execution_time: number;
  token_count: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
  };
  status: string;
  created_at: string;
}

@Injectable({
  providedIn: 'root'
})
export class PromptDebugService {
  private apiUrl = 'http://localhost:5000';
  private socket: Socket;
  private debugCompleted$ = new Subject<any>();

  constructor(private http: HttpClient) {
    this.socket = io(this.apiUrl);
    this.initSocketEvents();
  }

  private initSocketEvents(): void {
    this.socket.on('debug_completed', (data) => {
      this.debugCompleted$.next(data);
    });

    this.socket.on('debug_error', (data) => {
      console.error('调试错误:', data);
    });
  }

  getDebugCompleted(): Observable<any> {
    return this.debugCompleted$.asObservable();
  }

  getTemplates(): Observable<PromptTemplate[]> {
    return this.http.get<PromptTemplate[]>(`${this.apiUrl}/api/prompt-templates`);
  }

  getTemplate(templateId: string): Observable<PromptTemplate> {
    return this.http.get<PromptTemplate>(`${this.apiUrl}/api/prompt-templates/${templateId}`);
  }

  createTemplate(template: any): Observable<PromptTemplate> {
    return this.http.post<PromptTemplate>(`${this.apiUrl}/api/prompt-templates`, template);
  }

  updateTemplate(templateId: string, updates: any): Observable<PromptTemplate> {
    return this.http.put<PromptTemplate>(`${this.apiUrl}/api/prompt-templates/${templateId}`, updates);
  }

  deleteTemplate(templateId: string): Observable<any> {
    return this.http.delete(`${this.apiUrl}/api/prompt-templates/${templateId}`);
  }

  renderTemplate(templateId: string, parameters: any): Observable<any> {
    return this.http.post(`${this.apiUrl}/api/prompt-templates/${templateId}/render`, { parameters });
  }

  debugTemplate(templateId: string, parameters: any, modelConfig: any): Observable<any> {
    return this.http.post(`${this.apiUrl}/api/prompt-templates/${templateId}/debug`, {
      parameters,
      model_config: modelConfig
    });
  }

  getDebugSessions(templateId: string, limit: number = 10): Observable<any> {
    return this.http.get(`${this.apiUrl}/api/prompt-templates/${templateId}/debug-sessions?limit=${limit}`);
  }

  joinDebugRoom(templateId: string): void {
    this.socket.emit('join_debug_room', { template_id });
  }

  leaveDebugRoom(templateId: string): void {
    this.socket.emit('leave_debug_room', { template_id });
  }
}
```

---

## 🔧 开发工具

### 请求测试工具

#### curl 示例
```bash
# 获取模板列表
curl -X GET http://localhost:5000/api/pprompt-templates

# 创建模板
curl -X POST http://localhost:5000/api/prompt-templates \
  -H "Content-Type: application/json" \
  -d '{
    "name": "测试模板",
    "category": "node_a",
    "description": "测试描述",
    "template_content": "请分析：{{request}}",
    "parameters": [
      {
        "name": "request",
        "type": "string",
        "description": "请求信息",
        "required": true
      }
    ]
  }'

# 渲染模板
curl -X POST http://localhost:5000/api/prompt-templates/template_id/render \
  -H "Content-Type: application/json" \
  -d '{"parameters": {"request": "GET /api/users"}}'

# 执行调试
curl -X POST http://localhost:5000/api/prompt-templates/template_id/debug \
  -H "Content-Type: application/json" \
  -d '{
    "parameters": {"request": "GET /api/users"},
    "model_config": {"provider": "zhipuai", "model": "GLM-4.6"}
  }'
```

#### Postman 集合

```json
{
  "info": {
    "name": "提示词调试系统",
    "description": "API接口文档"
  },
  "variable": [
    {
      "key": "base_url",
      "value": "http://localhost:5000"
    },
    {
      "key": "template_id",
      "value": "node_a_request_template"
    }
  ]
}
```

### JavaScript SDK 封装

```javascript
class PromptDebuggerSDK {
    constructor(baseUrl = 'http://localhost:5000') {
        this.baseUrl = baseUrl;
        this.headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        };
    }

    // 通用请求方法
    async request(endpoint, options = {}) {
        const url = `${this.baseUrl}${endpoint}`;
        const config = {
            headers: this.headers,
            ...options
        };

        try {
            const response = await fetch(url, config);
            const result = await response.json();

            if (!result.success) {
                throw new Error(result.message || '请求失败');
            }

            return result.data;
        } catch (error) {
            throw new Error(`API请求失败: ${error.message}`);
        }
    }

    // 模板管理方法
    async getTemplates(filters = {}) {
        const params = new URLSearchParams(filters);
        return this.request(`/api/prompt-templates?${params}`);
    }

    async getTemplate(templateId) {
        return this.request(`/api/prompt-templates/${templateId}`);
    }

    async createTemplate(templateData) {
        return this.request('/api/prompt-templates', {
            method: 'POST',
            body: JSON.stringify(templateData)
        });
    }

    async updateTemplate(templateId, updates) {
        return this.request(`/api/prompt-templates/${templateId}`, {
            method: 'PUT',
            body: JSON.stringify(updates)
        });
    }

    async deleteTemplate(templateId) {
        return this.request(`/api/prompt-templates/${templateId}`, {
            method: 'DELETE'
        });
    }

    // 调试方法
    async renderTemplate(templateId, parameters) {
        return this.request(`/api/prompt-templates/${templateId}/render`, {
            method: 'POST',
            body: JSON.stringify({ parameters })
        });
    }

    async debugTemplate(templateId, parameters, modelConfig = {}) {
        return this.request(`/api/prompt-templates/${templateId}/debug`, {
            method: 'POST',
            body: JSON.stringify({
                parameters,
                model_config: modelConfig
            })
        });
    }

    async getDebugSessions(templateId, limit = 10) {
        return this.request(`/api/prompt-templates/${templateId}/debug-sessions?limit=${limit}`);
    }
}

// 使用示例
const sdk = new PromptDebuggerSDK();

// 获取模板列表
const templates = await sdk.getTemplates({ category: 'node_a' });

// 调试模板
const debugResult = await sdk.debugTemplate('template_id', {
    request: 'GET /api/users',
    parameters: '{"page": 1}'
}, {
    provider: 'zhipuai',
    model: 'GLM-4.6'
});
```

---

## 📚 完整示例项目

### 项目结构
```
prompt-debugger-frontend/
├── src/
│   ├── components/
│   │   ├── TemplateList.jsx
│   │   ├── TemplateEditor.jsx
│   │   ├── DebugPanel.jsx
│   │   └── HistoryView.jsx
│   ├── services/
│   │   └── promptDebuggerService.js
│   ├── hooks/
│   │   ├── useWebSocket.js
│   │   └── usePromptTemplates.js
│   └── App.jsx
├── public/
│   └── index.html
├── package.json
└── README.md
```

### 安装和运行

```bash
# 安装依赖
npm install react react-dom socket.io-client

# 启动开发服务器
npm start

# 或使用Python后端
python start_prompt_debugger.py
```

---

## 📞 技术支持

### 常见问题

**Q: WebSocket连接失败**
A: 确保服务器已启动，检查防火墙设置

**Q: AI模型调用超时**
A: 检查网络连接，调整超时设置

**Q: 模板渲染失败**
A: 检查模板语法和参数格式

### 联系方式

- 📧 邮箱: support@example.com
- 🐛 GitHub: https://github.com/project/issues
- 📱 文档: https://docs.example.com

---

*最后更新: 2025年1月5日*