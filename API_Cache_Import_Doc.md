# API 缓存导入接口文档

## 1. 接口概述

该接口用于将 Hoppscotch 导出的 JSON 集合文件导入到系统的 API 缓存数据库中。导入后，系统在生成测试用例时会优先匹配缓存中的模板，从而减少 AI 调用并提高一致性。

## 2. 接口定义

*   **URL**: `/api/cache/import`
*   **Method**: `POST`
*   **Content-Type**: `multipart/form-data`

## 3. 请求参数

| 参数名 | 类型 | 必选 | 说明 |
| :--- | :--- | :--- | :--- |
| `file` | File | 是 | Hoppscotch 导出的 JSON 集合文件 (.json) |

## 4. 请求示例

### 使用 curl

```bash
curl -X POST -F "file=@/path/to/hoppscotch_collection.json" http://localhost:5000/api/cache/import
```

### 使用 JavaScript (Fetch API)

```javascript
const formData = new FormData();
const fileInput = document.querySelector('input[type="file"]');
formData.append('file', fileInput.files[0]);

fetch('http://localhost:5000/api/cache/import', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => console.log(data))
.catch(error => console.error('Error:', error));
```

## 5. 响应说明

### 5.1 成功响应

HTTP 状态码: `200 OK`

```json
{
    "success": true,
    "message": "缓存导入完成",
    "data": {
        "total": 15,       // JSON 文件中包含的总请求数
        "imported": 12,    // 成功导入/更新的数量
        "skipped": 2,      // 跳过的无效请求数量
        "errors": 1        // 导入失败的数量
    }
}
```

### 5.2 失败响应

**情况 1：未上传文件**

HTTP 状态码: `400 Bad Request`

```json
{
    "success": false,
    "message": "没有找到文件"
}
```

**情况 2：文件格式错误**

HTTP 状态码: `400 Bad Request`

```json
{
    "success": false,
    "message": "只支持 JSON 文件"
}
```

**情况 3：缓存功能未启用**

HTTP 状态码: `503 Service Unavailable`

```json
{
    "success": false,
    "message": "缓存功能未启用"
}
```

**情况 4：服务器内部错误**

HTTP 状态码: `500 Internal Server Error`

```json
{
    "success": false,
    "message": "导入失败: [具体错误信息]"
}
```
