#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
调试工作流加载问题
"""

import json
import os

def debug_workflow_loading():
    """调试工作流加载过程"""
    print("调试工作流加载过程...")
    print("=" * 50)

    # 1. 检查结果文件
    result_files = [
        "direct_test_result.json",
        "api_result.json",
        "excel_processing_result.json"
    ]

    print("1. 检查结果文件:")
    for result_file in result_files:
        if os.path.exists(result_file):
            size = os.path.getsize(result_file)
            print(f"  ✓ {result_file}: {size} 字节")

            # 读取文件内容
            try:
                with open(result_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                if 'test_cases' in data:
                    test_cases = data['test_cases']
                    print(f"    - 测试用例数: {len(test_cases)}")
                    if test_cases:
                        print(f"    - 第一个用例ID: {test_cases[0].get('id', 'N/A')}")
                        print(f"    - 第一个用例请求长度: {len(test_cases[0].get('request', ''))}")
                else:
                    print(f"    - 警告: 文件中没有test_cases字段")
                    print(f"    - 文件键: {list(data.keys())}")

            except Exception as e:
                print(f"    ✗ 读取失败: {e}")
        else:
            print(f"  ✗ {result_file}: 文件不存在")

    print()

    # 2. 模拟_load_excel_results方法
    print("2. 模拟_load_excel_results方法:")
    try:
        json_data = None
        for result_file in result_files:
            if os.path.exists(result_file):
                print(f"  尝试读取: {result_file}")
                with open(result_file, 'r', encoding='utf-8') as f:
                    json_data = json.load(f)
                break

        if json_data and 'test_cases' in json_data:
            test_cases = json_data['test_cases']
            print(f"  ✓ 成功加载 {len(test_cases)} 个测试用例")

            # 转换为工作流期望的格式
            workflow_test_cases = []
            for case in test_cases:
                workflow_case = {
                    "request": case.get("request", ""),
                    "parameters": case.get("parameters", ""),
                    "response": case.get("response", ""),
                    "method": case.get("method", "POST"),
                    "endpoint": case.get("endpoint", "/api/endpoint")
                }
                workflow_test_cases.append(workflow_case)

            print(f"  ✓ 转换为工作流格式，共 {len(workflow_test_cases)} 个用例")
            return workflow_test_cases
        else:
            print("  ✗ 无法找到有效的测试用例数据")
            return None

    except Exception as e:
        print(f"  ✗ 加载过程出错: {e}")
        import traceback
        traceback.print_exc()
        return None

def check_workflow_execution():
    """检查工作流执行过程"""
    print("\n3. 检查工作流执行问题:")

    # 检查服务器日志中的关键信息
    try:
        # 模拟工作流执行的关键步骤
        print("  工作流执行步骤:")
        print("  1. Excel数据处理 → ✓ (我们已创建结果文件)")
        print("  2. 加载Excel结果 → ? (需要检查)")
        print("  3. 并行处理测试用例 → ? (依赖于步骤2)")
        print("  4. 批次处理保存 → ? (依赖于步骤3)")

        print("\n  可能的问题:")
        print("  - _load_excel_results返回None")
        print("  - test_cases_data格式不正确")
        print("  - _parallel_process_all_test_cases处理失败")

    except Exception as e:
        print(f"  检查过程出错: {e}")

def main():
    """主函数"""
    print("调试工作流加载问题")
    print("=" * 60)

    # 1. 调试加载过程
    test_cases = debug_workflow_loading()

    # 2. 检查执行问题
    check_workflow_execution()

    # 3. 提供解决方案
    print("\n" + "=" * 60)
    print("问题分析和解决方案:")

    if test_cases:
        print("✓ Excel结果文件正常，包含测试用例数据")
        print("✗ 问题可能在工作流的后续处理步骤")
        print("\n建议:")
        print("1. 检查_parallel_process_all_test_cases方法")
        print("2. 确认并行处理器模块是否存在")
        print("3. 检查依赖的处理器类是否可用")
    else:
        print("✗ Excel结果文件存在问题")
        print("\n建议:")
        print("1. 确保Excel结果文件包含test_cases字段")
        print("2. 检查文件格式是否正确")

    print("=" * 60)

if __name__ == "__main__":
    main()