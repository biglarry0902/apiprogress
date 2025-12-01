"""
总结节点 - 第3个节点
输入：节点A的结果（name, request_url, method）和节点B的结果（assert_script）
输出：合并和格式化后的测试用例列表
使用大模型处理（智普AI或Ollama）
"""

import json
import os
import re
import requests
from typing import Dict, Any, Optional, List, Union
from pathlib import Path


class AIModelClient:
    """AI模型客户端，支持智普AI和Ollama（复用前面的代码）"""

    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        self.provider = self.config.get("ai_model", {}).get("provider", "zhipuai")

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """加载配置文件"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"配置文件 {config_path} 不存在，使用默认配置")
            return self._get_default_config()
        except json.JSONDecodeError as e:
            print(f"配置文件格式错误: {e}")
            return self._get_default_config()

    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            "ai_model": {
                "provider": "zhipuai",
                "zhipuai": {
                    "api_key": "",
                    "model": "GLM-4.6",
                    "base_url": "https://open.bigmodel.cn/api/paas/v4"
                },
                "ollama": {
                    "base_url": "http://localhost:11434",
                    "model": "llama2",
                    "timeout": 30
                }
            }
        }

    def call_zhipuai(self, prompt: str) -> Optional[str]:
        """调用智普AI"""
        try:
            zhipuai_config = self.config.get("ai_model", {}).get("zhipuai", {})
            api_key = zhipuai_config.get("api_key")
            model = zhipuai_config.get("model", "GLM-4.6")
            base_url = zhipuai_config.get("base_url", "https://open.bigmodel.cn/api/paas/v4")

            if not api_key:
                print("智普AI API密钥未配置")
                return None

            # 使用正确的URL拼接方式
            if base_url.endswith('/'):
                url = f"{base_url}chat/completions/"
            else:
                url = f"{base_url}/chat/completions/"

            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }

            data = {
                "model": model,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 2000  # 增加token限制以生成完整的测试用例列表
            }

            print(f"正在调用智普AI API: {url}")
            print(f"使用模型: {model}")

            response = requests.post(url, headers=headers, json=data, timeout=60)  # 增加超时时间
            response.raise_for_status()

            result = response.json()
            print(f"API响应状态: {response.status_code}")

            # 支持智普AI的reasoning_content格式
            if "choices" in result and len(result["choices"]) > 0:
                choice = result["choices"][0]
                message = choice.get("message", {})

                # 优先使用content，如果为空则使用reasoning_content
                content = message.get("content", "").strip()
                reasoning_content = message.get("reasoning_content", "").strip()

                if content:
                    return content
                elif reasoning_content:
                    print("注意：智普AI返回了reasoning_content而非content")
                    # 从reasoning_content中提取最终答案
                    return self._extract_json_from_reasoning(reasoning_content)
                else:
                    print("警告：API响应中既没有content也没有reasoning_content")
                    return None
            else:
                print("API响应格式异常：缺少choices字段")
                print("完整响应:", json.dumps(result, ensure_ascii=False, indent=2))
                return None

        except requests.exceptions.RequestException as e:
            print(f"智普AI请求失败: {e}")
            return None
        except KeyError as e:
            print(f"智普AI响应格式错误: {e}")
            return None
        except Exception as e:
            print(f"智普AI调用异常: {e}")
            return None

    def _extract_json_from_reasoning(self, reasoning: str) -> Optional[str]:
        """从reasoning_content中提取JSON数组"""
        try:
            # 寻找JSON数组
            json_patterns = [
                r'\[[\s\S]*?\]',  # JSON数组
            ]

            for pattern in json_patterns:
                matches = re.findall(pattern, reasoning)
                for match in matches:
                    try:
                        parsed = json.loads(match)
                        if isinstance(parsed, list):
                            return json.dumps(parsed, ensure_ascii=False, indent=2)
                    except:
                        continue

            # 如果没有找到JSON数组，寻找JSON对象
            json_start = reasoning.find('[')
            json_end = reasoning.rfind(']') + 1

            if json_start != -1 and json_end > json_start:
                json_str = reasoning[json_start:json_end]
                try:
                    parsed = json.loads(json_str)
                    if isinstance(parsed, list):
                        return json.dumps(parsed, ensure_ascii=False, indent=2)
                except:
                    pass

            return reasoning

        except Exception as e:
            print(f"提取JSON失败: {e}")
            return reasoning

    def call_ollama(self, prompt: str) -> Optional[str]:
        """调用Ollama"""
        try:
            ollama_config = self.config.get("ai_model", {}).get("ollama", {})
            base_url = ollama_config.get("base_url", "http://localhost:11434")
            model = ollama_config.get("model", "llama2")
            timeout = ollama_config.get("timeout", 30)

            url = f"{base_url}/api/generate"
            data = {
                "model": model,
                "prompt": prompt,
                "stream": False
            }

            response = requests.post(url, json=data, timeout=timeout)
            response.raise_for_status()

            result = response.json()
            return result.get("response", "")

        except requests.exceptions.RequestException as e:
            print(f"Ollama请求失败: {e}")
            return None
        except KeyError as e:
            print(f"Ollama响应格式错误: {e}")
            return None
        except Exception as e:
            print(f"Ollama调用异常: {e}")
            return None

    def call_openrouter(self, prompt: str) -> Optional[str]:
        """调用OpenRouter"""
        try:
            openrouter_config = self.config.get("ai_model", {}).get("openrouter", {})
            api_key = openrouter_config.get("api_key")
            model = openrouter_config.get("model", "openai/gpt-3.5-turbo")
            base_url = openrouter_config.get("base_url", "https://openrouter.ai/api/v1")
            timeout = openrouter_config.get("timeout", 60)

            if not api_key:
                print("OpenRouter API密钥未配置")
                return None

            url = f"{base_url}/chat/completions"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:5000",
                "X-Title": "API Test Generator"
            }

            data = {
                "model": model,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 1000
            }

            response = requests.post(url, headers=headers, json=data, timeout=timeout)
            response.raise_for_status()

            result = response.json()
            return result["choices"][0]["message"]["content"]

        except requests.exceptions.RequestException as e:
            print(f"OpenRouter请求失败: {e}")
            return None
        except KeyError as e:
            print(f"OpenRouter响应格式错误: {e}")
            return None
        except Exception as e:
            print(f"OpenRouter调用异常: {e}")
            return None

    def generate_response(self, prompt: str) -> Optional[str]:
        """生成AI响应"""
        if self.provider == "zhipuai":
            return self.call_zhipuai(prompt)
        elif self.provider == "openrouter":
            return self.call_openrouter(prompt)
        elif self.provider == "ollama":
            return self.call_ollama(prompt)
        else:
            print(f"不支持的AI模型提供商: {self.provider}")
            return None


class PromptTemplate:
    """提示词模板管理"""

    def __init__(self, template_path: str):
        self.template_path = template_path
        self.template = self._load_template()

    def _load_template(self) -> str:
        """加载提示词模板"""
        try:
            with open(self.template_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            print(f"提示词模板文件 {self.template_path} 不存在")
            return ""
        except Exception as e:
            print(f"加载提示词模板失败: {e}")
            return ""

    def render(self, **kwargs) -> str:
        """渲染提示词模板"""
        try:
            template = self.template
            for key, value in kwargs.items():
                placeholder = "{{" + key + "}}"
                template = template.replace(placeholder, str(value))
            return template
        except Exception as e:
            print(f"渲染提示词模板失败: {e}")
            return ""


class SummaryProcessor:
    """总结处理器 - 第3个节点"""

    def __init__(self, config_path: str = "config.json"):
        self.ai_client = AIModelClient(config_path)

        # 加载提示词模板
        config = self.ai_client.config
        template_path = config.get("prompt_template", {}).get("verify_template_path", "prompt/verify_prompt.txt")
        self.prompt_template = PromptTemplate(template_path)

    def process_summary(self, node_a_result: Optional[Union[Dict, List[Dict]]], node_b_result: Optional[str]) -> Optional[List[Dict]]:
        """
        处理总结节点，合并节点A和节点B的结果

        Args:
            node_a_result: 节点A的结果（可以是单个字典或字典列表）
            node_b_result: 节点B的结果（断言脚本）

        Returns:
            测试用例列表，失败返回None
        """
        try:
            # 准备节点A的结果文本
            if node_a_result:
                # 处理列表格式（多个测试用例）
                if isinstance(node_a_result, list):
                    node_a_text = "测试用例信息：\n"
                    for idx, item in enumerate(node_a_result, 1):
                        node_a_text += f"""
{idx}. 名称: {item.get('name', 'N/A')}
   请求URL: {item.get('request_url', 'N/A')}
   HTTP方法: {item.get('method', 'N/A')}
   请求体: {item.get('body', '')}
"""
                # 处理字典格式（单个测试用例，向后兼容）
                elif isinstance(node_a_result, dict):
                    node_a_text = f"""
测试用例信息：
- 名称: {node_a_result.get('name', 'N/A')}
- 请求URL: {node_a_result.get('request_url', 'N/A')}
- HTTP方法: {node_a_result.get('method', 'N/A')}
- 请求体: {node_a_result.get('body', '')}
"""
                else:
                    print(f"警告：节点A返回格式错误，类型为 {type(node_a_result)}")
                    node_a_text = "节点A返回格式错误"
            else:
                node_a_text = "节点A处理失败，没有结果"

            # 准备节点B的结果文本
            if node_b_result:
                node_b_text = f"""
断言脚本：


{node_b_result}
"""
            else:
                node_b_text = "节点B处理失败，没有断言脚本"

            # 渲染提示词模板
            prompt = self.prompt_template.render(nodeA=node_a_text, nodeB=node_b_text)

            print("=" * 50)
            print("发送给大模型的提示词（总结节点）：")
            print("=" * 50)
            print(prompt)
            print("=" * 50)

            # 调用AI模型
            ai_response = self.ai_client.generate_response(prompt)

            if not ai_response:
                print("AI模型调用失败")
                return None

            print("大模型的返回结果（总结节点）：")
            print("=" * 50)
            print(ai_response)
            print("=" * 50)

            # 解析AI返回的JSON结果
            result = self._parse_summary_response(ai_response)

            if result:
                # ===================================================
                # 重要：将 Node A 的 body 字段合并到最终结果中
                # AI 可能不会返回 body 字段，但我们需要保留它
                # ===================================================
                if node_a_result and isinstance(node_a_result, list):
                    # 创建一个 name -> body 的映射
                    body_map = {item.get('name'): item.get('body', '') for item in node_a_result}
                    
                    # 将 body 添加到结果中
                    for item in result:
                        if item.get('name') in body_map:
                            # 只有当结果中没有 body 或 body 为空时，才从 Node A 补充
                            if 'body' not in item or not item.get('body'):
                                item['body'] = body_map[item.get('name')]
                
                print("解析成功的测试用例列表：")
                print(json.dumps(result, ensure_ascii=False, indent=2))
                return result
            else:
                print("解析AI响应失败")
                return None

        except Exception as e:
            print(f"处理总结时发生异常: {e}")
            return None

    def _parse_summary_response(self, response: str) -> Optional[List[Dict]]:
        """解析总结节点的AI响应，提取JSON数组"""
        try:
            # 清理响应文本，提取JSON部分
            cleaned_response = self._extract_json_from_response(response)

            if not cleaned_response:
                return None

            # 修复 JSON 转义问题
            # AI 经常在 test_script 字段中生成错误的转义序列
            # 例如：toBe(\"%\") 应该是 toBe(\\\"%\\\")
            # 策略：在 JSON 字符串值内部，将所有 \" 替换为 \\\"
            import re
            
            # 使用正则表达式找到所有 "test_script": "..." 的内容
            # 然后在这些内容中修复转义
            def fix_escapes_in_match(match):
                field_name = match.group(1)
                content = match.group(2)
                # 在内容中，将 \" 替换为 \\\"（但要避免重复转义）
                # 先将已经正确的 \\\" 临时替换
                content = content.replace(r'\\\"', '___TEMP_ESCAPE___')
                # 然后将错误的 \" 替换为 \\\"
                content = content.replace(r'\"', r'\\\"')
                # 恢复临时标记
                content = content.replace('___TEMP_ESCAPE___', r'\\\"')
                return f'"{field_name}": "{content}"'
            
            # 修复 test_script 字段中的转义
            cleaned_response = re.sub(
                r'"(test_script)"\s*:\s*"([^"]*(?:\\.[^"]*)*)"',
                fix_escapes_in_match,
                cleaned_response
            )

            # 解析JSON数组
            result = json.loads(cleaned_response)

            # 确保是列表
            if not isinstance(result, list):
                print("响应不是JSON数组格式")
                return None

            # 验证数组中的每个元素
            validated_results = []
            for i, item in enumerate(result):
                if isinstance(item, dict):
                    # 验证必需字段
                    required_fields = ["name", "request_url", "method", "test_script"]
                    if all(field in item for field in required_fields):
                        validated_results.append(item)
                    else:
                        print(f"第{i+1}个测试用例缺少必需字段，跳过")
                else:
                    print(f"第{i+1}个测试用例不是对象格式，跳过")

            if validated_results:
                print(f"成功验证了 {len(validated_results)} 个测试用例")
                return validated_results
            else:
                print("没有有效的测试用例")
                return None

        except json.JSONDecodeError as e:
            print(f"JSON解析失败: {e}")
            print(f"尝试解析的内容: {cleaned_response}")
            return None
        except Exception as e:
            print(f"解析响应时发生异常: {e}")
            return None

    def _extract_json_from_response(self, response: str) -> Optional[str]:
        """从响应文本中提取JSON数组"""
        try:
            # 移除markdown代码块标记
            cleaned = response.strip()
            
            # 移除 ```json 或 ``` 开头
            if cleaned.startswith('```json'):
                cleaned = cleaned[7:]  # 移除 ```json
            elif cleaned.startswith('```'):
                cleaned = cleaned[3:]  # 移除 ```
            
            # 移除 ``` 结尾
            if cleaned.endswith('```'):
                cleaned = cleaned[:-3]
            
            cleaned = cleaned.strip()
            
            # 寻找JSON数组的开始和结束
            json_start = cleaned.find('[')
            json_end = cleaned.rfind(']') + 1

            if json_start != -1 and json_end > json_start:
                return cleaned[json_start:json_end]

            # 如果没有找到JSON数组，尝试解析整个响应
            return cleaned

        except Exception as e:
            print(f"提取JSON失败: {e}")
            return None


def test_summary_processor():
    """测试总结处理器"""
    print("测试总结处理器（第3个节点）")
    print("=" * 60)

    processor = SummaryProcessor()

    # 测试用例1 - 正常情况
    print("\n测试用例1 - 正常情况:")
    node_a_result = {
        "name": "pairWirelessSwitchUnit",
        "request_url": "http://localhost:8080/Device/2aa8699381fe082096578d1ea8685cc7/pairWirelessSwitchUnit",
        "method": "POST"
    }

    node_b_result = """pw.expect(pw.response.status).toBe(200);
const body = pw.response.body;
pw.expect(body.status).toBe('Completed');
pw.expect(body.message).toBe('successfully');"""

    result = processor.process_summary(node_a_result, node_b_result)
    if result:
        print(f"✓ 处理成功，生成了 {len(result)} 个测试用例")
    else:
        print("✗ 处理失败")

    # 测试用例2 - 节点B失败的情况
    print("\n测试用例2 - 节点B失败的情况:")
    node_b_result = None

    result = processor.process_summary(node_a_result, node_b_result)
    if result:
        print(f"✓ 处理成功，生成了 {len(result)} 个测试用例")
    else:
        print("✗ 处理失败")


if __name__ == "__main__":
    test_summary_processor()