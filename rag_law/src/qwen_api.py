"""
通义千问API调用模块

这个模块封装了通义千问API的调用，用于RAG系统。
"""

import os
from typing import List, Dict, Any, Optional
import requests
import json


class QwenAPI:
    """通义千问API调用类

    支持调用阿里云通义千问大模型API。
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "qwen-plus",
        temperature: float = 0.7,
        max_tokens: int = 2000
    ):
        """初始化通义千问API

        Args:
            api_key: API密钥，如果不提供会使用默认密钥或从环境变量获取
            model: 模型名称，可选: qwen-turbo, qwen-plus, qwen-max
            temperature: 温度参数，控制随机性
            max_tokens: 最大生成token数
        """
        # 默认API密钥
        DEFAULT_API_KEY = "sk-c427cc4e4aa04fc3854019a3e1e747e0"

        self.api_key = api_key or DEFAULT_API_KEY or os.getenv("DASHSCOPE_API_KEY")
        if not self.api_key:
            raise ValueError(
                "请提供API密钥或设置环境变量DASHSCOPE_API_KEY\n"
                "获取密钥: https://dashscope.console.aliyun.com/apiKey"
            )

        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

        # API端点
        self.api_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"

        print(f"✓ 通义千问API初始化完成")
        print(f"  模型: {model}")
        print(f"  温度: {temperature}")

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """进行对话

        Args:
            messages: 消息列表，格式: [{"role": "user", "content": "问题"}]
            temperature: 可选的温度参数
            max_tokens: 可选的最大token数

        Returns:
            模型的回复文本
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "input": {
                "messages": messages
            },
            "parameters": {
                "temperature": temperature or self.temperature,
                "max_tokens": max_tokens or self.max_tokens,
                "result_format": "message"
            }
        }

        try:
            response = requests.post(
                self.api_url,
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

    def simple_chat(self, question: str, context: Optional[str] = None) -> str:
        """简单的问答

        Args:
            question: 用户问题
            context: 可选的上下文信息

        Returns:
            模型的回复
        """
        if context:
            # RAG模式：带上下文
            system_prompt = """你是一个专业的法律助手。请基于提供的法律文档内容回答用户的问题。
要求：
1. 回答要准确、专业
2. 如果文档中有相关内容，请引用相关条款
3. 如果文档中没有相关信息，请如实说明
4. 回答要简洁明了"""

            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"参考文档：\n{context}\n\n问题：{question}"}
            ]
        else:
            # 普通问答
            messages = [
                {"role": "user", "content": question}
            ]

        return self.chat(messages)


# 测试代码
if __name__ == "__main__":
    print("=" * 60)
    print("通义千问API测试")
    print("=" * 60)

    # 检查API密钥
    api_key = os.getenv("sk-c427cc4e4aa04fc3854019a3e1e747e0")
    if not api_key:
        print("\n❌ 未找到API密钥")
        print("\n设置方法:")
        print("1. 获取密钥: https://dashscope.console.aliyun.com/apiKey")
        print("2. 设置环境变量:")
        print("   Windows: set DASHSCOPE_API_KEY=your-api-key")
        print("   Linux/Mac: export DASHSCOPE_API_KEY=your-api-key")
        exit(1)

    try:
        # 创建API实例
        qwen = QwenAPI(api_key=api_key, model="qwen-plus")

        # 测试简单问答
        print("\n测试1: 简单问答")
        print("-" * 40)
        question = "你好，请介绍一下你自己"
        print(f"问题: {question}")

        answer = qwen.simple_chat(question)
        print(f"回答: {answer}")

        # 测试带上下文的问答
        print("\n\n测试2: 带上下文的问答")
        print("-" * 40)

        context = """
        《中华人民共和国民法典》第一条规定：
        为了保护民事主体的合法权益，调整民事关系，维护社会和经济秩序，
        适应中国特色社会主义发展要求，弘扬社会主义核心价值观，根据宪法，制定本法。
        """

        question = "民法典的立法目的是什么？"
        print(f"问题: {question}")
        print(f"上下文: {context[:100]}...")

        answer = qwen.simple_chat(question, context)
        print(f"回答: {answer}")

        print("\n✅ 测试成功！")

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
