# 快速配置 VSCode Python 环境到 D:\conda

Write-Host "正在配置 VSCode Python 环境..." -ForegroundColor Cyan

# 检查 conda Python 是否存在
$condaPython = "D:\conda\python.exe"
if (Test-Path $condaPython) {
    Write-Host "✓ 找到 conda Python: $condaPython" -ForegroundColor Green
    
    # 显示 Python 版本
    $version = & $condaPython --version
    Write-Host "  版本: $version" -ForegroundColor Gray
} else {
    Write-Host "✗ 未找到 conda Python: $condaPython" -ForegroundColor Red
    exit 1
}

# 创建 .vscode 目录（如果不存在）
$vscodeDir = "e:\apiprocess\.vscode"
if (-not (Test-Path $vscodeDir)) {
    New-Item -ItemType Directory -Path $vscodeDir -Force | Out-Null
    Write-Host "✓ 创建 .vscode 目录" -ForegroundColor Green
}

# 创建 settings.json
$settingsPath = Join-Path $vscodeDir "settings.json"
$settingsContent = @"
{
    "python.defaultInterpreterPath": "D:\\conda\\python.exe",
    "python.terminal.activateEnvironment": true,
    "python.analysis.extraPaths": [
        "`${workspaceFolder}"
    ]
}
"@

$settingsContent | Out-File -FilePath $settingsPath -Encoding utf8 -Force
Write-Host "✓ 创建 settings.json" -ForegroundColor Green

# 创建 launch.json
$launchPath = Join-Path $vscodeDir "launch.json"
$launchContent = @"
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: Current File",
            "type": "debugpy",
            "request": "launch",
            "program": "`${file}",
            "console": "integratedTerminal",
            "python": "D:\\conda\\python.exe",
            "justMyCode": true
        },
        {
            "name": "Python: Parallel Processor A",
            "type": "debugpy",
            "request": "launch",
            "program": "`${workspaceFolder}/parallel_processor_a.py",
            "console": "integratedTerminal",
            "python": "D:\\conda\\python.exe",
            "justMyCode": true
        },
        {
            "name": "Python: Fixed Parallel Processor A",
            "type": "debugpy",
            "request": "launch",
            "program": "`${workspaceFolder}/fixed_parallel_processor_a.py",
            "console": "integratedTerminal",
            "python": "D:\\conda\\python.exe",
            "justMyCode": true
        },
        {
            "name": "Python: Server",
            "type": "debugpy",
            "request": "launch",
            "program": "`${workspaceFolder}/unified_server_simple.py",
            "console": "integratedTerminal",
            "python": "D:\\conda\\python.exe",
            "justMyCode": false,
            "env": {
                "FLASK_ENV": "development"
            }
        }
    ]
}
"@

$launchContent | Out-File -FilePath $launchPath -Encoding utf8 -Force
Write-Host "✓ 创建 launch.json" -ForegroundColor Green

Write-Host ""
Write-Host "配置完成！" -ForegroundColor Green
Write-Host ""
Write-Host "下一步操作：" -ForegroundColor Yellow
Write-Host "1. 在 VSCode 中按 Ctrl+Shift+P" -ForegroundColor Gray
Write-Host "2. 输入 'Reload Window' 并回车" -ForegroundColor Gray
Write-Host "3. 或者直接关闭并重新打开 VSCode" -ForegroundColor Gray
Write-Host ""
Write-Host "验证配置：" -ForegroundColor Yellow
Write-Host "- 打开任意 .py 文件" -ForegroundColor Gray
Write-Host "- 查看右下角应显示: D:\conda\python.exe" -ForegroundColor Gray
Write-Host ""
