#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一服务器应用 - 简化版本
整合模板管理接口、HTTP接口和WebSocket接口到单个启动文件
"""

import os
import sys
import socket
import uuid
import json
import time
import asyncio
import threading
import queue
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
import pandas as pd

from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room, leave_room
from werkzeug.utils import secure_filename
from jinja2 import Environment, BaseLoader, Template
from concurrent.futures import ThreadPoolExecutor

# 导入工作流处理器
try:
    from complete_workflow_test import CompleteWorkflowTest
    WORKFLOW_AVAILABLE = True
except ImportError:
    print("工作流处理器不可用，将使用模拟模式")
    WORKFLOW_AVAILABLE = False

# 导入AI客户端
try:
    from fixed_parallel_processor_a import AIModelClient
    AI_CLIENT_AVAILABLE = True
except ImportError:
    print("AI客户端不可用")
    AI_CLIENT_AVAILABLE = False

# 导入AI日志记录器
try:
    from ai_logger import log_ai_request, log_ai_response, log_ai_summary, get_ai_log_stats
    AI_LOGGER_AVAILABLE = True
except ImportError:
    print("AI日志记录器不可用")
    AI_LOGGER_AVAILABLE = False

# 导入缓存管理器
try:
    from cache_manager import CacheManager
    CACHE_AVAILABLE = True
except ImportError as e:
    print(f"缓存管理器不可用: {e}")
    CACHE_AVAILABLE = False

def find_available_port(start_port=5000, max_port=5100):
    """寻找可用端口"""
    for port in range(start_port, max_port):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('127.0.0.1', port))
                return port
        except OSError:
            continue
    return None


@dataclass
class PromptTemplate:
    """提示词模板数据类"""
    id: str
    name: str
    category: str
    description: str
    template_content: str
    parameters: List[Dict[str, Any]]
    version: str = "1.0.0"
    created_at: str = None
    updated_at: str = None
    author: str = "system"
    tags: List[str] = None
    is_active: bool = True
    usage_count: int = 0
    success_rate: float = 0.0

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()
        if self.updated_at is None:
            self.updated_at = datetime.now().isoformat()
        if self.tags is None:
            self.tags = []


class SimpleTaskInfo:
    """简化的任务信息类"""
    def __init__(self, task_id: str, file_name: str, file_path: str,
                 file_size: int, output_name: str, result_file: str, client_id: str = None):
        self.task_id = task_id
        self.file_name = file_name
        self.file_path = file_path
        self.file_size = file_size
        self.output_name = output_name
        self.result_file = result_file
        self.status = "pending"
        self.progress = {
            "current_step": "等待处理",
            "percentage": 0,
            "processed_cases": 0,
            "total_cases": 0,
            "queue_position": 1,
            "estimated_wait_time": 30
        }
        self.statistics = {
            "node_a_success": 0,
            "node_b_success": 0,
            "summary_success": 0,
            "start_time": None,
            "errors": []
        }
        self.error_message = None
        self.created_at = datetime.now().isoformat()
        self.client_id = client_id


class PromptTemplateManager:
    """提示词模板管理器"""

    def __init__(self, storage_file: str = "prompt_templates.json"):
        self.storage_file = storage_file
        self.templates: Dict[str, PromptTemplate] = {}
        self.load_templates()

        if not self.templates:
            self._create_default_templates()

    def load_templates(self):
        """加载模板数据"""
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    templates_data = data.get('templates', {})

                    for template_id, template_data in templates_data.items():
                        self.templates[template_id] = PromptTemplate(**template_data)

                print(f"加载了 {len(self.templates)} 个模板")
            except Exception as e:
                print(f"加载模板数据失败: {e}")
                self._create_default_templates()

    def save_templates(self):
        """保存模板数据"""
        try:
            data = {
                'templates': {
                    template_id: asdict(template)
                    for template_id, template in self.templates.items()
                }
            }

            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

        except Exception as e:
            print(f"保存模板数据失败: {e}")

    def _create_default_templates(self):
        """创建默认模板"""
        default_templates = [
            PromptTemplate(
                id="request_template",
                name="API请求解析模板",
                category="API测试",
                description="用于解析API请求信息，生成测试用例基础信息",
                template_content="""你是一个专业的API测试工程师，请根据以下API请求信息和参数，生成测试用例的名称、请求URL和HTTP方法。

API请求信息：
请求描述：{{request}}
请求参数：{{parameters}}

请按照以下JSON格式返回结果：
{
    "name": "测试用例名称",
    "request_url": "完整的API请求URL地址",
    "method": "HTTP方法"
}

要求：
1. name字段应该简洁明了地描述测试用例的目的
2. request_url应该是完整的API地址
3. method应该是准确的HTTP请求方法
4. 只返回JSON格式的结果，不要包含其他说明文字""",
                parameters=[
                    {
                        "name": "request",
                        "type": "string",
                        "description": "API请求描述",
                        "required": True,
                        "example": "获取用户列表"
                    },
                    {
                        "name": "parameters",
                        "type": "string",
                        "description": "API请求参数",
                        "required": True,
                        "example": "page=1&size=10"
                    }
                ],
                tags=["request", "parsing", "api"]
            )
        ]

        for template in default_templates:
            self.templates[template.id] = template

        print(f"创建了 {len(default_templates)} 个默认模板")

    def list_templates(self, category: str = None, tags: List[str] = None, is_active: bool = None) -> List[PromptTemplate]:
        """列出模板"""
        templates = list(self.templates.values())

        if category:
            templates = [t for t in templates if t.category == category]

        if tags:
            templates = [t for t in templates if any(tag in t.tags for tag in tags)]

        if is_active is not None:
            templates = [t for t in templates if t.is_active == is_active]

        return templates

    def get_template(self, template_id: str) -> Optional[PromptTemplate]:
        """获取模板"""
        return self.templates.get(template_id)

    def create_template(self, template_data: Dict[str, Any]) -> PromptTemplate:
        """创建新模板"""
        template_id = str(uuid.uuid4())
        template = PromptTemplate(id=template_id, **template_data)
        self.templates[template_id] = template
        self.save_templates()
        return template

    def update_template(self, template_id: str, update_data: Dict[str, Any]) -> Optional[PromptTemplate]:
        """更新模板"""
        if template_id not in self.templates:
            return None

        template = self.templates[template_id]
        for key, value in update_data.items():
            if hasattr(template, key):
                setattr(template, key, value)

        template.updated_at = datetime.now().isoformat()
        self.save_templates()
        return template

    def delete_template(self, template_id: str) -> bool:
        """删除模板"""
        if template_id not in self.templates:
            return False

        del self.templates[template_id]
        self.save_templates()
        return True


class SimpleTaskManager:
    """简化的任务管理器"""
    def __init__(self, max_concurrent: int = 2, socketio=None, cache_manager=None):
        self.max_concurrent = max_concurrent
        self.task_queue = queue.Queue()
        self.active_tasks = {}
        self.task_results = {}
        self.executor = ThreadPoolExecutor(max_workers=max_concurrent)
        self.lock = threading.RLock()
        self.socketio = socketio  # 添加socketio属性
        self.cache_manager = cache_manager # 保存 cache_manager
        self._start_workers()

    def _start_workers(self):
        """启动工作线程"""
        for i in range(self.max_concurrent):
            worker = threading.Thread(target=self._worker_loop, name=f"TaskWorker-{i}")
            worker.daemon = True
            worker.start()

    def _worker_loop(self):
        """工作线程主循环"""
        while True:
            try:
                task_info = self.task_queue.get(timeout=1)
                self._execute_task(task_info)
            except queue.Empty:
                continue
            except Exception as e:
                print(f"工作线程异常: {e}")
                continue

    def _execute_task(self, task_info: SimpleTaskInfo):
        """执行任务"""
        try:
            print(f"开始执行任务: {task_info.task_id[:8]}...")
            with self.lock:
                # 任务已经在submit_task中添加到active_tasks了
                task_info.status = "processing"
                print(f"任务状态已更新为processing: {task_info.task_id[:8]}...")

            # 使用真实工作流处理器
            if WORKFLOW_AVAILABLE:
                print("使用真实工作流处理器")
                success = self._run_real_workflow(task_info)
            else:
                print("工作流不可用，使用模拟模式")
                success = self._simulate_task_progress(task_info)

            with self.lock:
                task_info.status = "completed" if success else "failed"
                if success:
                    task_info.progress["percentage"] = 100
                    task_info.progress["current_step"] = "处理完成"

                self.task_results[task_info.task_id] = {
                    "task_info": task_info,
                    "expires_at": (datetime.now() + timedelta(hours=24)).isoformat()
                }

                self.active_tasks.pop(task_info.task_id, None)
                print(f"任务完成: {task_info.task_id[:8]}, 状态: {task_info.status}")

        except Exception as e:
            print(f"任务执行异常: {e}")
            with self.lock:
                task_info.status = "failed"
                task_info.error_message = str(e)
                self.active_tasks.pop(task_info.task_id, None)

            # 发送任务失败事件
            if self.socketio:
                try:
                    self.socketio.emit('task_update', {
                        'event': 'task_failed',
                        'task_id': task_info.task_id,
                        'status': 'failed',
                        'error_message': task_info.error_message,
                        'timestamp': datetime.now().isoformat()
                    }, room=task_info.task_id)
                    print(f"WebSocket任务失败事件已发送: {task_info.task_id[:8]}")
                except Exception as ws_e:
                    print(f"发送WebSocket任务失败事件异常: {ws_e}")

    def _send_progress_update(self, task_info: SimpleTaskInfo):
        """发送WebSocket进度更新"""
        if self.socketio:
            try:
                self.socketio.emit('task_update', {
                    'event': 'progress_update',
                    'task_id': task_info.task_id,
                    'status': task_info.status,
                    'progress': task_info.progress,
                    'timestamp': datetime.now().isoformat()
                }, room=task_info.task_id)
                print(f"WebSocket进度更新已发送: {task_info.progress['percentage']}% - {task_info.progress['current_step']}")
            except Exception as e:
                print(f"发送WebSocket进度更新失败: {e}")

    def _run_real_workflow(self, task_info: SimpleTaskInfo) -> bool:
        """运行真实的工作流处理器"""
        workflow_start_time = time.time()
        total_cases = 0
        successful_cases = 0
        failed_cases = 0
        total_ai_response_time = 0
        model_usage = {}

        try:
            # 记录AI请求日志：任务开始
            if AI_LOGGER_AVAILABLE:
                try:
                    log_ai_request(
                        task_id=task_info.task_id,
                        node_name="工作流开始",
                        model_provider="system",
                        model_name="workflow",
                        prompt=f"开始处理任务: {task_info.file_name}",
                        input_data={"file_path": task_info.file_path, "result_path": task_info.result_file},
                        extra_info={"workflow_type": "CompleteWorkflowTest", "start_time": workflow_start_time}
                    )
                except Exception as log_error:
                    print(f"记录AI工作流开始日志失败: {log_error}")

            workflow = CompleteWorkflowTest(
                excel_file=task_info.file_path,
                output_file=task_info.result_file,
                cache_manager=self.cache_manager
            )

            # 设置进度回调函数
            def progress_callback(progress_data):
                """工作流进度回调函数"""
                if self.socketio:
                    # 🔧 修复：更新任务进度信息
                    if 'current_case' in progress_data and 'total_cases' in progress_data:
                        # 计算百分比
                        if progress_data['total_cases'] > 0:
                            percentage = (progress_data['current_case'] / progress_data['total_cases']) * 100
                        else:
                            percentage = 0

                        # 从工作流获取 message 和 success 字段
                        message = progress_data.get('message', f"处理用例 {progress_data['current_case']}/{progress_data['total_cases']}")
                        success = progress_data.get('success', True)

                        # 更新task_info中的进度信息
                        task_info.progress.update({
                            'percentage': round(percentage, 1),
                            'current_step': message,  # 保留 current_step 用于兼容
                            'message': message,        # 添加 message 字段
                            'success': success,        # 添加 success 字段
                            'current_case': progress_data['current_case'],  # 当前用例数
                            'total_cases': progress_data['total_cases'],    # 总用例数
                            'processed_cases': progress_data.get('processed_cases', progress_data['current_case']),
                            'remaining_cases': progress_data.get('remaining_cases', progress_data['total_cases'] - progress_data['current_case'])
                        })

                    self.socketio.emit('task_update', {
                        'event': 'case_progress',
                        'task_id': task_info.task_id,
                        'status': 'processing',
                        'progress': task_info.progress,  # 使用更新后的进度信息
                        'raw_progress': progress_data,    # 保留原始数据用于调试
                        'timestamp': datetime.now().isoformat()
                    }, room=task_info.task_id)

            workflow.set_progress_callback(progress_callback)

            # 发送任务开始事件
            if self.socketio:
                self.socketio.emit('task_update', {
                    'event': 'task_started',
                    'task_id': task_info.task_id,
                    'status': 'processing',
                    'progress': {
                        'current_step': '开始完整工作流处理',
                        'percentage': 10,
                        'processed_cases': 0,
                        'total_cases': 0
                    },
                    'timestamp': datetime.now().isoformat()
                }, room=task_info.task_id)
            print(f"任务开始: {task_info.task_id[:8]}")

            # 执行完整工作流（修复：使用完整工作流而不是分步调用）
            task_info.progress.update({
                "current_step": "执行完整AI工作流（Excel处理 + URL解析 + 脚本生成 + 总结）",
                "percentage": 50
            })
            self._send_progress_update(task_info)

            # 使用完整工作流确保所有步骤按正确顺序执行
            success = workflow.run_complete_workflow()


            if not success:
                if AI_LOGGER_AVAILABLE:
                    try:
                        log_ai_response(
                            task_id=task_info.task_id,
                            node_name="工作流失败",
                            model_provider="system",
                            model_name="workflow",
                            response="完整工作流执行失败",
                            response_time=time.time() - workflow_start_time,
                            success=False,
                            error_info={"error": "完整工作流执行失败", "step": "run_complete_workflow"}
                        )
                    except Exception as log_error:
                        print(f"记录AI工作流失败日志失败: {log_error}")
                return False

            # 获取工作流统计信息
            workflow_stats = workflow.stats
            total_cases = workflow_stats.get("total_test_cases", 0)
            cache_hits = workflow_stats.get("cache_hits", 0)  # 缓存命中的请求数
            ai_processed = workflow_stats.get("parallel_executions", 0)  # AI 处理的测试用例数
            
            # 获取成功和失败的用例数（统一为测试用例维度）
            ai_successful = workflow_stats.get("summary_success", 0)  # AI 成功的测试用例数
            
            # 计算缓存命中的测试用例数
            # 如果有缓存命中且没有 AI 处理，说明所有用例都从缓存成功
            if cache_hits > 0 and ai_processed == 0:
                cache_successful_cases = total_cases
            else:
                cache_successful_cases = 0
            
            successful_cases = cache_successful_cases + ai_successful
            failed_cases = total_cases - successful_cases
            processed_cases = total_cases  # 已处理的用例数等于总用例数

            # 更新进度信息
            task_info.progress.update({
                "total_cases": total_cases,
                "processed_cases": processed_cases
            })

            # 发送完成前的进度更新
            task_info.progress.update({
                "current_step": "工作流执行完成，准备保存结果",
                "percentage": 90
            })
            self._send_progress_update(task_info)

            workflow_end_time = time.time()
            total_ai_response_time = workflow_end_time - workflow_start_time

            # 统计模型使用情况（假设主要使用ollama gemma3:27b）
            model_usage = {
                "ollama:gemma3:27b": successful_cases * 3  # 每个测试用例通常经过3个AI节点处理
            }

            # 记录AI工作流成功总结日志
            if AI_LOGGER_AVAILABLE:
                try:
                    log_ai_summary(
                        task_id=task_info.task_id,
                        total_requests=successful_cases * 3,  # 假设每个用例3个AI请求
                        successful_requests=successful_cases * 3,
                        failed_requests=failed_cases * 3,
                        total_response_time=total_ai_response_time,
                        model_usage=model_usage
                    )
                except Exception as log_error:
                    print(f"记录AI工作流总结日志失败: {log_error}")

            # 发送任务完成事件
            if self.socketio:
                file_size = 0
                if os.path.exists(task_info.result_file):
                    file_size = os.path.getsize(task_info.result_file)

                self.socketio.emit('task_update', {
                    'event': 'task_completed',
                    'task_id': task_info.task_id,
                    'status': 'completed',
                    'progress': {
                        'current_step': '处理完成',
                        'percentage': 100,
                        'processed_cases': task_info.progress.get('processed_cases', 0),
                        'total_cases': task_info.progress.get('total_cases', 0)
                    },
                    'result_file': task_info.result_file,
                    'result_file_size': file_size,
                    'timestamp': datetime.now().isoformat()
                }, room=task_info.task_id)

            print(f"任务完成: {task_info.task_id[:8]} - 成功处理 {successful_cases}/{total_cases} 个测试用例")

            return True

        except Exception as e:
            # 记录AI工作流异常日志
            if AI_LOGGER_AVAILABLE:
                try:
                    log_ai_response(
                        task_id=task_info.task_id,
                        node_name="工作流异常",
                        model_provider="system",
                        model_name="workflow",
                        response=f"工作流处理异常: {str(e)}",
                        response_time=time.time() - workflow_start_time,
                        success=False,
                        error_info={"error": str(e), "type": "workflow_exception"}
                    )
                except Exception as log_error:
                    print(f"记录AI工作流异常日志失败: {log_error}")

            print(f"工作流处理失败: {e}")
            return False

    def _simulate_task_progress(self, task_info: SimpleTaskInfo):
        """模拟任务进度"""
        # 发送任务开始事件
        if self.socketio:
            self.socketio.emit('task_update', {
                'event': 'task_started',
                'task_id': task_info.task_id,
                'status': 'processing',
                'progress': {
                    'current_step': 'Excel数据处理',
                    'percentage': 0,
                    'processed_cases': 0,
                    'total_cases': 0
                },
                'timestamp': datetime.now().isoformat()
            }, room=task_info.task_id)

        steps = [
            ("Excel数据处理", 20),
            ("加载Excel处理结果", 40),
            ("并行处理所有测试用例", 70),
            ("批量保存到最终文件", 90),
            ("处理完成", 100)
        ]

        for step_name, percentage in steps:
            time.sleep(1)
            task_info.progress.update({
                "current_step": step_name,
                "percentage": percentage
            })
            self._send_progress_update(task_info)

        # 发送任务完成事件
        if self.socketio:
            file_size = 0
            if os.path.exists(task_info.result_file):
                file_size = os.path.getsize(task_info.result_file)

            self.socketio.emit('task_update', {
                'event': 'task_completed',
                'task_id': task_info.task_id,
                'status': 'completed',
                'progress': {
                    'current_step': '处理完成',
                    'percentage': 100,
                    'processed_cases': 0,
                    'total_cases': 0
                },
                'result_file': task_info.result_file,
                'result_file_size': file_size,
                'timestamp': datetime.now().isoformat()
            }, room=task_info.task_id)

        return True

    def submit_task(self, task_info: SimpleTaskInfo) -> str:
        """提交任务"""
        # 立即将任务添加到active_tasks，确保状态查询能找到
        with self.lock:
            self.active_tasks[task_info.task_id] = task_info
            print(f"任务已提交并加入active_tasks: {task_info.task_id[:8]}...")

        # 将任务放入队列等待处理
        self.task_queue.put(task_info)
        return task_info.task_id

    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """获取任务信息"""
        with self.lock:
            if task_id in self.active_tasks:
                task = self.active_tasks[task_id]

                # 动态计算队列位置和等待时间
                stats = self.get_system_stats()
                queue_position = stats["queued_tasks"] + 1  # 加上当前任务
                estimated_wait = queue_position * 30  # 预估等待时间（秒）

                # 更新任务进度信息
                progress = task.progress.copy()
                progress["queue_position"] = queue_position
                progress["estimated_wait_time"] = min(estimated_wait, 300)  # 最多5分钟预估

                return {
                    "task_id": task.task_id,
                    "file_name": task.file_name,
                    "status": task.status,
                    "progress": progress,
                    "error_message": task.error_message,
                    "created_at": task.created_at,
                    "result_file": task.result_file
                }

            if task_id in self.task_results:
                result = self.task_results[task_id]
                expires_at = datetime.fromisoformat(result["expires_at"])
                if datetime.now() < expires_at:
                    task = result["task_info"]

                    # 已完成的任务队列位置为0，等待时间为0
                    progress = task.progress.copy()
                    progress["queue_position"] = 0
                    progress["estimated_wait_time"] = 0

                    return {
                        "task_id": task.task_id,
                        "file_name": task.file_name,
                        "status": task.status,
                        "progress": progress,
                        "error_message": task.error_message,
                        "created_at": task.created_at,
                        "result_file": task.result_file
                    }
                else:
                    del self.task_results[task_id]

            return None

    def get_system_stats(self) -> Dict[str, Any]:
        """获取系统统计"""
        with self.lock:
            return {
                "active_tasks": len(self.active_tasks),
                "queued_tasks": self.task_queue.qsize(),
                "max_concurrent": self.max_concurrent,
                "cached_results": len(self.task_results)
            }


class UnifiedApp:
    """统一应用类"""

    def __init__(self, port=None):
        if port is None:
            port = find_available_port()
            if not port:
                print("无法找到可用端口 (5000-5099)")
                sys.exit(1)

        self.port = port

        # Flask应用初始化
        self.app = Flask(__name__)
        CORS(self.app)

        # 配置
        self.app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB
        self.app.config['UPLOAD_FOLDER'] = 'uploads'
        self.app.config['RESULTS_FOLDER'] = 'results'
        self.app.config['ALLOWED_EXTENSIONS'] = {'xlsx', 'xls'}

        # 确保目录存在
        os.makedirs(self.app.config['UPLOAD_FOLDER'], exist_ok=True)
        os.makedirs(self.app.config['RESULTS_FOLDER'], exist_ok=True)

        # SocketIO初始化
        try:
            self.socketio = SocketIO(
                self.app,
                cors_allowed_origins="*",
                async_mode='threading',
                ping_timeout=30,
                ping_interval=15,
                engineio_logger=False,
                socketio_logger=False
            )
            print("SocketIO初始化成功")
        except Exception as e:
            print(f"SocketIO初始化失败: {e}")
            self.socketio = None

        # 初始化组件
        self.template_manager = PromptTemplateManager()
        
        # 初始化缓存管理器
        self.cache_manager = None
        if CACHE_AVAILABLE:
            try:
                self.cache_manager = CacheManager()
                print("缓存管理器初始化成功")
            except Exception as e:
                print(f"缓存管理器初始化失败: {e}")
                self.cache_manager = None

        self.task_manager = SimpleTaskManager(max_concurrent=2, socketio=self.socketio, cache_manager=self.cache_manager)
        self.websocket_clients = {}

        if AI_CLIENT_AVAILABLE:
            try:
                self.ai_client = AIModelClient()
            except Exception as e:
                print(f"AI客户端初始化失败: {e}")
                self.ai_client = None
        else:
            self.ai_client = None

        # 注册路由
        self._register_routes()

    def _register_routes(self):
        """注册所有路由"""

        # 主页路由
        @self.app.route('/')
        def index():
            return jsonify({
                "message": "统一API服务器运行中",
                "port": self.port,
                "timestamp": datetime.now().isoformat(),
                "websocket_enabled": self.socketio is not None,
                "workflow_available": WORKFLOW_AVAILABLE,
                "features": {
                    "excel_processing": True,
                    "template_management": True,
                    "websocket_support": self.socketio is not None,
                    "ai_debugging": self.ai_client is not None
                }
            })

        # 提示词调试界面路由
        @self.app.route('/prompt-debugger')
        def prompt_debugger():
            # 返回简单的HTML页面或重定向
            return '''
            <!DOCTYPE html>
            <html>
            <head>
                <title>提示词调试器</title>
                <meta charset="utf-8">
            </head>
            <body>
                <h1>提示词调试器</h1>
                <p>统一API服务器运行中</p>
                <p>端口: {port}</p>
                <p><a href="/api/health">API健康检查</a></p>
            </body>
            </html>
            '''.format(port=self.port)

        # 健康检查
        @self.app.route('/api/health', methods=['GET'])
        def health_check():
            try:
                task_stats = self.task_manager.get_system_stats()
                return jsonify({
                    "success": True,
                    "message": "统一API服务正常运行",
                    "timestamp": datetime.now().isoformat(),
                    "system_stats": task_stats,
                    "websocket_clients": len(self.websocket_clients),
                    "port": self.port,
                    "websocket_enabled": self.socketio is not None,
                    "features": {
                        "excel_processing": True,
                        "template_management": True,
                        "ai_debugging": self.ai_client is not None
                    }
                })
            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"健康检查失败: {str(e)}"
                }), 500

        # 缓存导入路由
        @self.app.route('/api/cache/import', methods=['POST'])
        def import_cache():
            if not self.cache_manager:
                return jsonify({
                    "success": False,
                    "message": "缓存功能未启用"
                }), 503
                
            try:
                if 'file' not in request.files:
                    return jsonify({"success": False, "message": "没有找到文件"}), 400
                    
                file = request.files['file']
                if file.filename == '':
                    return jsonify({"success": False, "message": "文件名为空"}), 400
                    
                if not file.filename.endswith('.json'):
                    return jsonify({"success": False, "message": "只支持 JSON 文件"}), 400
                    
                # 读取 JSON 内容
                content = file.read().decode('utf-8')
                json_data = json.loads(content)
                
                # 执行导入
                stats = self.cache_manager.import_hoppscotch_json(json_data)
                
                return jsonify({
                    "success": True,
                    "message": "缓存导入完成",
                    "data": stats
                })
                
            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"导入失败: {str(e)}"
                }), 500

        # Excel处理相关路由
        print("DEBUG: About to define upload-excel route")
        @self.app.route('/api/upload-excel', methods=['POST'])
        def upload_excel():
            print("=" * 80, flush=True)
            print("UPLOAD ROUTE CALLED: Received POST request to /api/upload-excel", flush=True)
            print("=" * 80, flush=True)
            try:
                if 'file' not in request.files:
                    return jsonify({
                        "success": False,
                        "message": "没有找到文件",
                        "error_code": "MISSING_FILE"
                    }), 400

                file = request.files['file']
                if file.filename == '':
                    return jsonify({
                        "success": False,
                        "message": "文件名为空",
                        "error_code": "EMPTY_FILENAME"
                    }), 400

                # 检查文件格式
                if not self._allowed_file(file.filename):
                    return jsonify({
                        "success": False,
                        "message": "不支持的文件格式，仅支持.xlsx和.xls文件",
                        "error_code": "INVALID_FILE_FORMAT"
                    }), 422

                # 获取参数
                output_name = request.form.get('output_name', 'result.json')
                parallel = request.form.get('parallel', 'true').lower() == 'true'
                client_id = request.form.get('client_id') or 'default_client'

                # 保存文件
                print(f"开始保存文件: {file.filename}")
                original_filename = secure_filename(file.filename)
                unique_filename = self._generate_unique_filename(original_filename)
                file_path = os.path.join(self.app.config['UPLOAD_FOLDER'], unique_filename)
                file.save(file_path)
                print(f"文件保存完成: {file_path}")

                # 生成结果文件路径
                result_filename = f"{unique_filename.replace('.xlsx', '').replace('.xls', '')}_{output_name}"
                result_path = os.path.join(self.app.config['RESULTS_FOLDER'], result_filename)

                # 创建任务
                task_info = SimpleTaskInfo(
                    task_id=str(uuid.uuid4()),
                    file_name=original_filename,
                    file_path=file_path,
                    file_size=os.path.getsize(file_path),
                    output_name=output_name,
                    result_file=result_path,
                    client_id=client_id
                )

                # 提交任务
                print(f"DEBUG: 准备提交任务: {task_info.task_id[:8]}...")
                print(f"DEBUG: 任务管理器类型: {type(self.task_manager)}")
                try:
                    submitted_task_id = self.task_manager.submit_task(task_info)
                    print(f"DEBUG: 任务已提交，ID: {submitted_task_id[:8] if submitted_task_id else 'None'}")
                except Exception as submit_error:
                    print(f"ERROR: 任务提交失败: {submit_error}")
                    import traceback
                    traceback.print_exc()
                    return jsonify({
                        "success": False,
                        "message": f"任务提交失败: {str(submit_error)}",
                        "error_code": "TASK_SUBMIT_FAILED"
                    }), 500

                # 获取系统统计信息计算队列位置
                try:
                    stats = self.task_manager.get_system_stats()
                    queue_position = stats.get("active_tasks", 0) + 1  # 加上当前任务
                    estimated_wait = queue_position * 30  # 预估等待时间（秒）
                    priority = 1  # 默认优先级
                except:
                    queue_position = 1
                    estimated_wait = 30
                    priority = 1

                return jsonify({
                    "success": True,
                    "message": "文件上传成功，已加入处理队列",
                    "data": {
                        "task_id": submitted_task_id,
                        "file_name": original_filename,
                        "file_size": task_info.file_size,
                        "queue_position": queue_position,
                        "estimated_wait_time": min(estimated_wait, 300),  # 最多5分钟预估
                        "parallel": parallel,
                        "priority": priority,
                        "client_id": client_id,
                        "websocket_enabled": self.socketio is not None,
                        "status_url": f"/api/task-status/{submitted_task_id}",
                        "download_url": f"/api/download-result/{submitted_task_id}",
                        "websocket_events": [
                            "task_started",
                            "progress_update",
                            "task_completed",
                            "task_failed",
                            "task_error"
                        ]
                    }
                }), 201

            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"文件上传失败: {str(e)}",
                    "error_code": "UPLOAD_FAILED"
                }), 500

        @self.app.route('/api/task-status/<task_id>', methods=['GET'])
        def get_task_status(task_id: str):
            try:
                task_data = self.task_manager.get_task(task_id)

                if not task_data:
                    return jsonify({
                        "success": False,
                        "message": "任务不存在或已过期",
                        "error_code": "TASK_NOT_FOUND"
                    }), 404

                return jsonify({
                    "success": True,
                    "data": task_data
                })

            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"获取任务状态失败: {str(e)}",
                    "error_code": "STATUS_QUERY_FAILED"
                }), 500

        @self.app.route('/api/download-result/<task_id>', methods=['GET'])
        def download_result(task_id: str):
            try:
                task_data = self.task_manager.get_task(task_id)

                if not task_data:
                    return jsonify({
                        "success": False,
                        "message": "任务不存在或已过期",
                        "error_code": "TASK_NOT_FOUND"
                    }), 404

                if task_data["status"] != "completed":
                    return jsonify({
                        "success": False,
                        "message": f"任务未完成，当前状态: {task_data['status']}",
                        "error_code": "TASK_NOT_COMPLETED"
                    }), 400

                result_file = task_data.get("result_file")
                if not result_file or not os.path.exists(result_file):
                    return jsonify({
                        "success": False,
                        "message": "结果文件不存在",
                        "error_code": "RESULT_FILE_NOT_FOUND"
                    }), 404

                output_name = task_data.get("output_name", "result.json")
                return send_file(
                    result_file,
                    as_attachment=True,
                    download_name=output_name,
                    mimetype='application/json'
                )

            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"下载失败: {str(e)}",
                    "error_code": "DOWNLOAD_FAILED"
                }), 500

        # 模板管理相关路由
        @self.app.route('/api/prompt-templates', methods=['GET'])
        def list_templates():
            try:
                category = request.args.get('category')
                tags = request.args.getlist('tags')
                is_active = request.args.get('is_active')
                page = int(request.args.get('page', 1))
                limit = int(request.args.get('limit', 20))

                if is_active is not None:
                    is_active = is_active.lower() == 'true'

                templates = self.template_manager.list_templates(
                    category=category,
                    tags=tags,
                    is_active=is_active
                )

                start = (page - 1) * limit
                end = start + limit
                paginated_templates = templates[start:end]

                return jsonify({
                    "success": True,
                    "data": {
                        "templates": [asdict(t) for t in paginated_templates],
                        "total": len(templates),
                        "page": page,
                        "limit": limit
                    }
                })

            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"获取模板列表失败: {str(e)}"
                }), 500

        @self.app.route('/api/prompt-templates/<template_id>', methods=['GET'])
        def get_template(template_id: str):
            try:
                template = self.template_manager.get_template(template_id)
                if not template:
                    return jsonify({
                        "success": False,
                        "message": "模板不存在"
                    }), 404

                return jsonify({
                    "success": True,
                    "data": asdict(template)
                })

            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"获取模板失败: {str(e)}"
                }), 500

        @self.app.route('/api/prompt-templates/<template_id>', methods=['PUT'])
        def update_template(template_id: str):
            try:
                data = request.get_json()
                if not data:
                    return jsonify({
                        "success": False,
                        "message": "请求数据不能为空"
                    }), 400

                template = self.template_manager.update_template(template_id, data)
                if not template:
                    return jsonify({
                        "success": False,
                        "message": "模板不存在"
                    }), 404

                return jsonify({
                    "success": True,
                    "data": asdict(template)
                })

            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"更新模板失败: {str(e)}"
                }), 500

        @self.app.route('/api/prompt-templates/<template_id>', methods=['DELETE'])
        def delete_template(template_id: str):
            try:
                success = self.template_manager.delete_template(template_id)
                if not success:
                    return jsonify({
                        "success": False,
                        "message": "模板不存在"
                    }), 404

                return jsonify({
                    "success": True,
                    "message": "模板删除成功"
                })

            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"删除模板失败: {str(e)}"
                }), 500

        @self.app.route('/api/prompt-templates', methods=['POST'])
        def create_template():
            try:
                data = request.get_json()
                if not data:
                    return jsonify({
                        "success": False,
                        "message": "请求数据不能为空"
                    }), 400

                required_fields = ['name', 'category', 'description', 'template_content', 'parameters']
                for field in required_fields:
                    if field not in data:
                        return jsonify({
                            "success": False,
                            "message": f"缺少必需字段: {field}"
                        }), 400

                template = self.template_manager.create_template(data)

                return jsonify({
                    "success": True,
                    "data": asdict(template)
                }), 201

            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"创建模板失败: {str(e)}"
                }), 500

        # 模板渲染路由
        @self.app.route('/api/prompt-templates/<template_id>/render', methods=['POST'])
        def render_template(template_id: str):
            try:
                data = request.get_json()
                parameters = data.get('parameters', {})

                template = self.template_manager.get_template(template_id)
                if not template:
                    return jsonify({
                        "success": False,
                        "message": "模板不存在"
                    }), 404

                # 渲染模板
                jinja_env = Environment(loader=BaseLoader())
                jinja_template = jinja_env.from_string(template.template_content)
                rendered_prompt = jinja_template.render(**parameters)

                return jsonify({
                    "success": True,
                    "data": {
                        "rendered_prompt": rendered_prompt,
                        "template_info": {
                            "name": template.name,
                            "category": template.category
                        }
                    }
                })

            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"渲染模板失败: {str(e)}"
                }), 500

        # 模板调试路由
        @self.app.route('/api/prompt-templates/<template_id>/debug', methods=['POST'])
        def debug_template(template_id: str):
            try:
                data = request.get_json()
                parameters = data.get('parameters', {})
                model_config = data.get('model_config', {})

                template = self.template_manager.get_template(template_id)
                if not template:
                    return jsonify({
                        "success": False,
                        "message": "模板不存在"
                    }), 404

                if not self.ai_client:
                    return jsonify({
                        "success": False,
                        "message": "AI客户端不可用"
                    }), 503

                # 渲染模板
                jinja_env = Environment(loader=BaseLoader())
                jinja_template = jinja_env.from_string(template.template_content)
                rendered_prompt = jinja_template.render(**parameters)

                # 调用AI模型
                start_time = time.time()
                ai_response = self.ai_client.generate_response(rendered_prompt)
                execution_time = time.time() - start_time

                if not ai_response:
                    return jsonify({
                        "success": False,
                        "message": "AI模型调用失败"
                    }), 500

                return jsonify({
                    "success": True,
                    "data": {
                        "rendered_prompt": rendered_prompt,
                        "ai_response": ai_response,
                        "execution_time": execution_time,
                        "model_used": "AI Model"
                    }
                })

            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"调试模板失败: {str(e)}"
                }), 500

        # 直接渲染模板路由
        @self.app.route('/api/prompt-templates/render', methods=['POST'])
        def render_template_direct():
            try:
                data = request.get_json()
                if not data:
                    return jsonify({
                        "success": False,
                        "message": "请求数据不能为空"
                    }), 400

                template_content = data.get('template_content', '')
                parameters = data.get('parameters', {})

                if not template_content:
                    return jsonify({
                        "success": False,
                        "message": "模板内容不能为空"
                    }), 400

                # 直接渲染模板
                jinja_env = Environment(loader=BaseLoader())
                template = Template(template_content)
                rendered = template.render(**parameters)

                return jsonify({
                    "success": True,
                    "rendered": rendered,
                    "message": "模板渲染成功"
                })

            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"渲染模板失败: {str(e)}"
                }), 500

        # 直接调试模板路由
        @self.app.route('/api/prompt-templates/debug', methods=['POST'])
        def debug_template_direct():
            try:
                data = request.get_json()
                if not data:
                    return jsonify({
                        "success": False,
                        "message": "请求数据不能为空"
                    }), 400

                template_content = data.get('template_content', '')
                parameters = data.get('parameters', {})

                if not template_content:
                    return jsonify({
                        "success": False,
                        "message": "模板内容不能为空"
                    }), 400

                if not self.ai_client:
                    # 如果没有AI客户端，返回模拟响应
                    return jsonify({
                        "success": True,
                        "session_id": str(uuid.uuid4()),
                        "suggestions": [
                            "建议：模板结构清晰",
                            "建议：参数定义合理"
                        ],
                        "ai_response": "这是一个模拟的AI响应，用于测试模板调试功能",
                        "improved_template": template_content,
                        "message": "调试完成（模拟模式）"
                    })

                # 调用真实AI模型进行调试
                start_time = time.time()

                # 记录AI请求日志
                session_id = str(uuid.uuid4())
                if AI_LOGGER_AVAILABLE:
                    try:
                        model_info = getattr(self.ai_client, 'get_model_info', lambda: {"provider": "unknown", "model": "unknown"})()
                        log_ai_request(
                            task_id=session_id,
                            node_name="调试接口",
                            model_provider=model_info.get("provider", "unknown"),
                            model_name=model_info.get("model", "unknown"),
                            prompt=template_content,
                            input_data={"parameters": parameters},
                            extra_info={"interface": "/api/prompt-templates/debug", "template_length": len(template_content)}
                        )
                    except Exception as log_error:
                        print(f"记录AI请求日志失败: {log_error}")

                # 调用AI模型
                ai_response = self.ai_client.generate_response(template_content)
                execution_time = time.time() - start_time

                # 记录AI响应日志
                if AI_LOGGER_AVAILABLE:
                    try:
                        model_info = getattr(self.ai_client, 'get_model_info', lambda: {"provider": "unknown", "model": "unknown"})()
                        log_ai_response(
                            task_id=session_id,
                            node_name="调试接口",
                            model_provider=model_info.get("provider", "unknown"),
                            model_name=model_info.get("model", "unknown"),
                            response=ai_response,
                            response_time=execution_time,
                            success=True,
                            extra_info={"interface": "/api/prompt-templates/debug", "response_length": len(ai_response)}
                        )
                    except Exception as log_error:
                        print(f"记录AI响应日志失败: {log_error}")

                return jsonify({
                    "success": True,
                    "session_id": session_id,
                    "suggestions": [ai_response[:200] + "..." if len(ai_response) > 200 else ai_response],
                    "ai_response": ai_response,
                    "improved_template": template_content,
                    "execution_time": execution_time,
                    "message": "调试完成"
                })

            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"调试失败: {str(e)}"
                }), 500

        # AI日志统计路由
        @self.app.route('/api/ai-log-stats', methods=['GET'])
        def get_ai_log_stats_api():
            """获取AI日志统计信息"""
            try:
                date = request.args.get('date')  # 可选日期参数 YYYY-MM-DD

                if not AI_LOGGER_AVAILABLE:
                    return jsonify({
                        "success": False,
                        "message": "AI日志记录器不可用",
                        "data": None
                    }), 503

                stats = get_ai_log_stats(date)
                return jsonify({
                    "success": True,
                    "message": "AI日志统计获取成功",
                    "data": stats
                })

            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"获取AI日志统计失败: {str(e)}",
                    "error_code": "AI_LOG_STATS_FAILED"
                }), 500

        # 系统状态路由
        @self.app.route('/api/system-status', methods=['GET'])
        def get_system_status():
            try:
                task_stats = self.task_manager.get_system_stats()

                # 获取AI日志统计信息
                ai_log_stats = {}
                if AI_LOGGER_AVAILABLE:
                    try:
                        ai_log_stats = get_ai_log_stats()
                    except Exception as e:
                        print(f"获取AI日志统计失败: {e}")
                        ai_log_stats = {"error": str(e)}

                return jsonify({
                    "success": True,
                    "data": {
                        "system_health": "healthy",
                        "task_statistics": task_stats,
                        "websocket_statistics": {
                            "connected_clients": len(self.websocket_clients)
                        },
                        "template_statistics": {
                            "total_templates": len(self.template_manager.templates),
                            "active_templates": len([t for t in self.template_manager.templates.values() if t.is_active])
                        },
                        "ai_log_statistics": ai_log_stats,
                        "server_info": {
                            "port": self.port,
                            "websocket_enabled": self.socketio is not None,
                            "workflow_available": WORKFLOW_AVAILABLE,
                            "ai_client_available": self.ai_client is not None,
                            "ai_logger_available": AI_LOGGER_AVAILABLE
                        }
                    }
                })

            except Exception as e:
                return jsonify({
                    "success": False,
                    "message": f"获取系统状态失败: {str(e)}",
                    "error_code": "SYSTEM_STATUS_FAILED"
                }), 500

        # WebSocket事件处理
        if self.socketio:
            @self.socketio.on('connect')
            def handle_connect():
                client_id = request.sid
                self.websocket_clients[client_id] = {
                    'connected_at': datetime.now().isoformat()
                }
                emit('connected', {
                    'client_id': client_id,
                    'message': 'WebSocket连接成功',
                    'timestamp': datetime.now().isoformat()
                })
                print(f"WebSocket客户端连接: {client_id}")

            @self.socketio.on('disconnect')
            def handle_disconnect():
                client_id = request.sid
                self.websocket_clients.pop(client_id, None)
                print(f"WebSocket客户端断开: {client_id}")

            @self.socketio.on('join_task_room')
            def handle_join_task_room(data):
                client_id = request.sid
                task_id = data.get('task_id')
                if task_id:
                    join_room(task_id)
                    emit('joined_room', {
                        'task_id': task_id,
                        'message': f'已加入任务 {task_id} 的房间'
                    })

            @self.socketio.on('ping')
            def handle_ping():
                emit('pong', {'timestamp': datetime.now().isoformat()})

            @self.socketio.on('get_task_status')
            def handle_get_task_status(data):
                task_id = data.get('task_id')
                if task_id and task_id in self.tasks:
                    task_info = self.tasks[task_id]
                    emit('task_status_update', {
                        'event': 'status_query',
                        'task_id': task_id,
                        'data': {
                            'task_id': task_id,
                            'file_name': task_info.file_name,
                            'status': task_info.status,
                            'progress': task_info.progress,
                            'detailed_info': {
                                'workflow_node': task_info.progress.get('workflow_node', 'N/A'),
                                'processed_cases': task_info.progress.get('processed_cases', 0),
                                'total_cases': task_info.progress.get('total_cases', 0),
                                'step_description': task_info.progress.get('step_description', 'N/A'),
                                'estimated_remaining_time': 60
                            },
                            'created_at': task_info.created_at
                        },
                        'timestamp': datetime.now().isoformat()
                    })
                else:
                    emit('task_status_update', {
                        'event': 'task_not_found',
                        'task_id': task_id,
                        'message': '任务不存在或已过期',
                        'timestamp': datetime.now().isoformat()
                    })

    def _allowed_file(self, filename: str) -> bool:
        """检查文件格式是否允许"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in self.app.config['ALLOWED_EXTENSIONS']

    def _generate_unique_filename(self, original_name: str) -> str:
        """生成唯一文件名"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')[:-3]
        name, ext = os.path.splitext(original_name)
        return f"{timestamp}_{name}{ext}"

    def run(self):
        """运行应用"""
        print("启动统一API服务器...")
        print("=" * 60)
        print(f"服务器配置完成")
        print(f"   端口: {self.port}")
        print(f"   WebSocket: {'启用' if self.socketio else '禁用'}")
        print(f"   工作流: {'启用' if WORKFLOW_AVAILABLE else '模拟模式'}")
        print(f"   AI客户端: {'启用' if self.ai_client else '禁用'}")

        print("\n可用功能:")
        print("   Excel文件处理和API测试用例生成")
        print("   提示词模板管理")
        print("   实时WebSocket通信")
        if self.ai_client:
            print("   AI模型调试")

        print("\nAPI接口:")
        print("   - GET  /api/health                    - 健康检查")
        print("   - POST /api/upload-excel              - 上传Excel文件")
        print("   - GET  /api/task-status/{id}          - 查询任务状态")
        print("   - GET  /api/download-result/{id}      - 下载结果")
        print("   - GET  /api/system-status             - 系统状态")
        print("   - GET  /api/prompt-templates          - 获取模板列表")
        print("   - POST /api/prompt-templates          - 创建模板")
        print("   - GET  /api/prompt-templates/{id}      - 获取单个模板")

        print(f"\n访问地址:")
        print(f"   - HTTP API: http://localhost:{self.port}")
        if self.socketio:
            print(f"   - WebSocket: ws://localhost:{self.port}")

        print("\n使用示例:")
        print(f"   1. 健康检查: curl http://localhost:{self.port}/api/health")
        print(f"   2. 上传Excel: curl -X POST -F 'file=@api.xlsx' http://localhost:{self.port}/api/upload-excel")

        print("\n" + "=" * 60)

        # 启动服务器
        if self.socketio:
            self.socketio.run(
                self.app,
                host='0.0.0.0',
                port=self.port,
                debug=False,
                allow_unsafe_werkzeug=True
            )
        else:
            self.app.run(
                host='0.0.0.0',
                port=self.port,
                debug=False,
                threaded=True
            )


def main():
    """主函数"""
    try:
        app = UnifiedApp()
        app.run()
    except KeyboardInterrupt:
        print("\n服务器已停止")
    except Exception as e:
        print(f"\n服务器启动失败: {e}")
        print("\n故障排除:")
        print("1. 检查端口是否被占用")
        print("2. 检查Python依赖是否完整")
        print("3. 确保有足够的磁盘空间")
        print("4. 检查网络连接（如果需要AI功能）")


if __name__ == '__main__':
    main()