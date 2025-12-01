# API 测试用例生成服务

基于 AI 的 API 测试用例自动生成系统，支持从 Excel 文件生成 Hoppscotch 格式的测试用例。

## 功能特性

- ✅ Excel 文件解析和处理
- ✅ AI 驱动的测试用例生成（支持 Ollama、智谱AI、OpenRouter）
- ✅ 数据库缓存机制（MySQL）
- ✅ WebSocket 实时进度推送
- ✅ 批量并行处理
- ✅ Hoppscotch 格式输出
- ✅ Docker 容器化部署

## 快速开始

### 使用 Docker（推荐）

#### Linux / macOS

```bash
# 1. 克隆项目
git clone <repository-url>
cd apiprocess

# 2. 运行部署脚本
chmod +x deploy.sh
./deploy.sh
```

#### Windows

```cmd
# 1. 克隆项目
git clone <repository-url>
cd apiprocess

# 2. 运行部署脚本
deploy.bat
```

### 手动部署

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置 config.json
cp config.json.example config.json
# 编辑 config.json 配置 AI 模型和数据库

# 3. 启动服务
python unified_server_simple.py
```

## 使用方法

1. 访问 http://localhost:5000
2. 上传 Excel 文件（支持 .xlsx 格式）
3. 等待处理完成
4. 下载生成的 Hoppscotch JSON 文件

## 配置说明

编辑 `config.json` 文件：

```json
{
  "ai_model": {
    "provider": "ollama",
    "ollama_base_url": "http://localhost:11434",
    "model_name": "gemma2:27b"
  },
  "mysql": {
    "host": "localhost",
    "port": 3306,
    "user": "api_user",
    "password": "your_password",
    "database": "api_cache"
  }
}
```

## 项目结构

```
apiprocess/
├── unified_server_simple.py    # 主服务器
├── complete_workflow_test.py   # 工作流处理器
├── cache_manager.py            # 缓存管理器
├── summary_processor.py        # 总结处理器
├── parallel_processor_a.py     # 并行处理器 A
├── parallel_processor_b.py     # 并行处理器 B
├── template_save_processor_v2.py # 模板保存处理器
├── modules/
│   └── excel_processor/        # Excel 处理模块
├── prompt/                     # AI 提示词模板
├── uploads/                    # 上传文件目录
├── results/                    # 结果文件目录
├── Dockerfile                  # Docker 镜像配置
├── docker-compose.yml          # Docker Compose 配置
└── requirements.txt            # Python 依赖

```

## API 端点

- `GET /` - Web 界面
- `POST /api/upload-excel` - 上传 Excel 文件
- `GET /api/download-result/<task_id>` - 下载结果
- `GET /api/health` - 健康检查
- `WebSocket /socket.io` - 实时进度推送

## 开发

### 本地开发

```bash
# 安装开发依赖
pip install -r requirements.txt

# 启动开发服务器
python unified_server_simple.py
```

### 运行测试

```bash
# 运行单元测试
python -m pytest tests/

# 测试特定模块
python test_cache_manager.py
```

## 部署

详细部署文档请查看 [DEPLOYMENT.md](DEPLOYMENT.md)

### Docker 部署

```bash
# 构建镜像
docker-compose build

# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f
```

## 故障排查

### 常见问题

1. **AI 模型连接失败**
   - 检查 Ollama 是否运行：`curl http://localhost:11434/api/tags`
   - 检查 config.json 中的 URL 配置

2. **数据库连接失败**
   - 确保 MySQL 服务运行
   - 检查数据库凭据
   - 运行 `reset_db_table.py` 初始化表结构

3. **Excel 解析失败**
   - 确保 Excel 文件格式正确
   - 检查工作表索引配置（默认第 5 个工作表）

## 性能优化

- 启用数据库缓存以加速重复请求
- 调整并发处理数量（默认 3）
- 使用 SSD 存储提高 I/O 性能

## 安全建议

- 修改默认数据库密码
- 在生产环境使用 HTTPS
- 限制文件上传大小
- 定期备份数据库

## 许可证

[MIT License](LICENSE)

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题，请联系技术支持。

---

**版本**: 1.0.0  
**最后更新**: 2025-12-01