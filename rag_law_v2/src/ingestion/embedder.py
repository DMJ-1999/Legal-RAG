"""
向量嵌入模块

使用适合中文法律文本的嵌入模型
"""

import os
from typing import List, Optional
import numpy as np

# 设置HuggingFace镜像
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

# 添加项目路径
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from config import EmbeddingConfig


class EmbeddingModel:
    """嵌入模型"""

    def __init__(self, config: Optional[EmbeddingConfig] = None):
        """
        初始化嵌入模型

        Args:
            config: 嵌入配置
        """
        self.config = config or EmbeddingConfig()
        self.model = None
        self.model_name = self.config.model_name

        print(f"正在加载嵌入模型: {self.model_name}")
        self._load_model()

    def _load_model(self):
        """加载嵌入模型"""
        try:
            # 尝试加载主模型
            from langchain_community.embeddings import HuggingFaceEmbeddings

            self.model = HuggingFaceEmbeddings(
                model_name=self.config.model_name,
                model_kwargs={'device': self.config.device},
                encode_kwargs={'normalize_embeddings': True}  # 归一化向量，便于余弦相似度计算
            )

            print(f"✓ 成功加载嵌入模型: {self.model_name}")

        except Exception as e:
            print(f"⚠ 加载主模型失败: {e}")
            print(f"尝试加载备用模型: {self.config.fallback_model}")

            try:
                # 尝试加载备用模型
                from langchain_community.embeddings import HuggingFaceEmbeddings

                self.model = HuggingFaceEmbeddings(
                    model_name=self.config.fallback_model,
                    model_kwargs={'device': self.config.device},
                    encode_kwargs={'normalize_embeddings': True}
                )
                self.model_name = self.config.fallback_model
                print(f"✓ 成功加载备用模型: {self.model_name}")

            except Exception as e2:
                print(f"❌ 加载备用模型也失败: {e2}")
                print("将使用简单的TF-IDF嵌入方法")
                self.model = None

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        将文本列表转换为向量

        Args:
            texts: 文本列表

        Returns:
            向量列表
        """
        if self.model:
            # 使用预训练模型
            return self.model.embed_documents(texts)
        else:
            # 使用简单方法
            return self._simple_embed(texts)

    def embed_query(self, query: str) -> List[float]:
        """
        将查询文本转换为向量

        Args:
            query: 查询文本

        Returns:
            查询向量
        """
        if self.model:
            return self.model.embed_query(query)
        else:
            return self._simple_embed([query])[0]

    def _simple_embed(self, texts: List[str]) -> List[List[float]]:
        """
        简单的嵌入方法（备用方案）

        使用字符级别的TF-IDF作为嵌入
        """
        # 收集所有字符
        all_chars = set()
        for text in texts:
            all_chars.update(text)

        char_list = sorted(list(all_chars))
        char_to_idx = {char: idx for idx, char in enumerate(char_list)}

        # 维度
        dim = min(384, len(char_list))

        embeddings = []
        for text in texts:
            # 创建字符频率向量
            vec = [0.0] * dim
            for char in text:
                if char in char_to_idx:
                    idx = char_to_idx[char]
                    if idx < dim:
                        vec[idx] += 1

            # 归一化
            norm = sum(x * x for x in vec) ** 0.5
            if norm > 0:
                vec = [x / norm for x in vec]

            embeddings.append(vec)

        return embeddings

    def get_embedding_dimension(self) -> int:
        """获取嵌入维度"""
        if self.model:
            # 通过嵌入一个测试文本来获取维度
            test_vec = self.embed_query("测试")
            return len(test_vec)
        else:
            return 384  # 简单方法的默认维度


def main():
    """测试嵌入模型"""
    from config import DEFAULT_CONFIG

    # 创建嵌入模型
    embedder = EmbeddingModel(DEFAULT_CONFIG.embedding)

    # 测试文本嵌入
    texts = [
        "中华人民共和国刑法",
        "邯郸市居住证条例",
        "南京市历史文化保护条例"
    ]

    print("\n测试文本嵌入:")
    embeddings = embedder.embed_texts(texts)

    print(f"\n嵌入维度: {len(embeddings[0])}")
    print(f"\n文本数量: {len(embeddings)}")

    # 计算相似度
    from numpy import dot
    from numpy.linalg import norm

    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            sim = dot(embeddings[i], embeddings[j]) / (norm(embeddings[i]) * norm(embeddings[j]))
            print(f"\n相似度('{texts[i]}', '{texts[j]}'): {sim:.4f}")


if __name__ == "__main__":
    main()
