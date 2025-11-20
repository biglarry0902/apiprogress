"""
并行处理节点B
输入：response（API响应结果）
输出：assert_script（断言脚本）
使用大模型处理（智普AI或Ollama）
"""

import json
import os
import re
import requests
from typing import Dict, Any, Optional
from pathlib import Path


class AIModelClient:
    """AI模型客户端，支持智普AI和Ollama（复用节点A的代码）"""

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
                "max_tokens": 1000
            }

            print(f"正在调用智普AI API: {url}")
            print(f"使用模型: {model}")

            # 使用和fixed_parallel_processor_a.py相同的超时设置
            response = requests.post(url, headers=headers, json=data, timeout=30)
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
                    return self._extract_script_from_reasoning(reasoning_content)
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

    def _extract_script_from_reasoning(self, reasoning: str) -> Optional[str]:
        """从reasoning_content中提取断言脚本"""
        try:
            # 寻找代码块标记
            code_patterns = [
                r'```(?:javascript|js)?\s*\n([\s\S]*?)\n```',  # 代码块
                r'pw\.expect\([\s\S]*?(?=\n\n|\Z)',            # 从pw.expect开始的脚本
                r'export\s*\{[\s\S]*?(?=\n\n|\Z)',            # 从export开始的脚本
            ]

            for pattern in code_patterns:
                matches = re.findall(pattern, reasoning)
                if matches:
                    script = matches[0].strip()
                    # 清理可能的代码块标记
                    script = re.sub(r'```(?:javascript|js)?\s*$', '', script)
                    script = re.sub(r'^```\s*(?:javascript|js)?\s*', '', script)
                    return script

            # 如果没有找到代码块，提取最后几行作为脚本
            lines = reasoning.split('\n')
            lines = [line.strip() for line in lines if line.strip() and not line.startswith('//')]

            # 查找包含JavaScript代码的行
            script_lines = []
            for line in lines:
                if any(keyword in line for keyword in ['pw.expect', 'const', 'export', 'body.', 'pw.env.set']):
                    script_lines.append(line)

            if script_lines:
                return '\n'.join(script_lines)

            # 如果都没找到，返回原文本
            return reasoning

        except Exception as e:
            print(f"提取断言脚本失败: {e}")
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


class ParallelProcessorB:
    """并行处理节点B"""

    def __init__(self, config_path: str = "config.json"):
        self.ai_client = AIModelClient(config_path)

        # 加载提示词模板
        config = self.ai_client.config
        template_path = config.get("prompt_template", {}).get("response_template_path", "prompt/expectresult.txt")
        self.prompt_template = PromptTemplate(template_path)

    def process_response(self, response: str) -> Optional[str]:
        """
        处理API响应，生成断言脚本

        Args:
            response: API响应结果

        Returns:
            断言脚本字符串，失败返回None
        """
        try:
            # 渲染提示词模板
            prompt = self.prompt_template.render(response=response)

            print("=" * 50)
            print("发送给大模型的提示词（节点B）：")
            print("=" * 50)
            print(prompt)
            print("=" * 50)

            # 调用AI模型
            ai_response = self.ai_client.generate_response(prompt)

            if not ai_response:
                print("AI模型调用失败")
                return None

            print("大模型的返回结果（节点B）：")
            print("=" * 50)
            print(ai_response)
            print("=" * 50)

            # 清理和格式化断言脚本
            cleaned_script = self._clean_assert_script(ai_response)

            if cleaned_script:
                print("清理后的断言脚本：")
                print("=" * 50)
                print(cleaned_script)
                print("=" * 50)
                return cleaned_script
            else:
                print("清理断言脚本失败")
                return None

        except Exception as e:
            print(f"处理响应时发生异常: {e}")
            return None

    def _clean_assert_script(self, script: str) -> Optional[str]:
        """清理和格式化断言脚本"""
        try:
            if not script:
                return None

            # 移除可能的代码块标记
            script = re.sub(r'```(?:javascript|js)?\s*$', '', script, flags=re.MULTILINE)
            script = re.sub(r'^```\s*(?:javascript|js)?\s*', '', script, flags=re.MULTILINE)

            # 移除多余的空行
            lines = script.split('\n')
            cleaned_lines = []
            for line in lines:
                stripped_line = line.strip()
                if stripped_line:  # 只保留非空行
                    cleaned_lines.append(stripped_line)

            # 确保基本的断言语句存在
            cleaned_script = '\n'.join(cleaned_lines)

            # 如果脚本不包含基本断言，添加默认断言
            if 'pw.expect(pw.response.status)' not in cleaned_script:
                cleaned_script = f"pw.expect(pw.response.status).toBe(200);\n{cleaned_script}"

            return cleaned_script

        except Exception as e:
            print(f"清理断言脚本失败: {e}")
            return script


def test_parallel_processor_b():
    """测试并行处理节点B"""
    print("测试并行处理节点B")
    print("=" * 60)

    processor = ParallelProcessorB()

    # 测试用例1 - 基本响应
    print("\n测试用例1 - 基本响应:")
    response1 = '{"status": "Completed", "message": "successfully", "result": [{"id": "123", "name": "test"}]}'

    result1 = processor.process_response(response1)
    if result1:
        print(f"✓ 处理成功，生成了断言脚本")
    else:
        print("✗ 处理失败")

    # 测试用例2 - 包含objectId的响应
    print("\n测试用例2 - 包含objectId的响应:")
    response2 = '{"status": "Completed", "message": "successfully", "result": [{"objectId": "obj123", "objectName": "device", "id": "456"}]}'

    result2 = processor.process_response(response2)
    if result2:
        print(f"✓ 处理成功，生成了包含objectId的断言脚本")
    else:
        print("✗ 处理失败")

    # 测试用例3 - 错误响应
    print("\n测试用例3 - 错误响应:")
    response3 = '{"status": "Failed", "message": "error occurred", "result": null}'

    result3 = processor.process_response(response3)
    if result3:
        print(f"✓ 处理成功")
    else:
        print("✗ 处理失败")


if __name__ == "__main__":
    test_parallel_processor_b()