"""
包含记忆节点的工作流图
使用LangGraph实现基于记忆的API测试用例生成工作流
"""

from langgraph.graph import StateGraph, END
from typing import Dict, Any, Callable

from .workflow_state import WorkflowState
from .memory_node import create_memory_node


class MemoryWorkflowGraph:
    """包含记忆节点的工作流图构建器"""

    def __init__(self):
        self.graph = None
        self.compiled_graph = None
        self.memory_node = create_memory_node()

    def build_graph(self) -> StateGraph:
        """构建包含记忆节点的工作流图"""
        # 创建状态图
        self.graph = StateGraph(WorkflowState)

        # 添加节点
        self.graph.add_node("memory_node", self._memory_node_processor)
        self.graph.add_node("test_case_generation_node", self._test_case_generation_node_processor)
        self.graph.add_node("output_node", self._output_node_processor)
        self.graph.add_node("error_handler_node", self._error_handler_node_processor)
        self.graph.add_node("complete_node", self._complete_node_processor)

        # 定义路由函数
        def route_after_memory(state: WorkflowState) -> str:
            """记忆节点后的路由决策"""
            if len(state.errors) > 0:
                return "error_handler_node"

            # 检查记忆缓存命中
            if state.should_complete_directly():
                return "complete_node"  # 直接完成
            elif state.should_proceed_to_next_node():
                return "test_case_generation_node"  # 进入测试用例生成节点
            else:
                return "error_handler_node"

        def route_after_test_generation(state: WorkflowState) -> str:
            """测试用例生成节点后的路由决策"""
            if len(state.errors) > 0:
                return "error_handler_node"
            return "output_node"

        def route_after_output(state: WorkflowState) -> str:
            """输出节点后的路由决策"""
            if len(state.errors) > 0:
                return "error_handler_node"
            return "complete_node"

        # 添加条件边
        self.graph.add_conditional_edges(
            "memory_node",
            route_after_memory,
            {
                "test_case_generation_node": "test_case_generation_node",
                "complete_node": "complete_node",
                "error_handler_node": "error_handler_node"
            }
        )

        self.graph.add_conditional_edges(
            "test_case_generation_node",
            route_after_test_generation,
            {
                "output_node": "output_node",
                "error_handler_node": "error_handler_node"
            }
        )

        self.graph.add_conditional_edges(
            "output_node",
            route_after_output,
            {
                "complete_node": "complete_node",
                "error_handler_node": "error_handler_node"
            }
        )

        # 添加终止边
        self.graph.add_edge("complete_node", END)
        self.graph.add_edge("error_handler_node", END)

        # 设置入口点
        self.graph.set_entry_point("memory_node")

        return self.graph

    def compile(self):
        """编译图"""
        if not self.graph:
            self.build_graph()

        self.compiled_graph = self.graph.compile()
        return self.compiled_graph

    async def execute_workflow(self, initial_state: WorkflowState) -> WorkflowState:
        """
        执行工作流

        Args:
            initial_state: 初始状态

        Returns:
            WorkflowState: 最终状态
        """
        if not self.compiled_graph:
            self.compile()

        try:
            # 执行图
            final_state = await self.compiled_graph.ainvoke(initial_state)
            return final_state
        except Exception as e:
            # 处理执行异常
            initial_state.add_error(f"工作流执行异常: {str(e)}")
            initial_state.update_status("workflow_error")
            return initial_state

    def _memory_node_processor(self, state: WorkflowState) -> WorkflowState:
        """记忆节点处理器"""
        state.set_current_step("memory_node", "开始记忆查询")

        try:
            # 调用记忆节点处理
            memory_result = self.memory_node.process(state.model_dump())

            # 更新状态
            state.set_memory_query_result(memory_result["memory_query_result"])

            if state.is_memory_cache_hit():
                state.update_status("memory_cache_hit", "记忆缓存命中，跳过后续处理")
            else:
                state.update_status("memory_cache_miss", "记忆缓存未命中，继续处理")

            return state

        except Exception as e:
            state.add_error(f"记忆节点处理失败: {str(e)}")
            state.update_status("memory_node_error")
            return state

    def _test_case_generation_node_processor(self, state: WorkflowState) -> WorkflowState:
        """测试用例生成节点处理器（占位符）"""
        state.set_current_step("test_case_generation_node", "生成测试用例")

        try:
            # 这里应该实现实际的测试用例生成逻辑
            # 目前作为占位符，创建简单的测试用例
            test_cases = self._generate_test_cases_from_excel_data(state.excel_data)
            state.test_cases = test_cases
            state.update_stats("generated_test_cases", len(test_cases))

            # 将结果存储到记忆中
            if state.excel_data:
                params = state.excel_data[0] if state.excel_data else {}
                result = {"test_cases": test_cases, "generated_at": state.start_time.isoformat()}
                cache_key = self.memory_node.store_result(params, result)
                state.memory_cache_key = cache_key

            state.update_status("test_case_generation_completed", "测试用例生成完成")
            return state

        except Exception as e:
            state.add_error(f"测试用例生成失败: {str(e)}")
            state.update_status("test_case_generation_error")
            return state

    def _output_node_processor(self, state: WorkflowState) -> WorkflowState:
        """输出节点处理器（占位符）"""
        state.set_current_step("output_node", "生成输出")

        try:
            # 这里应该实现实际的输出逻辑
            # 目前作为占位符
            output_result = {
                "test_cases_count": len(state.test_cases),
                "output_file": "result.json",
                "generated_at": state.start_time.isoformat()
            }

            state.processing_results = output_result
            state.update_status("output_completed", "输出生成完成")
            return state

        except Exception as e:
            state.add_error(f"输出生成失败: {str(e)}")
            state.update_status("output_error")
            return state

    def _error_handler_node_processor(self, state: WorkflowState) -> WorkflowState:
        """错误处理节点处理器"""
        state.set_current_step("error_handler_node", "处理错误")

        state.add_log(f"执行错误处理，错误数量: {len(state.errors)}")

        # 错误处理逻辑
        if state.errors:
            state.add_log("错误处理完成，工作流终止")
        else:
            state.add_log("没有发现错误，继续处理")

        state.update_status("error_handled")
        state.end_time = state.end_time or state.start_time
        return state

    def _complete_node_processor(self, state: WorkflowState) -> WorkflowState:
        """完成节点处理器"""
        state.set_current_step("complete_node", "工作流完成")

        state.update_status("completed", "工作流执行完成")
        state.end_time = state.end_time or state.start_time

        # 添加完成日志
        execution_time = state.get_execution_time()
        state.add_log(f"工作流执行完成，用时: {execution_time}")
        state.add_log(f"生成测试用例: {len(state.test_cases)}个")
        state.add_log(f"记忆缓存: {'命中' if state.is_memory_cache_hit() else '未命中'}")

        return state

    def _generate_test_cases_from_excel_data(self, excel_data: list) -> list:
        """从Excel数据生成测试用例（简化版）"""
        test_cases = []

        for i, row_data in enumerate(excel_data):
            test_case = {
                "id": i + 1,
                "name": f"API测试用例_{i + 1}",
                "description": f"基于Excel第{row_data.get('row_index', i + 1)}行生成",
                "method": "GET",  # 简化处理，实际应该解析request字段
                "endpoint": "/api/test",  # 简化处理
                "parameters": {
                    "query_params": {},
                    "body_params": {},
                    "headers": {},
                    "path_params": {}
                },
                "expected_response": {
                    "status_code": 200,
                    "body": {}
                },
                "validation_rules": [
                    {
                        "type": "status_code",
                        "expected": 200,
                        "description": "验证状态码为200"
                    }
                ],
                "metadata": {
                    "source": "excel_workflow",
                    "row_index": row_data.get("row_index", i + 1),
                    "original_request": row_data.get("request", ""),
                    "original_parameters": row_data.get("parameters", ""),
                    "original_response": row_data.get("response", "")
                }
            }
            test_cases.append(test_case)

        return test_cases

    def get_graph_info(self) -> Dict[str, Any]:
        """获取图信息"""
        return {
            "nodes": [
                "memory_node",
                "test_case_generation_node",
                "output_node",
                "error_handler_node",
                "complete_node"
            ],
            "entry_point": "memory_node",
            "end_points": [END],
            "description": "基于记忆节点的API测试用例生成工作流",
            "memory_enabled": True,
            "cache_stats": self.memory_node.memory_store.get_cache_stats()
        }

    def get_memory_stats(self) -> Dict[str, Any]:
        """获取记忆节点统计信息"""
        return self.memory_node.get_node_stats()


# 便捷函数
def create_memory_workflow() -> MemoryWorkflowGraph:
    """创建记忆工作流的便捷函数"""
    return MemoryWorkflowGraph()


async def execute_memory_workflow(initial_state: WorkflowState) -> WorkflowState:
    """执行记忆工作流的便捷函数"""
    workflow = create_memory_workflow()
    return await workflow.execute_workflow(initial_state)