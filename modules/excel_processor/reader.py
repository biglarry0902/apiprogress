"""
Excel文件读取器
负责从Excel文件中读取原始数据
"""

import pandas as pd
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class ExcelReader:
    """Excel文件读取器"""

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.data: Optional[pd.DataFrame] = None
        self.workbook: Optional[pd.ExcelFile] = None

    def load_workbook(self) -> bool:
        """
        加载Excel工作簿

        Returns:
            bool: 加载成功返回True
        """
        try:
            self.workbook = pd.ExcelFile(self.file_path)
            logger.info(f"成功加载Excel工作簿: {self.file_path}")
            logger.info(f"可用工作表: {self.workbook.sheet_names}")
            return True
        except Exception as e:
            logger.error(f"加载Excel工作簿失败: {e}")
            return False

    def load_sheet(self, sheet_name: str) -> bool:
        """
        加载指定工作表

        Args:
            sheet_name: 工作表名称

        Returns:
            bool: 加载成功返回True
        """
        try:
            if not self.workbook:
                if not self.load_workbook():
                    return False

            if sheet_name not in self.workbook.sheet_names:
                logger.error(f"工作表 '{sheet_name}' 不存在")
                logger.info(f"可用工作表: {self.workbook.sheet_names}")
                return False

            self.data = pd.read_excel(self.file_path, sheet_name=sheet_name)
            logger.info(f"成功加载工作表 '{sheet_name}', 数据形状: {self.data.shape}")
            logger.info(f"列名: {list(self.data.columns)}")
            return True

        except Exception as e:
            logger.error(f"加载工作表失败: {e}")
            return False

    def get_sheet_names(self) -> List[str]:
        """
        获取所有工作表名称

        Returns:
            List[str]: 工作表名称列表
        """
        if not self.workbook:
            if not self.load_workbook():
                return []
        return self.workbook.sheet_names

    def get_column_names(self) -> List[str]:
        """
        获取当前工作表的列名

        Returns:
            List[str]: 列名列表
        """
        if self.data is None:
            logger.warning("数据未加载，请先调用load_sheet()")
            return []
        return list(self.data.columns)

    def get_data_shape(self) -> tuple:
        """
        获取数据形状

        Returns:
            tuple: (行数, 列数)
        """
        if self.data is None:
            return (0, 0)
        return self.data.shape

    def get_data_info(self) -> Dict[str, Any]:
        """
        获取数据基本信息

        Returns:
            Dict: 数据信息
        """
        if self.data is None:
            return {"error": "数据未加载"}

        return {
            "file_path": self.file_path,
            "sheet_names": self.get_sheet_names(),
            "current_sheet_shape": self.get_data_shape(),
            "column_names": self.get_column_names(),
            "data_types": self.data.dtypes.to_dict(),
            "non_null_counts": self.data.count().to_dict()
        }