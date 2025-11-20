# 🎯 提示词调试系统设计文档

## 📋 系统概述

提示词调试系统是一个专业的AI提示词开发和调试平台，支持模板管理、参数化渲染、实时调试、效果对比等功能，帮助优化工作流中各个节点的提示词质量。

## 🏗️ 系统架构

### 核心组件
```
前端调试界面 ←→ WebSocket实时通信 ←→ 后端API服务
                     ↓
              提示词调试引擎
                     ↓
              AI模型调用层
                     ↓
              模板管理系统
```

### 技术栈
- **后端**: Flask + SocketIO + SQLAlchemy
- **前端**: HTML5 + JavaScript + Socket.IO
- **存储**: JSON文件 + SQLite (可选)
- **AI集成**: 智谱AI + Ollama

## 📊 数据结构设计

### 1. 提示词模板 (PromptTemplate)
```json
{
  "id": "uuid",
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
      "example": "{\n  \"user_id\": \"123\"\n}"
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
```

### 2. 调试会话 (DebugSession)
```json
{
  "id": "uuid",
  "template_id": "template-uuid",
  "session_name": "API请求解析调试-20250105",
  "parameters": {
    "request": "GET /api/users",
    "parameters": "{\"user_id\": \"123\"}"
  },
  "rendered_prompt": "请分析以下API请求信息：\n请求：GET /api/users\n参数：{\"user_id\": \"123\"}",
  "ai_response": "根据请求信息，这是一个获取用户信息的API...",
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
  "notes": "响应质量良好，但可以更详细一些",
  "created_at": "2025-01-05T10:30:00Z"
}
```

### 3. 模板版本历史 (TemplateVersion)
```json
{
  "id": "version-uuid",
  "template_id": "template-uuid",
  "version": "1.1.0",
  "content": "更新后的模板内容...",
  "change_description": "优化了参数描述，增加了格式要求",
  "author": "user",
  "created_at": "2025-01-05T11:00:00Z"
}
```

## 🔌 API接口设计

### RESTful API端点

#### 1. 模板管理接口

##### 获取模板列表
```http
GET /api/prompt-templates
Query Parameters:
- category: string (可选) - 模板分类
- tags: string[] (可选) - 标签过滤
- is_active: boolean (可选) - 是否激活
- page: number (默认1) - 页码
- limit: number (默认20) - 每页数量

Response:
{
  "success": true,
  "data": {
    "templates": [PromptTemplate],
    "total": 50,
    "page": 1,
    "limit": 20
  }
}
```

##### 获取单个模板
```http
GET /api/prompt-templates/{template_id}

Response:
{
  "success": true,
  "data": PromptTemplate
}
```

##### 创建模板
```http
POST /api/prompt-templates
Content-Type: application/json

{
  "name": "新模板名称",
  "category": "node_a",
  "description": "模板描述",
  "template_content": "模板内容 {{param1}} {{param2}}",
  "parameters": [...],
  "tags": ["tag1", "tag2"]
}

Response:
{
  "success": true,
  "data": PromptTemplate
}
```

##### 更新模板
```http
PUT /api/prompt-templates/{template_id}
Content-Type: application/json

{
  "name": "更新的模板名称",
  "template_content": "更新的内容",
  "parameters": [...]
}

Response:
{
  "success": true,
  "data": PromptTemplate
}
```

##### 删除模板
```http
DELETE /api/prompt-templates/{template_id}

Response:
{
  "success": true,
  "message": "模板删除成功"
}
```

#### 2. 调试接口

##### 渲染提示词
```http
POST /api/prompt-templates/{template_id}/render
Content-Type: application/json

{
  "parameters": {
    "request": "GET /api/users",
    "parameters": "{\"user_id\": \"123\"}"
  }
}

Response:
{
  "success": true,
  "data": {
    "rendered_prompt": "渲染后的完整提示词",
    "parameter_validation": {
      "valid": true,
      "missing_params": [],
      "extra_params": []
    }
  }
}
```

##### 执行调试
```http
POST /api/prompt-templates/{template_id}/debug
Content-Type: application/json

{
  "parameters": {
    "request": "GET /api/users",
    "parameters": "{\"user_id\": \"123\"}"
  },
  "model_config": {
    "provider": "zhipuai",
    "model": "GLM-4.6",
    "temperature": 0.7,
    "max_tokens": 1000
  }
}

Response:
{
  "success": true,
  "data": {
    "session_id": "debug-session-uuid",
    "rendered_prompt": "渲染后的提示词",
    "ai_response": "AI模型响应",
    "model_used": "GLM-4.6",
    "execution_time": 2.3,
    "token_count": {...},
    "status": "completed"
  }
}
```

##### 获取调试历史
```http
GET /api/prompt-templates/{template_id}/debug-sessions
Query Parameters:
- limit: number (默认10)
- start_date: string (可选)
- end_date: string (可选)

Response:
{
  "success": true,
  "data": {
    "sessions": [DebugSession],
    "total": 25
  }
}
```

#### 3. 批量调试接口

##### 批量调试
```http
POST /api/prompt-templates/batch-debug
Content-Type: application/json

{
  "template_id": "template-uuid",
  "test_cases": [
    {
      "name": "测试用例1",
      "parameters": {...}
    },
    {
      "name": "测试用例2",
      "parameters": {...}
    }
  ],
  "model_config": {...}
}

Response:
{
  "success": true,
  "data": {
    "batch_id": "batch-uuid",
    "results": [
      {
        "test_case_name": "测试用例1",
        "session_id": "session-uuid",
        "status": "completed",
        "execution_time": 2.1
      }
    ]
  }
}
```

#### 4. 对比分析接口

##### 模板效果对比
```http
POST /api/prompt-templates/compare
Content-Type: application/json

{
  "template_ids": ["template-1", "template-2"],
  "test_parameters: {...},
  "evaluation_metrics": ["response_time", "token_usage", "quality_rating"]
}

Response:
{
  "success": true,
  "data": {
    "comparison_id": "comparison-uuid",
    "results": [
      {
        "template_id": "template-1",
        "template_name": "模板1",
        "avg_response_time": 2.1,
        "avg_token_usage": 350,
        "success_rate": 0.95,
        "quality_score": 4.2
      }
    ],
    "recommendation": "template-1"
  }
}
```

### WebSocket实时调试接口

#### 实时调试会话
```javascript
// 建立WebSocket连接
const socket = io('http://localhost:5000');

// 加入调试房间
socket.emit('join_debug_room', {
  template_id: 'template-uuid',
  session_id: 'session-uuid'
});

// 实时调试更新
socket.on('debug_update', (data) => {
  console.log('调试进度:', data);
  // { progress: 50, message: "正在调用AI模型..." }
});

// 调试完成
socket.on('debug_completed', (data) => {
  console.log('调试完成:', data);
  // { session_id, ai_response, execution_time }
});

// 调试错误
socket.on('debug_error', (data) => {
  console.error('调试错误:', data);
  // { error_type, error_message, session_id }
});
```

## 🎨 前端界面设计

### 1. 模板管理界面
- 模板列表展示
- 模板创建/编辑表单
- 参数配置界面
- 版本历史查看

### 2. 调试界面
- 参数输入表单
- 实时渲染预览
- AI响应显示
- 执行状态监控

### 3. 对比分析界面
- 多模板对比图表
- 性能指标对比
- 效果评分对比
- 推荐建议展示

### 4. 历史记录界面
- 调试会话列表
- 详细结果查看
- 评分和备注管理
- 导出功能

## 🔧 实现细节

### 1. 提示词渲染引擎
```python
class PromptRenderer:
    def __init__(self):
        self.jinja_env = Environment(loader=BaseLoader())

    def render(self, template_content: str, parameters: Dict) -> str:
        """渲染提示词模板"""
        template = self.jinja_env.from_string(template_content)
        return template.render(**parameters)

    def validate_parameters(self, template_content: str, parameters: Dict) -> Dict:
        """验证参数完整性"""
        # 提取模板中的变量
        template_vars = self._extract_variables(template_content)
        provided_vars = set(parameters.keys())

        missing_vars = template_vars - provided_vars
        extra_vars = provided_vars - template_vars

        return {
            "valid": len(missing_vars) == 0,
            "missing_vars": list(missing_vars),
            "extra_vars": list(extra_vars)
        }
```

### 2. AI调用管理器
```python
class AIModelManager:
    def __init__(self, config: Dict):
        self.config = config
        self.providers = {
            'zhipuai': ZhipuaiProvider(config),
            'ollama': OllamaProvider(config)
        }

    async def call_model(self, prompt: str, model_config: Dict) -> Dict:
        """调用AI模型"""
        provider = self.providers.get(model_config['provider'])
        if not provider:
            raise ValueError(f"不支持的AI提供商: {model_config['provider']}")

        start_time = time.time()
        response = await provider.call(prompt, model_config)
        execution_time = time.time() - start_time

        return {
            "response": response,
            "execution_time": execution_time,
            "token_count": self._count_tokens(prompt, response),
            "model_used": model_config.get('model', 'default')
        }
```

### 3. 模板版本管理
```python
class TemplateVersionManager:
    def create_version(self, template_id: str, content: str, author: str, description: str):
        """创建新版本"""
        current_version = self._get_latest_version(template_id)
        new_version = self._increment_version(current_version)

        version_record = {
            "id": str(uuid.uuid4()),
            "template_id": template_id,
            "version": new_version,
            "content": content,
            "change_description": description,
            "author": author,
            "created_at": datetime.now().isoformat()
        }

        self._save_version(version_record)
        return version_record

    def rollback_to_version(self, template_id: str, version: str):
        """回滚到指定版本"""
        version_record = self._get_version(template_id, version)
        if not version_record:
            raise ValueError(f"版本 {version} 不存在")

        return self._update_template_content(template_id, version_record['content'])
```

## 📈 性能优化

### 1. 缓存策略
- 模板渲染结果缓存
- AI响应缓存（相同参数）
- 静态资源缓存

### 2. 异步处理
- AI模型调用异步化
- 批量调试任务队列
- WebSocket实时推送

### 3. 资源管理
- 连接池管理
- 内存使用优化
- 临时文件清理

## 🔒 安全考虑

### 1. 数据安全
- API密钥加密存储
- 敏感数据脱敏
- 访问权限控制

### 2. 输入验证
- 模板内容安全检查
- 参数格式验证
- SQL注入防护

### 3. 资源限制
- API调用频率限制
- 单次调试超时限制
- 存储空间限制

## 🚀 部署方案

### 1. 开发环境
```bash
# 启动调试服务
python prompt_debug_server.py

# 访问调试界面
http://localhost:5000/prompt-debugger
```

### 2. 生产环境
- Docker容器化部署
- 负载均衡配置
- 监控和日志

## 📊 监控指标

### 1. 系统指标
- API响应时间
- AI调用成功率
- 错误率统计

### 2. 业务指标
- 模板使用频率
- 调试会话数量
- 模板优化效果

### 3. 用户指标
- 用户活跃度
- 功能使用分布
- 满意度评分

这个提示词调试系统将为工作流优化提供强大的支持，让提示词开发和调优变得更加高效和科学！