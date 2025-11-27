# Quick VSCode Python Environment Configuration for D:\conda

Write-Host "Configuring VSCode Python environment..." -ForegroundColor Cyan

# Check if conda Python exists
$condaPython = "D:\conda\python.exe"
if (Test-Path $condaPython) {
    Write-Host "[OK] Found conda Python: $condaPython" -ForegroundColor Green
    
    # Show Python version
    $version = & $condaPython --version
    Write-Host "  Version: $version" -ForegroundColor Gray
} else {
    Write-Host "[ERROR] Conda Python not found: $condaPython" -ForegroundColor Red
    exit 1
}

# Create .vscode directory if it doesn't exist
$vscodeDir = "e:\apiprocess\.vscode"
if (-not (Test-Path $vscodeDir)) {
    New-Item -ItemType Directory -Path $vscodeDir -Force | Out-Null
    Write-Host "[OK] Created .vscode directory" -ForegroundColor Green
}

# Create settings.json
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
Write-Host "[OK] Created settings.json" -ForegroundColor Green

# Create launch.json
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
Write-Host "[OK] Created launch.json" -ForegroundColor Green

Write-Host ""
Write-Host "Configuration completed successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Press Ctrl+Shift+P in VSCode" -ForegroundColor Gray
Write-Host "2. Type 'Reload Window' and press Enter" -ForegroundColor Gray
Write-Host "3. Or simply close and reopen VSCode" -ForegroundColor Gray
Write-Host ""
Write-Host "To verify:" -ForegroundColor Yellow
Write-Host "- Open any .py file" -ForegroundColor Gray
Write-Host "- Check bottom right corner shows: D:\conda\python.exe" -ForegroundColor Gray
Write-Host ""
