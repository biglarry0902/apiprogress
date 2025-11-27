# VSCode Python 环境配置指南

## 配置 D:\conda 下的 Python 环境

由于 `.vscode` 目录被 gitignore 阻止，请按照以下步骤手动配置：

### 方法 1：通过 VSCode 界面配置（推荐）

1. **选择 Python 解释器**：
   - 按 `Ctrl + Shift + P` 打开命令面板
   - 输入 `Python: Select Interpreter`
   - 选择或输入：`D:\conda\python.exe`

2. **验证配置**：
   - 打开任意 `.py` 文件
   - 查看 VSCode 右下角的 Python 版本信息
   - 应该显示 `D:\conda\python.exe`

### 方法 2：手动编辑配置文件

#### 1. 创建/编辑 `.vscode/settings.json`

在项目根目录 `e:\apiprocess\.vscode\settings.json` 中添加：

```json
{
    "python.defaultInterpreterPath": "D:\\conda\\python.exe",
    "python.terminal.activateEnvironment": true,
    "python.analysis.extraPaths": [
        "${workspaceFolder}"
    ]
}
```

#### 2. 创建/编辑 `.vscode/launch.json`

在项目根目录 `e:\apiprocess\.vscode\launch.json` 中添加：

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: Current File",
            "type": "debugpy",
            "request": "launch",
            "program": "${file}",
            "console": "integratedTerminal",
            "python": "D:\\conda\\python.exe",
            "justMyCode": true
        },
        {
            "name": "Python: Parallel Processor A",
            "type": "debugpy",
            "request": "launch",
            "program": "${workspaceFolder}/parallel_processor_a.py",
            "console": "integratedTerminal",
            "python": "D:\\conda\\python.exe",
            "justMyCode": true
        },
        {
            "name": "Python: Server",
            "type": "debugpy",
            "request": "launch",
            "program": "${workspaceFolder}/unified_server_simple.py",
            "console": "integratedTerminal",
            "python": "D:\\conda\\python.exe",
            "justMyCode": false
        }
    ]
}
```

### 方法 3：使用命令行验证

运行以下命令验证 conda 环境：

```powershell
# 检查 Python 版本
D:\conda\python.exe --version

# 检查已安装的包
D:\conda\python.exe -m pip list

# 如果需要安装项目依赖
D:\conda\python.exe -m pip install -r requirements.txt
```

### 常见问题

1. **如果 conda 环境中缺少依赖包**：
   ```powershell
   D:\conda\python.exe -m pip install requests flask flask-socketio flask-cors openpyxl pymysql
   ```

2. **如果需要使用特定的 conda 环境**：
   - 如果 `D:\conda` 下有多个环境，使用：
   ```
   D:\conda\envs\your_env_name\python.exe
   ```

3. **验证当前使用的 Python**：
   - 在 VSCode 终端中运行：
   ```powershell
   python --version
   Get-Command python
   ```

### 当前环境信息

- **目标 Python 路径**：`D:\conda\python.exe`
- **项目路径**：`e:\apiprocess`
- **当前虚拟环境**：`e:\apiprocess\venv`（将被替换）

### 下一步

配置完成后：
1. 重启 VSCode 或重新加载窗口（`Ctrl + Shift + P` → `Reload Window`）
2. 打开 `parallel_processor_a.py`
3. 按 `F5` 开始调试
4. 检查右下角是否显示 `D:\conda\python.exe`
