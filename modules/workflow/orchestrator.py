"""
工作流编排器
负责协调整个工作流的执行
"""

import asyncio
from typing import Dict, Any, Optional

from .state import WorkflowState
from .graph import WorkflowGraph


class WorkflowOrchestrator:
    """工作流编排器"""

    def __init__(self):
        self.graph = WorkflowGraph()
        self.current_state: Optional[WorkflowState] = None

    async def execute_workflow(self,
                              input_file: str,
                              output_file: str = "result.json",
                              target_sheet: str = "pairWirelessSwitchUnit",
                              target_columns: list = None,
                              config: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        执行完整的工作流

        Args:
            input_file: 输入Excel文件路径
            output_file: 输出JSON文件路径
            target_sheet: 目标工作表名称
            target_columns: 目标列名列表
            config: 额外配置

        Returns:
            Dict: 执行结果
        """
        # 设置默认值
        if target_columns is None:
            target_columns = ['リクエスト', 'パラメータ', 'レスポンス']
        if config is None:
            config = {}

        # 创建初始状态
        initial_state = WorkflowState(
            input_file=input_file,
            output_file=output_file,
            target_sheet=target_sheet,
            target_columns=target_columns,
            config=config
        )

        self.current_state = initial_state

        try:
            # 编译并执行图
            compiled_graph = self.graph.compile()

            # 执行工作流
            final_state = await compiled_graph.ainvoke(initial_state)
            self.current_state = final_state

            # 生成执行结果
            result = self._generate_execution_result(final_state)

            return result

        except Exception as e:
            # 处理执行异常
            if self.current_state:
                self.current_state.add_error(f"工作流执行异常: {str(e)}")
                return self._generate_execution_result(self.current_state)
            else:
                return {
                    "success": False,
                    "error": f"工作流执行异常: {str(e)}",
                    "execution_time": None,
                    "stats": {}
                }

    def _generate_execution_result(self, state: WorkflowState) -> Dict[str, Any]:
        """生成执行结果"""
        summary = state.get_summary()

        result = {
            "success": summary["successful"],
            "status": state.status,
            "execution_time": summary["execution_time"],
            "stats": {
                **summary,
                "input_file": state.input_file,
                "output_file": state.output_file,
                "validation_result": state.validation_result,
                "total_errors": len(state.errors),
                "total_warnings": len(state.warnings)
            },
            "errors": state.errors,
            "warnings": state.warnings,
            "execution_log": state.execution_log
        }

        if not summary["successful"]:
            result["error"] = "; ".join(state.errors) if state.errors else "未知错误"

        return result

    def get_current_state(self) -> Optional[WorkflowState]:
        """获取当前状态"""
        return self.current_state

    def get_execution_progress(self) -> Dict[str, Any]:
        """获取执行进度"""
        if not self.current_state:
            return {"progress": 0, "current_step": "未开始"}

        total_steps = 5  # initialize, validate, extract, generate, output
        completed_steps = len([log for log in self.current_state.execution_log if "进入步骤" in log])

        progress = min(100, (completed_steps / total_steps) * 100)

        return {
            "progress": progress,
            "current_step": self.current_state.current_step,
            "status": self.current_state.status,
            "completed_steps": completed_steps,
            "total_steps": total_steps
        }

    def reset(self):
        """重置编排器状态"""
        self.current_state = None

    def get_workflow_info(self) -> Dict[str, Any]:
        """获取工作流信息"""
        return {
            "graph_info": self.graph.get_graph_info(),
            "current_state": self.current_state.status if self.current_state else "未初始化",
            "execution_progress": self.get_execution_progress()
        }