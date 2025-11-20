"""
结果验证器
负责验证生成的测试用例结果的有效性和完整性
"""

import os
import json
from typing import List, Dict, Any, Optional, Set
import re

from .formatter import ResultFormatter


class ResultValidator:
    """结果验证器"""

    def __init__(self, test_cases: List[Dict[str, Any]], metadata: Dict[str, Any] = None):
        self.test_cases = test_cases
        self.metadata = metadata or {}
        self.validation_errors = []
        self.validation_warnings = []

    def validate_all(self) -> Dict[str, Any]:
        """
        执行所有验证

        Returns:
            Dict: 验证结果
        """
        results = {
            "overall_valid": True,
            "errors": [],
            "warnings": [],
            "validation_details": {}
        }

        # 基础验证
        basic_result = self.validate_basic_structure()
        results["validation_details"]["basic_structure"] = basic_result
        if not basic_result["valid"]:
            results["overall_valid"] = False

        # 内容验证
        content_result = self.validate_content()
        results["validation_details"]["content"] = content_result
        if not content_result["valid"]:
            results["overall_valid"] = False

        # 一致性验证
        consistency_result = self.validate_consistency()
        results["validation_details"]["consistency"] = consistency_result
        if not consistency_result["valid"]:
            results["overall_valid"] = False

        # 质量验证
        quality_result = self.validate_quality()
        results["validation_details"]["quality"] = quality_result
        if not quality_result["valid"]:
            results["overall_valid"] = False

        # 收集所有错误和警告
        for detail in results["validation_details"].values():
            results["errors"].extend(detail.get("errors", []))
            results["warnings"].extend(detail.get("warnings", []))

        results["total_errors"] = len(results["errors"])
        results["total_warnings"] = len(results["warnings"])

        return results

    def validate_basic_structure(self) -> Dict[str, Any]:
        """验证基础结构"""
        result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }

        # 检查是否有测试用例
        if not self.test_cases:
            result["valid"] = False
            result["errors"].append("没有测试用例数据")
            return result

        # 检查必需字段
        required_fields = ["id", "name", "method", "endpoint", "parameters", "expected_response", "validation_rules"]
        for i, test_case in enumerate(self.test_cases):
            for field in required_fields:
                if field not in test_case:
                    result["valid"] = False
                    result["errors"].append(f"测试用例 {i+1} 缺少必需字段: {field}")

        # 检查ID唯一性
        ids = [test_case.get("id") for test_case in self.test_cases]
        if len(ids) != len(set(ids)):
            result["valid"] = False
            result["errors"].append("测试用例ID不唯一")

        return result

    def validate_content(self) -> Dict[str, Any]:
        """验证内容有效性"""
        result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }

        for i, test_case in enumerate(self.test_cases):
            # 验证HTTP方法
            method = test_case.get("method", "").upper()
            valid_methods = ["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"]
            if method not in valid_methods:
                result["warnings"].append(f"测试用例 {i+1} 使用了非标准HTTP方法: {method}")

            # 验证端点
            endpoint = test_case.get("endpoint", "")
            if not endpoint:
                result["warnings"].append(f"测试用例 {i+1} 端点为空")
            elif not (endpoint.startswith("/") or endpoint.startswith("http")):
                result["warnings"].append(f"测试用例 {i+1} 端点格式可能不正确: {endpoint}")

            # 验证状态码
            status_code = test_case.get("expected_response", {}).get("status_code")
            if status_code and not (100 <= status_code <= 599):
                result["errors"].append(f"测试用例 {i+1} 状态码无效: {status_code}")

            # 验证参数结构
            parameters = test_case.get("parameters", {})
            required_param_types = ["query_params", "body_params", "headers", "path_params"]
            for param_type in required_param_types:
                if param_type not in parameters:
                    result["warnings"].append(f"测试用例 {i+1} 缺少参数类型: {param_type}")

            # 验证验证规则
            validation_rules = test_case.get("validation_rules", [])
            if not validation_rules:
                result["warnings"].append(f"测试用例 {i+1} 没有验证规则")
            else:
                for j, rule in enumerate(validation_rules):
                    if "type" not in rule:
                        result["errors"].append(f"测试用例 {i+1} 验证规则 {j+1} 缺少类型")

        return result

    def validate_consistency(self) -> Dict[str, Any]:
        """验证一致性"""
        result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }

        if not self.test_cases:
            return result

        # 检查命名一致性
        name_patterns = {}
        for test_case in self.test_cases:
            name = test_case.get("name", "")
            if name:
                # 提取命名模式
                pattern = re.sub(r'\d+', '', name).strip()
                if pattern not in name_patterns:
                    name_patterns[pattern] = 0
                name_patterns[pattern] += 1

        if len(name_patterns) > 1:
            result["warnings"].append(f"发现多种命名模式: {list(name_patterns.keys())}")

        # 检查参数一致性
        param_fields = set()
        for test_case in self.test_cases:
            query_params = test_case.get("parameters", {}).get("query_params", {})
            param_fields.update(query_params.keys())

        if len(param_fields) > 20:  # 假设参数字段过多可能表示不一致
            result["warnings"].append(f"发现大量不同的参数字段: {len(param_fields)}个")

        return result

    def validate_quality(self) -> Dict[str, Any]:
        """验证质量"""
        result = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "quality_metrics": {}
        }

        if not self.test_cases:
            return result

        total_cases = len(self.test_cases)

        # 计算质量指标
        cases_with_description = sum(1 for tc in self.test_cases if tc.get("description", "").strip())
        cases_with_params = sum(1 for tc in self.test_cases if any(tc.get("parameters", {}).values()))
        cases_with_rules = sum(1 for tc in self.test_cases if tc.get("validation_rules"))

        result["quality_metrics"] = {
            "description_coverage": cases_with_description / total_cases,
            "parameter_coverage": cases_with_params / total_cases,
            "validation_coverage": cases_with_rules / total_cases,
            "avg_rules_per_case": sum(len(tc.get("validation_rules", [])) for tc in self.test_cases) / total_cases
        }

        # 质量警告
        if result["quality_metrics"]["description_coverage"] < 0.5:
            result["warnings"].append("描述覆盖率较低(小于50%)")

        if result["quality_metrics"]["validation_coverage"] < 0.8:
            result["warnings"].append("验证规则覆盖率较低(小于80%)")

        if result["quality_metrics"]["avg_rules_per_case"] < 1:
            result["warnings"].append("平均验证规则数量较少(小于1)")

        return result

    def validate_file_output(self, file_path: str) -> Dict[str, Any]:
        """
        验证文件输出

        Args:
            file_path: 文件路径

        Returns:
            Dict: 验证结果
        """
        result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }

        # 检查文件是否存在
        if not os.path.exists(file_path):
            result["valid"] = False
            result["errors"].append(f"文件不存在: {file_path}")
            return result

        # 检查文件大小
        file_size = os.path.getsize(file_path)
        if file_size == 0:
            result["valid"] = False
            result["errors"].append("文件为空")
            return result

        # 根据文件扩展名验证内容
        if file_path.lower().endswith('.json'):
            return self._validate_json_file(file_path)
        elif file_path.lower().endswith('.xml'):
            return self._validate_xml_file(file_path)
        elif file_path.lower().endswith('.csv'):
            return self._validate_csv_file(file_path)

        return result

    def _validate_json_file(self, file_path: str) -> Dict[str, Any]:
        """验证JSON文件"""
        result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 验证JSON结构
            if not isinstance(data, dict):
                result["valid"] = False
                result["errors"].append("JSON根节点不是对象")
                return result

            if "test_cases" not in data:
                result["valid"] = False
                result["errors"].append("JSON缺少test_cases字段")
                return result

            if not isinstance(data["test_cases"], list):
                result["valid"] = False
                result["errors"].append("test_cases字段不是数组")
                return result

        except json.JSONDecodeError as e:
            result["valid"] = False
            result["errors"].append(f"JSON格式错误: {str(e)}")
        except Exception as e:
            result["valid"] = False
            result["errors"].append(f"读取文件失败: {str(e)}")

        return result

    def _validate_xml_file(self, file_path: str) -> Dict[str, Any]:
        """验证XML文件"""
        result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }

        try:
            import xml.etree.ElementTree as ET
            ET.parse(file_path)
        except ET.ParseError as e:
            result["valid"] = False
            result["errors"].append(f"XML格式错误: {str(e)}")
        except Exception as e:
            result["valid"] = False
            result["errors"].append(f"读取XML文件失败: {str(e)}")

        return result

    def _validate_csv_file(self, file_path: str) -> Dict[str, Any]:
        """验证CSV文件"""
        result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }

        try:
            import csv
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                rows = list(reader)

            if len(rows) < 2:  # 至少有标题行和一行数据
                result["warnings"].append("CSV文件数据行数较少")

        except Exception as e:
            result["valid"] = False
            result["errors"].append(f"读取CSV文件失败: {str(e)}")

        return result

    def get_validation_summary(self) -> Dict[str, Any]:
        """获取验证摘要"""
        full_validation = self.validate_all()

        return {
            "total_test_cases": len(self.test_cases),
            "validation_passed": full_validation["overall_valid"],
            "total_errors": full_validation["total_errors"],
            "total_warnings": full_validation["total_warnings"],
            "validation_summary": "通过" if full_validation["overall_valid"] else "失败",
            "recommendation": self._get_recommendation(full_validation)
        }

    def _get_recommendation(self, validation_result: Dict[str, Any]) -> str:
        """获取改进建议"""
        if validation_result["overall_valid"]:
            if validation_result["total_warnings"] == 0:
                return "验证通过，质量良好"
            else:
                return f"验证通过，但有{validation_result['total_warnings']}个警告需要注意"
        else:
            return f"验证失败，需要修复{validation_result['total_errors']}个错误"