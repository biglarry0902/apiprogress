"""
Excel处理模块性能优化和错误处理增强
"""

import logging
import pandas as pd
import os
import time
from typing import Dict, Any, List, Optional, Iterator
from pathlib import Path
import gc
import psutil

logger = logging.getLogger(__name__)


class OptimizedExcelProcessor:
    """优化版Excel处理器"""

    def __init__(self, chunk_size: int = 1000, memory_threshold_mb: int = 500):
        """
        初始化优化处理器

        Args:
            chunk_size: 分块处理大小
            memory_threshold_mb: 内存阈值(MB)
        """
        self.chunk_size = chunk_size
        self.memory_threshold_mb = memory_threshold_mb
        self.processing_stats = {
            "peak_memory_mb": 0,
            "processing_time_per_chunk": [],
            "total_gc_runs": 0
        }

    def process_excel_file_optimized(self,
                                   file_path: str,
                                   sheet_name: str = "pairWirelessSwitchUnit",
                                   target_columns: List[str] = None,
                                   use_chunking: bool = True) -> Dict[str, Any]:
        """
        优化版Excel文件处理

        Args:
            file_path: Excel文件路径
            sheet_name: 工作表名称
            target_columns: 目标列名列表
            use_chunking: 是否使用分块处理

        Returns:
            Dict: 处理结果
        """
        if target_columns is None:
            target_columns = ["リクエスト", "パラメータ", "レスポンス"]

        start_time = time.time()
        initial_memory = self._get_memory_usage()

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
                "optimization_stats": self.processing_stats.copy(),
                "data_quality": {
                    "empty_request_rows": 0,
                    "empty_param_rows": 0,
                    "empty_response_rows": 0
                }
            }
        }

        try:
            # 文件大小检查
            file_size = os.path.getsize(file_path)
            result["metadata"]["file_size"] = file_size

            # 根据文件大小决定处理策略
            if file_size > 50 * 1024 * 1024:  # 50MB以上使用分块处理
                use_chunking = True
                logger.info(f"大文件检测 ({file_size/1024/1024:.1f}MB)，启用分块处理")

            if use_chunking:
                result = self._process_with_chunking(file_path, sheet_name, target_columns, result)
            else:
                result = self._process_standard(file_path, sheet_name, target_columns, result)

            # 计算最终统计
            processing_time = time.time() - start_time
            result["metadata"]["processing_time"] = f"{processing_time:.3f}秒"

            peak_memory = max(initial_memory, self.processing_stats["peak_memory_mb"])
            result["metadata"]["optimization_stats"]["peak_memory_mb"] = peak_memory
            result["metadata"]["optimization_stats"]["memory_saved_mb"] = peak_memory - initial_memory

            result["success"] = len(result["errors"]) == 0

        except Exception as e:
            error_msg = f"优化处理异常: {str(e)}"
            result["errors"].append(error_msg)
            logger.error(error_msg, exc_info=True)

        return result

    def _process_with_chunking(self, file_path: str, sheet_name: str,
                              target_columns: List[str], result: Dict[str, Any]) -> Dict[str, Any]:
        """分块处理大文件"""
        logger.info(f"开始分块处理，块大小: {self.chunk_size}")

        try:
            # 使用pandas的chunksize功能（如果支持）
            # 注意：Excel文件不支持直接的chunksize读取，这里模拟分块处理
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            result["total_rows"] = len(df)

            total_chunks = (len(df) + self.chunk_size - 1) // self.chunk_size
            logger.info(f"总行数: {len(df)}, 分为 {total_chunks} 个块")

            for chunk_idx in range(total_chunks):
                start_row = chunk_idx * self.chunk_size
                end_row = min(start_row + self.chunk_size, len(df))
                chunk_df = df.iloc[start_row:end_row]

                chunk_start_time = time.time()

                # 处理当前块
                chunk_data = self._process_chunk(chunk_df, target_columns, start_row, result)
                result["data"].extend(chunk_data)

                # 更新统计信息
                chunk_time = time.time() - chunk_start_time
                self.processing_stats["processing_time_per_chunk"].append(chunk_time)

                # 内存检查和清理
                current_memory = self._get_memory_usage()
                self.processing_stats["peak_memory_mb"] = max(
                    self.processing_stats["peak_memory_mb"], current_memory
                )

                if current_memory > self.memory_threshold_mb:
                    logger.warning(f"内存使用过高 ({current_memory}MB)，执行垃圾回收")
                    gc.collect()
                    self.processing_stats["total_gc_runs"] += 1

                logger.info(f"处理块 {chunk_idx + 1}/{total_chunks} 完成，用时: {chunk_time:.3f}秒")

        except Exception as e:
            result["errors"].append(f"分块处理失败: {str(e)}")

        return result

    def _process_standard(self, file_path: str, sheet_name: str,
                         target_columns: List[str], result: Dict[str, Any]) -> Dict[str, Any]:
        """标准处理模式"""
        df = pd.read_excel(file_path, sheet_name=sheet_name)
        result["total_rows"] = len(df)

        # 直接处理整个DataFrame
        result["data"] = self._process_chunk(df, target_columns, 0, result)

        return result

    def _process_chunk(self, df: pd.DataFrame, target_columns: List[str],
                      start_offset: int, result: Dict[str, Any]) -> List[Dict[str, str]]:
        """处理数据块"""
        processed_data = []

        for index, row in df.iterrows():
            try:
                row_data = self._extract_and_clean_row(row, target_columns, start_offset + index + 1)

                # 检查空行
                if self._is_empty_row(row_data):
                    result["skipped_rows"] += 1
                    self._update_quality_stats(row_data, result["metadata"]["data_quality"])
                    continue

                processed_data.append(row_data)
                result["processed_rows"] += 1

            except Exception as e:
                error_msg = f"处理第{start_offset + index + 1}行时出错: {str(e)}"
                result["errors"].append(error_msg)
                logger.error(error_msg)

        return processed_data

    def _extract_and_clean_row(self, row: pd.Series, target_columns: List[str], row_index: int) -> Dict[str, str]:
        """提取并清洗单行数据"""
        row_data = {"row_index": row_index}

        for i, col in enumerate(target_columns):
            if i < 3:  # request, parameters, response
                key = ["request", "parameters", "response"][i]
                row_data[key] = self._clean_cell_value(row, col)

        return row_data

    def _clean_cell_value(self, row: pd.Series, column_name: str) -> str:
        """清洗单元格值"""
        try:
            value = row[column_name]
            if pd.isna(value):
                return ""
            return str(value).strip()
        except (KeyError, AttributeError):
            return ""

    def _is_empty_row(self, row_data: Dict[str, str]) -> bool:
        """检查是否为空行"""
        return not any(row_data.get(col, "").strip() for col in ["request", "parameters", "response"])

    def _update_quality_stats(self, row_data: Dict[str, str], quality_stats: Dict[str, int]):
        """更新质量统计"""
        if not row_data.get("request", "").strip():
            quality_stats["empty_request_rows"] += 1
        if not row_data.get("parameters", "").strip():
            quality_stats["empty_param_rows"] += 1
        if not row_data.get("response", "").strip():
            quality_stats["empty_response_rows"] += 1

    def _clean_text(self, text: str) -> str:
        """清洗文本"""
        if not text:
            return ""

        import re
        text = str(text).strip()
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def _get_memory_usage(self) -> float:
        """获取当前内存使用量(MB)"""
        try:
            process = psutil.Process(os.getpid())
            return process.memory_info().rss / 1024 / 1024
        except:
            return 0.0


class EnhancedErrorHandler:
    """增强的错误处理器"""

    def __init__(self):
        self.error_categories = {
            "file_errors": ["文件不存在", "文件格式错误", "权限不足"],
            "excel_errors": ["工作表不存在", "列不存在", "数据格式错误"],
            "processing_errors": ["内存不足", "数据处理异常", "类型转换错误"],
            "system_errors": ["磁盘空间不足", "系统资源不足"]
        }

    def categorize_error(self, error_message: str) -> str:
        """错误分类"""
        for category, keywords in self.error_categories.items():
            for keyword in keywords:
                if keyword in error_message:
                    return category
        return "unknown_errors"

    def get_error_recovery_suggestion(self, error_message: str) -> str:
        """获取错误恢复建议"""
        category = self.categorize_error(error_message)

        suggestions = {
            "file_errors": "请检查文件路径是否正确，确保文件存在且有读取权限",
            "excel_errors": "请检查Excel文件格式，确认工作表和列名是否正确",
            "processing_errors": "尝试使用分块处理模式或增加内存限制",
            "system_errors": "检查磁盘空间和系统资源，关闭其他程序重试",
            "unknown_errors": "查看详细错误信息，联系技术支持"
        }

        return suggestions.get(category, "未知错误类型")

    def create_detailed_error_report(self, errors: List[str]) -> Dict[str, Any]:
        """创建详细错误报告"""
        categorized_errors = {}
        recovery_suggestions = {}

        for error in errors:
            category = self.categorize_error(error)
            if category not in categorized_errors:
                categorized_errors[category] = []
            categorized_errors[category].append(error)

            if category not in recovery_suggestions:
                recovery_suggestions[category] = self.get_error_recovery_suggestion(error)

        return {
            "total_errors": len(errors),
            "categorized_errors": categorized_errors,
            "recovery_suggestions": recovery_suggestions,
            "error_summary": {category: len(errors) for category, errors in categorized_errors.items()}
        }


# 性能监控装饰器
def monitor_performance(func):
    """性能监控装饰器"""
    def wrapper(*args, **kwargs):
        start_time = time.time()
        start_memory = 0

        try:
            # 获取开始内存
            process = psutil.Process(os.getpid())
            start_memory = process.memory_info().rss / 1024 / 1024

            # 执行函数
            result = func(*args, **kwargs)

            # 计算性能指标
            end_time = time.time()
            end_memory = process.memory_info().rss / 1024 / 1024

            performance_info = {
                "execution_time": end_time - start_time,
                "memory_used": end_memory - start_memory,
                "peak_memory": end_memory
            }

            # 将性能信息添加到结果中
            if isinstance(result, dict) and "metadata" in result:
                result["metadata"]["performance"] = performance_info

            return result

        except Exception as e:
            logger.error(f"性能监控异常: {str(e)}")
            raise

    return wrapper


# 使用示例
def create_optimized_processor() -> OptimizedExcelProcessor:
    """创建优化的Excel处理器"""
    return OptimizedExcelProcessor(
        chunk_size=1000,
        memory_threshold_mb=500
    )


# 便捷的优化处理函数
@monitor_performance
def process_excel_file_optimized(file_path: str,
                                sheet_name: str = "pairWirelessSwitchUnit",
                                target_columns: List[str] = None,
                                use_chunking: bool = True) -> Dict[str, Any]:
    """
    优化的Excel文件处理函数

    Args:
        file_path: Excel文件路径
        sheet_name: 工作表名称
        target_columns: 目标列名列表
        use_chunking: 是否使用分块处理

    Returns:
        Dict: 处理结果，包含性能统计信息
    """
    processor = create_optimized_processor()
    result = processor.process_excel_file_optimized(
        file_path=file_path,
        sheet_name=sheet_name,
        target_columns=target_columns,
        use_chunking=use_chunking
    )

    # 添加增强的错误处理
    if result["errors"]:
        error_handler = EnhancedErrorHandler()
        error_report = error_handler.create_detailed_error_report(result["errors"])
        result["metadata"]["error_analysis"] = error_report

    return result