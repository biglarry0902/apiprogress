# 记忆节点依赖安装指南

## 🚀 快速安装

### Windows 用户（推荐）

1. **打开命令提示符（管理员权限）**

2. **进入项目目录**
   ```cmd
   cd E:\apiprocess
   ```

3. **运行安装脚本**
   ```cmd
   install_memory.bat
   ```

4. **验证安装**
   ```cmd
   python test_memory_installation.py
   ```

### 手动安装

如果批处理文件无法运行，请手动执行以下命令：

```cmd
# 进入项目目录
cd E:\apiprocess

# 升级pip
python -m pip install --upgrade pip

# 安装核心依赖
pip install mem0ai chromadb openai sentence-transformers
pip install numpy pandas python-dotenv tqdm colorlog pydantic

# 安装可选依赖
pip install faiss-cpu matplotlib seaborn pytest black
```

## 📋 依赖包清单

### 核心依赖（必须安装）
- `mem0ai` - 智能记忆框架
- `chromadb` - 本地向量数据库
- `openai` - OpenAI API客户端
- `sentence-transformers` - 句子嵌入模型
- `numpy` - 数值计算
- `pandas` - 数据处理
- `pydantic` - 数据验证
- `python-dotenv` - 环境变量管理

### 可选依赖
- `faiss-cpu` - 高性能向量检索
- `matplotlib` - 数据可视化
- `seaborn` - 统计图表
- `pytest` - 测试框架
- `black` - 代码格式化

## 🔧 环境配置

### 1. 创建 `.env` 文件
在 `E:\apiprocess` 目录下创建 `.env` 文件：

```env
# OpenAI API配置
OPENAI_API_KEY=your_openai_api_key_here

# 记忆节点配置
MEMORY_STORAGE_PATH=./memory_storage
SIMILARITY_THRESHOLD=0.85
ENABLE_CACHE=true

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=./memory_node.log
```

### 2. 获取OpenAI API密钥
1. 访问 [OpenAI官网](https://platform.openai.com/)
2. 注册账号并获取API密钥
3. 将密钥填入 `.env` 文件的 `OPENAI_API_KEY` 处

## ✅ 验证安装

### 1. 运行测试脚本
```cmd
python test_memory_installation.py
```

### 2. 测试基本功能
```cmd
python memory_node_design.py
```

### 3. 查看集成示例
```cmd
python memory_node_integration.py
```

## 🔧 常见问题解决

### 问题1: Python版本过低
**解决方案**: 升级到Python 3.8或更高版本

### 问题2: pip版本过旧
**解决方案**:
```cmd
python -m pip install --upgrade pip
```

### 问题3: 网络连接问题
**解决方案**: 使用国内镜像源
```cmd
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple mem0ai
```

### 问题4: 权限不足
**解决方案**: 以管理员身份运行命令提示符

### 问题5: 依赖冲突
**解决方案**: 使用虚拟环境
```cmd
python -m venv memory_env
memory_env\Scripts\activate
pip install -r requirements_memory.txt
```

## 📞 技术支持

如果安装过程中遇到问题，请：

1. 检查Python版本：`python --version`
2. 检查pip版本：`pip --version`
3. 查看详细错误信息
4. 确认网络连接正常

## 🎯 安装完成后

安装成功后，您可以：

1. **测试记忆节点功能**
2. **配置API密钥**
3. **开始使用工作流模块**
4. **查看示例和文档**

---

**注意**: 首次运行可能需要下载模型文件，请确保网络连接稳定。