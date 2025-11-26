import os
import shutil
import glob
from datetime import datetime

def cleanup_project():
    # 1. 创建备份目录
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = os.path.join("archive", f"cleanup_{timestamp}")
    
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)
        print(f"✅ 创建备份目录: {backup_dir}")

    # 2. 定义保留名单 (白名单)
    # 这些文件绝对不能移动或删除
    KEEP_FILES = {
        # 核心代码
        "unified_server_simple.py",
        "complete_workflow_test.py",  # 注意：这是核心工作流，虽然名字带test
        "fixed_parallel_processor_a.py",
        "parallel_processor_b.py",
        "summary_processor.py",
        "template_save_processor_v2.py",
        "ai_logger.py",
        "typing_compat.py",
        
        # 配置和数据
        "config.json",
        "prompt_templates.json",
        "api.xlsx",
        
        # 依赖
        "requirements.txt",
        "requirements_flask.txt",
        "requirements_websocket.txt",
        "requirements_memory.txt",
        
        # 重要文档
        "README.md",
        "WebSocket_Progress_Documentation.md",
        "进度更新功能实现总结.md",
        "websocket_progress_test.html", # 保留这个好用的测试页面
        
        # 脚本自身
        "cleanup_project.py"
    }

    # 3. 定义要清理的模式
    PATTERNS_TO_MOVE = [
        "test_*.py",        # 测试脚本
        "check_*.py",       # 检查脚本
        "debug_*.py",       # 调试脚本
        "simple_*.py",      # 简单测试脚本
        "*.bat",            # 批处理脚本
        "*.sh",             # Shell脚本
        "*.json",           # 根目录下的JSON结果 (config.json等在白名单中)
        "*.xlsx",           # 根目录下的Excel (api.xlsx在白名单中)
        "*.log",            # 日志文件
        "run_fixed.py",
        "monitor_new_task.py",
        "analyze_*.py",
        "fix_*.py",
        "detailed_excel_analysis.py",
        "excel_with_openpyxl.py"
    ]

    moved_count = 0

    print("\n开始清理文件...")
    print("=" * 50)

    for pattern in PATTERNS_TO_MOVE:
        files = glob.glob(pattern)
        for file_path in files:
            file_name = os.path.basename(file_path)
            
            # 跳过白名单文件
            if file_name in KEEP_FILES:
                continue
            
            # 跳过目录
            if os.path.isdir(file_path):
                continue

            # 移动文件
            try:
                shutil.move(file_path, os.path.join(backup_dir, file_name))
                print(f"📦 已移动: {file_name}")
                moved_count += 1
            except Exception as e:
                print(f"❌ 移动失败 {file_name}: {e}")

    print("=" * 50)
    print(f"✅ 清理完成！共移动 {moved_count} 个文件到 {backup_dir}")
    print("核心文件已保留。")

if __name__ == "__main__":
    cleanup_project()
