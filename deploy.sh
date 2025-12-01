#!/bin/bash

# API 处理服务快速部署脚本

set -e

echo "========================================="
echo "API 处理服务 Docker 部署脚本"
echo "========================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查 Docker 是否安装
if ! command -v docker &> /dev/null; then
    echo -e "${RED}错误: Docker 未安装${NC}"
    echo "请先安装 Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

# 检查 Docker Compose 是否安装
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}错误: Docker Compose 未安装${NC}"
    echo "请先安装 Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi

echo -e "${GREEN}✓ Docker 和 Docker Compose 已安装${NC}"
echo ""

# 创建必要的目录
echo "创建必要的目录..."
mkdir -p uploads results logs
chmod 777 uploads results logs
echo -e "${GREEN}✓ 目录创建完成${NC}"
echo ""

# 检查配置文件
if [ ! -f "config.json" ]; then
    echo -e "${YELLOW}警告: config.json 不存在，创建默认配置...${NC}"
    cat > config.json <<EOF
{
  "ai_model": {
    "provider": "ollama",
    "ollama_base_url": "http://10.10.103.151:11434",
    "model_name": "gemma2:27b"
  },
  "mysql": {
    "host": "mysql",
    "port": 3306,
    "user": "api_user",
    "password": "!qaz!QAZ",
    "database": "api_cache"
  }
}
EOF
    echo -e "${YELLOW}请编辑 config.json 文件以配置您的环境${NC}"
fi

echo -e "${GREEN}✓ 配置文件检查完成${NC}"
echo ""

# 询问是否启动 MySQL
read -p "是否启动 MySQL 容器？(y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    USE_MYSQL=true
else
    USE_MYSQL=false
fi

# 构建镜像
echo "构建 Docker 镜像..."
docker-compose build
echo -e "${GREEN}✓ 镜像构建完成${NC}"
echo ""

# 启动服务
echo "启动服务..."
if [ "$USE_MYSQL" = true ]; then
    docker-compose up -d
else
    docker-compose up -d api-processor
fi
echo -e "${GREEN}✓ 服务启动完成${NC}"
echo ""

# 等待服务就绪
echo "等待服务就绪..."
sleep 5

# 检查服务状态
echo "检查服务状态..."
docker-compose ps
echo ""

# 测试健康检查
echo "测试服务健康状态..."
for i in {1..10}; do
    if curl -f http://localhost:5000/api/health &> /dev/null; then
        echo -e "${GREEN}✓ 服务运行正常${NC}"
        break
    else
        if [ $i -eq 10 ]; then
            echo -e "${RED}✗ 服务健康检查失败${NC}"
            echo "请查看日志: docker-compose logs api-processor"
            exit 1
        fi
        echo "等待服务启动... ($i/10)"
        sleep 3
    fi
done
echo ""

# 显示访问信息
echo "========================================="
echo -e "${GREEN}部署成功！${NC}"
echo "========================================="
echo ""
echo "访问信息:"
echo "  - Web 界面: http://localhost:5000"
echo "  - 健康检查: http://localhost:5000/api/health"
echo ""
echo "常用命令:"
echo "  - 查看日志: docker-compose logs -f api-processor"
echo "  - 停止服务: docker-compose stop"
echo "  - 重启服务: docker-compose restart"
echo "  - 删除服务: docker-compose down"
echo ""
echo "详细文档请查看: DEPLOYMENT.md"
echo "========================================="
