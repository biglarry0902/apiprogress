"""
Excel处理模块核心接口
定义明确的输入输出规范和处理逻辑
"""

import pandas as pd
import os
import time
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class ExcelProcessor:
    """Excel处理模块核心类"""

    def __init__(self):
        self.processing_start_time = None
        self.file_size = 0

    def process_excel_file(self,
                          file_path: str,
                          sheet_name: str = "pairWirelessSwitchUnit",
                          target_columns: List[str] = None) -> Dict[str, Any]:
        """
        处理Excel文件，提取并格式化目标列数据

        Args:
            file_path: Excel文件路径
            sheet_name: 工作表名称，默认"pairWirelessSwitchUnit"
            target_columns: 目标列名列表，默认["リクエスト", "パラメータ", "レスポンス"]

        Returns:
            Dict: 标准化的处理结果
        """
        # 设置默认值
        if target_columns is None:
            target_columns = ["リクエスト", "パラメータ", "レスポンス"]

        self.processing_start_time = time.time()

        # 初始化结果结构
        result = {
            "success": False,
            "total_rows": 0,
            "processed_rows": 0,
            "skipped_rows": 0,
            "errors": [],
            "warnings": [],
            "data": [],
            "metadata": {
                "file_path": file_path,
                "sheet_name": sheet_name,
                "target_columns": target_columns,
                "processing_time": "",
                "file_size": 0,
                "data_quality": {
                    "empty_request_rows": 0,
                    "empty_param_rows": 0,
                    "empty_response_rows": 0
                }
            }
        }

        try:
            # 1. 验证文件存在性
            if not self._validate_file(file_path, result):
                return result

            # 2. 加载Excel工作簿
            workbook_data = self._load_excel_workbook(file_path, sheet_name, result)
            if not workbook_data:
                return result

            df, actual_columns = workbook_data

            # 3. 验证目标列
            if not self._validate_target_columns(actual_columns, target_columns, result):
                return result

            # 4. 处理数据行
            processed_data = self._process_data_rows(df, target_columns, result)
            result["data"] = processed_data
            result["processed_rows"] = len(processed_data)

            # 5. 完成处理
            result["success"] = True
            self._finalize_result(result)

            logger.info(f"Excel处理完成: {result['processed_rows']}/{result['total_rows']} 行数据")

        except Exception as e:
            error_msg = f"Excel处理异常: {str(e)}"
            result["errors"].append(error_msg)
            logger.error(error_msg, exc_info=True)

        return result

    def _validate_file(self, file_path: str, result: Dict[str, Any]) -> bool:
        """验证文件存在性和基本属性"""
        if not os.path.exists(file_path):
            result["errors"].append(f"文件不存在: {file_path}")
            return False

        # 检查文件大小
        self.file_size = os.path.getsize(file_path)
        result["metadata"]["file_size"] = self.file_size

        if self.file_size == 0:
            result["errors"].append("文件为空")
            return False

        # 检查文件扩展名
        if not file_path.lower().endswith(('.xlsx', '.xls')):
            result["warnings"].append("文件扩展名不是.xlsx或.xls，可能无法正确读取")

        return True

    def _load_excel_workbook(self, file_path: str, sheet_name: str, result: Dict[str, Any]) -> Optional[Tuple[pd.DataFrame, List[str]]]:
        """加载Excel工作簿和工作表"""
        try:
            # 获取所有工作表名称
            excel_file = pd.ExcelFile(file_path)
            all_sheets = excel_file.sheet_names
            logger.info(f"工作簿包含工作表: {all_sheets}")

            # 固定读取第 5 个 sheet（索引 4）
            target_sheet_index = 4
            
            if len(all_sheets) <= target_sheet_index:
                result["errors"].append(f"工作簿中没有第 {target_sheet_index + 1} 个工作表")
                result["errors"].append(f"可用工作表数量: {len(all_sheets)}")
                result["errors"].append(f"可用工作表: {all_sheets}")
                return None

            # 获取第 5 个 sheet 的名称
            actual_sheet_name = all_sheets[target_sheet_index]
            logger.info(f"读取第 {target_sheet_index + 1} 个工作表: '{actual_sheet_name}'")

            # 读取工作表数据
            df = pd.read_excel(file_path, sheet_name=target_sheet_index)
            actual_columns = list(df.columns)

            logger.info(f"成功加载工作表 '{actual_sheet_name}': {df.shape[0]}行 x {df.shape[1]}列")
            logger.info(f"列名: {actual_columns}")

            # 更新总行数
            result["total_rows"] = len(df)
            
            # 更新 metadata 中的实际 sheet 名称
            result["metadata"]["sheet_name"] = actual_sheet_name

            return df, actual_columns

        except Exception as e:
            result["errors"].append(f"加载Excel文件失败: {str(e)}")
            return None

    def _validate_target_columns(self, actual_columns: List[str], target_columns: List[str], result: Dict[str, Any]) -> bool:
        """验证目标列是否存在"""
        missing_columns = []
        found_columns = []

        for col in target_columns:
            if col in actual_columns:
                found_columns.append(col)
                logger.info(f"找到目标列: {col}")
            else:
                missing_columns.append(col)
                logger.warning(f"未找到目标列: {col}")

        if missing_columns:
            result["errors"].append(f"缺少必需列: {missing_columns}")
            result["errors"].append(f"可用列: {actual_columns}")
            return False

        return True

    def _process_data_rows(self, df: pd.DataFrame, target_columns: List[str], result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """处理数据行，提取并格式化目标列数据"""
        processed_data = []
        empty_stats = result["metadata"]["data_quality"]

        for index, row in df.iterrows():
            try:
                # 提取目标列数据
                row_data = self._extract_row_data(row, target_columns, index + 1)

                # 检查是否为空行
                if self._is_empty_row(row_data):
                    result["skipped_rows"] += 1
                    empty_stats["empty_request_rows"] += 1 if not row_data["request"] else 0
                    empty_stats["empty_param_rows"] += 1 if not row_data["parameters"] else 0
                    empty_stats["empty_response_rows"] += 1 if not row_data["response"] else 0
                    continue

                # 数据清洗和格式化
                cleaned_data = self._clean_row_data(row_data)
                processed_data.append(cleaned_data)

            except Exception as e:
                error_msg = f"处理第{index + 1}行时出错: {str(e)}"
                result["errors"].append(error_msg)
                logger.error(error_msg)

        return processed_data

    def _extract_row_data(self, row: pd.Series, target_columns: List[str], row_index: int) -> Dict[str, str]:
        """提取单行的目标列数据"""
        # 尝试提取 testcase_id（テストNo. 列）
        testcase_id = self._get_cell_value(row, "テストNo.")
        if not testcase_id:
            testcase_id = f"TC_{row_index}"
        
        return {
            "row_index": row_index,
            "testcase_id": testcase_id,
            "request": self._get_cell_value(row, target_columns[0]),
            "parameters": self._get_cell_value(row, target_columns[1]),
            "response": self._get_cell_value(row, target_columns[2])
        }

    def _get_cell_value(self, row: pd.Series, column_name: str) -> str:
        """获取单元格值，处理各种数据类型"""
        try:
            value = row[column_name]
            if pd.isna(value):
                return ""
            return str(value).strip()
        except (KeyError, AttributeError):
            return ""

    def _is_empty_row(self, row_data: Dict[str, str]) -> bool:
        """检查行是否为空（所有目标列都为空）"""
        return not any(row_data[col].strip() for col in ["request", "parameters", "response"])

    def _clean_row_data(self, row_data: Dict[str, str]) -> Dict[str, str]:
        """清洗和格式化行数据"""
        cleaned = {}
        for key, value in row_data.items():
            if key == "row_index":
                cleaned[key] = value
            else:
                # 清理文本：去除多余空格、换行符等
                cleaned_value = self._clean_text(value)
                cleaned[key] = cleaned_value

        return cleaned

    def _clean_text(self, text: str) -> str:
        """清洗文本数据"""
        if not text:
            return ""

        # 转换为字符串并去除首尾空格
        text = str(text).strip()

        # 替换换行符和制表符为单个空格
        import re
        text = re.sub(r'\s+', ' ', text)

        # 再次去除首尾空格
        return text.strip()

    def _finalize_result(self, result: Dict[str, Any]):
        """完成处理，计算统计信息"""
        # 计算处理时间
        processing_time = time.time() - self.processing_start_time
        result["metadata"]["processing_time"] = f"{processing_time:.3f}秒"

        # 添加成功信息
        result["success"] = len(result["errors"]) == 0

        # 计算处理成功率
        if result["total_rows"] > 0:
            success_rate = (result["processed_rows"] / result["total_rows"]) * 100
            result["metadata"]["success_rate"] = f"{success_rate:.1f}%"
        else:
            result["metadata"]["success_rate"] = "0%"

        logger.info(f"Excel处理完成统计:")
        logger.info(f"  总行数: {result['total_rows']}")
        logger.info(f"  处理行数: {result['processed_rows']}")
        logger.info(f"  跳过行数: {result['skipped_rows']}")
        logger.info(f"  错误数量: {len(result['errors'])}")
        logger.info(f"  警告数量: {len(result['warnings'])}")
        logger.info(f"  处理时间: {result['metadata']['processing_time']}")


# 便捷接口函数
def process_excel_file(file_path: str,
                      sheet_name: str = "pairWirelessSwitchUnit",
                      target_columns: List[str] = None) -> Dict[str, Any]:
    """
    便捷函数：处理Excel文件

    Args:
        file_path: Excel文件路径
        sheet_name: 工作表名称
        target_columns: 目标列名列表

    Returns:
        Dict: 处理结果
    """
    processor = ExcelProcessor()
    return processor.process_excel_file(file_path, sheet_name, target_columns)