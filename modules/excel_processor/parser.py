"""
Excel数据解析器
负责解析Excel中的API测试用例数据
"""

import pandas as pd
from typing import List, Dict, Any, Optional
import re
import json

from .reader import ExcelReader


class DataParser:
    """Excel数据解析器"""

    def __init__(self, excel_reader: ExcelReader):
        self.reader = excel_reader
        self.target_columns = ['リクエスト', 'パラメータ', 'レスポンス']

    def find_target_columns(self) -> List[str]:
        """
        查找目标列

        Returns:
            List[str]: 找到的目标列名列表
        """
        if self.reader.data is None:
            logger.error("数据未加载")
            return []

        available_columns = self.reader.get_column_names()
        found_columns = []

        for target_col in self.target_columns:
            if target_col in available_columns:
                found_columns.append(target_col)
                logger.info(f"找到目标列: {target_col}")
            else:
                logger.warning(f"未找到目标列: {target_col}")

        return found_columns

    def extract_raw_data(self) -> List[Dict[str, Any]]:
        """
        提取原始数据

        Returns:
            List[Dict]: 原始数据列表
        """
        if self.reader.data is None:
            logger.error("数据未加载")
            return []

        target_columns = self.find_target_columns()
        if not target_columns:
            logger.error("未找到任何目标列")
            return []

        raw_data = []

        # 过滤掉所有目标列都为空的行
        df = self.reader.data.dropna(subset=target_columns, how='all')

        for index, row in df.iterrows():
            data_row = {
                'row_index': index,
                'id': index + 1
            }

            for col in target_columns:
                data_row[col.lower().replace('リ', 'request').replace('パ', 'parameters').replace('レ', 'response')] = \
                    self._clean_cell_value(row.get(col))

            # 只有当至少有一个字段不为空时才添加
            if any(data_row.get(field, '') for field in ['request', 'parameters', 'response']):
                raw_data.append(data_row)

        logger.info(f"提取到 {len(raw_data)} 条原始数据")
        return raw_data

    def _clean_cell_value(self, value: Any) -> str:
        """
        清理单元格值

        Args:
            value: 原始值

        Returns:
            str: 清理后的值
        """
        if pd.isna(value):
            return ""

        # 转换为字符串
        text = str(value).strip()

        # 替换换行符和制表符
        text = re.sub(r'\s+', ' ', text)

        # 去除首尾空格
        text = text.strip()

        return text

    def parse_request_data(self, request_text: str) -> Dict[str, Any]:
        """
        解析请求数据

        Args:
            request_text: 请求文本

        Returns:
            Dict: 解析后的请求数据
        """
        if not request_text:
            return {"method": "GET", "endpoint": "", "description": ""}

        # 尝试提取HTTP方法
        methods = ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS']
        method = "GET"
        endpoint = ""
        description = request_text

        for m in methods:
            if request_text.upper().startswith(m):
                method = m
                remaining = request_text[len(m):].strip()
                if remaining:
                    # 提取端点
                    endpoint_match = re.search(r'(/[^\s]*)|(https?://[^\s]*)', remaining)
                    if endpoint_match:
                        endpoint = endpoint_match.group(1) or endpoint_match.group(2)
                description = remaining
                break

        # 如果没有找到方法，尝试从文本中提取URL
        if not endpoint:
            url_pattern = r'https?://[^\s]+|/[^\s]*'
            urls = re.findall(url_pattern, request_text)
            if urls:
                endpoint = urls[0]

        return {
            "method": method,
            "endpoint": endpoint,
            "description": description
        }

    def parse_parameters(self, params_text: str) -> Dict[str, Any]:
        """
        解析参数

        Args:
            params_text: 参数文本

        Returns:
            Dict: 解析后的参数
        """
        params = {
            "query_params": {},
            "body_params": {},
            "headers": {},
            "path_params": {}
        }

        if not params_text:
            return params

        # 尝试解析JSON
        try:
            if params_text.strip().startswith('{') or params_text.strip().startswith('['):
                json_data = json.loads(params_text)
                if isinstance(json_data, dict):
                    params["body_params"] = json_data
                return params
        except json.JSONDecodeError:
            pass

        # 解析键值对
        lines = params_text.split('\n')
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue

            # 尝试不同的分隔符
            for sep in ['=', ':', '：']:
                if sep in line:
                    key, value = line.split(sep, 1)
                    key = key.strip()
                    value = value.strip().strip('"\'')

                    # 分类参数
                    if key.lower() in ['content-type', 'authorization', 'accept']:
                        params["headers"][key] = value
                    elif key.startswith('{') or ':' in key:
                        params["query_params"][key] = value
                    else:
                        params["query_params"][key] = value
                    break

        return params

    def parse_response(self, response_text: str) -> Dict[str, Any]:
        """
        解析响应数据

        Args:
            response_text: 响应文本

        Returns:
            Dict: 解析后的响应数据
        """
        response = {
            "status_code": 200,
            "body": {},
            "headers": {}
        }

        if not response_text:
            return response

        # 提取状态码
        status_match = re.search(r'(\d{3})', response_text)
        if status_match:
            status_code = int(status_match.group(1))
            if 100 <= status_code <= 599:
                response["status_code"] = status_code

        # 提取JSON响应
        try:
            json_pattern = r'\{.*\}|\[.*\]'
            json_match = re.search(json_pattern, response_text, re.DOTALL)
            if json_match:
                json_data = json.loads(json_match.group())
                response["body"] = json_data
        except json.JSONDecodeError:
            response["body"] = {"text": response_text}

        return response

    def get_processing_summary(self) -> Dict[str, Any]:
        """
        获取处理摘要

        Returns:
            Dict: 处理摘要
        """
        target_columns = self.find_target_columns()

        summary = {
            "total_rows": self.reader.get_data_shape()[0],
            "target_columns": target_columns,
            "found_columns_count": len(target_columns),
            "expected_columns": self.target_columns,
            "processing_status": "completed" if target_columns else "failed"
        }

        if target_columns and self.reader.data is not None:
            # 统计非空数据
            non_null_counts = {}
            for col in target_columns:
                non_null_counts[col] = self.reader.data[col].count()
            summary["non_null_counts"] = non_null_counts

        return summary