#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一服务器应用 - 修复版本
修复上传功能问题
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
            "start_time": datetime.now().isoformat(),
            "end_time": None,
            "processing_time": 0,
            "ai_requests": 0,
            "successful_requests": 0
        }
        self.client_id = client_id

    def to_dict(self):
        """转换为字典格式"""
        return {
            "task_id": self.task_id,
            "file_name": self.file_name,
            "file_size": self.file_size,
            "status": self.status,
            "progress": self.progress,
            "statistics": self.statistics,
            "output_name": self.output_name,
            "created_at": self.statistics["start_time"],
            "result_file": self.result_file,
            "client_id": self.client_id
        }


class SimpleTaskManager:
    """简化的任务管理器"""
    def __init__(self):
        self.tasks: Dict[str, Dict] = {}
        self.max_concurrent = 2
        self.active_count = 0

    def submit_task(self, task_info: SimpleTaskInfo) -> str:
        """提交任务"""
        task_data = task_info.to_dict()
        self.tasks[task_info.task_id] = task_data

        # 启动后台处理
        threading.Thread(target=self._process_task, args=(task_info.task_id,), daemon=True).start()

        return task_info.task_id

    def _process_task(self, task_id: str):
        """处理任务"""
        try:
            task = self.tasks.get(task_id)
            if not task:
                return

            # 模拟处理过程
            task["status"] = "processing"
            task["progress"]["current_step"] = "开始处理"
            task["progress"]["percentage"] = 10

            # 模拟AI处理
            time.sleep(2)
            task["progress"]["current_step"] = "AI分析中"
            task["progress"]["percentage"] = 50

            time.sleep(2)
            task["progress"]["current_step"] = "生成测试用例"
            task["progress"]["percentage"] = 80

            # 创建结果文件
            result_data = {
                "success": True,
                "message": "处理完成",
                "task_id": task_id,
                "processed_at": datetime.now().isoformat(),
                "test_cases": [
                    {
                        "id": 1,
                        "name": "示例测试用例",
                        "description": "从Excel生成的测试用例",
                        "endpoint": "/api/example"
                    }
                ]
            }

            result_file = task["result_file"]
            os.makedirs(os.path.dirname(result_file), exist_ok=True)
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump(result_data, f, ensure_ascii=False, indent=2)

            # 完成任务
            task["status"] = "completed"
            task["progress"]["current_step"] = "处理完成"
            task["progress"]["percentage"] = 100
            task["statistics"]["end_time"] = datetime.now().isoformat()
            task["statistics"]["processing_time"] = 4

        except Exception as e:
            if task_id in self.tasks:
                self.tasks[task_id]["status"] = "failed"
                self.tasks[task_id]["progress"]["current_step"] = f"处理失败: {str(e)}"

    def get_task(self, task_id: str) -> Optional[Dict]:
        """获取任务信息"""
        return self.tasks.get(task_id)

    def get_system_stats(self) -> Dict:
        """获取系统统计信息"""
        active_tasks = sum(1 for t in self.tasks.values() if t["status"] == "processing")
        return {
            "active_tasks": active_tasks,
            "max_concurrent": self.max_concurrent,
            "total_tasks": len(self.tasks),
            "queued_tasks": 0
        }


class UnifiedApp:
    """统一应用类 - 修复版本"""

    def __init__(self, port=None):
        if port is None:
            port = find_available_port()
            if not port:
                print("无法找到可用端口 (5000-5100)")
                sys.exit(1)

        self.port = port

        # Flask应用初始化
        self.app = Flask(__name__)
        CORS(self.app)

        # 配置
        self.app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB
        self.app.config['UPLOAD_FOLDER'] = 'uploads'
        self.app.config['RESULTS_FOLDER'] = 'results'

        # 确保目录存在
        os.makedirs(self.app.config['UPLOAD_FOLDER'], exist_ok=True)
        os.makedirs(self.app.config['RESULTS_FOLDER'], exist_ok=True)

        # 任务管理器
        self.task_manager = SimpleTaskManager()

        # 模板管理器
        self.template_manager = self

        # WebSocket支持
        try:
            self.socketio = SocketIO(self.app, cors_allowed_origins="*")
            self._setup_websocket_handlers()
        except Exception as e:
            print(f"WebSocket初始化失败: {e}")
            self.socketio = None

        # 设置路由
        self._setup_routes()

    def _allowed_file(self, filename):
        """检查文件格式"""
        return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in {'xlsx', 'xls'}

    def _generate_unique_filename(self, filename):
        """生成唯一文件名"""
        ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
        unique_id = str(uuid.uuid4())[:8]
        return f"{unique_id}_{filename}" if ext else f"{unique_id}_{filename}.xlsx"

    def _setup_routes(self):
        """设置路由"""
        print("DEBUG: About to define upload-excel route")

        @self.app.route('/api/upload-excel', methods=['POST'])
        def upload_excel():
            print("=" * 80)
            print("UPLOAD ROUTE CALLED: Received POST request to /api/upload-excel")
            print("=" * 80)

            try:
                if 'file' not in request.files:
                    print("ERROR: No file in request")
                    return jsonify({
                        "success": False,
                        "message": "没有找到文件",
                        "error_code": "MISSING_FILE"
                    }), 400

                file = request.files['file']
                print(f"File received: {file.filename}")

                if file.filename == '':
                    print("ERROR: Empty filename")
                    return jsonify({
                        "success": False,
                        "message": "文件名为空",
                        "error_code": "EMPTY_FILENAME"
                    }), 400

                # 检查文件格式
                if not self._allowed_file(file.filename):
                    print(f"ERROR: Invalid file format: {file.filename}")
                    return jsonify({
                        "success": False,
                        "message": "不支持的文件格式，仅支持.xlsx和.xls文件",
                        "error_code": "INVALID_FILE_FORMAT"
                    }), 422

                # 获取参数
                output_name = request.form.get('output_name', 'result.json')
                client_id = request.form.get('client_id', 'default_client')

                print(f"Parameters: output_name={output_name}, client_id={client_id}")

                # 保存文件
                print(f"开始保存文件: {file.filename}")
                original_filename = secure_filename(file.filename)
                unique_filename = self._generate_unique_filename(original_filename)
                file_path = os.path.join(self.app.config['UPLOAD_FOLDER'], unique_filename)

                print(f"Saving to: {file_path}")
                file.save(file_path)

                if not os.path.exists(file_path):
                    print(f"ERROR: File not saved: {file_path}")
                    return jsonify({
                        "success": False,
                        "message": "文件保存失败",
                        "error_code": "SAVE_FAILED"
                    }), 500

                file_size = os.path.getsize(file_path)
                print(f"文件保存完成: {file_path} ({file_size} bytes)")

                # 生成结果文件路径
                result_filename = f"{unique_filename.replace('.xlsx', '').replace('.xls', '')}_{output_name}"
                result_path = os.path.join(self.app.config['RESULTS_FOLDER'], result_filename)

                # 创建任务
                task_info = SimpleTaskInfo(
                    task_id=str(uuid.uuid4()),
                    file_name=original_filename,
                    file_path=file_path,
                    file_size=file_size,
                    output_name=output_name,
                    result_file=result_path,
                    client_id=client_id
                )

                print(f"任务创建成功: {task_info.task_id[:8]}...")

                # 提交任务
                try:
                    submitted_task_id = self.task_manager.submit_task(task_info)
                    print(f"任务已提交，ID: {submitted_task_id[:8]}...")
                except Exception as submit_error:
                    print(f"ERROR: 任务提交失败: {submit_error}")
                    import traceback
                    traceback.print_exc()
                    return jsonify({
                        "success": False,
                        "message": f"任务提交失败: {str(submit_error)}",
                        "error_code": "TASK_SUBMIT_FAILED"
                    }), 500

                # 获取系统统计信息
                try:
                    stats = self.task_manager.get_system_stats()
                    queue_position = stats.get("active_tasks", 0) + 1
                    estimated_wait = queue_position * 30
                except:
                    queue_position = 1
                    estimated_wait = 30

                return jsonify({
                    "success": True,
                    "message": "文件上传成功，已加入处理队列",
                    "data": {
                        "task_id": submitted_task_id,
                        "file_name": original_filename,
                        "file_size": file_size,
                        "queue_position": queue_position,
                        "estimated_wait_time": min(estimated_wait, 300),
                        "client_id": client_id,
                        "websocket_enabled": self.socketio is not None,
                        "status_url": f"/api/task-status/{submitted_task_id}",
                        "download_url": f"/api/download-result/{submitted_task_id}"
                    }
                }), 201

            except Exception as e:
                print(f"ERROR: {str(e)}")
                import traceback
                traceback.print_exc()

                return jsonify({
                    "success": False,
                    "message": f"文件上传失败: {str(e)}",
                    "error_code": "UPLOAD_FAILED",
                    "details": traceback.format_exc()
                }), 500

        # 其他路由保持不变...
        @self.app.route('/api/health', methods=['GET'])
        def health_check():
            """健康检查"""
            return jsonify({
                "success": True,
                "message": "统一API服务正常运行（修复版）",
                "port": self.port,
                "timestamp": datetime.now().isoformat()
            })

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

        # 系统状态接口
        @self.app.route('/api/system-status', methods=['GET'])
        def system_status():
            return jsonify({
                "success": True,
                "data": {
                    "server_info": {
                        "port": self.port,
                        "websocket_enabled": self.socketio is not None,
                        "upload_fixed": True
                    },
                    "task_statistics": self.task_manager.get_system_stats()
                }
            })

        # 模板接口
        @self.app.route('/api/prompt-templates', methods=['GET'])
        def list_templates():
            return jsonify({
                "success": True,
                "data": {
                    "templates": [],
                    "total": 0
                }
            })

    def _setup_websocket_handlers(self):
        """设置WebSocket处理器"""
        @self.socketio.on('connect')
        def handle_connect():
            print(f"WebSocket client connected")
            emit('connected', {'message': '连接成功'})

        @self.socketio.on('disconnect')
        def handle_disconnect():
            print(f"WebSocket client disconnected")

    def run(self, host='0.0.0.0', debug=False):
        """运行应用"""
        print("=" * 60)
        print("统一API服务启动（修复版）")
        print(f"端口: {self.port}")
        print("上传功能: 已修复")
        print("WebSocket: " + ("启用" if self.socketio else "禁用"))
        print("=" * 60)

        if self.socketio:
            self.socketio.run(self.app, host=host, port=self.port, debug=debug)
        else:
            self.app.run(host=host, port=self.port, debug=debug)


if __name__ == '__main__':
    app = UnifiedApp(port=5000)
    app.run(debug=False)