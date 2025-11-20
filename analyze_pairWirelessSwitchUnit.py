#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
专门分析pairWirelessSwitchUnit工作表
"""

import openpyxl
import json

def analyze_pairWirelessSwitchUnit():
    """分析pairWirelessSwitchUnit工作表"""
    try:
        wb = openpyxl.load_workbook('api.xlsx')
        ws = wb['pairWirelessSwitchUnit']

        print(f"工作表大小: {ws.max_row} 行 x {ws.max_column} 列")

        # 查找包含实际API用例数据的行
        api_cases = []

        for row in range(1, ws.max_row + 1):
            row_data = []
            has_real_data = False

            for col in range(1, ws.max_column + 1):
                cell_value = ws.cell(row=row, column=col).value
                if cell_value is not None:
                    cell_str = str(cell_value).strip()
                    if cell_str and cell_str not in ['', 'nan', 'None']:
                        has_real_data = True
                        row_data.append(cell_str)
                    else:
                        row_data.append("")
                else:
                    row_data.append("")

            if has_real_data:
                # 检查是否是有效的API用例行
                # 跳过表头和统计行
                if any(keyword in str(cell).lower() for cell in row_data for keyword in [
                    'request', 'get', 'post', 'put', 'delete', 'api', 'endpoint',
                    '参数', 'parameter', '请求', '响应', 'response'
                ]):
                    api_cases.append({
                        'row': row,
                        'data': row_data,
                        'length': len([x for x in row_data if x.strip()])
                    })

        print(f"\n找到 {len(api_cases)} 个包含API相关信息的行:")

        for i, case in enumerate(api_cases, 1):
            print(f"\n行 {case['row']} (#{i}):")
            print(f"  有效数据项: {case['length']}")
            print(f"  数据: {case['data'][:10]}...")  # 显示前10个数据项

        # 检查是否有典型的3列结构 (リクエスト, パラメータ, レスポンス)
        print(f"\n" + "="*60)
        print("分析数据结构:")

        # 按列分析数据
        for col in range(1, min(20, ws.max_column + 1)):  # 检查前20列
            column_data = []
            for row in range(1, ws.max_row + 1):
                cell_value = ws.cell(row=row, column=col).value
                if cell_value is not None:
                    cell_str = str(cell_value).strip()
                    if cell_str and cell_str not in ['', 'nan', 'None']:
                        column_data.append(cell_str)

            if column_data:
                print(f"\n列 {col} (共 {len(column_data)} 个非空值):")
                print(f"  数据: {column_data[:5]}...")

        return api_cases

    except Exception as e:
        print(f"分析失败: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    analyze_pairWirelessSwitchUnit()