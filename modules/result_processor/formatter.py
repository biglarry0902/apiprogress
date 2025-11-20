"""
结果格式化器
负责将生成的测试用例格式化为不同的输出格式
"""

import json
from typing import List, Dict, Any, Optional
from datetime import datetime
import xml.etree.ElementTree as ET
from xml.dom import minidom
import csv
import io


class ResultFormatter:
    """结果格式化器"""

    def __init__(self, test_cases: List[Dict[str, Any]], metadata: Dict[str, Any] = None):
        self.test_cases = test_cases
        self.metadata = metadata or {}

    def format_json(self, indent: int = 2, ensure_ascii: bool = False) -> str:
        """
        格式化为JSON字符串

        Args:
            indent: 缩进空格数
            ensure_ascii: 是否确保ASCII编码

        Returns:
            str: JSON格式字符串
        """
        result = {
            "metadata": self._get_enhanced_metadata(),
            "test_cases": self.test_cases
        }

        return json.dumps(result, indent=indent, ensure_ascii=ensure_ascii, default=str)

    def format_xml(self) -> str:
        """
        格式化为XML字符串

        Returns:
            str: XML格式字符串
        """
        # 创建根元素
        root = ET.Element("test_cases")

        # 添加元数据
        metadata_elem = ET.SubElement(root, "metadata")
        for key, value in self._get_enhanced_metadata().items():
            meta_elem = ET.SubElement(metadata_elem, key)
            meta_elem.text = str(value)

        # 添加测试用例
        for test_case in self.test_cases:
            case_elem = ET.SubElement(root, "test_case")
            case_elem.set("id", str(test_case["id"]))

            # 基本信息
            ET.SubElement(case_elem, "name").text = test_case["name"]
            ET.SubElement(case_elem, "description").text = test_case["description"]
            ET.SubElement(case_elem, "method").text = test_case["method"]
            ET.SubElement(case_elem, "endpoint").text = test_case["endpoint"]

            # 参数
            params_elem = ET.SubElement(case_elem, "parameters")
            for param_type, param_data in test_case["parameters"].items():
                if param_data:
                    param_elem = ET.SubElement(params_elem, param_type)
                    for key, value in param_data.items():
                        item_elem = ET.SubElement(param_elem, "item")
                        item_elem.set("key", key)
                        item_elem.text = str(value)

            # 期望响应
            response_elem = ET.SubElement(case_elem, "expected_response")
            ET.SubElement(response_elem, "status_code").text = str(test_case["expected_response"]["status_code"])

            # 响应体
            body_elem = ET.SubElement(response_elem, "body")
            body_elem.text = json.dumps(test_case["expected_response"]["body"], ensure_ascii=False)

            # 验证规则
            rules_elem = ET.SubElement(case_elem, "validation_rules")
            for rule in test_case["validation_rules"]:
                rule_elem = ET.SubElement(rules_elem, "rule")
                rule_elem.set("type", rule["type"])
                rule_elem.set("expected", str(rule.get("expected", "")))
                rule_elem.text = rule["description"]

        # 美化XML
        rough_string = ET.tostring(root, encoding='unicode')
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ")

    def format_csv(self) -> str:
        """
        格式化为CSV字符串

        Returns:
            str: CSV格式字符串
        """
        output = io.StringIO()

        # 定义CSV字段
        fieldnames = [
            'id', 'name', 'description', 'method', 'endpoint',
            'query_params', 'body_params', 'headers', 'expected_status_code',
            'expected_response_body', 'validation_rules'
        ]

        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()

        for test_case in self.test_cases:
            row = {
                'id': test_case['id'],
                'name': test_case['name'],
                'description': test_case['description'],
                'method': test_case['method'],
                'endpoint': test_case['endpoint'],
                'query_params': json.dumps(test_case['parameters']['query_params'], ensure_ascii=False),
                'body_params': json.dumps(test_case['parameters']['body_params'], ensure_ascii=False),
                'headers': json.dumps(test_case['parameters']['headers'], ensure_ascii=False),
                'expected_status_code': test_case['expected_response']['status_code'],
                'expected_response_body': json.dumps(test_case['expected_response']['body'], ensure_ascii=False),
                'validation_rules': json.dumps(test_case['validation_rules'], ensure_ascii=False)
            }
            writer.writerow(row)

        return output.getvalue()

    def format_markdown(self) -> str:
        """
        格式化为Markdown字符串

        Returns:
            str: Markdown格式字符串
        """
        md_lines = []

        # 标题
        md_lines.append("# API测试用例报告")
        md_lines.append("")

        # 元数据
        metadata = self._get_enhanced_metadata()
        md_lines.append("## 元数据")
        md_lines.append("")
        for key, value in metadata.items():
            md_lines.append(f"- **{key}**: {value}")
        md_lines.append("")

        # 测试用例
        md_lines.append(f"## 测试用例 ({len(self.test_cases)}个)")
        md_lines.append("")

        for i, test_case in enumerate(self.test_cases, 1):
            md_lines.append(f"### {i}. {test_case['name']}")
            md_lines.append("")
            md_lines.append(f"**描述**: {test_case['description']}")
            md_lines.append("")
            md_lines.append(f"**方法**: `{test_case['method']}`")
            md_lines.append("")
            md_lines.append(f"**端点**: `{test_case['endpoint']}`")
            md_lines.append("")

            # 参数
            md_lines.append("**参数**:")
            md_lines.append("")
            for param_type, param_data in test_case['parameters'].items():
                if param_data:
                    md_lines.append(f"- {param_type}: `{json.dumps(param_data, ensure_ascii=False)}`")
            md_lines.append("")

            # 期望响应
            md_lines.append("**期望响应**:")
            md_lines.append("")
            md_lines.append(f"- 状态码: `{test_case['expected_response']['status_code']}`")
            md_lines.append(f"- 响应体: ```json\n{json.dumps(test_case['expected_response']['body'], ensure_ascii=False, indent=2)}\n```")
            md_lines.append("")

            # 验证规则
            md_lines.append("**验证规则**:")
            md_lines.append("")
            for rule in test_case['validation_rules']:
                md_lines.append(f"- {rule['description']}")
            md_lines.append("")

        return "\n".join(md_lines)

    def format_summary(self) -> Dict[str, Any]:
        """
        格式化为摘要信息

        Returns:
            Dict: 摘要信息
        """
        if not self.test_cases:
            return {"error": "没有测试用例数据"}

        # 统计信息
        methods = {}
        status_codes = {}
        total_rules = 0

        for test_case in self.test_cases:
            # 统计HTTP方法
            method = test_case['method']
            methods[method] = methods.get(method, 0) + 1

            # 统计状态码
            status_code = test_case['expected_response']['status_code']
            status_codes[status_code] = status_codes.get(status_code, 0) + 1

            # 统计验证规则
            total_rules += len(test_case['validation_rules'])

        return {
            "total_test_cases": len(self.test_cases),
            "http_methods": methods,
            "status_codes": status_codes,
            "total_validation_rules": total_rules,
            "average_rules_per_case": total_rules / len(self.test_cases),
            "generation_time": self.metadata.get("generated_at"),
            "source_file": self.metadata.get("source_file"),
            "generator_version": self.metadata.get("version", "2.0")
        }

    def _get_enhanced_metadata(self) -> Dict[str, Any]:
        """获取增强的元数据"""
        base_metadata = {
            "total_test_cases": len(self.test_cases),
            "generated_at": datetime.now().isoformat(),
            "generator": "API TestCase Generator (Modular)",
            "version": "2.0"
        }

        # 合并用户提供的元数据
        base_metadata.update(self.metadata)

        # 添加格式化特有的元数据
        if self.test_cases:
            base_metadata.update(self.format_summary())

        return base_metadata