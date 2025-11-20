# Flask + WebSocket API 服务说明

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install -r requirements_websocket.txt
```

### 2. 启动服务 (推荐使用WebSocket版本)
```bash
# 启动WebSocket增强版服务
python flask_websocket_fixed.py

# 或启动基础HTTP服务
python flask_app.py
```

服务将在 `http://localhost:5000` 启动
WebSocket地址: `ws://localhost:5000`

### 3. 测试API
```bash
# WebSocket完整测试
python test_websocket_complete.py

# 基础HTTP API测试
python test_flask_api.py
```

### 4. 完整文档
📋 **WebSocket API完整文档**: [WebSocket_API_Documentation.md](./WebSocket_API_Documentation.md)

## 📋 API接口文档

### 核心接口

#### 1. 文件上传
```bash
POST /api/upload-excel
Content-Type: multipart/form-data

参数:
- file: Excel文件 (.xlsx, .xls)
- output_name: 输出文件名 (可选，默认: result.json)
- parallel: 是否并行执行 (可选，默认: true)
```

#### 2. 状态查询
```bash
GET /api/task-status/{task_id}
```

#### 3. 结果下载
```bash
GET /api/download-result/{task_id}
```

#### 4. 系统状态
```bash
GET /api/system-status
```

## 🔄 工作流程

1. **上传Excel** → 获得task_id
2. **查询状态** → 监控处理进度
3. **下载结果** → 获取result.json

## 📁 目录结构

```
apiprocess/
├── flask_app.py              # Flask应用主文件
├── test_flask_api.py         # API测试客户端
├── requirements_flask.txt     # Flask依赖
├── uploads/                  # 上传文件目录
├── results/                  # 结果文件目录
└── api.xlsx                  # 测试用Excel文件
```

## ⚡ 功能特性

- ✅ **异步处理**: 文件上传后异步执行工作流
- ✅ **进度监控**: 实时查询处理状态和进度
- ✅ **并行执行**: 节点A和节点B并行处理
- ✅ **任务管理**: 支持多任务并发
- ✅ **错误处理**: 完整的错误信息返回
- ✅ **文件清理**: 自动清理过期任务和文件
- ✅ **跨域支持**: 支持前端跨域请求

## 🔧 配置说明

### 应用配置
- `MAX_CONTENT_LENGTH`: 最大文件大小 (50MB)
- `UPLOAD_FOLDER`: 上传目录 (uploads/)
- `RESULTS_FOLDER`: 结果目录 (results/)
- `ALLOWED_EXTENSIONS`: 支持的文件格式 (.xlsx, .xls)

### 系统要求
- Python 3.8+
- 内存: 建议2GB+
- 磁盘空间: 建议1GB+

## 🧪 测试用例

### 基本功能测试
```python
from test_flask_api import FlaskAPITester

tester = FlaskAPITester("http://localhost:5000")

# 上传文件
task_id = tester.upload_excel("api.xlsx")

# 监控进度
tester.monitor_task(task_id)

# 下载结果
tester.download_result(task_id, "my_result.json")
```

### 批量测试
```python
# 测试多个文件
files = ["test1.xlsx", "test2.xlsx", "test3.xlsx"]
for file in files:
    task_id = tester.upload_excel(file)
    tester.monitor_task(task_id, timeout=300)  # 5分钟超时
```

## 📊 监控指标

### 任务状态
- `pending`: 等待处理
- `processing`: 正在处理
- `completed`: 处理完成
- `failed`: 处理失败

### 进度信息
- 当前步骤: Excel数据处理 → 加载结果 → 并行处理 → 保存文件
- 处理进度: 百分比和用例数量
- 统计信息: 各节点成功数量

### 系统资源
- 活跃任务数
- 队列长度
- 磁盘空间

## 🛡️ 安全考虑

- 文件大小限制: 50MB
- 文件格式验证: 仅支持Excel格式
- 文件名安全: 防止路径遍历
- 任务隔离: 每个任务独立处理

## 🚀 生产部署建议

### 1. 使用Gunicorn
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 flask_app:app
```

### 2. 配置Nginx
```nginx
location / {
    proxy_pass http://127.0.0.1:5000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    client_max_body_size 50M;
}
```

### 3. 使用Celery + Redis
```python
# 异步任务处理
from celery import Celery

celery = Celery('flask_app', broker='redis://localhost:6379/0')
```

## 📝 日志记录

- 应用日志: 控制台输出
- 任务日志: 存储在任务数据中
- 错误日志: 详细的错误信息

## 🔍 故障排除

### 常见问题

1. **文件上传失败**
   - 检查文件格式和大小
   - 确认uploads目录权限

2. **任务处理失败**
   - 检查Excel文件格式
   - 查看任务日志信息

3. **内存不足**
   - 调整批量处理大小
   - 增加系统内存

4. **并发限制**
   - 调整worker数量
   - 使用任务队列

### 调试模式
```bash
export FLASK_ENV=development
python flask_app.py
```

## 📞 技术支持

如有问题，请检查:
1. Flask服务是否正常运行
2. 依赖是否正确安装
3. 文件路径是否正确
4. 系统资源是否充足