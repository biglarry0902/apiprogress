"""
API测试用例生成器的状态管理
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class AppState(BaseModel):
    """API测试用例生成器的应用状态"""

    # 基础状态
    messages: List[str] = Field(default_factory=list, description="处理过程中的消息记录")
    status: str = Field(default="initialized", description="当前状态")
    error_message: Optional[str] = Field(default=None, description="错误信息")

    # 文件配置
    excel_file: str = Field(default="api.xlsx", description="Excel文件路径")
    output_file: str = Field(default="result.json", description="输出文件路径")

    # 处理数据
    excel_data: Optional[List[Dict[str, Any]]] = Field(default=None, description="从Excel提取的原始数据")
    test_cases: Optional[List[Dict[str, Any]]] = Field(default=None, description="生成的测试用例")
    processing_result: Optional[Dict[str, Any]] = Field(default=None, description="最终处理结果")

    # 统计信息
    start_time: Optional[datetime] = Field(default=None, description="开始时间")
    end_time: Optional[datetime] = Field(default=None, description="结束时间")
    data_summary: Optional[Dict[str, Any]] = Field(default=None, description="数据摘要")

    def add_message(self, message: str):
        """添加消息记录"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.messages.append(f"[{timestamp}] {message}")

    def set_error(self, error: str):
        """设置错误状态"""
        self.error_message = error
        self.status = "error"
        self.add_message(f"错误: {error}")

    def set_status(self, status: str, message: Optional[str] = None):
        """更新状态"""
        self.status = status
        if message:
            self.add_message(message)

    def get_processing_time(self) -> Optional[str]:
        """获取处理时间"""


        if self.start_time and self.end_time:
            duration = self.end_time - self.start_time
            return str(duration).split('.')[0]  # 去掉微秒
        return None