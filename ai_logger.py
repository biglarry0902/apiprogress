#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
AI模型请求和返回日志记录器
用于专门记录AI模型的请求和响应数据，便于后续分析
"""

import json
import os
import time
from datetime import datetime
from typing import Dict, Any, Optional
import threading


class AILogger:
    """AI模型请求和响应日志记录器"""

    def __init__(self, log_dir: str = "logs"):
        """
        初始化AI日志记录器

        Args:
            log_dir: 日志文件目录
        """
        self.log_dir = log_dir
        self.ensure_log_dir()
        self.lock = threading.Lock()

    def ensure_log_dir(self):
        """确保日志目录存在"""
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)

    def get_log_file_path(self, log_type: str = "ai_requests") -> str:
        """
        获取日志文件路径

        Args:
            log_type: 日志类型 ('ai_requests', 'ai_responses', 'ai_errors')

        Returns:
            日志文件完整路径
        """
        today = datetime.now().strftime("%Y-%m-%d")
        filename = f"{log_type}_{today}.jsonl"
        return os.path.join(self.log_dir, filename)

    def log_request(self,
                   task_id: str,
                   node_name: str,
                   model_provider: str,
                   model_name: str,
                   prompt: str,
                   input_data: Optional[Dict[str, Any]] = None,
                   extra_info: Optional[Dict[str, Any]] = None):
        """
        记录AI模型请求

        Args:
            task_id: 任务ID
            node_name: 处理节点名称 (如 "节点A", "节点B", "汇总节点")
            model_provider: 模型提供商 (如 "ollama", "zhipuai", "openrouter")
            model_name: 模型名称 (如 "gemma3:27b", "GLM-4.6")
            prompt: 发送给模型的提示词
            input_data: 输入数据
            extra_info: 额外信息
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "request",
            "task_id": task_id,
            "node_name": node_name,
            "model": {
                "provider": model_provider,
                "name": model_name
            },
            "prompt": prompt,
            "input_data": input_data or {},
            "extra_info": extra_info or {},
            "prompt_length": len(prompt),
            "request_id": f"{task_id}_{node_name}_{int(time.time() * 1000)}"
        }

        self._write_log_entry(log_entry, "ai_requests")
        print(f"📤 AI请求已记录: {node_name} - {model_provider}:{model_name} (提示词长度: {len(prompt)})")

    def log_response(self,
                    task_id: str,
                    node_name: str,
                    model_provider: str,
                    model_name: str,
                    response: str,
                    response_time: float,
                    success: bool = True,
                    error_info: Optional[Dict[str, Any]] = None,
                    extra_info: Optional[Dict[str, Any]] = None):
        """
        记录AI模型响应

        Args:
            task_id: 任务ID
            node_name: 处理节点名称
            model_provider: 模型提供商
            model_name: 模型名称
            response: 模型返回的响应
            response_time: 响应时间（秒）
            success: 请求是否成功
            error_info: 错误信息
            extra_info: 额外信息
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "response",
            "task_id": task_id,
            "node_name": node_name,
            "model": {
                "provider": model_provider,
                "name": model_name
            },
            "response": response,
            "response_time_seconds": round(response_time, 3),
            "response_length": len(response),
            "success": success,
            "error_info": error_info,
            "extra_info": extra_info or {},
            "request_id": f"{task_id}_{node_name}_{int(time.time() * 1000)}"
        }

        if success:
            self._write_log_entry(log_entry, "ai_responses")
            print(f"📥 AI响应已记录: {node_name} - 响应时间: {response_time:.3f}秒 (响应长度: {len(response)})")
        else:
            self._write_log_entry(log_entry, "ai_errors")
            print(f"❌ AI错误已记录: {node_name} - {error_info.get('error', '未知错误') if error_info else '未知错误'}")

    def log_summary(self,
                   task_id: str,
                   total_requests: int,
                   successful_requests: int,
                   failed_requests: int,
                   total_response_time: float,
                   model_usage: Dict[str, int]):
        """
        记录任务处理总结

        Args:
            task_id: 任务ID
            total_requests: 总请求数
            successful_requests: 成功请求数
            failed_requests: 失败请求数
            total_response_time: 总响应时间
            model_usage: 模型使用统计
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "type": "summary",
            "task_id": task_id,
            "statistics": {
                "total_requests": total_requests,
                "successful_requests": successful_requests,
                "failed_requests": failed_requests,
                "success_rate": round(successful_requests / total_requests * 100, 2) if total_requests > 0 else 0,
                "total_response_time_seconds": round(total_response_time, 3),
                "average_response_time_seconds": round(total_response_time / total_requests, 3) if total_requests > 0 else 0
            },
            "model_usage": model_usage
        }

        self._write_log_entry(log_entry, "ai_requests")
        print(f"📊 AI处理总结已记录: 任务 {task_id} - 成功率: {log_entry['statistics']['success_rate']}%")

    def _write_log_entry(self, log_entry: Dict[str, Any], log_type: str):
        """
        写入日志条目到文件

        Args:
            log_entry: 日志条目
            log_type: 日志类型
        """
        with self.lock:
            log_file = self.get_log_file_path(log_type)
            try:
                with open(log_file, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
            except Exception as e:
                print(f"❌ 写入AI日志失败: {e}")

    def get_log_stats(self, date: Optional[str] = None) -> Dict[str, Any]:
        """
        获取日志统计信息

        Args:
            date: 日期字符串 (YYYY-MM-DD)，默认为今天

        Returns:
            统计信息字典
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        stats = {
            "date": date,
            "total_requests": 0,
            "total_responses": 0,
            "total_errors": 0,
            "model_usage": {},
            "average_response_time": 0,
            "total_response_time": 0
        }

        # 统计请求日志
        requests_file = os.path.join(self.log_dir, f"ai_requests_{date}.jsonl")
        if os.path.exists(requests_file):
            try:
                with open(requests_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.strip():
                            entry = json.loads(line)
                            if entry.get("type") == "request":
                                stats["total_requests"] += 1
                                model_key = f"{entry['model']['provider']}:{entry['model']['name']}"
                                stats["model_usage"][model_key] = stats["model_usage"].get(model_key, 0) + 1
                            elif entry.get("type") == "summary":
                                # 更新统计信息
                                if "statistics" in entry:
                                    stats["total_response_time"] += entry["statistics"]["total_response_time_seconds"]
            except Exception as e:
                print(f"❌ 读取请求日志失败: {e}")

        # 统计响应日志
        responses_file = os.path.join(self.log_dir, f"ai_responses_{date}.jsonl")
        response_times = []
        if os.path.exists(responses_file):
            try:
                with open(responses_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.strip():
                            entry = json.loads(line)
                            stats["total_responses"] += 1
                            if entry.get("response_time_seconds"):
                                response_times.append(entry["response_time_seconds"])
            except Exception as e:
                print(f"❌ 读取响应日志失败: {e}")

        # 统计错误日志
        errors_file = os.path.join(self.log_dir, f"ai_errors_{date}.jsonl")
        if os.path.exists(errors_file):
            try:
                with open(errors_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        if line.strip():
                            entry = json.loads(line)
                            stats["total_errors"] += 1
            except Exception as e:
                print(f"❌ 读取错误日志失败: {e}")

        # 计算平均响应时间
        if response_times:
            stats["average_response_time"] = round(sum(response_times) / len(response_times), 3)

        return stats


# 全局AI日志记录器实例
ai_logger = AILogger()


def log_ai_request(task_id: str, node_name: str, model_provider: str, model_name: str,
                  prompt: str, input_data: Optional[Dict[str, Any]] = None,
                  extra_info: Optional[Dict[str, Any]] = None):
    """便捷函数：记录AI请求"""
    ai_logger.log_request(task_id, node_name, model_provider, model_name,
                         prompt, input_data, extra_info)


def log_ai_response(task_id: str, node_name: str, model_provider: str, model_name: str,
                   response: str, response_time: float, success: bool = True,
                   error_info: Optional[Dict[str, Any]] = None,
                   extra_info: Optional[Dict[str, Any]] = None):
    """便捷函数：记录AI响应"""
    ai_logger.log_response(task_id, node_name, model_provider, model_name,
                          response, response_time, success, error_info, extra_info)


def log_ai_summary(task_id: str, total_requests: int, successful_requests: int,
                  failed_requests: int, total_response_time: float,
                  model_usage: Dict[str, int]):
    """便捷函数：记录AI处理总结"""
    ai_logger.log_summary(task_id, total_requests, successful_requests,
                         failed_requests, total_response_time, model_usage)


def get_ai_log_stats(date: Optional[str] = None) -> Dict[str, Any]:
    """便捷函数：获取AI日志统计"""
    return ai_logger.get_log_stats(date)