# 🎯 提示词调试系统使用指南

## 📋 系统概述

提示词调试系统是一个专业的AI提示词开发和调试平台，提供模板管理、参数化调试、AI模型调用和效果对比等功能，帮助优化工作流中各个节点的提示词质量。

## 🚀 快速开始

### 1. 环境准备

#### 检查Python依赖
```bash
pip install flask flask_cors flask_socketio jinja2 requests pandas
```

#### 检查配置文件
确保 `config.json` 文件存在且包含智谱AI配置：

```json
{
    "ai_model": {
        "provider": "zhipuai",
        "zhipuai": {
            "api_key": "your_api_key_here",
            "model": "GLM-4.6",
            "base_url": "https://open.bigmodel.cn/api/coding/paas/v4/"
        }
    }
}
```

### 2. 启动系统

#### 方式1：使用启动脚本（推荐）
```bash
python start_prompt_debugger.py
```

#### 方式2：直接启动服务器
```bash
python prompt_debug_server.py
```

### 3. 访问界面
- **主界面**: http://localhost:5000
- **调试界面**: http://localhost:5000/prompt-debugger

## 📚 功能模块详解

### 1. 📝 模板管理

#### 创建新模板
1. 点击"模板管理"标签页
2. 点击"新建"按钮
3. 填写模板信息：
   - **模板名称**: 简洁明了的名称
   - **分类**: 选择节点类型（节点A/B/总结）
   - **描述**: 详细说明模板用途
   - **模板内容**: 使用 `{{参数名}}` 定义参数
   - **参数配置**: 定义参数类型和描述

#### 模板语法示例
```jinja2
请分析以下API请求信息，提取出结构化的请求数据：

请求信息：
{{request}}

参数信息：
{{parameters}}

请以JSON格式返回，包含以下字段：
{
    "name": "测试用例名称",
    "url": "API端点URL",
    "method": "HTTP方法",
    "headers": {{"header1": "value1"}},
    "body": {{"param1": "value1"}}
}
```

#### 默认模板
系统提供3个默认模板：
- **节点A-请求解析模板**: 解析API请求信息
- **节点B-响应处理模板**: 生成断言脚本
- **总结节点模板**: 合并节点结果

### 2. 🔍 实时调试

#### 调试流程
1. **选择模板**: 从模板列表中选择要调试的模板
2. **配置模型**:
   - AI提供商：智谱AI/Ollama
   - 模型名称：GLM-4.6等
   - Temperature：0-1，控制创造性
   - Max Tokens：响应长度限制
3. **输入参数**: 根据模板参数输入测试数据
4. **预览渲染**: 查看参数替换后的完整提示词
5. **开始调试**: 调用AI模型获取响应

#### 参数输入示例
对于节点A模板，输入：
```json
{
  "request": "GET /api/users?page=1&limit=10",
  "parameters": "{\"page\": 1, \"limit\": 10}"
}
```

#### AI响应示例
```json
{
    "name": "获取用户列表",
    "url": "/api/users",
    "method": "GET",
    "headers": {},
    "body": {},
    "path_params": {},
    "query_params": {
        "page": "1",
        "limit": "10"
    }
}
```

### 3. 📊 调试历史

#### 历史记录功能
- **会话列表**: 显示所有调试会话
- **详细信息**: 查看完整的调试过程
- **统计信息**: 响应时间、成功率等
- **重跑功能**: 使用相同参数重新调试
- **评分系统**: 对调试结果进行评分

#### 数据分析
```javascript
// 调试统计示例
{
    "totalSessions": 25,
    "avgResponseTime": 2.3,
    "successRate": 0.92,
    "popularTemplate": "节点A-请求解析模板"
}
```

## 🎯 使用场景和最佳实践

### 1. 节点A模板优化

#### 常见问题和解决方案
```jinja2
<!-- 问题：提示词太简单 -->
请分析：{{request}}

<!-- 解决方案：详细指导 -->
请分析以下API请求信息，提取出结构化的请求数据：

请求信息：
{{request}}

参数信息：
{{parameters}}

请以JSON格式返回，包含以下字段：
{
    "name": "测试用例名称",
    "url": "API端点URL",
    "method": "HTTP方法",
    ...
}

注意：
1. name字段应该简洁明了，描述API的功能
2. url应该是完整的API路径
3. method应该是标准的HTTP方法
```

#### 调试技巧
- 使用真实的API请求数据进行测试
- 验证JSON格式是否正确
- 检查必需字段是否完整

### 2. 节点B模板优化

#### 断言脚本生成
```jinja2
请分析以下API响应信息，生成Postman测试断言脚本：

响应信息：
{{response}}

请生成完整的测试脚本，包含：
1. 状态码验证
2. 响应时间验证
3. 响应体验证
4. 数据完整性检查

返回格式：
{
    "assert_script": "完整的JavaScript断言脚本",
    "expected_status": 200,
    "response_checks": [...]
}
```

#### 优化建议
- 明确指定输出格式要求
- 提供代码示例
- 包含常见的验证逻辑

### 3. 总结节点模板优化

#### 数据合并策略
```jinja2
请合并以下两个节点的处理结果：

节点A结果（请求信息）：
{{node_a_result}}

节点B结果（响应断言）：
{{node_b_result}}

请生成包含以下字段的测试用例：
{
    "name": "测试用例名称",
    "description": "测试用例描述",
    "method": "HTTP方法",
    "endpoint": "API端点",
    "headers": {},
    "body": {},
    "preRequestScript": "前置脚本",
    "testScript": "测试断言脚本"
}
```

## 🔧 API接口说明

### RESTful API

#### 模板管理
```http
GET    /api/prompt-templates          # 获取模板列表
POST   /api/prompt-templates          # 创建模板
GET    /api/prompt-templates/{id}     # 获取单个模板
PUT    /api/prompt-templates/{id}     # 更新模板
DELETE /api/prompt-templates/{id}     # 删除模板
```

#### 调试功能
```http
POST   /api/prompt-templates/{id}/render     # 渲染模板
POST   /api/prompt-templates/{id}/debug      # 执行调试
GET    /api/prompt-templates/{id}/debug-sessions  # 获取调试历史
```

### WebSocket事件

#### 调试实时通信
```javascript
// 加入调试房间
socket.emit('join_debug_room', {
    template_id: 'template-uuid'
});

// 接收调试结果
socket.on('debug_completed', (data) => {
    console.log('调试完成:', data);
});
```

## 📈 性能优化建议

### 1. 模板设计优化
- **参数明确**: 清晰定义每个参数的用途和格式
- **示例提供**: 为每个参数提供示例值
- **格式要求**: 明确指定输出格式和验证规则

### 2. 调试效率提升
- **批量测试**: 使用相同模板测试多个参数组合
- **对比分析**: 对比不同版本模板的效果
- **缓存结果**: 保存成功的调试结果供参考

### 3. 模型参数调优
- **Temperature**: 调整创造性和一致性
- **Max Tokens**: 平衡响应完整性和速度
- **模型选择**: 根据任务复杂度选择合适模型

## 🔍 故障排除

### 常见问题

#### 1. AI模型调用失败
**现象**: 调试超时或返回错误
**解决方案**:
- 检查API密钥是否正确配置
- 验证网络连接是否正常
- 调整超时时间设置

#### 2. 模板渲染失败
**现象**: 参数验证失败
**解决方案**:
- 检查参数名称是否匹配
- 验证参数值格式是否正确
- 确认必需参数是否提供

#### 3. WebSocket连接问题
**现象**: 无法接收实时更新
**解决方案**:
- 检查网络连接状态
- 刷新页面重新连接
- 查看浏览器控制台错误信息

### 调试技巧

#### 1. 分步验证
```bash
# 1. 测试模板渲染
curl -X POST http://localhost:5000/api/prompt-templates/template-id/render \
  -H "Content-Type: application/json" \
  -d '{"parameters": {"request": "test"}}'

# 2. 测试完整调试
curl -X POST http://localhost:5000/api/prompt-templates/template-id/debug \
  -H "Content-Type: application/json" \
  -d '{"parameters": {"request": "test"}, "model_config": {"provider": "zhipuai"}}'
```

#### 2. 日志分析
```python
# 启用详细日志
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📊 扩展功能

### 1. 自定义AI提供商
```python
# 在 AIModelClient 中添加新提供商
class CustomProvider:
    def call(self, prompt: str, config: Dict) -> str:
        # 自定义AI调用逻辑
        pass
```

### 2. 批量对比测试
```python
# 对比不同模板效果
def compare_templates(template_ids, test_cases):
    results = {}
    for template_id in template_ids:
        for test_case in test_cases:
            result = debug_template(template_id, test_case)
            results[f"{template_id}_{test_case['name']}"] = result
    return results
```

### 3. 自动化评分
```python
# 基于规则自动评分
def auto_score(ai_response: str, expected_format: Dict) -> float:
    score = 0.0
    # 实现评分逻辑
    return score
```

## 🎉 总结

提示词调试系统为AI提示词开发提供了完整的工具链：

- **📝 完善的模板管理**: 创建、编辑、版本控制
- **🔍 实时调试能力**: 参数化渲染和AI调用
- **📊 效果分析**: 历史记录和对比分析
- **🎛️ 灵活配置**: 支持多种AI模型和参数
- **🌐 现代界面**: 响应式设计和实时通信

通过这个系统，你可以：
1. **快速开发**: 在可视化界面中创建和测试提示词
2. **参数化调试**: 测试不同参数组合的效果
3. **持续优化**: 基于历史数据优化提示词质量
4. **团队协作**: 保存和分享优秀的模板

开始使用提示词调试系统，让AI提示词开发变得更加高效和科学！