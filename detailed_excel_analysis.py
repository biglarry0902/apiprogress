#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
详细分析Excel文件结构
"""

import pandas as pd
import json

def analyze_excel_detailed():
    """详细分析Excel文件"""
    try:
        # 尝试不同的方式读取Excel
        print("尝试方法1: 默认读取")
        df1 = pd.read_excel('api.xlsx')
        print(f"行数: {len(df1)}, 列数: {len(df1.columns)}")
        print(f"前5行数据:")
        print(df1.head())

        print("\n" + "="*60)
        print("尝试方法2: 读取前几行来识别标题")
        # 读取前10行来分析结构
        df_header = pd.read_excel('api.xlsx', header=None, nrows=10)
        print("前10行原始数据:")
        for i, row in df_header.iterrows():
            print(f"行{i}: {row.tolist()}")

        print("\n" + "="*60)
        print("尝试方法3: 查找包含'リクエスト'、'パラメータ'、'レスポンス'的行")

        # 读取整个文件但不设置header
        df_full = pd.read_excel('api.xlsx', header=None)

        # 查找包含目标列名的行
        target_row = None
        for i, row in df_full.iterrows():
            row_values = [str(val) if pd.notna(val) else '' for val in row.tolist()]
            if any('リクエスト' in str(val) or 'パラメータ' in str(val) or 'レスポンス' in str(val) for val in row_values):
                target_row = i
                print(f"找到目标行: 第{i}行")
                print(f"内容: {row_values}")
                break

        if target_row is not None:
            print(f"\n使用第{target_row}行作为列标题")
            df_correct = pd.read_excel('api.xlsx', header=target_row)
            print(f"正确读取的列名: {list(df_correct.columns)}")
            print(f"有效行数: {len(df_correct)}")

            # 显示非空数据行
            print("\n有效的API用例:")
            valid_rows = 0
            for index, row in df_correct.iterrows():
                # 检查是否包含有效数据
                if not all(pd.isna(row[col]) for col in df_correct.columns[:3]):  # 检查前3列
                    valid_rows += 1
                    print(f"\n用例 #{valid_rows}:")
                    for col in df_correct.columns:
                        value = row[col]
                        if pd.notna(value) and str(value).strip():
                            print(f"  {col}: {value}")

            print(f"\n总计有效用例数: {valid_rows}")
            return df_correct
        else:
            print("未找到包含目标列名的行")

            # 尝试手动识别列
            print("\n尝试手动识别数据结构...")
            # 查看包含实际数据的行
            for i in range(min(20, len(df_full))):
                row_values = [str(val) if pd.notna(val) else '' for val in df_full.iloc[i].tolist()]
                non_empty_values = [val for val in row_values if val.strip()]
                if len(non_empty_values) > 2:  # 至少有3个非空值
                    print(f"行{i} (可能包含数据): {non_empty_values}")

        return df1

    except Exception as e:
        print(f"分析Excel文件失败: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    analyze_excel_detailed()