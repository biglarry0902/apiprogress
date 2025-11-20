"""
API测试用例生成器的节点定义
"""

from typing import Dict, Any
from src.state import AppState
from src.excel_reader import ExcelReader
from src.test_case_generator import TestCaseGenerator
from datetime import datetime
import os


def initialize_processor(state: AppState) -> AppState:
    """初始化处理节点"""
    state.set_status("initializing", "开始初始化API测试用例生成器")
    state.start_time = datetime.now()

    # 检查文件是否存在
    if not os.path.exists(state.excel_file):
        state.set_error(f"Excel文件不存在: {state.excel_file}")
        return state

    state.add_message(f"配置: 输入文件={state.excel_file}, 输出文件={state.output_file}")
    state.set_status("initialized", "初始化完成")
    return state


def excel_reader_node(state: AppState) -> AppState:
    """Excel读取节点"""
    state.set_status("reading_excel", f"正在读取Excel文件: {state.excel_file}")

    try:
        # 创建Excel读取器
        reader = ExcelReader(state.excel_file)

        # 加载Excel文件
        if not reader.load_excel():
            state.set_error("Excel文件加载失败")
            return state

        # 获取数据摘要
        state.data_summary = reader.get_data_summary()
        state.add_message(f"Excel数据摘要: {state.data_summary}")

        # 提取测试用例数据
        excel_data = reader.extract_test_cases()
        state.excel_data = excel_data

        state.add_message(f"从Excel提取到 {len(excel_data)} 条原始数据")
        state.set_status("excel_read", "Excel文件读取完成")

    except Exception as e:
        state.set_error(f"读取Excel文件时出错: {str(e)}")

    return state


def test_case_generator_node(state: AppState) -> AppState:
    """测试用例生成节点"""
    if not state.excel_data:
        state.set_error("没有Excel数据可用于生成测试用例")
        return state

    state.set_status("generating_tests", "正在生成API测试用例")

    try:
        # 创建测试用例生成器
        generator = TestCaseGenerator()

        # 生成测试用例
        test_cases = generator.generate_test_cases(state.excel_data)
        state.test_cases = test_cases

        state.add_message(f"成功生成 {len(test_cases)} 个测试用例")
        state.set_status("tests_generated", "测试用例生成完成")

    except Exception as e:
        state.set_error(f"生成测试用例时出错: {str(e)}")

    return state


def output_generator_node(state: AppState) -> AppState:
    """输出生成节点"""
    if not state.test_cases:
        state.set_error("没有测试用例可用于输出")
        return state

    state.set_status("generating_output", f"正在生成输出文件: {state.output_file}")

    try:
        # 创建生成器并保存结果
        generator = TestCaseGenerator()
        generator.test_cases = state.test_cases

        if generator.save_to_json(state.output_file):
            # 创建处理结果摘要
            state.processing_result = {
                "success": True,
                "test_cases_count": len(state.test_cases),
                "excel_data_count": len(state.excel_data) if state.excel_data else 0,
                "output_file": state.output_file,
                "processing_time": state.get_processing_time()
            }

            state.end_time = datetime.now()
            state.add_message(f"测试用例已保存到: {state.output_file}")
            state.set_status("completed", "处理完成")
        else:
            state.set_error("保存输出文件失败")

    except Exception as e:
        state.set_error(f"生成输出文件时出错: {str(e)}")

    return state


def error_handler_node(state: AppState) -> AppState:
    """错误处理节点"""
    state.add_message(f"执行错误处理: {state.error_message}")
    state.set_status("error_handled", "错误已处理")

    # 记录错误信息到处理结果
    state.processing_result = {
        "success": False,
        "error": state.error_message,
        "status": state.status,
        "messages": state.messages[-5:]  # 保留最后5条消息
    }

    state.end_time = datetime.now()
    return state


def validator_node(state: AppState) -> AppState:
    """验证节点 - 验证处理结果"""
    state.set_status("validating", "正在验证处理结果")

    if state.processing_result and state.processing_result.get("success"):
        # 验证输出文件是否存在
        if os.path.exists(state.output_file):
            file_size = os.path.getsize(state.output_file)
            state.add_message(f"输出文件验证通过: {state.output_file} ({file_size} bytes)")
            state.set_status("validated", "验证通过")
        else:
            state.set_error("输出文件不存在，验证失败")
    else:
        state.set_error("处理结果无效，无法验证")

    return state