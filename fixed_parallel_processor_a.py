"""
修复版本的并行处理节点A
支持智普AI的reasoning_content格式响应
"""

import json
import os
import re
import requests
from typing import Dict, Any, Optional
from pathlib import Path


class AIModelClient:
    """AI模型客户端，支持智普AI和Ollama"""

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
                "openrouter": {
                    "api_key": "",
                    "model": "anthropic/claude-3.5-sonnet",
                    "base_url": "https://openrouter.ai/api/v1",
                    "timeout": 60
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

            # 使用你在debug脚本中成功的URL拼接方式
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
                "max_tokens": 1000
            }

            print(f"正在调用智普AI API: {url}")
            print(f"使用模型: {model}")

            # 使用和debug脚本相同的超时设置
            response = requests.post(url, headers=headers, json=data, timeout=30)
            response.raise_for_status()

            result = response.json()
            print(f"API响应状态: {response.status_code}")

            # 修复：支持智普AI的reasoning_content格式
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
                    return self._extract_final_answer_from_reasoning(reasoning_content)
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

    def _extract_final_answer_from_reasoning(self, reasoning: str) -> Optional[str]:
        """从reasoning_content中提取最终答案"""
        try:
            # 尝试从reasoning中提取JSON结果
            # 寻找可能的JSON格式
            json_patterns = [
                r'\{[\s\S]*?\}',  # JSON对象
                r'\[[\s\S]*?\]',  # JSON数组
            ]

            for pattern in json_patterns:
                matches = re.findall(pattern, reasoning)
                for match in matches:
                    try:
                        parsed = json.loads(match)
                        # 验证是否包含我们需要的字段
                        if all(key in parsed for key in ["name", "request_url", "method"]):
                            return json.dumps(parsed, ensure_ascii=False)
                    except:
                        continue

            # 如果没有找到JSON，尝试提取最后一句话或总结
            lines = reasoning.split('\n')
            lines = [line.strip() for line in lines if line.strip()]

            # 查找可能的结论性语句
            conclusion_keywords = ["总结", "结论", "最终", "答案", "结果", "因此"]
            for line in reversed(lines):
                if any(keyword in line for keyword in conclusion_keywords):
                    return line

            # 如果没找到结论，返回最后几行
            if len(lines) > 0:
                return '\n'.join(lines[-3:]) if len(lines) > 3 else lines[0]

            return reasoning

        except Exception as e:
            print(f"提取最终答案失败: {e}")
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
        """调用OpenRouter API"""
        try:
            openrouter_config = self.config.get("ai_model", {}).get("openrouter", {})
            api_key = openrouter_config.get("api_key")
            model = openrouter_config.get("model", "anthropic/claude-3.5-sonnet")
            base_url = openrouter_config.get("base_url", "https://openrouter.ai/api/v1")
            timeout = openrouter_config.get("timeout", 60)

            if not api_key:
                print("OpenRouter API密钥未配置")
                return None

            url = f"{base_url}/chat/completions"

            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/your-repo",  # 可选：设置referer
                "X-Title": "Prompt Debugger"  # 可选：设置标题
            }

            data = {
                "model": model,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 4000
            }

            response = requests.post(url, headers=headers, json=data, timeout=timeout)
            response.raise_for_status()

            result = response.json()

            if "choices" in result and len(result["choices"]) > 0:
                choice = result["choices"][0]
                message = choice.get("message", {})
                content = message.get("content", "").strip()

                if content:
                    return content
                else:
                    print("警告：OpenRouter响应中没有content字段")
                    return None
            else:
                print("OpenRouter响应格式异常：缺少choices字段")
                print("完整响应:", json.dumps(result, ensure_ascii=False, indent=2))
                return None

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


class ParallelProcessorA:
    """并行处理节点A - 修复版本"""

    def __init__(self, config_path: str = "config.json"):
        self.ai_client = AIModelClient(config_path)

        # 加载提示词模板
        config = self.ai_client.config
        template_path = config.get("prompt_template", {}).get("request_template_path", "prompt/request_prompt.txt")
        self.prompt_template = PromptTemplate(template_path)

    def process_request(self, request: str, parameters: str) -> Optional[Dict[str, str]]:
        """
        处理请求和参数，返回解析结果

        Args:
            request: API请求描述
            parameters: API请求参数

        Returns:
            Dict包含name, request_url, method，失败返回None
        """
        try:
            # 渲染提示词模板
            prompt = self.prompt_template.render(request=request, parameters=parameters)

            print("=" * 50)
            print("发送给大模型的提示词：")
            print("=" * 50)
            print(prompt)
            print("=" * 50)

            # 调用AI模型
            response = self.ai_client.generate_response(prompt)

            if not response:
                print("AI模型调用失败")
                return None

            print("大模型的返回结果：")
            print("=" * 50)
            print(response)
            print("=" * 50)

            # 解析AI返回的JSON结果
            result = self._parse_ai_response(response)

            if result:
                print("解析成功的结果：")
                print(json.dumps(result, ensure_ascii=False, indent=2))
                return result
            else:
                print("解析AI响应失败")
                return None

        except Exception as e:
            print(f"处理请求时发生异常: {e}")
            return None

    def _parse_ai_response(self, response: str) -> Optional[Any]:
        """解析AI响应，支持单对象和数组格式，增强调试输出"""
        try:
            # 清理响应文本，提取JSON部分
            cleaned_response = self._extract_json_from_response(response)
            print("[DEBUG] cleaned_response:")
            print(cleaned_response)

            if not cleaned_response:
                print("[DEBUG] cleaned_response is empty")
                return None

            # 解析JSON
            try:
                result = json.loads(cleaned_response)
            except Exception as e:
                print(f"[DEBUG] json.loads 失败: {e}")
                return None

            print(f"[DEBUG] result type: {type(result)}")
            print(f"[DEBUG] result value: {result}")

            required_fields = ["name", "request_url", "method"]

            # 支持list格式
            if isinstance(result, list):
                valid_items = []
                for idx, item in enumerate(result):
                    print(f"[DEBUG] item {idx+1}: {item}")
                    if not isinstance(item, dict):
                        print(f"第{idx+1}项不是对象，跳过: {item}")
                        continue
                    for field in required_fields:
                        if field not in item:
                            print(f"第{idx+1}项缺少必需字段: {field}")
                            break
                    else:
                        # method大写
                        item["method"] = item["method"].upper()
                        print(f"[DEBUG] item {idx+1} 校验通过: {item}")
                        valid_items.append(item)
                if not valid_items:
                    print("数组中无有效对象")
                    return None
                print(f"[DEBUG] valid_items: {valid_items}")
                return valid_items
            # 支持单对象
            elif isinstance(result, dict):
                print(f"[DEBUG] 单对象: {result}")
                for field in required_fields:
                    if field not in result:
                        print(f"缺少必需字段: {field}")
                        return None
                result["method"] = result["method"].upper()
                print(f"[DEBUG] 单对象校验通过: {result}")
                return result
            else:
                print("AI响应既不是对象也不是数组")
                return None

        except json.JSONDecodeError as e:
            print(f"JSON解析失败: {e}")
            print(f"尝试解析的内容: {cleaned_response}")
            return None
        except Exception as e:
            print(f"解析响应时发生异常: {e}")
            return None

    def _extract_json_from_response(self, response: str) -> Optional[str]:
        """从响应文本中提取JSON部分"""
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
            
            print(f"[DEBUG] 移除markdown标记后: {cleaned[:100]}...")
            
            # 首先尝试找到JSON数组
            json_start = cleaned.find('[')
            json_end = cleaned.rfind(']') + 1

            if json_start != -1 and json_end > json_start:
                extracted = cleaned[json_start:json_end]
                print(f"[DEBUG] 提取到JSON数组，长度: {len(extracted)}")
                return extracted

            # 然后尝试找到JSON对象
            json_start = cleaned.find('{')
            json_end = cleaned.rfind('}') + 1

            if json_start != -1 and json_end > json_start:
                extracted = cleaned[json_start:json_end]
                print(f"[DEBUG] 提取到JSON对象，长度: {len(extracted)}")
                return extracted

            # 如果没有找到JSON标记，尝试解析整个响应
            print(f"[DEBUG] 未找到JSON标记，返回整个清理后的响应")
            return cleaned

        except Exception as e:
            print(f"提取JSON失败: {e}")
            return None


def test_fixed_processor():
    """测试修复版本的处理器"""
    print("测试修复版本的并行处理节点A")
    print("=" * 60)

    processor = ParallelProcessorA()

    # 测试用例
    print("\n测试用例:")
    request = "pairWirelessSwitchUnit"
    parameters = '{"deviceId": "12345", "switchId": "ABCDEF"}'

    result = processor.process_request(request, parameters)
    if result:
        print(f"✓ 处理成功: {json.dumps(result, ensure_ascii=False, indent=2)}")
    else:
        print("✗ 处理失败")


if __name__ == "__main__":
    test_fixed_processor()