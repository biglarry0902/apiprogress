"""
工作流状态管理
定义工作流中传递的状态数据结构
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class WorkflowState(BaseModel):
    """工作流状态定义"""

    # 基础配置
    config: Dict[str, Any] = Field(default_factory=dict, description="工作流配置")
    status: str = Field(default="initialized", description="当前状态")
    current_step: str = Field(default="start", description="当前步骤")

    # 输入输出
    input_file: str = Field(default="", description="输入文件路径")
    output_file: str = Field(default="result.json", description="输出文件路径")
    target_sheet: str = Field(default="pairWirelessSwitchUnit", description="目标工作表")
    target_columns: List[str] = Field(default_factory=lambda: ['リクエスト', 'パラメータ', 'レスポンス'], description="目标列")

    # 处理数据
    raw_data: List[Dict[str, Any]] = Field(default_factory=list, description="原始数据")
    parsed_data: List[Dict[str, Any]] = Field(default_factory=list, description="解析后数据")
    test_cases: List[Dict[str, Any]] = Field(default_factory=list, description="生成的测试用例")
    validation_result: Optional[Dict[str, Any]] = Field(default=None, description="验证结果")

    # 执行信息
    start_time: Optional[datetime] = Field(default=None, description="开始时间")
    end_time: Optional[datetime] = Field(default=None, description="结束时间")
    execution_log: List[str] = Field(default_factory=list, description="执行日志")
    errors: List[str] = Field(default_factory=list, description="错误列表")
    warnings: List[str] = Field(default_factory=list, description="警告列表")

    # 统计信息
    stats: Dict[str, Any] = Field(default_factory=dict, description="统计信息")

    def add_log(self, message: str, level: str = "info"):
        """添加执行日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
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
        self.status = status
        if message:
            self.add_log(message)

    def set_current_step(self, step: str):
        """设置当前步骤"""
        self.current_step = step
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

    def is_successful(self) -> bool:
        """检查执行是否成功"""
        return self.status == "completed" and len(self.errors) == 0

    def get_summary(self) -> Dict[str, Any]:
        """获取执行摘要"""
        return {
            "status": self.status,
            "successful": self.is_successful(),
            "execution_time": self.get_execution_time(),
            "steps_completed": len([log for log in self.execution_log if "进入步骤" in log]),
            "total_errors": len(self.errors),
            "total_warnings": len(self.warnings),
            "stats": self.stats
        }