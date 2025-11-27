import sys
import os
import json

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.cache.mysql_cache_manager import create_cache_manager, URLPatternMatcher
from config.mysql_config import MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE

INPUT_FILE = r"e:\apiprocess\results\11.json"

def extract_requests(data):
    """递归提取所有请求"""
    requests = []
    
    # 1. 提取当前层级的 requests
    if 'requests' in data and isinstance(data['requests'], list):
        requests.extend(data['requests'])
        
    # 2. 递归提取 folders 中的 requests
    if 'folders' in data and isinstance(data['folders'], list):
        for folder in data['folders']:
            requests.extend(extract_requests(folder))
            
    return requests

def import_cache():
    print(f"正在读取文件: {INPUT_FILE}")
    
    if not os.path.exists(INPUT_FILE):
        print(f"❌ 文件不存在: {INPUT_FILE}")
        return

    try:
        with open(INPUT_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        # 提取所有请求
        test_cases = []
        
        if isinstance(data, dict):
            # 尝试 Hoppscotch Collection 格式
            extracted = extract_requests(data)
            if extracted:
                test_cases = extracted
            # 尝试其他格式
            elif 'data' in data:
                test_cases = data['data']
            elif 'test_cases' in data:
                test_cases = data['test_cases']
            else:
                # 假设本身就是单个请求
                test_cases = [data]
        elif isinstance(data, list):
            test_cases = data

        print(f"找到 {len(test_cases)} 个请求，准备导入...")

        # 初始化管理器
        cache = create_cache_manager(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
        matcher = URLPatternMatcher()
        
        count = 0
        skipped = 0
        
        for i, case in enumerate(test_cases):
            try:
                # 1. 获取URL
                # Hoppscotch 格式通常使用 'endpoint'
                url = case.get('endpoint') or case.get('url') or case.get('request_url')
                
                if not url:
                    print(f"⚠️ 第 {i+1} 个请求没有URL (endpoint)，跳过")
                    skipped += 1
                    continue

                # 处理 <<localHost>> 占位符
                if '<<localHost>>' in url:
                    url = url.replace('<<localHost>>', 'http://localhost:8080')
                if '<<localhost>>' in url:
                    url = url.replace('<<localhost>>', 'http://localhost:8080')

                # 2. 提取模式
                pattern = matcher.extract_pattern(url)
                
                # 3. 构建Hoppscotch数据
                # 直接使用原有的case数据，因为它已经是Hoppscotch格式了
                # 但我们需要确保它是一个完整的结构
                import copy
                script_data = copy.deepcopy(case)
                
                # 确保关键字段存在
                if 'url' not in script_data:
                    script_data['url'] = url
                if 'name' not in script_data:
                    script_data['name'] = f"Request {i+1}"
                
                # 4. 保存到数据库
                cache.save_cache(
                    url_pattern=pattern,
                    hoppscotch_script=json.dumps(script_data),
                    test_case_name=script_data['name'],
                    ai_model="imported",
                    quality_score=1.0,
                    tags=["imported", "from_hoppscotch"]
                )
                
                print(f"✅ 已导入: {pattern}")
                count += 1
                
            except Exception as e:
                print(f"❌ 导入第 {i+1} 个请求失败: {e}")
                skipped += 1

        print("\n" + "=" * 30)
        print(f"导入完成！")
        print(f"成功: {count}")
        print(f"跳过: {skipped}")
        print("=" * 30)

    except Exception as e:
        print(f"❌ 发生错误: {e}")

if __name__ == "__main__":
    import_cache()
