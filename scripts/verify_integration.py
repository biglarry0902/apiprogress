import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from complete_workflow_test import CompleteWorkflowTest
    print("✅ 成功导入 CompleteWorkflowTest")
    
    workflow = CompleteWorkflowTest("test.xlsx", "test.json")
    
    if hasattr(workflow, 'cache_manager') and workflow.cache_manager:
        print("✅ 缓存管理器初始化成功")
        print(f"✅ 缓存功能状态: {'启用' if getattr(workflow, 'cache_enabled', False) else '禁用'}")
    else:
        print("❌ 缓存管理器未初始化")
        
    if hasattr(workflow, '_match_cache'):
        print("✅ _match_cache 方法存在")
    else:
        print("❌ _match_cache 方法缺失")
        
except Exception as e:
    print(f"❌ 验证失败: {e}")
