"""
LLM模块

调用通义千问API生成答案
"""

from typing import List, Dict, Any, Optional
import requests

# 添加项目路径
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from config import LLMConfig


class QwenLLM:
    """通义千问LLM"""

    def __init__(self, config: Optional[LLMConfig] = None):
        """
        初始化通义千问LLM

        Args:
            config: LLM配置
        """
        self.config = config or LLMConfig()

        print(f"✓ 通义千问LLM初始化完成")
        print(f"  模型: {self.config.model}")
        print(f"  API密钥: {self.config.api_key[:10]}...")

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        进行对话

        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大token数

        Returns:
            模型回复
        """
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.config.model,
            "input": {
                "messages": messages
            },
            "parameters": {
                "temperature": temperature or self.config.temperature,
                "max_tokens": max_tokens or self.config.max_tokens,
                "result_format": "message"
            }
        }

        try:
            response = requests.post(
                self.config.api_url,
                headers=headers,
                json=payload,
                timeout=30
            )

            response.raise_for_status()
            result = response.json()

            # 提取回复内容
            if "output" in result and "choices" in result["output"]:
                return result["output"]["choices"][0]["message"]["content"]
            else:
                raise ValueError(f"API返回格式错误: {result}")

        except requests.exceptions.RequestException as e:
            raise Exception(f"API调用失败: {e}")

    def generate_answer(
        self,
        question: str,
        context: str,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        基于上下文生成答案

        Args:
            question: 用户问题
            context: 上下文内容
            system_prompt: 系统提示词

        Returns:
            生成的答案
        """
        # 默认系统提示词
        if system_prompt is None:
            system_prompt = """你是一个专业的法律助手。请基于提供的法律文档内容回答用户的问题。

要求：
1. **准确性**：严格基于提供的法律文档回答，不要编造内容
2. **专业性**：使用法律术语，准确引用相关条款
3. **清晰性**：回答要结构清晰，条理分明
4. **完整性**：如果文档中有多个相关条款，要全面引用
5. **诚实性**：如果文档中没有相关信息，请明确告知

回答格式：
- 先给出直接答案
- 然后引用具体法律条文
- 最后总结要点"""

        # 构建消息
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"参考文档：\n{context}\n\n问题：{question}"}
        ]

        return self.chat(messages)


def main():
    """测试LLM"""
    from config import DEFAULT_CONFIG

    # 创建LLM实例
    llm = QwenLLM(DEFAULT_CONFIG.llm)

    # 测试生成答案
    context = """
《邯郸市居住证条例》第一条规定：
为了规范居住证管理，保障居住证持有人合法权益，促进新型城镇化健康发展，根据有关法律、法规，结合本市实际，制定本条例。
"""

    question = "邯郸市居住证条例的立法目的是什么？"

    answer = llm.generate_answer(question, context)

    print(f"\n问题: {question}")
    print(f"\n答案:\n{answer}")


if __name__ == "__main__":
    main()
