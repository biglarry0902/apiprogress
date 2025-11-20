#!/bin/bash
# 记忆节点快速安装脚本

echo "🚀 记忆节点快速安装"
echo "================================"

# 检查Python版本
echo "🐍 检查Python版本..."
python_version=$(python --version 2>&1)
echo "版本: $python_version"

# 升级pip
echo "📦 升级pip..."
python -m pip install --upgrade pip

# 安装核心依赖
echo "📥 安装核心依赖..."
echo "1. 安装mem0框架..."
pip install mem0ai

echo "2. 安装ChromaDB..."
pip install chromadb

echo "3. 安装OpenAI..."
pip install openai

echo "4. 安装sentence-transformers..."
pip install sentence-transformers

echo "5. 安装其他依赖..."
pip install numpy pandas python-dotenv tqdm colorlog pydantic

# 验证安装
echo "🔍 验证安装..."
python -c "
try:
    import mem0
    print('✅ mem0: 安装成功')
except ImportError:
    print('❌ mem0: 安装失败')

try:
    import chromadb
    print('✅ chromadb: 安装成功')
except ImportError:
    print('❌ chromadb: 安装失败')

try:
    import openai
    print('✅ openai: 安装成功')
except ImportError:
    print('❌ openai: 安装失败')

try:
    import sentence_transformers
    print('✅ sentence_transformers: 安装成功')
except ImportError:
    print('❌ sentence_transformers: 安装失败')
"

echo "✅ 安装完成!"
echo "💡 请设置环境变量 OPENAI_API_KEY"
echo "🧪 运行测试: python memory_node_design.py"