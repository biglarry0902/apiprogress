#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
使用openpyxl直接分析Excel文件
"""

import openpyxl
from openpyxl.utils import get_column_letter

def analyze_with_openpyxl():
    """使用openpyxl分析Excel文件"""
    try:
        # 加载工作簿
        wb = openpyxl.load_workbook('api.xlsx')
        print(f"工作表名称: {wb.sheetnames}")

        # 获取第一个工作表
        ws = wb.active
        print(f"活动工作表: {ws.title}")
        print(f"最大行数: {ws.max_row}")
        print(f"最大列数: {ws.max_column}")

        print("\n分析所有单元格内容:")
        print("="*80)

        api_data = []
        current_case = {}

        for row in range(1, ws.max_row + 1):
            row_data = []
            has_data = False

            for col in range(1, ws.max_column + 1):
                cell_value = ws.cell(row=row, column=col).value
                if cell_value is not None:
                    cell_str = str(cell_value).strip()
                    if cell_str:
                        has_data = True
                        row_data.append(cell_str)
                    else:
                        row_data.append("")
                else:
                    row_data.append("")

            if has_data:
                print(f"行 {row}: {row_data}")

                # 尝试识别API用例模式
                if any('リクエスト' in str(cell) or 'request' in str(cell).lower() for cell in row_data):
                    print(f"  -> 找到请求相关行")
                    if current_case:
                        api_data.append(current_case.copy())
                    current_case = {'request': row_data}
                elif any('パラメータ' in str(cell) or 'parameter' in str(cell).lower() or 'param' in str(cell).lower() for cell in row_data):
                    print(f"  -> 找到参数相关行")
                    current_case['parameters'] = row_data
                elif any('レスポンス' in str(cell) or 'response' in str(cell).lower() for cell in row_data):
                    print(f"  -> 找到响应相关行")
                    current_case['response'] = row_data
                elif len(row_data) > 0 and not any(keyword in ' '.join(row_data).lower() for keyword in ['unnamed', 'nan']):
                    print(f"  -> 其他数据行")
                    if not current_case:
                        current_case = {}
                    current_case[f'other_{len(current_case)}'] = row_data

        # 添加最后一个用例
        if current_case:
            api_data.append(current_case)

        print(f"\n" + "="*80)
        print(f"识别的API用例数量: {len(api_data)}")

        for i, case in enumerate(api_data, 1):
            print(f"\n用例 #{i}:")
            for key, value in case.items():
                print(f"  {key}: {value}")

        return api_data

    except Exception as e:
        print(f"使用openpyxl分析失败: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    analyze_with_openpyxl()