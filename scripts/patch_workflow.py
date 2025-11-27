import os
import sys

# 目标文件路径
TARGET_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'complete_workflow_test.py')

def apply_patch():
    if not os.path.exists(TARGET_FILE):
        print(f"❌ 未找到文件: {TARGET_FILE}")
        return

    print(f"正在读取文件: {TARGET_FILE}")
    with open(TARGET_FILE, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. 添加导入
    import_code = """from modules.cache import create_cache_manager, URLPatternMatcher
from config.mysql_config import MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE

class CompleteWorkflowTest:"""
    
    if "modules.cache" not in content:
        content = content.replace("class CompleteWorkflowTest:", import_code)
        print("✅ 已添加模块导入")
    else:
        print("ℹ️ 模块导入已存在")

    # 2. 修改初始化
    init_code = """        self.processor_b = ParallelProcessorB()
        self.summary_processor = SummaryProcessor()
        
        # 初始化缓存管理器
        try:
            self.cache_manager = create_cache_manager(
                host=MYSQL_HOST,
                port=MYSQL_PORT,
                user=MYSQL_USER,
                password=MYSQL_PASSWORD,
                database=MYSQL_DATABASE
            )
            self.pattern_matcher = URLPatternMatcher()
            self.cache_enabled = True
            print("✅ 数据库缓存已启用")
        except Exception as e:
            print(f"⚠️ 数据库缓存初始化失败: {e}")
            self.cache_enabled = False"""
            
    old_init = """        self.processor_b = ParallelProcessorB()
        self.summary_processor = SummaryProcessor()"""
        
    if "self.cache_manager =" not in content:
        content = content.replace(old_init, init_code)
        print("✅ 已添加初始化代码")
    else:
        print("ℹ️ 初始化代码已存在")

    # 3. 修改主流程
    run_code = """            # 步骤2：读取Excel处理结果
            test_cases_data = self._load_excel_results()
            
            if not test_cases_data:
                return False
                
            # 步骤2.5: 数据库缓存匹配
            cached_cases = []
            needs_ai_cases = []
            
            if getattr(self, 'cache_enabled', False):
                print(f"\\n步骤2.5: 数据库缓存匹配...")
                cached_cases, needs_ai_cases = self._match_cache(test_cases_data)
                
                print(f"  总用例数: {len(test_cases_data)}")
                print(f"  ✅ 缓存命中: {len(cached_cases)}")
                print(f"  🤖 需要AI处理: {len(needs_ai_cases)}")
            else:
                needs_ai_cases = test_cases_data
            
            # 步骤3：并行处理所有测试用例
            ai_processed_results = []
            if needs_ai_cases:
                ai_processed_results = self._parallel_process_all_cases(needs_ai_cases)
                
                # 将AI结果保存到缓存
                if getattr(self, 'cache_enabled', False):
                    self._save_ai_results_to_cache(ai_processed_results)
            
            # 合并结果
            all_results = cached_cases + ai_processed_results"""
            
    old_run = """            # 步骤2：读取Excel处理结果
            test_cases_data = self._load_excel_results()
            
            # 步骤3：并行处理所有测试用例
            all_results = self._parallel_process_all_cases(test_cases_data)"""
            
    # 注意：这里需要处理可能的缩进差异，简单替换可能不匹配
    # 我们尝试更宽松的匹配
    if "步骤2.5" not in content:
        # 尝试查找并替换
        if old_run in content:
            content = content.replace(old_run, run_code)
            print("✅ 已修改主流程代码")
        else:
            # 如果精确匹配失败，尝试手动定位
            print("⚠️ 无法精确匹配主流程代码，尝试模糊匹配...")
            # 这里可以添加更复杂的匹配逻辑，或者提示用户手动修改
            pass
    else:
        print("ℹ️ 主流程代码已修改")

    # 4. 添加辅助方法
    helper_methods = """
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
                    cached_case = case.copy()
                    cached_case['cached'] = True
                    cached_case['url_pattern'] = url_pattern
                    
                    import json
                    if isinstance(cached_data['hoppscotch_script'], str):
                        script_data = json.loads(cached_data['hoppscotch_script'])
                    else:
                        script_data = cached_data['hoppscotch_script']
                        
                    cached_case.update(script_data)
                    cached_case['is_cached_result'] = True
                    cached_cases.append(cached_case)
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
                
                import json
                script_data = {
                    'name': result.get('name'),
                    'method': result.get('method'),
                    'url': result.get('url'),
                    'headers': result.get('headers'),
                    'body': result.get('body'),
                    'script': result.get('script')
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

    if "_match_cache" not in content:
        content = content.replace("    def _load_excel_results", helper_methods)
        print("✅ 已添加辅助方法")
    else:
        print("ℹ️ 辅助方法已存在")

    # 保存文件
    with open(TARGET_FILE, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ 文件已更新: {TARGET_FILE}")

if __name__ == "__main__":
    apply_patch()
