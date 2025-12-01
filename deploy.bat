@echo off
REM API 处理服务快速部署脚本 (Windows)

echo =========================================
echo API 处理服务 Docker 部署脚本
echo =========================================
echo.

REM 检查 Docker 是否安装
docker --version >nul 2>&1
if errorlevel 1 (
    echo 错误: Docker 未安装
    echo 请先安装 Docker Desktop: https://docs.docker.com/desktop/install/windows-install/
    pause
    exit /b 1
)

REM 检查 Docker Compose 是否安装
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo 错误: Docker Compose 未安装
    pause
    exit /b 1
)

echo [OK] Docker 和 Docker Compose 已安装
echo.

REM 创建必要的目录
echo 创建必要的目录...
if not exist "uploads" mkdir uploads
if not exist "results" mkdir results
if not exist "logs" mkdir logs
echo [OK] 目录创建完成
echo.

REM 检查配置文件
if not exist "config.json" (
    echo 警告: config.json 不存在，创建默认配置...
    (
        echo {
        echo   "ai_model": {
        echo     "provider": "ollama",
        echo     "ollama_base_url": "http://host.docker.internal:11434",
        echo     "model_name": "gemma2:27b"
        echo   },
        echo   "mysql": {
        echo     "host": "mysql",
        echo     "port": 3306,
        echo     "user": "api_user",
        echo     "password": "change_me_in_production",
        echo     "database": "api_cache"
        echo   }
        echo }
    ) > config.json
    echo 请编辑 config.json 文件以配置您的环境
)

echo [OK] 配置文件检查完成
echo.

REM 询问是否启动 MySQL
set /p USE_MYSQL="是否启动 MySQL 容器？(y/n): "
echo.

REM 构建镜像
echo 构建 Docker 镜像...
docker-compose build
if errorlevel 1 (
    echo 错误: 镜像构建失败
    pause
    exit /b 1
)
echo [OK] 镜像构建完成
echo.

REM 启动服务
echo 启动服务...
if /i "%USE_MYSQL%"=="y" (
    docker-compose up -d
) else (
    docker-compose up -d api-processor
)
if errorlevel 1 (
    echo 错误: 服务启动失败
    pause
    exit /b 1
)
echo [OK] 服务启动完成
echo.

REM 等待服务就绪
echo 等待服务就绪...
timeout /t 5 /nobreak >nul

REM 检查服务状态
echo 检查服务状态...
docker-compose ps
echo.

REM 测试健康检查
echo 测试服务健康状态...
set RETRY=0
:HEALTH_CHECK
set /a RETRY+=1
curl -f http://localhost:5000/api/health >nul 2>&1
if errorlevel 1 (
    if %RETRY% LSS 10 (
        echo 等待服务启动... (%RETRY%/10)
        timeout /t 3 /nobreak >nul
        goto HEALTH_CHECK
    ) else (
        echo [ERROR] 服务健康检查失败
        echo 请查看日志: docker-compose logs api-processor
        pause
        exit /b 1
    )
)
echo [OK] 服务运行正常
echo.

REM 显示访问信息
echo =========================================
echo 部署成功！
echo =========================================
echo.
echo 访问信息:
echo   - Web 界面: http://localhost:5000
echo   - 健康检查: http://localhost:5000/api/health
echo.
echo 常用命令:
echo   - 查看日志: docker-compose logs -f api-processor
echo   - 停止服务: docker-compose stop
echo   - 重启服务: docker-compose restart
echo   - 删除服务: docker-compose down
echo.
echo 详细文档请查看: DEPLOYMENT.md
echo =========================================
echo.
pause
