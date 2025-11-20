"""
工作流图定义
使用LangGraph构建API测试用例生成的工作流图
"""

from langgraph.graph import StateGraph, END
from typing import Dict, Any, Callable

from .state import WorkflowState
from .nodes import WorkflowNodes


class WorkflowGraph:
    """工作流图构建器"""

    def __init__(self):
        self.graph = None
        self.compiled_graph = None

    def build_graph(self) -> StateGraph:
        """构建工作流图"""
        # 创建状态图
        self.graph = StateGraph(WorkflowState)

        # 添加节点
        self.graph.add_node("initialize", WorkflowNodes.initialize_node)
        self.graph.add_node("validate", WorkflowNodes.validate_node)
        self.graph.add_node("extract", WorkflowNodes.extract_node)
        self.graph.add_node("generate", WorkflowNodes.generate_node)
        self.graph.add_node("output", WorkflowNodes.output_node)
        self.graph.add_node("error_handler", WorkflowNodes.error_handler_node)

        # 定义路由函数
        def route_after_initialize(state: WorkflowState) -> str:
            """初始化后的路由决策"""
            if len(state.errors) > 0:
                return "error_handler"
            return "validate"

        def route_after_validate(state: WorkflowState) -> str:
            """验证后的路由决策"""
            if len(state.errors) > 0:
                return "error_handler"
            return "extract"

        def route_after_extract(state: WorkflowState) -> str:
            """数据提取后的路由决策"""
            if len(state.errors) > 0:
                return "error_handler"
            return "generate"

        def route_after_generate(state: WorkflowState) -> str:
            """测试用例生成后的路由决策"""
            if len(state.errors) > 0:
                return "error_handler"
            return "output"

        def route_after_output(state: WorkflowState) -> str:
            """输出生成后的路由决策"""
            if len(state.errors) > 0:
                return "error_handler"
            return END

        # 添加条件边
        self.graph.add_conditional_edges(
            "initialize",
            route_after_initialize,
            {
                "validate": "validate",
                "error_handler": "error_handler"
            }
        )

        self.graph.add_conditional_edges(
            "validate",
            route_after_validate,
            {
                "extract": "extract",
                "error_handler": "error_handler"
            }
        )

        self.graph.add_conditional_edges(
            "extract",
            route_after_extract,
            {
                "generate": "generate",
                "error_handler": "error_handler"
            }
        )

        self.graph.add_conditional_edges(
            "generate",
            route_after_generate,
            {
                "output": "output",
                "error_handler": "error_handler"
            }
        )

        self.graph.add_conditional_edges(
            "output",
            route_after_output,
            {
                "error_handler": "error_handler",
                END: END
            }
        )

        # 添加终止边
        self.graph.add_edge("error_handler", END)

        # 设置入口点
        self.graph.set_entry_point("initialize")

        return self.graph

    def compile(self) -> Any:
        """编译图"""
        if not self.graph:
            self.build_graph()

        self.compiled_graph = self.graph.compile()
        return self.compiled_graph

    def get_graph_info(self) -> Dict[str, Any]:
        """获取图信息"""
        return {
            "nodes": [
                "initialize",
                "validate",
                "extract",
                "generate",
                "output",
                "error_handler"
            ],
            "entry_point": "initialize",
            "end_points": [END],
            "description": "API测试用例生成工作流图"
        }