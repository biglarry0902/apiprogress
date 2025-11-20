#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
检查Excel文件内容
"""

import pandas as pd
import json

def check_excel_content():
    """检查Excel文件内容"""
    try:
        # 读取Excel文件
        df = pd.read_excel('api.xlsx')

        print("Excel文件基本信息:")
        print(f"行数: {len(df)}")
        print(f"列数: {len(df.columns)}")
        print(f"列名: {list(df.columns)}")

        print("\nExcel文件内容:")
        print("=" * 80)

        for index, row in df.iterrows():
            print(f"\n用例 #{index + 1}:")
            for col in df.columns:
                value = row[col]
                if pd.isna(value):
                    value = "空"
                print(f"  {col}: {value}")

        print("\n" + "=" * 80)
        print(f"总计用例数: {len(df)}")

        return df

    except Exception as e:
        print(f"读取Excel文件失败: {e}")
        return None

if __name__ == "__main__":
    check_excel_content()