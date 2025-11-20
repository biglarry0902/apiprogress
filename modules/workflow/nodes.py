"""
工作流节点定义
定义LangGraph中的各个处理节点
"""

import os
from typing import Dict, Any, List
from datetime import datetime

from .state import WorkflowState
from ..excel_processor import ExcelReader, DataParser, ExcelValidator


class WorkflowNodes:
    """工作流节点集合"""

    @staticmethod
    def initialize_node(state: WorkflowState) -> WorkflowState:
        """初始化节点"""
        state.set_current_step("initialize")
        state.start_time = datetime.now()

        # 验证输入文件
        if not state.input_file:
            state.add_error("未指定输入文件")
            return state

        if not os.path.exists(state.input_file):
            state.add_error(f"输入文件不存在: {state.input_file}")
            return state

        # 设置默认值
        if not state.output_file:
            state.output_file = "result.json"

        state.add_log(f"工作流初始化完成")
        state.add_log(f"输入文件: {state.input_file}")
        state.add_log(f"输出文件: {state.output_file}")
        state.add_log(f"目标工作表: {state.target_sheet}")
        state.add_log(f"目标列: {state.target_columns}")

        state.update_status("initialized", "初始化完成")
        return state

    @staticmethod
    def validate_node(state: WorkflowState) -> WorkflowState:
        """验证节点"""
        state.set_current_step("validate")

        try:
            # 创建Excel读取器和验证器
            reader = ExcelReader(state.input_file)
            validator = ExcelValidator(reader)

            # 执行验证
            validation_report = validator.get_full_validation_report(
                state.target_sheet,
                state.target_columns
            )

            state.validation_result = validation_report

            if not validation_report["overall_valid"]:
                state.add_error("Excel文件验证失败")
                for error in validation_report["file_validation"].get("errors", []):
                    state.add_error(f"文件错误: {error}")
                for error in validation_report["sheet_validation"].get("errors", []):
                    state.add_error(f"工作表错误: {error}")
                for error in validation_report["column_validation"].get("errors", []):
                    state.add_error(f"列错误: {error}")
                for error in validation_report["quality_validation"].get("errors", []):
                    state.add_error(f"数据质量错误: {error}")
                return state

            # 添加警告
            for warning in validation_report["file_validation"].get("warnings", []):
                state.add_warning(f"文件警告: {warning}")
            for warning in validation_report["sheet_validation"].get("warnings", []):
                state.add_warning(f"工作表警告: {warning}")
            for warning in validation_report["column_validation"].get("warnings", []):
                state.add_warning(f"列警告: {warning}")
            for warning in validation_report["quality_validation"].get("warnings", []):
                state.add_warning(f"数据质量警告: {warning}")

            # 更新统计信息
            state.update_stats("validation_result", validation_report["summary"])
            state.add_log("Excel文件验证通过")

        except Exception as e:
            state.add_error(f"验证过程出错: {str(e)}")
            return state

        state.update_status("validated", "验证完成")
        return state

    @staticmethod
    def extract_node(state: WorkflowState) -> WorkflowState:
        """数据提取节点"""
        state.set_current_step("extract")

        try:
            # 创建Excel读取器和解析器
            reader = ExcelReader(state.input_file)
            parser = DataParser(reader)

            # 加载工作表
            if not reader.load_sheet(state.target_sheet):
                state.add_error(f"无法加载工作表: {state.target_sheet}")
                return state

            # 提取原始数据
            raw_data = parser.extract_raw_data()
            state.raw_data = raw_data

            if not raw_data:
                state.add_error("没有提取到有效数据")
                return state

            # 解析数据
            parsed_data = []
            for item in raw_data:
                parsed_item = {
                    "id": item["id"],
                    "request_info": parser.parse_request_data(item.get("request", "")),
                    "parameters": parser.parse_parameters(item.get("parameters", "")),
                    "response": parser.parse_response(item.get("response", "")),
                    "original_data": item
                }
                parsed_data.append(parsed_item)

            state.parsed_data = parsed_data

            # 更新统计信息
            state.update_stats("extracted_rows", len(raw_data))
            state.update_stats("parsed_items", len(parsed_data))
            state.add_log(f"成功提取 {len(raw_data)} 行原始数据")
            state.add_log(f"成功解析 {len(parsed_data)} 条数据")

        except Exception as e:
            state.add_error(f"数据提取过程出错: {str(e)}")
            return state

        state.update_status("extracted", "数据提取完成")
        return state

    @staticmethod
    def generate_node(state: WorkflowState) -> WorkflowState:
        """测试用例生成节点"""
        state.set_current_step("generate")

        if not state.parsed_data:
            state.add_error("没有解析后的数据可用于生成测试用例")
            return state

        try:
            test_cases = []
            current_time = datetime.now().isoformat()

            for item in state.parsed_data:
                test_case = {
                    "id": item["id"],
                    "name": f"API测试用例_{item['id']}",
                    "description": item["request_info"].get("description", ""),
                    "method": item["request_info"].get("method", "GET"),
                    "endpoint": item["request_info"].get("endpoint", ""),
                    "headers": item["parameters"].get("headers", {}),
                    "parameters": {
                        "query_params": item["parameters"].get("query_params", {}),
                        "body_params": item["parameters"].get("body_params", {}),
                        "path_params": item["parameters"].get("path_params", {})
                    },
                    "expected_response": item["response"],
                    "validation_rules": WorkflowNodes._generate_validation_rules(item["response"]),
                    "metadata": {
                        "created_at": current_time,
                        "source": "excel_workflow",
                        "original_request": item.get("original_data", {}).get("request", ""),
                        "original_parameters": item.get("original_data", {}).get("parameters", ""),
                        "original_response": item.get("original_data", {}).get("response", "")
                    }
                }
                test_cases.append(test_case)

            state.test_cases = test_cases

            # 更新统计信息
            state.update_stats("generated_test_cases", len(test_cases))
            state.add_log(f"成功生成 {len(test_cases)} 个测试用例")

        except Exception as e:
            state.add_error(f"测试用例生成过程出错: {str(e)}")
            return state

        state.update_status("generated", "测试用例生成完成")
        return state

    @staticmethod
    def output_node(state: WorkflowState) -> WorkflowState:
        """输出生成节点"""
        state.set_current_step("output")

        if not state.test_cases:
            state.add_error("没有测试用例可用于输出")
            return state

        try:
            # 生成输出数据
            output_data = {
                "metadata": {
                    "total_test_cases": len(state.test_cases),
                    "generated_at": datetime.now().isoformat(),
                    "generator": "API TestCase Generator (Workflow)",
                    "version": "2.0",
                    "source_file": state.input_file,
                    "workflow_stats": state.stats
                },
                "test_cases": state.test_cases,
                "execution_info": {
                    "execution_time": state.get_execution_time(),
                    "total_steps": len([log for log in state.execution_log if "进入步骤" in log]),
                    "errors_count": len(state.errors),
                    "warnings_count": len(state.warnings)
                }
            }

            # 保存到文件
            import json
            with open(state.output_file, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, ensure_ascii=False, indent=2)

            # 更新统计信息
            file_size = os.path.getsize(state.output_file)
            state.update_stats("output_file_size", file_size)
            state.add_log(f"测试用例已保存到: {state.output_file}")
            state.add_log(f"输出文件大小: {file_size} bytes")

        except Exception as e:
            state.add_error(f"输出生成过程出错: {str(e)}")
            return state

        state.update_status("completed", "处理完成")
        return state

    @staticmethod
    def error_handler_node(state: WorkflowState) -> WorkflowState:
        """错误处理节点"""
        state.set_current_step("error_handler")
        state.add_log("执行错误处理流程")

        # 记录错误摘要
        error_summary = {
            "total_errors": len(state.errors),
            "total_warnings": len(state.warnings),
            "failed_step": state.current_step,
            "execution_time": state.get_execution_time()
        }

        state.update_stats("error_summary", error_summary)
        state.add_log(f"错误处理完成，共 {len(state.errors)} 个错误")

        state.update_status("error_handled", "错误已处理")
        state.end_time = datetime.now()
        return state

    @staticmethod
    def _generate_validation_rules(response_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成验证规则"""
        rules = []

        # 状态码验证
        status_code = response_data.get("status_code", 200)
        rules.append({
            "type": "status_code",
            "expected": status_code,
            "description": f"验证状态码为 {status_code}"
        })

        # 响应体验证
        body = response_data.get("body", {})
        if isinstance(body, dict) and body and "text" not in body:
            # 如果有具体字段，添加字段存在验证
            for key in body.keys():
                rules.append({
                    "type": "field_exists",
                    "field": key,
                    "description": f"验证响应包含字段: {key}"
                })

        # 响应时间验证
        rules.append({
            "type": "response_time",
            "max_time": 5000,
            "description": "验证响应时间小于5秒"
        })

        return rules