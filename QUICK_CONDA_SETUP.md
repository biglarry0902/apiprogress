# 🐍 Conda环境快速设置

## 🚀 一键设置（推荐）

### 步骤1：创建环境
```bash
cd E:\apiprocess
conda env create -f conda_environment.yml
```

### 步骤2：激活环境
```bash
conda activate api-memory-env
```

### 步骤3：验证安装
```bash
python test_memory_installation.py
```

## 📋 如果上面失败，尝试手动设置

### 创建环境
```bash
conda create -n api-memory-env python=3.9
```

### 激活环境
```bash
conda activate api-memory-env
```

### 安装依赖
```bash
# 安装基础包
conda install numpy pandas matplotlib seaborn

# 安装AI和向量数据库包
pip install mem0ai chromadb openai sentence-transformers python-dotenv tqdm colorlog pydantic faiss-cpu
```

## 🔧 验证环境

激活环境后运行：
```bash
python -c "import mem0, chromadb, openai; print('✅ Conda环境设置成功!')"
```

## 📝 配置API密钥

创建 `.env` 文件：
```env
OPENAI_API_KEY=your_api_key_here
```

## ✅ 完成后

运行记忆节点测试：
```bash
python memory_node_design.py
```

---

**💡 提示**: 每次使用时记得先激活环境 `conda activate api-memory-env`