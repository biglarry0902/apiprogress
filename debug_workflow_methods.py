#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
直接调试工作流方法
找出具体哪个步骤失败
"""

import os
import sys

def test_workflow_methods_directly():
    """直接测试工作流方法"""
    print("直接测试工作流方法...")
    print("=" * 50)

    try:
        from complete_workflow_test import CompleteWorkflowTest
        print("[OK] 成功导入 CompleteWorkflowTest")
    except Exception as e:
        print(f"[ERROR] 导入失败: {e}")
        return False

    # 创建工作流实例
    try:
        workflow = CompleteWorkflowTest(
            excel_file="api.xlsx",
            output_file="test_debug_output.json"
        )
        print("[OK] 成功创建工作流实例")
    except Exception as e:
        print(f"[ERROR] 创建实例失败: {e}")
        return False

    # 测试步骤1: _process_excel_data
    print("\n步骤1: 测试 _process_excel_data")
    try:
        result = workflow._process_excel_data()
        print(f"结果: {result}")
        if result:
            print("[OK] Excel数据处理成功")
        else:
            print("[ERROR] Excel数据处理失败")
            return False
    except Exception as e:
        print(f"[ERROR] _process_excel_data 异常: {e}")
        import traceback
        traceback.print_exc()
        return False

    # 测试步骤2: _load_excel_results
    print("\n步骤2: 测试 _load_excel_results")
    try:
        test_cases_data = workflow._load_excel_results()
        print(f"结果类型: {type(test_cases_data)}")
        print(f"结果: {test_cases_data}")

        if test_cases_data is None:
            print("[ERROR] 加载Excel结果失败")
            return False
        elif isinstance(test_cases_data, list):
            print(f"[OK] 成功加载 {len(test_cases_data)} 个测试用例")
        else:
            print(f"[WARNING] 返回了意外的数据类型: {type(test_cases_data)}")
            return False
    except Exception as e:
        print(f"[ERROR] _load_excel_results 异常: {e}")
        import traceback
        traceback.print_exc()
        return False

    # 测试步骤3: _parallel_process_all_test_cases
    print("\n步骤3: 测试 _parallel_process_all_test_cases")
    try:
        processed_cases = workflow._parallel_process_all_test_cases(test_cases_data)
        print(f"结果类型: {type(processed_cases)}")
        print(f"结果: {processed_cases}")

        if processed_cases is None:
            print("[ERROR] 并行处理测试用例失败")
            return False
        elif isinstance(processed_cases, list):
            print(f"[OK] 成功处理 {len(processed_cases)} 个测试用例")
        else:
            print(f"[WARNING] 返回了意外的数据类型: {type(processed_cases)}")
            return False
    except Exception as e:
        print(f"[ERROR] _parallel_process_all_test_cases 异常: {e}")
        import traceback
        traceback.print_exc()
        return False

    # 测试步骤4: _batch_process_and_save
    print("\n步骤4: 测试 _batch_process_and_save")
    try:
        save_result = workflow._batch_process_and_save(processed_cases)
        print(f"结果: {save_result}")

        if save_result:
            print("[OK] 批量处理和保存成功")

            # 检查输出文件
            if os.path.exists("test_debug_output.json"):
                size = os.path.getsize("test_debug_output.json")
                print(f"[OK] 输出文件存在，大小: {size} 字节")
            else:
                print("[WARNING] 输出文件不存在")
        else:
            print("[ERROR] 批量处理和保存失败")
            return False
    except Exception as e:
        print(f"[ERROR] _batch_process_and_save 异常: {e}")
        import traceback
        traceback.print_exc()
        return False

    print("\n" + "=" * 50)
    print("[SUCCESS] 所有工作流步骤测试通过!")
    return True

def test_missing_modules():
    """测试缺失的模块"""
    print("\n测试缺失的模块:")
    print("-" * 30)

    modules = [
        "parallel_processor_a",
        "parallel_processor_b",
        "summary_processor",
        "template_save_processor_v2"
    ]

    for module in modules:
        try:
            __import__(module)
            print(f"[OK] {module}")
        except ImportError as e:
            print(f"[MISSING] {module}: {e}")

def main():
    """主函数"""
    print("调试工作流方法")
    print("=" * 60)

    # 1. 测试缺失模块
    test_missing_modules()

    # 2. 测试工作流方法
    success = test_workflow_methods_directly()

    print("\n" + "=" * 60)
    if success:
        print("[SUCCESS] 工作流方法调试完成 - 没有发现问题!")
        print("问题可能在于:")
        print("1. 服务器中的异常处理")
        print("2. 线程执行环境")
        print("3. 文件路径问题")
    else:
        print("[FAILED] 工作流方法调试完成 - 找到问题!")

if __name__ == "__main__":
    main()