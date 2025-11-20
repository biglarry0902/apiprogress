# Python环境检查指南

## 🔍 检查Python环境位置

### 方法1：使用检查脚本
在E:\apiprocess目录下运行：
```cmd
python where_is_python.py
```

### 方法2：直接在命令行查看

#### Windows 命令提示符 (CMD)
```cmd
# 查看Python版本
python --version
# 或者
python -V

# 查看Python位置
where python

# 查看pip位置
where pip
```

#### Windows PowerShell
```powershell
# 查看Python版本
python --version

# 查看Python位置
(Get-Command python).Source

# 查看pip位置
(Get-Command pip).Source
```

### 方法3：在Python交互环境查看
```cmd
python
```
然后输入：
```python
import sys
print(sys.executable)
print(sys.version)
exit()
```

## 📁 常见的Python安装位置

### Windows系统默认位置：
- **Python 3.9+**: `C:\Users\[用户名]\AppData\Local\Programs\Python\Python[版本]\python.exe`
- **旧版本**: `C:\Python[版本]\python.exe`
- **虚拟环境**: `项目目录\venv\Scripts\python.exe`
- **Anaconda**: `C:\Users\[用户名]\anaconda3\python.exe`

### Scripts目录（pip等工具）：
- 通常在Python安装目录下的 `Scripts` 文件夹
- 例如：`C:\Python39\Scripts\pip.exe`

## 🚀 使用正确的Python环境

### 如果使用虚拟环境：
```cmd
# 激活虚拟环境
cd E:\apiprocess
venv\Scripts\activate

# 安装依赖
pip install mem0ai chromadb openai sentence-transformers
```

### 如果使用系统Python：
```cmd
# 直接使用pip
pip install mem0ai chromadb openai sentence-transformers

# 或者指定Python路径
python -m pip install mem0ai chromadb openai sentence-transformers
```

### 如果使用Anaconda：
```cmd
# 激活conda环境
conda activate [环境名]

# 安装依赖
pip install mem0ai chromadb openai sentence-transformers
```

## 💡 快速测试

运行以下命令测试您的Python环境：
```cmd
cd E:\apiprocess
python where_is_python.py
```

这将显示：
- Python可执行文件的确切路径
- 包安装位置
- 推荐的安装命令

---

**注意**: 如果您有多个Python版本，建议使用虚拟环境来避免依赖冲突。