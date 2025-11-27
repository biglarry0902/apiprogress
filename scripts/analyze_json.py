import json

INPUT_FILE = r"e:\apiprocess\results\11.json"

try:
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    print(f"数据类型: {type(data)}")
    
    if isinstance(data, dict):
        print(f"顶层键: {list(data.keys())}")
        if 'data' in data and isinstance(data['data'], list) and len(data['data']) > 0:
            print(f"data[0] 键: {list(data['data'][0].keys())}")
            print(f"data[0] 内容预览: {str(data['data'][0])[:200]}...")
            
    elif isinstance(data, list) and len(data) > 0:
        print(f"列表项[0] 键: {list(data[0].keys())}")
        print(f"列表项[0] 内容预览: {str(data[0])[:200]}...")
        
except Exception as e:
    print(f"错误: {e}")
