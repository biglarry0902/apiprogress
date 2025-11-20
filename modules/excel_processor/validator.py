"""
Excel数据验证器
负责验证Excel文件和数据的有效性
"""

import os
import pandas as pd
from typing import List, Dict, Any, Optional
import logging

from .reader import ExcelReader

logger = logging.getLogger(__name__)


class ExcelValidator:
    """Excel数据验证器"""

    def __init__(self, excel_reader: ExcelReader):
        self.reader = excel_reader
        self.validation_errors = []
        self.validation_warnings = []

    def validate_file(self) -> Dict[str, Any]:
        """
        验证Excel文件

        Returns:
            Dict: 验证结果
        """
        result = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "file_info": {}
        }

        # 检查文件是否存在
        if not os.path.exists(self.reader.file_path):
            result["valid"] = False
            result["errors"].append(f"文件不存在: {self.reader.file_path}")
            return result

        # 检查文件大小
        file_size = os.path.getsize(self.reader.file_path)
        result["file_info"]["file_size"] = file_size
        if file_size == 0:
            result["valid"] = False
            result["errors"].append("文件为空")
            return result

        # 检查文件扩展名
        if not self.reader.file_path.lower().endswith(('.xlsx', '.xls')):
            result["warnings"].append("文件扩展名不是.xlsx或.xls")

        # 尝试加载工作簿
        if not self.reader.load_workbook():
            result["valid"] = False
            result["errors"].append("无法加载Excel工作簿")
            return result

        result["file_info"]["sheet_count"] = len(self.reader.get_sheet_names())
        result["file_info"]["sheet_names"] = self.reader.get_sheet_names()

        return result

    def validate_sheet(self, sheet_name: str) -> Dict[str, Any]:
        """
        验证工作表

        Args:
            sheet_name: 工作表名称

        Returns:
            Dict: 验证结果
        """
        result = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "sheet_info": {}
        }

        # 检查工作表是否存在
        if sheet_name not in self.reader.get_sheet_names():
            result["valid"] = False
            result["errors"].append(f"工作表不存在: {sheet_name}")
            return result

        # 加载工作表
        if not self.reader.load_sheet(sheet_name):
            result["valid"] = False
            result["errors"].append(f"无法加载工作表: {sheet_name}")
            return result

        # 检查数据形状
        rows, cols = self.reader.get_data_shape()
        result["sheet_info"]["rows"] = rows
        result["sheet_info"]["columns"] = cols
        result["sheet_info"]["column_names"] = self.reader.get_column_names()

        if rows == 0:
            result["warnings"].append("工作表没有数据行")
        if cols == 0:
            result["valid"] = False
            result["errors"].append("工作表没有列")

        return result

    def validate_target_columns(self, target_columns: List[str]) -> Dict[str, Any]:
        """
        验证目标列

        Args:
            target_columns: 目标列名列表

        Returns:
            Dict: 验证结果
        """
        result = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "column_info": {}
        }

        if self.reader.data is None:
            result["valid"] = False
            result["errors"].append("数据未加载")
            return result

        available_columns = self.reader.get_column_names()
        found_columns = []
        missing_columns = []

        for target_col in target_columns:
            if target_col in available_columns:
                found_columns.append(target_col)
            else:
                missing_columns.append(target_col)

        result["column_info"]["expected_columns"] = target_columns
        result["column_info"]["found_columns"] = found_columns
        result["column_info"]["missing_columns"] = missing_columns

        if missing_columns:
            result["warnings"].append(f"缺少目标列: {missing_columns}")

        if not found_columns:
            result["valid"] = False
            result["errors"].append("未找到任何目标列")

        # 检查数据完整性
        if found_columns and self.reader.data is not None:
            data_counts = {}
            for col in found_columns:
                count = self.reader.data[col].count()
                data_counts[col] = count
                if count == 0:
                    result["warnings"].append(f"列 '{col}' 没有数据")

            result["column_info"]["data_counts"] = data_counts

        return result

    def validate_data_quality(self, target_columns: List[str]) -> Dict[str, Any]:
        """
        验证数据质量

        Args:
            target_columns: 目标列名列表

        Returns:
            Dict: 验证结果
        """
        result = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "quality_info": {}
        }

        if self.reader.data is None:
            result["valid"] = False
            result["errors"].append("数据未加载")
            return result

        # 统计数据质量
        total_rows = len(self.reader.data)
        valid_rows = 0
        empty_rows = 0

        # 过滤掉所有目标列都为空的行
        if target_columns:
            filtered_data = self.reader.data.dropna(subset=target_columns, how='all')
            valid_rows = len(filtered_data)
            empty_rows = total_rows - valid_rows

        result["quality_info"]["total_rows"] = total_rows
        result["quality_info"]["valid_rows"] = valid_rows
        result["quality_info"]["empty_rows"] = empty_rows
        result["quality_info"]["valid_ratio"] = valid_rows / total_rows if total_rows > 0 else 0

        if valid_rows == 0:
            result["valid"] = False
            result["errors"].append("没有有效的数据行")
        elif valid_rows < total_rows * 0.5:
            result["warnings"].append("有效数据行少于50%")

        return result

    def get_full_validation_report(self, sheet_name: str, target_columns: List[str]) -> Dict[str, Any]:
        """
        获取完整的验证报告

        Args:
            sheet_name: 工作表名称
            target_columns: 目标列名列表

        Returns:
            Dict: 完整验证报告
        """
        report = {
            "overall_valid": True,
            "file_validation": {},
            "sheet_validation": {},
            "column_validation": {},
            "quality_validation": {},
            "summary": {}
        }

        # 文件验证
        file_result = self.validate_file()
        report["file_validation"] = file_result
        if not file_result["valid"]:
            report["overall_valid"] = False

        # 工作表验证
        if file_result["valid"]:
            sheet_result = self.validate_sheet(sheet_name)
            report["sheet_validation"] = sheet_result
            if not sheet_result["valid"]:
                report["overall_valid"] = False

        # 列验证
        if sheet_result.get("valid", False):
            column_result = self.validate_target_columns(target_columns)
            report["column_validation"] = column_result
            if not column_result["valid"]:
                report["overall_valid"] = False

        # 数据质量验证
        if column_result.get("valid", False):
            quality_result = self.validate_data_quality(target_columns)
            report["quality_validation"] = quality_result
            if not quality_result["valid"]:
                report["overall_valid"] = False

        # 生成摘要
        total_errors = (len(file_result.get("errors", [])) +
                       len(sheet_result.get("errors", [])) +
                       len(column_result.get("errors", [])) +
                       len(quality_result.get("errors", [])))

        total_warnings = (len(file_result.get("warnings", [])) +
                         len(sheet_result.get("warnings", [])) +
                         len(column_result.get("warnings", [])) +
                         len(quality_result.get("warnings", [])))

        report["summary"] = {
            "overall_valid": report["overall_valid"],
            "total_errors": total_errors,
            "total_warnings": total_warnings,
            "recommendation": "可以继续处理" if report["overall_valid"] else "需要修复错误后重试"
        }

        return report