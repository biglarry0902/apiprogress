#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import requests
import json
import time

def check_task_status(task_id):
    """检查任务状态"""
    base_url = "http://127.0.0.1:5000"

    print(f"监控任务状态: {task_id}")
    print("-" * 50)

    max_attempts = 120  # 最多等待10分钟
    attempt = 0

    while attempt < max_attempts:
        try:
            response = requests.get(f"{base_url}/api/task-status/{task_id}", timeout=10)

            if response.status_code == 200:
                data = response.json()
                status = data.get('status', 'unknown')
                progress = data.get('progress', 0)
                message = data.get('message', '')

                print(f"[{attempt+1:3d}] 状态: {status:10} | 进度: {progress:3d}% | {message}")

                if status == 'completed':
                    print("\n[OK] 任务完成!")
                    print(f"结果文件: {data.get('result_file', 'N/A')}")
                    print(f"处理时间: {data.get('processing_time', 'N/A')}秒")
                    print(f"处理的行数: {data.get('processed_rows', 'N/A')}")

                    # 下载结果
                    print("\n开始下载结果文件...")
                    download_response = requests.get(f"{base_url}/api/download-result/{task_id}", timeout=30)
                    if download_response.status_code == 200:
                        result_filename = f"ollama_result_{task_id}.xlsx"
                        with open(result_filename, 'wb') as f:
                            f.write(download_response.content)
                        print(f"[OK] 结果已保存为: {result_filename}")
                    else:
                        print(f"[ERROR] 下载失败: {download_response.status_code}")

                    return True

                elif status == 'failed':
                    print(f"\n[ERROR] 任务失败!")
                    print(f"错误信息: {data.get('error', '未知错误')}")
                    return False

            else:
                print(f"[{attempt+1:3d}] 查询失败: HTTP {response.status_code}")

            attempt += 1
            if attempt < max_attempts:
                time.sleep(5)  # 等待5秒

        except Exception as e:
            print(f"[{attempt+1:3d}] 查询出错: {e}")
            attempt += 1
            if attempt < max_attempts:
                time.sleep(5)

    print("\n[ERROR] 监控超时!")
    return False

if __name__ == "__main__":
    # 使用之前获得的任务ID
    task_id = "4467e5fb-e84f-4cfc-b685-161894ca7f8c"

    print("开始使用ollama模型处理api.xlsx任务监控...")
    print("=" * 60)

    success = check_task_status(task_id)

    print("=" * 60)
    if success:
        print("任务处理完成!")
    else:
        print("任务处理失败!")