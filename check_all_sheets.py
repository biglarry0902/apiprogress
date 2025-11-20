#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
检查所有Excel工作表
"""

import openpyxl
import json

def check_all_sheets():
    """检查所有工作表的API用例"""
    try:
        wb = openpyxl.load_workbook('api.xlsx')
        print(f"工作簿包含 {len(wb.sheetnames)} 个工作表:")
        for i, sheet_name in enumerate(wb.sheetnames, 1):
            print(f"  {i}. {sheet_name}")

        all_cases = []

        # 检查每个工作表
        for sheet_name in wb.sheetnames:
            print(f"\n" + "="*80)
            print(f"检查工作表: {sheet_name}")
            print("="*80)

            ws = wb[sheet_name]
            print(f"工作表大小: {ws.max_row} 行 x {ws.max_column} 列")

            # 查找包含API相关数据的行
            api_cases = []
            current_case = {}

            for row in range(1, min(ws.max_row + 1, 20)):  # 只检查前20行
                row_data = []
                has_content = False

                for col in range(1, min(ws.max_column + 1, 10)):  # 只检查前10列
                    cell_value = ws.cell(row=row, column=col).value
                    if cell_value is not None:
                        cell_str = str(cell_value).strip()
                        if cell_str and cell_str not in ['None', 'nan', '']:
                            has_content = True
                            row_data.append(cell_str)
                        else:
                            row_data.append("")
                    else:
                        row_data.append("")

                if has_content:
                    print(f"行 {row}: {row_data[:5]}...")  # 只显示前5列

                    # 检查是否是API用例行
                    row_text = ' '.join(row_data).lower()
                    if any(keyword in row_text for keyword in ['request', 'リクエスト', 'get', 'post', 'put', 'delete', 'api']):
                        if current_case:
                            api_cases.append(current_case.copy())
                        current_case = {
                            'sheet': sheet_name,
                            'row': row,
                            'data': row_data
                        }
                    elif any(keyword in row_text for keyword in ['parameter', 'パラメータ', 'param']):
                        if 'data' in current_case:
                            current_case['parameters'] = row_data
                    elif any(keyword in row_text for keyword in ['response', 'レスポンス']):
                        if 'data' in current_case:
                            current_case['response'] = row_data

            if current_case:
                api_cases.append(current_case)

            if api_cases:
                print(f"\n在工作表 '{sheet_name}' 中找到 {len(api_cases)} 个API用例:")
                for i, case in enumerate(api_cases, 1):
                    print(f"  用例 #{i} (行 {case.get('row', 'N/A')}):")
                    print(f"    数据: {case.get('data', [])[:3]}...")
                    if 'parameters' in case:
                        print(f"    参数: {case['parameters'][:3]}...")
                    if 'response' in case:
                        print(f"    响应: {case['response'][:3]}...")

                all_cases.extend(api_cases)
            else:
                print(f"工作表 '{sheet_name}' 中未找到API用例")

        print(f"\n" + "="*80)
        print(f"总结: 在整个Excel文件中找到 {len(all_cases)} 个API用例")
        print("="*80)

        if all_cases:
            for i, case in enumerate(all_cases, 1):
                print(f"用例 #{i}: 工作表 '{case['sheet']}', 行 {case['row']}")
                print(f"  数据: {case['data'][:2]}...")

        return all_cases

    except Exception as e:
        print(f"检查Excel文件失败: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    check_all_sheets()