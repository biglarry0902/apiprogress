"""
结果分析器
负责分析和统计生成的测试用例结果
"""

import json
from typing import List, Dict, Any, Optional, Tuple
from collections import Counter, defaultdict
import re
from datetime import datetime


class ResultAnalyzer:
    """结果分析器"""

    def __init__(self, test_cases: List[Dict[str, Any]], metadata: Dict[str, Any] = None):
        self.test_cases = test_cases
        self.metadata = metadata or {}

    def analyze_comprehensive(self) -> Dict[str, Any]:
        """
        执行综合分析

        Returns:
            Dict: 综合分析结果
        """
        return {
            "basic_statistics": self.get_basic_statistics(),
            "http_analysis": self.analyze_http_methods(),
            "endpoint_analysis": self.analyze_endpoints(),
            "parameter_analysis": self.analyze_parameters(),
            "response_analysis": self.analyze_responses(),
            "validation_analysis": self.analyze_validation_rules(),
            "quality_assessment": self.assess_quality(),
            "complexity_analysis": self.analyze_complexity(),
            "coverage_analysis": self.analyze_coverage(),
            "recommendations": self.generate_recommendations()
        }

    def get_basic_statistics(self) -> Dict[str, Any]:
        """获取基础统计信息"""
        if not self.test_cases:
            return {"error": "没有测试用例数据"}

        return {
            "total_test_cases": len(self.test_cases),
            "generation_time": self.metadata.get("generated_at"),
            "source_file": self.metadata.get("source_file"),
            "generator_version": self.metadata.get("version", "2.0"),
            "analysis_time": datetime.now().isoformat()
        }

    def analyze_http_methods(self) -> Dict[str, Any]:
        """分析HTTP方法"""
        methods = [test_case.get("method", "UNKNOWN") for test_case in self.test_cases]
        method_counts = Counter(methods)

        return {
            "method_distribution": dict(method_counts),
            "most_common_method": method_counts.most_common(1)[0] if method_counts else None,
            "method_diversity": len(method_counts),
            "restful_compliance": self._assess_restful_compliance(method_counts)
        }

    def analyze_endpoints(self) -> Dict[str, Any]:
        """分析端点"""
        endpoints = [test_case.get("endpoint", "") for test_case in self.test_cases]

        # 提取端点模式
        endpoint_patterns = []
        for endpoint in endpoints:
            if endpoint:
                # 移除ID和具体参数，保留模式
                pattern = re.sub(r'/\d+', '/{id}', endpoint)
                pattern = re.sub(r'\{[^}]+\}[^/]*', '{param}', pattern)
                endpoint_patterns.append(pattern)

        pattern_counts = Counter(endpoint_patterns)

        # 分析端点深度
        depths = [len(endpoint.split('/')) - 1 for endpoint in endpoints if endpoint]

        return {
            "total_unique_endpoints": len(set(endpoints)),
            "endpoint_patterns": dict(pattern_counts),
            "average_endpoint_depth": sum(depths) / len(depths) if depths else 0,
            "max_endpoint_depth": max(depths) if depths else 0,
            "most_common_pattern": pattern_counts.most_common(1)[0] if pattern_counts else None
        }

    def analyze_parameters(self) -> Dict[str, Any]:
        """分析参数"""
        param_analysis = {
            "query_params": defaultdict(int),
            "body_params": defaultdict(int),
            "headers": defaultdict(int),
            "path_params": defaultdict(int)
        }

        total_params = {"query": 0, "body": 0, "headers": 0, "path": 0}

        for test_case in self.test_cases:
            parameters = test_case.get("parameters", {})

            for param_type in ["query_params", "body_params", "headers", "path_params"]:
                params = parameters.get(param_type, {})
                type_key = param_type.replace("_params", "")

                if isinstance(params, dict):
                    for param_name in params.keys():
                        param_analysis[param_type][param_name] += 1
                        total_params[type_key] += 1

        # 找出最常用的参数
        common_params = {}
        for param_type, counts in param_analysis.items():
            if counts:
                common_params[param_type] = Counter(counts).most_common(5)

        return {
            "parameter_distribution": {k: dict(v) for k, v in param_analysis.items()},
            "total_parameters_by_type": total_params,
            "most_common_parameters": common_params,
            "parameter_diversity": {
                param_type: len(counts) for param_type, counts in param_analysis.items()
            }
        }

    def analyze_responses(self) -> Dict[str, Any]:
        """分析响应"""
        status_codes = [test_case.get("expected_response", {}).get("status_code", 200) for test_case in self.test_cases]
        status_counts = Counter(status_codes)

        # 分析响应体结构
        response_types = defaultdict(int)
        response_complexity = []

        for test_case in self.test_cases:
            response_body = test_case.get("expected_response", {}).get("body", {})

            if isinstance(response_body, dict):
                # 根据结构特征分类
                if "text" in response_body:
                    response_types["text"] += 1
                    response_complexity.append(1)
                else:
                    response_types["structured"] += 1
                    response_complexity.append(len(response_body))
            elif isinstance(response_body, list):
                response_types["array"] += 1
                response_complexity.append(len(response_body))
            else:
                response_types["other"] += 1
                response_complexity.append(1)

        return {
            "status_code_distribution": dict(status_counts),
            "most_common_status_code": status_counts.most_common(1)[0] if status_counts else None,
            "response_type_distribution": dict(response_types),
            "average_response_complexity": sum(response_complexity) / len(response_complexity) if response_complexity else 0
        }

    def analyze_validation_rules(self) -> Dict[str, Any]:
        """分析验证规则"""
        rule_types = []
        rule_counts = Counter()
        total_rules = 0

        for test_case in self.test_cases:
            validation_rules = test_case.get("validation_rules", [])
            total_rules += len(validation_rules)

            for rule in validation_rules:
                rule_type = rule.get("type", "unknown")
                rule_types.append(rule_type)
                rule_counts[rule_type] += 1

        return {
            "total_validation_rules": total_rules,
            "rules_per_case_average": total_rules / len(self.test_cases) if self.test_cases else 0,
            "rule_type_distribution": dict(rule_counts),
            "most_common_rule_type": rule_counts.most_common(1)[0] if rule_counts else None,
            "cases_without_rules": sum(1 for tc in self.test_cases if not tc.get("validation_rules"))
        }

    def assess_quality(self) -> Dict[str, Any]:
        """评估质量"""
        quality_metrics = {
            "description_completeness": 0,
            "parameter_completeness": 0,
            "validation_completeness": 0,
            "endpoint_clarity": 0,
            "overall_score": 0
        }

        if not self.test_cases:
            return quality_metrics

        total_cases = len(self.test_cases)

        # 描述完整性
        cases_with_description = sum(1 for tc in self.test_cases if tc.get("description", "").strip())
        quality_metrics["description_completeness"] = cases_with_description / total_cases

        # 参数完整性
        cases_with_params = sum(1 for tc in self.test_cases if any(tc.get("parameters", {}).values()))
        quality_metrics["parameter_completeness"] = cases_with_params / total_cases

        # 验证完整性
        cases_with_rules = sum(1 for tc in self.test_cases if tc.get("validation_rules"))
        quality_metrics["validation_completeness"] = cases_with_rules / total_cases

        # 端点清晰度
        valid_endpoints = sum(1 for tc in self.test_cases if tc.get("endpoint", "").strip())
        quality_metrics["endpoint_clarity"] = valid_endpoints / total_cases

        # 总体质量分数
        quality_metrics["overall_score"] = sum(quality_metrics.values()) / len(quality_metrics)

        # 质量等级
        score = quality_metrics["overall_score"]
        if score >= 0.9:
            quality_metrics["quality_grade"] = "优秀"
        elif score >= 0.8:
            quality_metrics["quality_grade"] = "良好"
        elif score >= 0.6:
            quality_metrics["quality_grade"] = "一般"
        else:
            quality_metrics["quality_grade"] = "需要改进"

        return quality_metrics

    def analyze_complexity(self) -> Dict[str, Any]:
        """分析复杂度"""
        complexity_scores = []

        for test_case in self.test_cases:
            score = 0

            # 基于参数数量
            total_params = sum(len(params) for params in test_case.get("parameters", {}).values())
            score += min(total_params * 2, 20)  # 最多20分

            # 基于验证规则数量
            rules_count = len(test_case.get("validation_rules", []))
            score += min(rules_count * 3, 15)  # 最多15分

            # 基于响应复杂度
            response_body = test_case.get("expected_response", {}).get("body", {})
            if isinstance(response_body, dict):
                score += min(len(response_body), 10)  # 最多10分
            else:
                score += 5

            complexity_scores.append(score)

        if not complexity_scores:
            return {"error": "没有可分析的数据"}

        return {
            "average_complexity": sum(complexity_scores) / len(complexity_scores),
            "max_complexity": max(complexity_scores),
            "min_complexity": min(complexity_scores),
            "complexity_distribution": self._categorize_complexity(complexity_scores),
            "high_complexity_cases": sum(1 for score in complexity_scores if score > 30)
        }

    def analyze_coverage(self) -> Dict[str, Any]:
        """分析覆盖度"""
        coverage = {
            "http_methods_coverage": 0,
            "status_codes_coverage": 0,
            "parameter_types_coverage": 0,
            "endpoint_types_coverage": 0
        }

        # HTTP方法覆盖度
        methods_found = set(test_case.get("method") for test_case in self.test_cases)
        standard_methods = {"GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"}
        coverage["http_methods_coverage"] = len(methods_found & standard_methods) / len(standard_methods)

        # 状态码覆盖度
        status_codes_found = set(test_case.get("expected_response", {}).get("status_code") for test_case in self.test_cases)
        common_status_codes = {200, 201, 400, 401, 403, 404, 500}
        coverage["status_codes_coverage"] = len(status_codes_found & common_status_codes) / len(common_status_codes)

        # 参数类型覆盖度
        param_types_found = set()
        for test_case in self.test_cases:
            for param_type, params in test_case.get("parameters", {}).items():
                if params:
                    param_types_found.add(param_type)
        expected_param_types = {"query_params", "body_params", "headers", "path_params"}
        coverage["parameter_types_coverage"] = len(param_types_found) / len(expected_param_types)

        # 端点类型覆盖度
        endpoint_patterns = set()
        for test_case in self.test_cases:
            endpoint = test_case.get("endpoint", "")
            if endpoint.startswith("/api/"):
                endpoint_patterns.add("api")
            elif endpoint.startswith("/"):
                endpoint_patterns.add("relative")
            elif endpoint.startswith("http"):
                endpoint_patterns.add("absolute")

        expected_patterns = {"api", "relative", "absolute"}
        coverage["endpoint_types_coverage"] = len(endpoint_patterns) / len(expected_patterns)

        # 总体覆盖度
        coverage["overall_coverage"] = sum(coverage.values()) / len(coverage)

        return coverage

    def generate_recommendations(self) -> List[str]:
        """生成改进建议"""
        recommendations = []

        if not self.test_cases:
            return ["没有测试用例数据可供分析"]

        # 基于分析结果生成建议
        http_analysis = self.analyze_http_methods()
        if http_analysis["method_diversity"] < 3:
            recommendations.append("建议增加更多HTTP方法类型的测试用例")

        quality_assessment = self.assess_quality()
        if quality_assessment["description_completeness"] < 0.8:
            recommendations.append("建议为更多测试用例添加详细描述")

        if quality_assessment["validation_completeness"] < 0.9:
            recommendations.append("建议为每个测试用例添加验证规则")

        validation_analysis = self.analyze_validation_rules()
        if validation_analysis["cases_without_rules"] > 0:
            recommendations.append(f"有{validation_analysis['cases_without_rules']}个测试用例缺少验证规则")

        parameter_analysis = self.analyze_parameters()
        if parameter_analysis["total_parameters_by_type"]["query"] == 0:
            recommendations.append("建议添加一些包含查询参数的测试用例")

        complexity_analysis = self.analyze_complexity()
        if complexity_analysis.get("high_complexity_cases", 0) > len(self.test_cases) * 0.3:
            recommendations.append("考虑简化一些过于复杂的测试用例")

        if not recommendations:
            recommendations.append("测试用例质量良好，没有明显改进建议")

        return recommendations

    def _assess_restful_compliance(self, method_counts: Counter) -> Dict[str, Any]:
        """评估RESTful合规性"""
        restful_methods = {"GET", "POST", "PUT", "DELETE", "PATCH"}
        restful_count = sum(method_counts.get(method, 0) for method in restful_methods)
        total_count = sum(method_counts.values())

        compliance_score = restful_count / total_count if total_count > 0 else 0

        return {
            "compliance_score": compliance_score,
            "restful_methods_used": list(restful_methods & set(method_counts.keys())),
            "non_restful_methods": list(set(method_counts.keys()) - restful_methods)
        }

    def _categorize_complexity(self, scores: List[int]) -> Dict[str, int]:
        """分类复杂度"""
        categories = {"低": 0, "中": 0, "高": 0}

        for score in scores:
            if score <= 15:
                categories["低"] += 1
            elif score <= 30:
                categories["中"] += 1
            else:
                categories["高"] += 1

        return categories

    def export_analysis_report(self, file_path: str) -> Dict[str, Any]:
        """导出分析报告"""
        try:
            analysis_result = self.analyze_comprehensive()

            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(analysis_result, f, ensure_ascii=False, indent=2, default=str)

            return {
                "success": True,
                "file_path": file_path,
                "message": "分析报告导出成功"
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "分析报告导出失败"
            }