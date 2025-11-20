#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
监控新任务的执行状态
"""

import requests
import time
import json

def monitor_task(task_id: str, max_wait_time: int = 120):
    """监控任务执行"""
    print(f"监控任务: {task_id}")
    print("-" * 50)

    start_time = time.time()

    while time.time() - start_time < max_wait_time:
        try:
            response = requests.get(f'http://127.0.0.1:5000/api/task-status/{task_id}', timeout=10)

            if response.status_code == 200:
                data = response.json()
                task_data = data['data']
                status = task_data.get('status', 'unknown')
                progress = task_data.get('progress', {}).get('percentage', 0)
                current_step = task_data.get('progress', {}).get('current_step', 'unknown')
                processed_cases = task_data.get('progress', {}).get('processed_cases', 0)

                print(f"状态: {status:12} | 进度: {progress:3d}% | 处理用例: {processed_cases:2d} | 步骤: {current_step}")

                if status == 'completed':
                    print(f"\n[OK] 任务完成!")
                    print(f"处理用例数: {processed_cases}")
                    result_file = task_data.get('result_file', 'N/A')
                    print(f"结果文件: {result_file}")

                    # 检查结果文件
                    if result_file and result_file != 'N/A':
                        import os
                        if os.path.exists(result_file):
                            file_size = os.path.getsize(result_file)
                            print(f"结果文件大小: {file_size} 字节")
                        else:
                            print("结果文件不存在")

                    return True

                elif status == 'failed':
                    error_msg = task_data.get('error_message', '未知错误')
                    print(f"\n[ERROR] 任务失败: {error_msg}")
                    return False

            else:
                print(f"查询任务状态失败: HTTP {response.status_code}")

        except Exception as e:
            print(f"查询状态出错: {e}")

        time.sleep(3)  # 每3秒查询一次

    print(f"\n[TIMEOUT] 监控超时 ({max_wait_time}秒)")
    return False

if __name__ == "__main__":
    # 使用最新的任务ID
    task_id = "04e69337-bf85-48aa-9f5c-c4901c5634c2"

    print("开始监控新任务执行...")
    print("=" * 50)

    success = monitor_task(task_id, max_wait_time=180)  # 3分钟超时

    print("=" * 50)
    if success:
        print("监控完成 - 任务成功!")
    else:
        print("监控完成 - 任务失败或超时!")