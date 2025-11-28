# API 缓存功能开发设计文档

## 1. 背景与目标

当前 API 测试生成工作流依赖大模型（LLM）进行 URL 解析、脚本生成和结果总结。为了降低 AI 调用成本、提高生成速度并保证相同接口生成的脚本一致性，计划引入**API 缓存机制**。

**核心目标**：
1.  **降本**：对于已处理过的 API 接口，直接复用已有结果，不再调用 AI。
2.  **提速**：数据库查询毫秒级响应，显著快于 AI 生成（通常需几十秒）。
3.  **一致性**：确保同一接口在不同测试用例中生成的变量命名和断言风格完全一致。

## 2. 系统架构

### 2.1 核心流程

引入缓存层后，工作流处理逻辑如下：

```mermaid
graph TD
    Input[Excel 输入行] --> Matcher{缓存匹配器}
    
    Matcher -->|解析与标准化| Norm[URL 标准化]
    Norm --> Query[(SQLite 缓存库)]
    
    Query -->|完全命中| CacheHit[组装缓存结果]
    Query -->|未命中/部分命中| AI[AI 处理流程 (Node A + B)]
    
    AI --> NewResult[生成新结果]
    NewResult --> Output[最终输出]
    CacheHit --> Output
```

### 2.2 匹配策略（连续匹配）

由于 Excel 输入的一行可能包含多个 API 请求（步骤），缓存匹配采用**“全量匹配”**或**“连续匹配”**策略：

*   **策略**：如果一行 Excel 数据包含 5 个请求，系统会尝试在缓存中查找这 5 个请求的序列。
*   **当前版本简化方案**：对 Excel 中的每个 URL 进行独立匹配。如果所有 URL 都能在缓存中找到，则直接组装结果；只要有一个未命中，则回退到 AI 流程（或者仅将未命中的部分交给 AI，视复杂度而定，初期建议全量回退以保证上下文完整性）。

## 3. 数据库设计

使用轻量级 **SQLite** 数据库，无需额外部署，方便迁移。

### 3.1 表结构：`api_cache`

| 字段名 | 类型 | 说明 | 示例 |
| :--- | :--- | :--- | :--- |
| `id` | INTEGER | 主键，自增 | 1 |
| `url_pattern` | TEXT | **核心索引**，标准化后的 URL 指纹 | `/BLEDevice/{id}/findBike` |
| `method` | TEXT | HTTP 方法 | `GET` |
| `name` | TEXT | 接口/测试用例名称 | `查找自行车` |
| `endpoint` | TEXT | Hoppscotch 格式的 Endpoint (带变量) | `<<localHost>>/BLEDevice/<<BLEDeviceId>>/findBike` |
| `body` | TEXT | 请求体模板 (带变量) | `{"id": "<<BLEDeviceId>>"}` |
| `test_script` | TEXT | 断言脚本 | `pw.expect(pw.response.status).toBe(200);...` |
| `created_at` | DATETIME | 创建时间 | `2025-11-28 12:00:00` |

### 3.2 URL 标准化逻辑 (Normalization)

为了匹配 Excel 中的具体 URL 和数据库中的模板 URL，需要统一转换为“指纹”格式：

1.  **去除 Host**：移除 `http://localhost:8080` 或 `<<localHost>>` 前缀。
2.  **参数归一化**：
    *   **Excel 输入**：`/BLEDevice/4057f61643c94b6b81cfc360cfee427a/findBike` -> 识别 32位 UUID -> 替换为 `{id}`。
    *   **缓存模板**：`/BLEDevice/<<BLEDeviceId>>/findBike` -> 识别 `<<...>>` -> 替换为 `{id}`。
3.  **结果**：两者均为 `/BLEDevice/{id}/findBike`，匹配成功。

## 4. 接口定义

### 4.1 导入缓存接口

用于将已生成的 Hoppscotch JSON 结果文件导入数据库，建立缓存。

*   **URL**: `/api/cache/import`
*   **Method**: `POST`
*   **Content-Type**: `multipart/form-data`

**请求参数**：

| 参数名 | 类型 | 必选 | 说明 |
| :--- | :--- | :--- | :--- |
| `file` | File | 是 | Hoppscotch 导出的 JSON 文件 (.json) |

**响应示例**：

```json
{
    "status": "success",
    "message": "缓存导入完成",
    "data": {
        "total_imported": 15,
        "new_entries": 10,
        "updated_entries": 5
    }
}
```

### 4.2 (可选) 查询缓存统计

*   **URL**: `/api/cache/stats`
*   **Method**: `GET`

**响应示例**：

```json
{
    "total_templates": 150,
    "last_updated": "2025-11-28 13:00:00"
}
```

## 5. 开发计划

### 第一阶段：基础建设
1.  **数据库初始化**：创建 `CacheManager` 类，实现 SQLite 连接和建表。
2.  **导入功能实现**：
    *   解析 Hoppscotch JSON 结构。
    *   实现 `UrlNormalizer` 标准化逻辑。
    *   实现数据入库逻辑（`INSERT OR REPLACE`）。
3.  **API 接口开发**：在 `unified_server_simple.py` 中添加 `/api/cache/import` 路由。

### 第二阶段：匹配与集成
1.  **匹配器开发**：实现 `CacheManager.match(excel_url_list)` 方法。
2.  **工作流集成**：
    *   修改 `CompleteWorkflowTest`。
    *   在调用 AI 前先查询缓存。
    *   如果命中，构造 `Node A` 和 `Node B` 的模拟结果，直接跳过 AI 阶段。

## 6. 示例代码片段

### URL 标准化演示

```python
import re

def normalize_url(url: str) -> str:
    # 1. 移除 Host (http/https 或 变量前缀)
    # 移除 http://localhost:8080 等
    url = re.sub(r'^https?://[^/]+', '', url)
    # 移除 ((localHost)) 或 <<localHost>>
    url = re.sub(r'^(\(\(|<<)[^)>]+(\)\)|>>)', '', url)
    
    # 2. 统一变量占位符
    # 将 32位 UUID 替换为 {id}
    url = re.sub(r'/[0-9a-fA-F]{32}', '/{id}', url)
    # 将 ((...)) 或 <<...>> 变量替换为 {id}
    url = re.sub(r'/(\(\(|<<)[^)>]+(\)\)|>>)', '/{id}', url)
    
    return url
```
