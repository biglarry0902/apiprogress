import os
import re

TARGET_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'complete_workflow_test.py')

def apply_patch_v4():
    if not os.path.exists(TARGET_FILE):
        print(f"❌ 未找到文件: {TARGET_FILE}")
        return

    print(f"正在读取文件: {TARGET_FILE}")
    with open(TARGET_FILE, 'r', encoding='utf-8') as f:
        content = f.read()

    # 新的 _match_cache 实现
    new_match_cache = """    def _match_cache(self, test_cases):
        from typing import List, Dict
        cached_cases = []
        needs_ai_cases = []
        stop_caching = False  # 连续匹配标志位
        
        print(f"  开始连续缓存匹配 (总数: {len(test_cases)})...")
        
        for i, case in enumerate(test_cases):
            # 1. 如果已经触发断链，后续所有请求直接交给AI
            if stop_caching:
                needs_ai_cases.append(case)
                continue

            request_url = case.get('request', '')
            if not request_url:
                print(f"  ⚠️ 第 {i+1} 个请求URL为空，触发断链")
                stop_caching = True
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
                    hoppscotch_req = self._assemble_hoppscotch_structure(script_data)
                    
                    final_case = case.copy()
                    final_case.update(hoppscotch_req)
                    final_case['cached'] = True
                    final_case['url_pattern'] = url_pattern
                    final_case['is_cached_result'] = True
                    
                    cached_cases.append(final_case)
                    # print(f"  ✅ 第 {i+1} 个请求命中: {url_pattern}")
                else:
                    # 缓存未命中 -> 触发断链
                    print(f"  ❌ 第 {i+1} 个请求未命中，触发断链机制")
                    print(f"     URL: {url_pattern}")
                    print(f"     后续 {len(test_cases) - i} 个请求将全部转交AI处理")
                    
                    stop_caching = True
                    case['url_pattern'] = url_pattern
                    needs_ai_cases.append(case)
            except Exception as e:
                print(f"  ⚠️ 缓存匹配出错: {e}，触发断链")
                stop_caching = True
                needs_ai_cases.append(case)
                
        return cached_cases, needs_ai_cases"""

    # 使用正则替换 _match_cache 方法
    # 匹配从 def _match_cache 开始，直到下一个 def (这里是 _save_ai_results_to_cache)
    pattern = r"    def _match_cache\(self, test_cases\):.*?    def _save_ai_results_to_cache"
    
    if re.search(pattern, content, re.DOTALL):
        # 注意：我们需要保留 _save_ai_results_to_cache 的定义头，因为正则匹配会包含它
        replacement = new_match_cache + "\n\n    def _save_ai_results_to_cache"
        new_content = re.sub(pattern, replacement, content, flags=re.DOTALL)
        
        with open(TARGET_FILE, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"✅ 文件已更新: {TARGET_FILE}")
        print("✅ 已实现连续匹配策略 (Chain Matching Strategy)")
    else:
        print("❌ 未找到要替换的代码块，请检查文件结构")

if __name__ == "__main__":
    apply_patch_v4()
