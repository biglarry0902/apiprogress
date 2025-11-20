"""
Excel文件读取模块
用于读取api.xlsx文件并提取API测试用例数据
"""

import pandas as pd
from typing import List, Dict, Any, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ExcelReader:
    """Excel文件读取器"""

    def __init__(self, file_path: str):
        self.file_path = file_path
        self.data: Optional[pd.DataFrame] = None

    def load_excel(self, sheet_name: str = 'pairWirelessSwitchUnit') -> bool:
        """
        加载Excel文件

        Args:
            sheet_name: 工作表名称

        Returns:
            bool: 加载成功返回True
        """
        try:
            # 首先检查工作表是否存在
            xl = pd.ExcelFile(self.file_path)
            if sheet_name not in xl.sheet_names:
                logger.error(f"工作表 '{sheet_name}' 不存在")
                logger.info(f"可用的工作表: {xl.sheet_names}")
                return False

            # 读取数据
            self.data = pd.read_excel(self.file_path, sheet_name=sheet_name)
            logger.info(f"成功加载工作表 '{sheet_name}', 数据形状: {self.data.shape}")
            logger.info(f"列名: {list(self.data.columns)}")
            return True

        except Exception as e:
            logger.error(f"加载Excel文件失败: {e}")
            return False

    def get_target_columns(self) -> List[str]:
        """
        获取关心的列名

        Returns:
            List[str]: 找到的目标列名列表
        """
        if self.data is None:
            logger.error("数据未加载，请先调用load_excel()")
            return []

        target_columns = ['リクエスト', 'パラメータ', 'レスポンス']
        existing_columns = []

        for col in target_columns:
            if col in self.data.columns:
                existing_columns.append(col)
                logger.info(f"找到目标列: {col}")
            else:
                logger.warning(f"未找到目标列: {col}")

        if not existing_columns:
            logger.warning("未找到任何目标列")
            logger.info(f"可用列: {list(self.data.columns)}")

        return existing_columns

    def extract_test_cases(self) -> List[Dict[str, Any]]:
        """
        提取API测试用例数据

        Returns:
            List[Dict]: 测试用例列表
        """
        if self.data is None:
            logger.error("数据未加载，请先调用load_excel()")
            return []

        target_columns = self.get_target_columns()
        if not target_columns:
            return []

        test_cases = []

        # 过滤掉所有目标列都为空的行
        filtered_data = self.data.dropna(subset=target_columns, how='all')

        for index, row in filtered_data.iterrows():
            test_case = {
                'id': index + 1,  # 使用行号作为ID
                'request': self._clean_text(row.get('リクエスト', '')),
                'parameters': self._clean_text(row.get('パラメータ', '')),
                'response': self._clean_text(row.get('レスポンス', ''))
            }

            # 只有当至少有一个字段不为空时才添加
            if any(test_case[field] for field in ['request', 'parameters', 'response']):
                test_cases.append(test_case)

        logger.info(f"提取到 {len(test_cases)} 个测试用例")
        return test_cases

    def _clean_text(self, text: Any) -> str:
        """
        清理文本数据

        Args:
            text: 原始文本

        Returns:
            str: 清理后的文本
        """
        if pd.isna(text):
            return ""

        # 转换为字符串并去除前后空白
        text = str(text).strip()

        # 替换常见的空白字符
        text = text.replace('\n', ' ').replace('\r', ' ').replace('\t', ' ')

        # 去除多余的空格
        while '  ' in text:
            text = text.replace('  ', ' ')

        return text

    def get_data_summary(self) -> Dict[str, Any]:
        """
        获取数据摘要信息

        Returns:
            Dict: 数据摘要
        """
        if self.data is None:
            return {"error": "数据未加载"}

        target_columns = self.get_target_columns()

        summary = {
            "total_rows": len(self.data),
            "total_columns": len(self.data.columns),
            "target_columns": target_columns,
            "non_null_counts": {},
            "data_types": {}
        }

        if target_columns:
            for col in target_columns:
                summary["non_null_counts"][col] = self.data[col].count()
                summary["data_types"][col] = str(self.data[col].dtype)

        return summary