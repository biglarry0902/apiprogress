#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
简化版AI日志功能演示
"""

import json
import time
import os
from datetime import datetime

def write_ai_log_entry(log_file, entry_data):
    """写入AI日志条目"""
    try:
        # 确保logs目录存在
        os.makedirs('logs', exist_ok=True)

        # 写入JSONL格式
        with open(log_file, 'a', encoding='utf-8') as f:
            json.dump(entry_data, f, ensure_ascii=False)
            f.write('\n')
        return True
    except Exception as e:
        print(f"写入日志失败: {e}")
        return False

def log_ai_request_simple(task_id, node_name, model_provider, model_name, prompt, extra_info=None):
    """记录AI请求"""
    entry = {
        "timestamp": datetime.now().isoformat(),
        "task_id": task_id,
        "node_name": node_name,
        "type": "request",
        "model": {
            "provider": model_provider,
            "name": model_name
        },
        "prompt": prompt,
        "prompt_length": len(prompt) if prompt else 0,
        "request_id": f"req_{int(time.time() * 1000)}",
        "extra_info": extra_info or {}
    }

    today = datetime.now().strftime("%Y-%m-%d")
    log_file = f"logs/ai_requests_{today}.jsonl"
    return write_ai_log_entry(log_file, entry)

def log_ai_response_simple(task_id, node_name, model_provider, model_name, response, response_time, success=True, error_info=None, extra_info=None):
    """记录AI响应"""
    entry = {
        "timestamp": datetime.now().isoformat(),
        "task_id": task_id,
        "node_name": node_name,
        "type": "response",
        "model": {
            "provider": model_provider,
            "name": model_name
        },
        "response": response,
        "response_length": len(response) if response else 0,
        "response_time_seconds": response_time,
        "success": success,
        "request_id": f"req_{int(time.time() * 1000)}",
        "extra_info": extra_info or {}
    }

    if not success and error_info:
        entry["error_info"] = error_info
        today = datetime.now().strftime("%Y-%m-%d")
        log_file = f"logs/ai_errors_{today}.jsonl"
    else:
        today = datetime.now().strftime("%Y-%m-%d")
        log_file = f"logs/ai_responses_{today}.jsonl"

    return write_ai_log_entry(log_file, entry)

def demonstrate_ai_logging():
    """演示AI日志功能"""
    print("=== AI日志功能演示 ===\n")

    task_id = "demo_task_20251117_001"

    # 1. 记录AI请求日志 - 节点A
    print("1. 记录节点A的AI请求日志...")
    log_ai_request_simple(
        task_id=task_id,
        node_name="节点A",
        model_provider="zhipuai",
        model_name="GLM-4.6",
        prompt="请分析以下API请求信息并生成测试用例：\n请求：pairWirelessSwitchUnit\n参数：{\"productSerialNumber\": \"xxx\", \"pairingUnitIndexType\": \"FIRST\"}",
        extra_info={"step": "API请求解析", "workflow_stage": "node_a"}
    )

    # 2. 记录AI响应日志 - 节点A
    print("2. 记录节点A的AI响应日志...")
    time.sleep(0.1)  # 模拟处理时间
    log_ai_response_simple(
        task_id=task_id,
        node_name="节点A",
        model_provider="zhipuai",
        model_name="GLM-4.6",
        response='{"name": "配对无线开关单元", "request_url": "http://localhost:8080/WirelessSwitchUnit/12345/pairWirelessSwitchUnit", "method": "POST"}',
        response_time=2.3,
        success=True,
        extra_info={"step": "API请求解析完成", "workflow_stage": "node_a"}
    )

    # 3. 记录节点B的AI请求
    print("3. 记录节点B的AI请求日志...")
    log_ai_request_simple(
        task_id=task_id,
        node_name="节点B",
        model_provider="zhipuai",
        model_name="GLM-4.6",
        prompt="为以下API响应生成测试脚本：\n响应：{\"status\": \"completed\", \"result\": {\"useX2Y2\": false}}",
        extra_info={"step": "响应脚本生成", "workflow_stage": "node_b"}
    )

    # 4. 记录节点B的AI响应
    print("4. 记录节点B的AI响应日志...")
    time.sleep(0.1)
    log_ai_response_simple(
        task_id=task_id,
        node_name="节点B",
        model_provider="zhipuai",
        model_name="GLM-4.6",
        response="pw.expect(pw.response.status).toBe(200);\nconst body = pw.response.body;\npw.expect(body.status).toBe('completed');\npw.expect(body.result.useX2Y2).toBe(false);",
        response_time=1.8,
        success=True,
        extra_info={"step": "响应脚本生成完成", "workflow_stage": "node_b"}
    )

    # 5. 记录错误情况
    print("5. 记录AI错误日志...")
    log_ai_request_simple(
        task_id=task_id,
        node_name="汇总节点",
        model_provider="ollama",
        model_name="llama2",
        prompt="汇总测试用例...",
        extra_info={"step": "结果汇总", "workflow_stage": "summary"}
    )

    log_ai_response_simple(
        task_id=task_id,
        node_name="汇总节点",
        model_provider="ollama",
        model_name="llama2",
        response="",
        response_time=30.0,
        success=False,
        error_info={"error": "Connection timeout", "details": "Ollama服务器连接超时"},
        extra_info={"step": "结果汇总失败", "workflow_stage": "summary"}
    )

    # 6. 显示生成的日志文件
    print("6. 显示生成的AI日志文件内容...")
    display_ai_logs(task_id)

    print(f"\n=== AI日志功能演示完成 ===")
    print(f"日志文件位置: logs/")
    print(f"任务ID: {task_id}")

def display_ai_logs(task_id):
    """显示特定任务的AI日志"""
    today = datetime.now().strftime("%Y-%m-%d")
    log_types = ['ai_requests', 'ai_responses', 'ai_errors']

    print(f"\n任务 {task_id} 的AI日志内容:")
    print("=" * 80)

    total_requests = 0
    total_responses = 0
    total_errors = 0

    for log_type in log_types:
        log_file = f"logs/{log_type}_{today}.jsonl"
        print(f"\n{log_type.upper()} 日志文件: {log_file}")
        print("-" * 60)

        try:
            if os.path.exists(log_file):
                with open(log_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()

                    task_logs = []
                    for line in lines:
                        try:
                            log_entry = json.loads(line.strip())
                            if log_entry.get('task_id') == task_id:
                                task_logs.append(log_entry)
                        except json.JSONDecodeError:
                            continue

                    if task_logs:
                        print(f"找到 {len(task_logs)} 条记录:")

                        for i, log_entry in enumerate(task_logs, 1):
                            print(f"\n记录 #{i}:")
                            print(f"  时间: {log_entry.get('timestamp', 'N/A')}")
                            print(f"  节点: {log_entry.get('node_name', 'N/A')}")
                            print(f"  模型: {log_entry.get('model', {}).get('provider', 'N/A')}:{log_entry.get('model', {}).get('name', 'N/A')}")

                            if log_type == 'ai_requests':
                                prompt_length = log_entry.get('prompt_length', 0)
                                print(f"  提示词长度: {prompt_length} 字符")
                                print(f"  请求ID: {log_entry.get('request_id', 'N/A')}")

                                prompt = log_entry.get('prompt', '')
                                if prompt:
                                    preview = prompt[:150] + "..." if len(prompt) > 150 else prompt
                                    print(f"  提示词预览: {preview}")

                            elif log_type == 'ai_responses':
                                response_time = log_entry.get('response_time_seconds', 0)
                                response_length = log_entry.get('response_length', 0)
                                success = log_entry.get('success', False)
                                print(f"  响应时间: {response_time} 秒")
                                print(f"  响应长度: {response_length} 字符")
                                print(f"  成功: {'是' if success else '否'}")
                                print(f"  请求ID: {log_entry.get('request_id', 'N/A')}")

                                response = log_entry.get('response', '')
                                if response:
                                    preview = response[:150] + "..." if len(response) > 150 else response
                                    print(f"  响应预览: {preview}")

                            elif log_type == 'ai_errors':
                                error_info = log_entry.get('error_info', {})
                                print(f"  错误: {error_info.get('error', 'N/A')}")
                                print(f"  详细信息: {error_info.get('details', 'N/A')}")

                            extra_info = log_entry.get('extra_info', {})
                            if extra_info:
                                print(f"  额外信息: {extra_info}")

                        if log_type == 'ai_requests':
                            total_requests = len(task_logs)
                        elif log_type == 'ai_responses':
                            total_responses = len(task_logs)
                        elif log_type == 'ai_errors':
                            total_errors = len(task_logs)
                    else:
                        print(f"任务 {task_id} 的 {log_type} 日志暂无记录")
            else:
                print(f"文件不存在: {log_file}")

        except Exception as e:
            print(f"读取日志文件失败: {e}")

    # 显示统计
    print(f"\n" + "=" * 80)
    print(f"AI日志统计信息")
    print("=" * 80)
    print(f"AI请求总数: {total_requests}")
    print(f"AI响应总数: {total_responses}")
    print(f"AI错误总数: {total_errors}")

    if total_requests > 0:
        success_count = total_responses - total_errors
        print(f"成功率: {(success_count / total_requests * 100):.1f}%")

if __name__ == "__main__":
    demonstrate_ai_logging()