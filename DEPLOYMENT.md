# API 处理服务 Docker 部署文档

## 目录
- [系统要求](#系统要求)
- [快速开始](#快速开始)
- [详细部署步骤](#详细部署步骤)
- [配置说明](#配置说明)
- [常用命令](#常用命令)
- [故障排查](#故障排查)
- [性能优化](#性能优化)

---

## 系统要求

### 硬件要求
- **CPU**: 2 核心或以上
- **内存**: 4GB RAM 或以上（推荐 8GB）
- **磁盘**: 20GB 可用空间

### 软件要求
- **Docker**: 20.10.0 或以上
- **Docker Compose**: 1.29.0 或以上
- **操作系统**: Linux / macOS / Windows (with WSL2)

---

## 快速开始

### 1. 克隆或上传项目代码

```bash
# 如果使用 Git
git clone <repository-url>
cd apiprocess

# 或者直接上传项目文件夹到服务器
```

### 2. 配置环境

编辑 `config.json` 文件，配置 AI 模型和数据库连接：

```json
{
  "ai_model": {
    "provider": "ollama",
    "ollama_base_url": "http://host.docker.internal:11434",
    "model_name": "gemma2:27b"
  },
  "mysql": {
    "host": "mysql",
    "port": 3306,
    "user": "api_user",
    "password": "your_password",
    "database": "api_cache"
  }
}
```

**注意**: 
- 如果 Ollama 运行在宿主机上，使用 `host.docker.internal`
- 如果 MySQL 使用 Docker Compose 中的服务，host 设置为 `mysql`

### 3. 启动服务

```bash
# 使用 Docker Compose 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f api-processor
```

### 4. 访问服务

- **Web 界面**: http://localhost:5000
- **健康检查**: http://localhost:5000/api/health

---

## 详细部署步骤

### 方式一：使用 Docker Compose（推荐）

#### 1. 准备配置文件

确保以下文件存在并正确配置：
- `config.json` - 应用配置
- `docker-compose.yml` - Docker 编排配置
- `Dockerfile` - 镜像构建文件

#### 2. 修改 docker-compose.yml

根据实际需求修改 `docker-compose.yml`：

```yaml
services:
  api-processor:
    ports:
      - "5000:5000"  # 修改端口映射
    environment:
      - FLASK_ENV=production
    volumes:
      - ./uploads:/app/uploads
      - ./results:/app/results
      - ./config.json:/app/config.json
```

#### 3. 构建并启动

```bash
# 构建镜像
docker-compose build

# 启动服务
docker-compose up -d

# 查看状态
docker-compose ps
```

### 方式二：仅使用 Docker

#### 1. 构建镜像

```bash
docker build -t api-processor:latest .
```

#### 2. 运行容器

```bash
docker run -d \
  --name api-processor \
  -p 5000:5000 \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/results:/app/results \
  -v $(pwd)/config.json:/app/config.json \
  --restart unless-stopped \
  api-processor:latest
```

---

## 配置说明

### config.json 配置项

```json
{
  "ai_model": {
    "provider": "ollama",           // AI 提供商: ollama, zhipuai, openrouter
    "ollama_base_url": "http://host.docker.internal:11434",
    "model_name": "gemma2:27b",
    "zhipuai_api_key": "",          // 智谱 AI API Key（如使用）
    "openrouter_api_key": ""        // OpenRouter API Key（如使用）
  },
  "mysql": {
    "host": "mysql",                // MySQL 主机
    "port": 3306,
    "user": "api_user",
    "password": "your_password",
    "database": "api_cache"
  },
  "excel_processor": {
    "sheet_index": 4                // Excel 工作表索引（从 0 开始）
  }
}
```

### 环境变量

可以通过环境变量覆盖配置：

```bash
docker run -d \
  -e FLASK_ENV=production \
  -e MYSQL_HOST=mysql \
  -e MYSQL_PORT=3306 \
  api-processor:latest
```

---

## 常用命令

### 服务管理

```bash
# 启动服务
docker-compose up -d

# 停止服务
docker-compose stop

# 重启服务
docker-compose restart

# 停止并删除容器
docker-compose down

# 停止并删除容器、网络、卷
docker-compose down -v
```

### 日志查看

```bash
# 查看所有服务日志
docker-compose logs

# 查看特定服务日志
docker-compose logs api-processor

# 实时跟踪日志
docker-compose logs -f api-processor

# 查看最近 100 行日志
docker-compose logs --tail=100 api-processor
```

### 容器管理

```bash
# 进入容器
docker exec -it api-processor bash

# 查看容器状态
docker-compose ps

# 查看容器资源使用
docker stats api-processor
```

### 数据库管理

```bash
# 连接到 MySQL 容器
docker exec -it api-mysql mysql -u api_user -p

# 备份数据库
docker exec api-mysql mysqldump -u api_user -p api_cache > backup.sql

# 恢复数据库
docker exec -i api-mysql mysql -u api_user -p api_cache < backup.sql
```

---

## 故障排查

### 1. 容器无法启动

**检查日志**:
```bash
docker-compose logs api-processor
```

**常见问题**:
- 端口被占用：修改 `docker-compose.yml` 中的端口映射
- 配置文件错误：检查 `config.json` 格式
- 依赖服务未启动：确保 MySQL 等服务正常运行

### 2. 无法连接到 AI 模型

**检查配置**:
```bash
# 进入容器测试连接
docker exec -it api-processor bash
curl http://host.docker.internal:11434/api/tags
```

**解决方案**:
- 确保 Ollama 在宿主机上运行
- 检查防火墙设置
- 使用正确的 URL（`host.docker.internal` 或实际 IP）

### 3. 数据库连接失败

**检查 MySQL 状态**:
```bash
docker-compose ps mysql
docker-compose logs mysql
```

**测试连接**:
```bash
docker exec -it api-processor bash
ping mysql
telnet mysql 3306
```

### 4. 文件上传失败

**检查权限**:
```bash
# 确保 uploads 目录有写权限
chmod 777 uploads
```

**检查磁盘空间**:
```bash
df -h
```

---

## 性能优化

### 1. 资源限制

在 `docker-compose.yml` 中添加资源限制：

```yaml
services:
  api-processor:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G
```

### 2. 日志管理

配置日志轮转：

```yaml
services:
  api-processor:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

### 3. 网络优化

使用 host 网络模式（仅 Linux）：

```yaml
services:
  api-processor:
    network_mode: "host"
```

### 4. 缓存优化

- 启用 MySQL 缓存功能
- 定期清理旧的上传文件和结果文件

---

## 生产环境建议

### 1. 使用反向代理

使用 Nginx 作为反向代理：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

### 2. 启用 HTTPS

使用 Let's Encrypt 获取免费 SSL 证书：

```bash
certbot --nginx -d your-domain.com
```

### 3. 定期备份

设置定时任务备份数据：

```bash
# 添加到 crontab
0 2 * * * docker exec api-mysql mysqldump -u api_user -p api_cache > /backup/api_cache_$(date +\%Y\%m\%d).sql
```

### 4. 监控

使用 Prometheus + Grafana 监控服务：

```yaml
services:
  prometheus:
    image: prom/prometheus
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
    ports:
      - "9090:9090"
```

---

## 更新部署

### 更新应用代码

```bash
# 1. 停止服务
docker-compose stop api-processor

# 2. 拉取最新代码
git pull

# 3. 重新构建镜像
docker-compose build api-processor

# 4. 启动服务
docker-compose up -d api-processor
```

### 滚动更新（零停机）

```bash
# 使用 Docker Swarm 或 Kubernetes 实现零停机更新
docker service update --image api-processor:new api-processor
```

---

## 安全建议

1. **不要在镜像中硬编码敏感信息**
   - 使用环境变量或 Docker Secrets

2. **定期更新基础镜像**
   ```bash
   docker pull python:3.9-slim
   docker-compose build --no-cache
   ```

3. **限制容器权限**
   ```yaml
   services:
     api-processor:
       user: "1000:1000"
       read_only: true
   ```

4. **使用私有镜像仓库**
   ```bash
   docker tag api-processor:latest registry.example.com/api-processor:latest
   docker push registry.example.com/api-processor:latest
   ```

---

## 联系支持

如有问题，请联系技术支持或查看项目文档。

**版本**: 1.0.0  
**最后更新**: 2025-12-01
