"""
工作流状态管理
专门适配记忆节点和整个工作流的状态传递
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class WorkflowState(BaseModel):
    """工作流状态定义"""

    # === 基础配置信息 ===
    config: Dict[str, Any] = Field(default_factory=dict, description="工作流配置")
    workflow_id: str = Field(default="", description="工作流实例ID")
    status: str = Field(default="initialized", description="当前状态")
    current_step: str = Field(default="start", description="当前步骤")
    previous_step: Optional[str] = Field(default=None, description="上一步骤")

    # === Excel处理模块输入 ===
    excel_file: str = Field(default="", description="Excel文件路径")
    excel_data: List[Dict[str, Any]] = Field(default_factory=list, description="Excel处理后的数据")
    excel_metadata: Dict[str, Any] = Field(default_factory=dict, description="Excel处理元数据")

    # === 记忆节点相关 ===
    memory_query_result: Optional[Dict[str, Any]] = Field(default=None, description="记忆查询结果")
    memory_cache_hit: bool = Field(default=False, description="是否记忆缓存命中")
    memory_cache_key: Optional[str] = Field(default=None, description="记忆缓存键")

    # === 处理结果 ===
    test_cases: List[Dict[str, Any]] = Field(default_factory=list, description="生成的测试用例")
    processing_results: Dict[str, Any] = Field(default_factory=dict, description="处理结果")

    # === 执行信息 ===
    start_time: Optional[datetime] = Field(default=None, description="开始时间")
    end_time: Optional[datetime] = Field(default=None, description="结束时间")
    step_history: List[str] = Field(default_factory=list, description="步骤历史")
    execution_log: List[str] = Field(default_factory=list, description="执行日志")
    errors: List[str] = Field(default_factory=list, description="错误列表")
    warnings: List[str] = Field(default_factory=list, description="警告列表")

    # === 统计信息 ===
    stats: Dict[str, Any] = Field(default_factory=dict, description="统计信息")
    performance_metrics: Dict[str, Any] = Field(default_factory=dict, description="性能指标")

    def add_log(self, message: str, level: str = "info"):
        """添加执行日志"""
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        log_entry = f"[{timestamp}] [{level.upper()}] {message}"
        self.execution_log.append(log_entry)

    def add_error(self, error: str):
        """添加错误"""
        self.errors.append(error)
        self.add_log(f"错误: {error}", "error")

    def add_warning(self, warning: str):
        """添加警告"""
        self.warnings.append(warning)
        self.add_log(f"警告: {warning}", "warning")

    def update_status(self, status: str, message: Optional[str] = None):
        """更新状态"""
        self.previous_step = self.current_step
        self.status = status
        if message:
            self.add_log(message)

    def set_current_step(self, step: str, message: Optional[str] = None):
        """设置当前步骤"""
        self.previous_step = self.current_step
        self.current_step = step
        self.step_history.append(step)
        if message:
            self.add_log(f"进入步骤: {step} - {message}")
        else:
            self.add_log(f"进入步骤: {step}")

    def get_execution_time(self) -> Optional[str]:
        """获取执行时间"""
        if self.start_time and self.end_time:
            duration = self.end_time - self.start_time
            return str(duration).split('.')[0]  # 去掉微秒
        return None

    def update_stats(self, key: str, value: Any):
        """更新统计信息"""
        self.stats[key] = value

    def update_performance_metrics(self, metrics: Dict[str, Any]):
        """更新性能指标"""
        self.performance_metrics.update(metrics)

    def is_successful(self) -> bool:
        """检查执行是否成功"""
        return self.status == "completed" and len(self.errors) == 0

    def is_memory_cache_hit(self) -> bool:
        """检查是否记忆缓存命中"""
        return self.memory_cache_hit

    def get_memory_query_result(self) -> Optional[Dict[str, Any]]:
        """获取记忆查询结果"""
        return self.memory_query_result

    def set_excel_data(self, excel_result: Dict[str, Any]):
        """设置Excel处理数据"""
        self.excel_data = excel_result.get("data", [])
        self.excel_metadata = excel_result.get("metadata", {})
        self.update_stats("excel_processed_rows", len(self.excel_data))
        self.add_log(f"接收Excel数据: {len(self.excel_data)}行")

    def set_memory_query_result(self, query_result: Dict[str, Any]):
        """设置记忆查询结果"""
        self.memory_query_result = query_result
        self.memory_cache_hit = query_result.get("cache_hit", False)
        self.add_log(f"记忆查询结果: {'命中' if self.memory_cache_hit else '未命中'}")

    def should_proceed_to_next_node(self) -> bool:
        """判断是否应该进入下一个节点"""
        if not self.memory_query_result:
            return True

        next_action = self.memory_query_result.get("next_action", "proceed_to_next_node")
        return next_action == "proceed_to_next_node"

    def should_complete_directly(self) -> bool:
        """判断是否应该直接完成（记忆缓存命中）"""
        if not self.memory_query_result:
            return False

        next_action = self.memory_query_result.get("next_action", "proceed_to_next_node")
        return next_action == "complete"

    def get_summary(self) -> Dict[str, Any]:
        """获取执行摘要"""
        return {
            "workflow_id": self.workflow_id,
            "status": self.status,
            "successful": self.is_successful(),
            "current_step": self.current_step,
            "memory_cache_hit": self.memory_cache_hit,
            "execution_time": self.get_execution_time(),
            "steps_completed": len(self.step_history),
            "total_errors": len(self.errors),
            "total_warnings": len(self.warnings),
            "excel_rows_processed": len(self.excel_data),
            "test_cases_generated": len(self.test_cases),
            "stats": self.stats,
            "performance_metrics": self.performance_metrics
        }


class WorkflowStateFactory:
    """工作流状态工厂"""

    @staticmethod
    def create_initial_state(workflow_id: str = None,
                           excel_file: str = "",
                           config: Dict[str, Any] = None) -> WorkflowState:
        """
        创建初始工作流状态

        Args:
            workflow_id: 工作流ID
            excel_file: Excel文件路径
            config: 配置信息

        Returns:
            WorkflowState: 初始状态
        """
        if workflow_id is None:
            workflow_id = f"workflow_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        if config is None:
            config = {}

        state = WorkflowState(
            workflow_id=workflow_id,
            excel_file=excel_file,
            config=config,
            start_time=datetime.now(),
            status="initialized",
            current_step="memory_node"
        )

        state.add_log(f"工作流初始化: {workflow_id}")
        state.add_log(f"Excel文件: {excel_file}")

        return state

    @staticmethod
    def create_from_excel_result(excel_result: Dict[str, Any],
                                workflow_id: str = None,
                                config: Dict[str, Any] = None) -> WorkflowState:
        """
        从Excel处理结果创建工作流状态

        Args:
            excel_result: Excel处理结果
            workflow_id: 工作流ID
            config: 配置信息

        Returns:
            WorkflowState: 工作流状态
        """
        state = WorkflowStateFactory.create_initial_state(
            workflow_id=workflow_id,
            excel_file=excel_result.get("metadata", {}).get("file_path", ""),
            config=config
        )

        # 设置Excel数据
        state.set_excel_data(excel_result)

        # 更新状态
        if excel_result.get("success"):
            state.update_status("excel_data_loaded", "Excel数据加载完成")
        else:
            state.add_error("Excel数据加载失败")
            for error in excel_result.get("errors", []):
                state.add_error(f"Excel处理错误: {error}")

        return state

    @staticmethod
    def create_memory_cache_hit_state(cached_data: Dict[str, Any],
                                     original_state: WorkflowState) -> WorkflowState:
        """
        创建记忆缓存命中状态

        Args:
            cached_data: 缓存的数据
            original_state: 原始状态

        Returns:
            WorkflowState: 更新后的状态
        """
        # 复制原始状态
        new_state = original_state.model_copy(deep=True)

        # 设置记忆查询结果
        memory_result = {
            "cache_hit": True,
            "cached_data": cached_data,
            "query_time": datetime.now().isoformat(),
            "next_action": "complete"
        }
        new_state.set_memory_query_result(memory_result)

        # 更新状态
        new_state.update_status("memory_cache_hit", "记忆缓存命中，直接完成")
        new_state.end_time = datetime.now()

        # 如果缓存数据中包含测试用例，直接设置
        if "test_cases" in cached_data:
            new_state.test_cases = cached_data["test_cases"]
            new_state.update_stats("test_cases_from_cache", len(cached_data["test_cases"]))

        return new_state


class WorkflowStateValidator:
    """工作流状态验证器"""

    @staticmethod
    def validate_state(state: WorkflowState) -> Dict[str, Any]:
        """
        验证工作流状态的有效性

        Args:
            state: 工作流状态

        Returns:
            Dict: 验证结果
        """
        validation_result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }

        # 检查必需字段
        if not state.workflow_id:
            validation_result["errors"].append("工作流ID为空")
            validation_result["valid"] = False

        if not state.current_step:
            validation_result["errors"].append("当前步骤为空")
            validation_result["valid"] = False

        # 检查状态一致性
        if state.status == "completed" and not state.end_time:
            validation_result["warnings"].append("状态为完成但缺少结束时间")

        if state.memory_cache_hit and not state.memory_query_result:
            validation_result["warnings"].append("记忆缓存命中标志为真但缺少查询结果")

        # 检查数据完整性
        if state.excel_file and not state.excel_data:
            validation_result["warnings"].append("指定了Excel文件但没有数据")

        # 检查步骤历史
        if state.step_history and state.current_step not in state.step_history:
            validation_result["warnings"].append("当前步骤不在步骤历史中")

        return validation_result

    @staticmethod
    def validate_transition(from_state: str, to_state: str) -> bool:
        """
        验证状态转换的有效性

        Args:
            from_state: 源状态
            to_state: 目标状态

        Returns:
            bool: 转换是否有效
        """
        # 定义有效的状态转换
        valid_transitions = {
            "initialized": ["memory_node"],
            "memory_node": ["memory_node_completed", "memory_node_error"],
            "memory_node_completed": ["test_case_generation", "completed"],
            "memory_node_error": ["error", "retry"],
            "test_case_generation": ["test_case_generation_completed", "test_case_generation_error"],
            "test_case_generation_completed": ["output_generation", "completed"],
            "output_generation": ["completed", "error"],
            "error": ["retry", "completed"],
            "completed": []
        }

        return to_state in valid_transitions.get(from_state, [])


# 便捷函数
def create_workflow_state(excel_file: str = "", config: Dict[str, Any] = None) -> WorkflowState:
    """创建工作流状态的便捷函数"""
    return WorkflowStateFactory.create_initial_state(excel_file=excel_file, config=config)


def validate_workflow_state(state: WorkflowState) -> Dict[str, Any]:
    """验证工作流状态的便捷函数"""
    return WorkflowStateValidator.validate_state(state)