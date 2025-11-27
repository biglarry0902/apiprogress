import os

TARGET_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'complete_workflow_test.py')

def apply_patch_v3():
    if not os.path.exists(TARGET_FILE):
        print(f"❌ 未找到文件: {TARGET_FILE}")
        return

    print(f"正在读取文件: {TARGET_FILE}")
    with open(TARGET_FILE, 'r', encoding='utf-8') as f:
        content = f.read()

    # 新的辅助方法代码
    new_helpers = """
    def _assemble_hoppscotch_structure(self, data):
        \"\"\"组装Hoppscotch标准请求结构\"\"\"
        # 标准模板
        structure = {
            "v": "15",
            "name": data.get("name", "Request"),
            "method": data.get("method", "GET"),
            "endpoint": data.get("url", "").replace("http://localhost:8080", "<<localHost>>").replace("http://127.0.0.1:8080", "<<localHost>>"),
            "params": data.get("params", []),
            "headers": data.get("headers", []),
            "preRequestScript": data.get("preRequestScript", ""),
            "testScript": data.get("testScript", ""),
            "auth": {
                "authType": "inherit",
                "authActive": True
            },
            "body": {
                "contentType": None,
                "body": None
            },
            "requestVariables": [],
            "responses": {}
        }
        
        # 处理Body
        if data.get("body"):
            structure["body"] = data.get("body")
            
        # 处理Auth
        if data.get("auth"):
            structure["auth"] = data.get("auth")

        # 如果endpoint为空，尝试使用url_pattern
        if not structure["endpoint"] and data.get("url_pattern"):
            structure["endpoint"] = data.get("url_pattern")
            
        return structure

    def _match_cache(self, test_cases):
        from typing import List, Dict
        cached_cases = []
        needs_ai_cases = []
        
        for case in test_cases:
            request_url = case.get('request', '')
            if not request_url:
                needs_ai_cases.append(case)
                continue
            
            try:
                url_pattern = self.pattern_matcher.extract_pattern(request_url)
                cached_data = self.cache_manager.find_by_pattern(url_pattern)
                
                if cached_data:
                    # 缓存命中
                    import json
                    if isinstance(cached_data['hoppscotch_script'], str):
                        try:
                            script_data = json.loads(cached_data['hoppscotch_script'])
                        except:
                            script_data = {}
                    else:
                        script_data = cached_data['hoppscotch_script']
                    
                    # 组装标准结构
                    # 优先使用缓存中的数据，同时保留原始case的一些信息（如row_index）
                    hoppscotch_req = self._assemble_hoppscotch_structure(script_data)
                    
                    # 更新名称（如果case中有更具体的描述）
                    # if case.get('request'):
                    #     hoppscotch_req['name'] = case.get('request')
                    
                    # 将组装好的结构合并回case
                    # 注意：这里我们将整个结构作为结果，但为了保持与工作流其他部分的兼容性
                    # 我们可能需要保留一些顶层字段，或者将结构放在一个特定字段中
                    # 这里假设后续步骤会直接使用这些字段
                    
                    final_case = case.copy()
                    final_case.update(hoppscotch_req)
                    final_case['cached'] = True
                    final_case['url_pattern'] = url_pattern
                    final_case['is_cached_result'] = True
                    
                    cached_cases.append(final_case)
                else:
                    case['url_pattern'] = url_pattern
                    needs_ai_cases.append(case)
            except Exception as e:
                print(f"  缓存匹配出错: {e}")
                needs_ai_cases.append(case)
                
        return cached_cases, needs_ai_cases

    def _save_ai_results_to_cache(self, ai_results):
        print("正在保存新结果到缓存...")
        count = 0
        for result in ai_results:
            try:
                url_pattern = result.get('url_pattern')
                if not url_pattern and result.get('request_url'):
                     url_pattern = self.pattern_matcher.extract_pattern(result['request_url'])
                
                if not url_pattern:
                    continue
                
                # 提取关键数据用于缓存
                import json
                
                # 尝试构建完整的Hoppscotch结构以便保存
                script_data = {
                    'name': result.get('name', 'API Request'),
                    'method': result.get('method', 'GET'),
                    'url': result.get('url', result.get('request_url', '')),
                    'headers': result.get('headers', []),
                    'body': result.get('body', {'contentType': None, 'body': None}),
                    'testScript': result.get('script', result.get('testScript', '')),
                    'params': result.get('params', [])
                }
                
                self.cache_manager.save_cache(
                    url_pattern=url_pattern,
                    hoppscotch_script=json.dumps(script_data),
                    test_case_name=result.get('name'),
                    ai_model="zhipuai-glm-4",
                    quality_score=0.8
                )
                count += 1
            except Exception as e:
                print(f"保存缓存失败: {e}")
        print(f"已保存 {count} 条新记录到缓存")

    def _load_excel_results"""

    # 替换旧的辅助方法
    # 我们查找 _match_cache 的定义开始，直到 _load_excel_results 之前
    import re
    
    # 构建正则表达式来匹配从 _match_cache 开始到 _load_excel_results 之前的所有内容
    # 注意：re.DOTALL 让 . 匹配换行符
    pattern = r"    def _match_cache\(self, test_cases\):.*?    def _load_excel_results"
    
    if re.search(pattern, content, re.DOTALL):
        new_content = re.sub(pattern, new_helpers, content, flags=re.DOTALL)
        
        with open(TARGET_FILE, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"✅ 文件已更新: {TARGET_FILE}")
        print("✅ 已添加 Hoppscotch 结构组装逻辑")
    else:
        print("❌ 未找到要替换的代码块，请检查文件结构")

if __name__ == "__main__":
    apply_patch_v3()
