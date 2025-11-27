import os
import re

TARGET_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'complete_workflow_test.py')

def apply_patch_v2():
    if not os.path.exists(TARGET_FILE):
        print(f"❌ 未找到文件: {TARGET_FILE}")
        return

    print(f"正在读取文件: {TARGET_FILE}")
    with open(TARGET_FILE, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    new_lines = []
    in_target_method = False
    skip_lines = False
    
    # 新的方法体代码
    new_method_body = [
        "        try:\n",
        "            # 步骤1：Excel数据处理\n",
        "            result = process_excel_file(self.excel_file)\n",
        "            \n",
        "            # 步骤2：读取Excel处理结果\n",
        "            test_cases_data = self._load_excel_results()\n",
        "            \n",
        "            if not test_cases_data:\n",
        "                return False\n",
        "                \n",
        "            # 步骤2.5: 数据库缓存匹配\n",
        "            cached_cases = []\n",
        "            needs_ai_cases = []\n",
        "            \n",
        "            if getattr(self, 'cache_enabled', False):\n",
        "                print(f\"\\n步骤2.5: 数据库缓存匹配...\")\n",
        "                cached_cases, needs_ai_cases = self._match_cache(test_cases_data)\n",
        "                \n",
        "                print(f\"  总用例数: {len(test_cases_data)}\")\n",
        "                print(f\"  ✅ 缓存命中: {len(cached_cases)}\")\n",
        "                print(f\"  🤖 需要AI处理: {len(needs_ai_cases)}\")\n",
        "            else:\n",
        "                needs_ai_cases = test_cases_data\n",
        "            \n",
        "            # 步骤3：并行处理所有测试用例\n",
        "            ai_processed_results = []\n",
        "            if needs_ai_cases:\n",
        "                ai_processed_results = self._parallel_process_all_cases(needs_ai_cases)\n",
        "                \n",
        "                # 将AI结果保存到缓存\n",
        "                if getattr(self, 'cache_enabled', False):\n",
        "                    self._save_ai_results_to_cache(ai_processed_results)\n",
        "            \n",
        "            # 合并结果\n",
        "            all_results = cached_cases + ai_processed_results\n",
        "            \n",
        "            # 步骤4：批量保存到最终文件\n",
        "            self._batch_save_results(all_results)\n"
    ]

    for i, line in enumerate(lines):
        if "def run_complete_workflow(self)" in line:
            in_target_method = True
            new_lines.append(line)
            # 插入新代码
            new_lines.extend(new_method_body)
            skip_lines = True
            continue
            
        if in_target_method and skip_lines:
            # 跳过原有的代码，直到找到步骤5或异常处理
            if "步骤5" in line or "except Exception" in line:
                skip_lines = False
                in_target_method = False
                new_lines.append(line)
            else:
                # 忽略被替换的行
                continue
        else:
            new_lines.append(line)

    # 保存文件
    with open(TARGET_FILE, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    print(f"✅ 文件已更新: {TARGET_FILE}")

if __name__ == "__main__":
    apply_patch_v2()
