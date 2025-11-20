"""
API测试用例生成器的LangGraph定义
"""

from langgraph.graph import StateGraph, END
from src.state import AppState
from src.nodes import (
    initialize_processor,
    excel_reader_node,
    test_case_generator_node,
    output_generator_node,
    error_handler_node,
    validator_node
)


def create_api_test_generation_graph() -> StateGraph:
    """创建API测试用例生成的LangGraph"""

    # 创建图
    workflow = StateGraph(AppState)

    # 添加节点
    workflow.add_node("initialize", initialize_processor)
    workflow.add_node("excel_reader", excel_reader_node)
    workflow.add_node("test_generator", test_case_generator_node)
    workflow.add_node("output_generator", output_generator_node)
    workflow.add_node("error_handler", error_handler_node)
    workflow.add_node("validator", validator_node)

    # 定义路由函数
    def route_after_initialization(state: AppState) -> str:
        """初始化后的路由"""
        if state.status == "error" or state.error_message:
            return "error_handler"
        return "excel_reader"

    def route_after_excel_reading(state: AppState) -> str:
        """Excel读取后的路由"""
        if state.status == "error" or state.error_message:
            return "error_handler"
        return "test_generator"

    def route_after_test_generation(state: AppState) -> str:
        """测试用例生成后的路由"""
        if state.status == "error" or state.error_message:
            return "error_handler"
        return "output_generator"

    def route_after_output_generation(state: AppState) -> str:
        """输出生成后的路由"""
        if state.status == "error" or state.error_message:
            return "error_handler"
        return "validator"

    # 添加边
    workflow.add_conditional_edges(
        "initialize",
        route_after_initialization,
        {
            "excel_reader": "excel_reader",
            "error_handler": "error_handler"
        }
    )

    workflow.add_conditional_edges(
        "excel_reader",
        route_after_excel_reading,
        {
            "test_generator": "test_generator",
            "error_handler": "error_handler"
        }
    )

    workflow.add_conditional_edges(
        "test_generator",
        route_after_test_generation,
        {
            "output_generator": "output_generator",
            "error_handler": "error_handler"
        }
    )

    workflow.add_conditional_edges(
        "output_generator",
        route_after_output_generation,
        {
            "validator": "validator",
            "error_handler": "error_handler"
        }
    )

    workflow.add_edge("validator", END)
    workflow.add_edge("error_handler", END)

    # 设置入口点
    workflow.set_entry_point("initialize")

    # 编译图
    app = workflow.compile()

    return app


async def run_api_test_generation_graph(excel_file: str = "api.xlsx",
                                       output_file: str = "result.json") -> dict:
    """运行API测试用例生成图"""

    try:
        # 创建图
        app = create_api_test_generation_graph()

        # 初始状态
        initial_state = AppState(
            excel_file=excel_file,
            output_file=output_file,
            status="initialized"
        )

        # 运行图
        result = await app.ainvoke(initial_state)

        # 返回处理结果
        if result.processing_result:
            return result.processing_result
        else:
            return {
                "success": False,
                "error": "没有处理结果",
                "status": result.status,
                "error_message": result.error_message
            }

    except Exception as e:
        return {
            "success": False,
            "error": f"图执行失败: {str(e)}",
            "status": "failed"
        }


# 向后兼容的函数
def create_app_graph() -> StateGraph:
    """向后兼容：创建应用图"""
    return create_api_test_generation_graph()


async def run_graph_with_input(user_input: str) -> AppState:
    """向后兼容：运行图"""
    # 这里可以实现一个简单的输入处理
    return await run_api_test_generation_graph()