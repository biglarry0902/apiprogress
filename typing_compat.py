"""
Python 3.8兼容性补丁
为langgraph提供typing兼容性
"""

import sys
from typing import Dict, Any

if sys.version_info < (3, 9):
    # 为Python 3.8提供类型注解兼容性
    try:
        # 尝试monkey patch来修复dict[str, Any]语法
        import typing
        original_getitem = typing._GenericAlias.__getitem__

        def compatible_getitem(self, params):
            if isinstance(params, tuple) and len(params) == 2:
                if params[0] == dict and hasattr(params[1], '__args__'):
                    # 将dict[str, Any]转换为Dict[str, Any]
                    return Dict[params[1].__args__]
                elif params[0] == list and hasattr(params[1], '__args__'):
                    # 将list[str]转换为List[str]
                    from typing import List
                    return List[params[1].__args__]
            return original_getitem(self, params)

        typing._GenericAlias.__getitem__ = compatible_getitem
        print("Python 3.8 typing compatibility patch applied")

    except Exception as e:
        print(f"Failed to apply typing compatibility patch: {e}")
else:
    print("Python 3.9+ detected, no typing compatibility patch needed")