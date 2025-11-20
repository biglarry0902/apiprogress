#!/bin/bash

# 使用conda Python 3.8环境启动统一服务器

# 设置Python路径
PYTHON_PATH="/mnt/d/conda/envs/py38/python.exe"
PIP_PATH="/mnt/d/conda/envs/py38/Scripts/pip.exe"

echo "🐍 使用Python 3.8 conda环境"
echo "Python路径: $PYTHON_PATH"
echo "Pip路径: $PIP_PATH"

# 检查Python版本
echo "📋 Python版本信息:"
$PYTHON_PATH --version

# 检查已安装的包
echo "📦 检查已安装的包..."
REQUIRED_PACKAGES=("flask" "flask_cors" "flask_socketio" "jinja2" "pandas" "openpyxl")

MISSING_PACKAGES=()
for package in "${REQUIRED_PACKAGES[@]}"; do
    if $PYTHON_PATH -c "import $package" 2>/dev/null; then
        echo "✅ $package 已安装"
    else
        echo "❌ $package 未安装"
        MISSING_PACKAGES+=("$package")
    fi
done

# 安装缺失的包
if [ ${#MISSING_PACKAGES[@]} -gt 0 ]; then
    echo ""
    echo "📦 安装缺失的包..."
    for package in "${MISSING_PACKAGES[@]}"; do
        echo "   安装 $package..."
        $PIP_PATH install "$package"
    done
fi

# 可选：安装websocket客户端
if $PYTHON_PATH -c "import websocket" 2>/dev/null; then
    echo "✅ websocket-client 已安装"
else
    echo "📦 安装 websocket-client (可选)..."
    $PIP_PATH install websocket-client
fi

echo ""
echo "🚀 启动统一服务器..."
echo "=================================="

# 启动服务器
$PYTHON_PATH unified_server.py