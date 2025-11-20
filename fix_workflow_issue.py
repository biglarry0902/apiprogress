#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
修复工作流处理用例数为0的问题
"""

import json
import pandas as pd
import os
from datetime import datetime

def create_excel_result_file(excel_file: str = "api.xlsx"):
    """创建Excel处理结果文件"""

    print(f"为 {excel_file} 创建处理结果文件...")

    try:
        # 读取Excel文件
        df = pd.read_excel(excel_file, sheet_name="pairWirelessSwitchUnit")
        print(f"成功读取Excel文件，工作表维度: {df.shape}")

        # 过滤有效数据
        target_columns = ['リクエスト', 'パラメータ', 'レスポンス']
        df_filtered = df.dropna(subset=target_columns, how='all')
        print(f"过滤后有效数据行数: {len(df_filtered)}")

        # 转换为测试用例格式
        test_cases = []
        for index, row in df_filtered.iterrows():
            test_case = {
                "id": index + 1,
                "request": str(row.get('リクエスト', '')).strip(),
                "parameters": str(row.get('パラメータ', '')).strip(),
                "response": str(row.get('レスポンス', '')).strip(),
                "method": "POST",
                "endpoint": "/api/endpoint"
            }

            if test_case["request"]:
                test_cases.append(test_case)

        print(f"生成了 {len(test_cases)} 个测试用例")

        # 创建结果数据
        result_data = {
            "success": True,
            "message": f"成功处理Excel文件，生成{len(test_cases)}个测试用例",
            "total_rows": len(df),
            "valid_rows": len(df_filtered),
            "test_cases": test_cases,
            "sheet_name": "pairWirelessSwitchUnit",
            "processed_at": datetime.now().isoformat(),
            "file_info": {
                "original_file": excel_file,
                "file_size": os.path.getsize(excel_file) if os.path.exists(excel_file) else 0
            }
        }

        # 保存结果文件
        result_files = [
            "direct_test_result.json",
            f"{excel_file.replace('.xlsx', '').replace('.xls', '')}_result.json",
            "excel_processing_result.json"
        ]

        for result_file in result_files:
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump(result_data, f, indent=2, ensure_ascii=False)
            print(f"已创建结果文件: {result_file}")

        return True

    except Exception as e:
        print(f"创建结果文件失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_workflow_loading():
    """测试工作流加载功能"""
    print("\n测试工作流加载功能...")

    try:
        from complete_workflow_test import CompleteWorkflowTest

        # 创建工作流实例
        workflow = CompleteWorkflowTest(excel_file="api.xlsx")

        # 测试加载Excel结果
        test_cases_data = workflow._load_excel_results()

        if test_cases_data:
            print(f"[OK] 成功加载 {len(test_cases_data)} 个测试用例")
            print(f"第一个测试用例: {test_cases_data[0] if test_cases_data else 'None'}")
            return True
        else:
            print("[ERROR] 无法加载测试用例数据")
            return False

    except Exception as e:
        print(f"[ERROR] 测试失败: {e}")
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("修复工作流处理用例数为0的问题")
    print("=" * 60)

    # 1. 创建Excel处理结果文件
    print("步骤1: 创建Excel处理结果文件")
    success = create_excel_result_file("api.xlsx")

    if not success:
        print("[FAILED] 无法创建Excel处理结果文件")
        return False

    # 2. 测试工作流加载
    print("\n步骤2: 测试工作流加载")
    load_success = test_workflow_loading()

    if not load_success:
        print("[FAILED] 工作流加载测试失败")
        return False

    print("\n" + "=" * 60)
    print("[SUCCESS] 问题修复完成！")
    print("现在应该可以正常处理Excel文件并生成测试用例了")
    print("=" * 60)

    return True

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n修复脚本执行失败: {e}")
        import traceback
        traceback.print_exc()
        exit(1)