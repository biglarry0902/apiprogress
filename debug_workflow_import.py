#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
调试工作流模块导入问题
"""

import sys
import traceback

def debug_imports():
    """逐步调试导入问题"""
    print("开始调试工作流模块导入...")

    try:
        print("1. 测试基本导入...")
        from typing import List, Dict, Any, Optional
        print("   [OK] typing imports")

        from pydantic import BaseModel, Field
        print("   [OK] pydantic imports")

        from datetime import datetime
        print("   [OK] datetime imports")

    except Exception as e:
        print(f"   [ERROR] Basic imports failed: {e}")
        return False

    try:
        print("2. 测试langgraph导入...")
        from langgraph.graph import StateGraph, END
        print("   [OK] langgraph imports")

    except Exception as e:
        print(f"   [ERROR] langgraph imports failed: {e}")
        traceback.print_exc()
        return False

    try:
        print("3. 测试state.py导入...")
        from modules.workflow.state import WorkflowState
        print("   [OK] WorkflowState imported")

        # 尝试创建一个实例
        state = WorkflowState(
            input_file="test.xlsx",
            output_file="test.json"
        )
        print(f"   [OK] WorkflowState created: {state.input_file}")

    except Exception as e:
        print(f"   [ERROR] WorkflowState failed: {e}")
        traceback.print_exc()
        return False

    try:
        print("4. 测试nodes.py导入...")
        from modules.workflow.nodes import WorkflowNodes
        print("   [OK] WorkflowNodes imported")

    except Exception as e:
        print(f"   [ERROR] WorkflowNodes failed: {e}")
        traceback.print_exc()
        return False

    try:
        print("5. 测试graph.py导入...")
        from modules.workflow.graph import WorkflowGraph
        print("   [OK] WorkflowGraph imported")

    except Exception as e:
        print(f"   [ERROR] WorkflowGraph failed: {e}")
        traceback.print_exc()
        return False

    try:
        print("6. 测试orchestrator.py导入...")
        from modules.workflow.orchestrator import WorkflowOrchestrator
        print("   [OK] WorkflowOrchestrator imported")

        # 尝试创建实例
        orchestrator = WorkflowOrchestrator()
        print("   [OK] WorkflowOrchestrator created")

    except Exception as e:
        print(f"   [ERROR] WorkflowOrchestrator failed: {e}")
        traceback.print_exc()
        return False

    return True

def test_simple_workflow():
    """测试简单工作流创建"""
    try:
        print("\n7. 测试简单工作流创建...")
        from modules.workflow.graph import WorkflowGraph

        graph = WorkflowGraph()
        print("   [OK] WorkflowGraph instance created")

        state_graph = graph.build_graph()
        print("   [OK] StateGraph built")

        return True

    except Exception as e:
        print(f"   [ERROR] Simple workflow failed: {e}")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("工作流模块导入调试")
    print("=" * 50)

    success = debug_imports()

    if success:
        print("\n所有导入测试通过!")
        test_simple_workflow()
    else:
        print("\n导入测试失败!")