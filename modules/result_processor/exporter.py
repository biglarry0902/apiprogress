"""
结果导出器
负责将格式化的结果导出到不同的输出目标
"""

import os
import json
from typing import Dict, Any, List, Optional
from pathlib import Path

from .formatter import ResultFormatter


class ResultExporter:
    """结果导出器"""

    def __init__(self, test_cases: List[Dict[str, Any]], metadata: Dict[str, Any] = None):
        self.formatter = ResultFormatter(test_cases, metadata)
        self.export_history = []

    def export_to_json(self, file_path: str, **kwargs) -> Dict[str, Any]:
        """
        导出到JSON文件

        Args:
            file_path: 输出文件路径
            **kwargs: 格式化参数

        Returns:
            Dict: 导出结果
        """
        try:
            json_content = self.formatter.format_json(**kwargs)
            return self._write_to_file(file_path, json_content, "json")
        except Exception as e:
            return self._create_error_result("json_export", str(e))

    def export_to_xml(self, file_path: str) -> Dict[str, Any]:
        """
        导出到XML文件

        Args:
            file_path: 输出文件路径

        Returns:
            Dict: 导出结果
        """
        try:
            xml_content = self.formatter.format_xml()
            return self._write_to_file(file_path, xml_content, "xml")
        except Exception as e:
            return self._create_error_result("xml_export", str(e))

    def export_to_csv(self, file_path: str) -> Dict[str, Any]:
        """
        导出到CSV文件

        Args:
            file_path: 输出文件路径

        Returns:
            Dict: 导出结果
        """
        try:
            csv_content = self.formatter.format_csv()
            return self._write_to_file(file_path, csv_content, "csv")
        except Exception as e:
            return self._create_error_result("csv_export", str(e))

    def export_to_markdown(self, file_path: str) -> Dict[str, Any]:
        """
        导出到Markdown文件

        Args:
            file_path: 输出文件路径

        Returns:
            Dict: 导出结果
        """
        try:
            md_content = self.formatter.format_markdown()
            return self._write_to_file(file_path, md_content, "markdown")
        except Exception as e:
            return self._create_error_result("markdown_export", str(e))

    def export_all_formats(self, base_path: str) -> Dict[str, Any]:
        """
        导出到所有格式

        Args:
            base_path: 基础文件路径（不含扩展名）

        Returns:
            Dict: 导出结果
        """
        results = {}
        formats = {
            "json": self.export_to_json,
            "xml": self.export_to_xml,
            "csv": self.export_to_csv,
            "md": self.export_to_markdown
        }

        for format_name, export_func in formats.items():
            file_path = f"{base_path}.{format_name}"
            result = export_func(file_path)
            results[format_name] = result

        # 生成总体结果
        successful_exports = [k for k, v in results.items() if v["success"]]
        total_size = sum(r.get("file_size", 0) for r in results.values() if r.get("success"))

        return {
            "success": len(successful_exports) > 0,
            "total_formats": len(formats),
            "successful_formats": successful_exports,
            "failed_formats": [k for k in formats.keys() if k not in successful_exports],
            "total_size": total_size,
            "individual_results": results,
            "base_path": base_path
        }

    def export_summary(self, file_path: str) -> Dict[str, Any]:
        """
        导出摘要信息

        Args:
            file_path: 输出文件路径

        Returns:
            Dict: 导出结果
        """
        try:
            summary = self.formatter.format_summary()
            summary_content = json.dumps(summary, indent=2, ensure_ascii=False, default=str)
            return self._write_to_file(file_path, summary_content, "summary")
        except Exception as e:
            return self._create_error_result("summary_export", str(e))

    def _write_to_file(self, file_path: str, content: str, format_type: str) -> Dict[str, Any]:
        """
        写入文件

        Args:
            file_path: 文件路径
            content: 文件内容
            format_type: 格式类型

        Returns:
            Dict: 写入结果
        """
        try:
            # 确保目录存在
            file_path = Path(file_path)
            file_path.parent.mkdir(parents=True, exist_ok=True)

            # 写入文件
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)

            # 获取文件信息
            file_size = file_path.stat().st_size
            creation_time = file_path.stat().st_ctime

            result = {
                "success": True,
                "file_path": str(file_path),
                "file_size": file_size,
                "format_type": format_type,
                "creation_time": creation_time,
                "message": f"成功导出{format_type.upper()}文件"
            }

            # 记录导出历史
            self.export_history.append({
                "timestamp": creation_time,
                "format": format_type,
                "file_path": str(file_path),
                "file_size": file_size
            })

            return result

        except Exception as e:
            return self._create_error_result(f"{format_type}_write", str(e))

    def _create_error_result(self, operation: str, error_message: str) -> Dict[str, Any]:
        """创建错误结果"""
        return {
            "success": False,
            "operation": operation,
            "error": error_message,
            "message": f"{operation}失败: {error_message}"
        }

    def get_export_history(self) -> List[Dict[str, Any]]:
        """获取导出历史"""
        return self.export_history.copy()

    def clear_export_history(self):
        """清空导出历史"""
        self.export_history.clear()

    def get_supported_formats(self) -> List[str]:
        """获取支持的导出格式"""
        return ["json", "xml", "csv", "markdown", "summary"]

    def estimate_file_size(self, format_type: str) -> Dict[str, Any]:
        """
        估算导出文件大小

        Args:
            format_type: 格式类型

        Returns:
            Dict: 估算结果
        """
        try:
            if format_type == "json":
                content = self.formatter.format_json()
            elif format_type == "xml":
                content = self.formatter.format_xml()
            elif format_type == "csv":
                content = self.formatter.format_csv()
            elif format_type == "markdown":
                content = self.formatter.format_markdown()
            elif format_type == "summary":
                summary = self.formatter.format_summary()
                content = json.dumps(summary, indent=2, ensure_ascii=False, default=str)
            else:
                return {"error": f"不支持的格式: {format_type}"}

            estimated_size = len(content.encode('utf-8'))

            return {
                "format": format_type,
                "estimated_size_bytes": estimated_size,
                "estimated_size_kb": round(estimated_size / 1024, 2),
                "estimated_size_mb": round(estimated_size / (1024 * 1024), 3)
            }

        except Exception as e:
            return {"error": f"估算失败: {str(e)}"}