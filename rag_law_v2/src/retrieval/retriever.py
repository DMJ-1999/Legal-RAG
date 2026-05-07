"""
检索器模块

实现混合检索策略：向量检索 + 关键词检索
"""

import re
from typing import List, Dict, Any, Optional
from collections import Counter

# 添加项目路径
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from config import RetrievalConfig
from ..ingestion.embedder import EmbeddingModel
from .vector_store import VectorStore


class LegalRetriever:
    """法律文档检索器"""

    def __init__(
        self,
        vector_store: VectorStore,
        embedding_model: EmbeddingModel,
        config: Optional[RetrievalConfig] = None
    ):
        """
        初始化检索器

        Args:
            vector_store: 向量存储
            embedding_model: 嵌入模型
            config: 检索配置
        """
        self.vector_store = vector_store
        self.embedding_model = embedding_model
        self.config = config or RetrievalConfig()

    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        filters: Optional[Dict] = None,
        verbose: bool = True
    ) -> List[Dict[str, Any]]:
        """
        检索相关文档

        Args:
            query: 查询文本
            top_k: 返回结果数量
            filters: 过滤条件
            verbose: 是否显示详细信息

        Returns:
            检索结果列表
        """
        top_k = top_k or self.config.top_k

        if verbose:
            print(f"\n[检索] 查询: {query}")
            print(f"  检索数量: {top_k}")

        # 1. 向量检索
        query_embedding = self.embedding_model.embed_query(query)
        vector_results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k * 2,  # 获取更多候选结果
            where_filter=filters
        )

        if verbose:
            print(f"  向量检索结果: {len(vector_results)} 个")

        # 2. 关键词检索（如果启用）
        if self.config.use_keyword_search:
            keyword_results = self._keyword_search(query, top_k * 2)
            if verbose:
                print(f"  关键词检索结果: {len(keyword_results)} 个")

            # 3. 混合检索：合并结果
            final_results = self._merge_results(
                vector_results,
                keyword_results,
                top_k
            )
        else:
            # 只使用向量检索
            final_results = vector_results[:top_k]

        # 4. 过滤低相似度结果
        final_results = [
            r for r in final_results
            if r.get('similarity', 0) >= self.config.min_similarity
        ]

        # 如果过滤后为空，返回前top_k个结果（降低阈值）
        if not final_results and len(final_results) == 0:
            if verbose:
                print(f"  ⚠️  所有结果相似度低于阈值({self.config.min_similarity})，返回最相关的结果")
            # 不过滤相似度，直接返回前top_k个
            final_results = vector_results[:top_k]
            for result in final_results:
                result['similarity'] = result.get('similarity', 0)

        if verbose:
            print(f"  最终结果: {len(final_results)} 个")
            for i, result in enumerate(final_results, 1):
                source = result['metadata'].get('file_name', '未知')
                similarity = result.get('similarity', 0)
                print(f"    {i}. {source} (相似度: {similarity:.2%})")
                print(f"       {result['content'][:80]}...")

        return final_results

    def _keyword_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """
        关键词检索

        基于TF-IDF的简单关键词匹配
        """
        # 提取关键词
        keywords = self._extract_keywords(query)

        if not keywords:
            return []

        # 从向量存储中获取所有文档（这里简化处理）
        # 在实际应用中，应该使用专门的全文搜索引擎
        all_docs = self._get_all_documents()

        # 计算每个文档的关键词匹配分数
        scored_docs = []
        for doc in all_docs:
            score = self._calculate_keyword_score(doc['content'], keywords)
            if score > 0:
                doc['keyword_score'] = score
                scored_docs.append(doc)

        # 按分数排序
        scored_docs.sort(key=lambda x: x['keyword_score'], reverse=True)

        return scored_docs[:top_k]

    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        # 移除停用词和标点
        text = re.sub(r'[^\w\s一-鿿]', ' ', text)

        # 简单分词（按空格和字符）
        words = []

        # 中文字符组合成词语（连续2-4个字）
        chinese_pattern = re.findall(r'[一-鿿]{2,4}', text)
        words.extend(chinese_pattern)

        # 也包含单字（用于精确匹配）
        chinese_chars = re.findall(r'[一-鿿]', text)
        words.extend(chinese_chars)

        # 英文单词
        english_words = re.findall(r'[a-zA-Z]+', text)
        words.extend(english_words)

        # 统计词频
        word_freq = Counter(words)

        # 返回高频词（过滤停用词）
        stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这', '什么', '怎么', '如何'}

        keywords = [
            word for word, freq in word_freq.most_common(15)
            if word not in stop_words
        ]

        return keywords

    def _calculate_keyword_score(self, content: str, keywords: List[str]) -> float:
        """计算关键词匹配分数"""
        if not keywords:
            return 0.0

        score = 0.0
        content_lower = content.lower()

        for keyword in keywords:
            # 统计关键词出现次数
            count = content_lower.count(keyword.lower())
            if count > 0:
                # 使用对数归一化
                score += min(count / 10.0, 1.0)

        # 归一化分数
        return score / len(keywords) if keywords else 0.0

    def _get_all_documents(self) -> List[Dict[str, Any]]:
        """获取所有文档（用于关键词检索）"""
        # 从ChromaDB获取所有文档
        # 注意：这在文档量大时性能不好，应该使用专门的搜索引擎
        all_results = self.vector_store.collection.get()

        documents = []
        if all_results['ids']:
            for i in range(len(all_results['ids'])):
                doc = {
                    "id": all_results['ids'][i],
                    "content": all_results['documents'][i] if all_results['documents'] else "",
                    "metadata": all_results['metadatas'][i] if all_results['metadatas'] else {}
                }
                documents.append(doc)

        return documents

    def _merge_results(
        self,
        vector_results: List[Dict[str, Any]],
        keyword_results: List[Dict[str, Any]],
        top_k: int
    ) -> List[Dict[str, Any]]:
        """
        合并向量检索和关键词检索的结果

        使用加权分数融合
        """
        # 创建文档ID到结果的映射
        result_map = {}

        # 添加向量检索结果
        for idx, result in enumerate(vector_results):
            doc_id = result['id']
            result_map[doc_id] = result.copy()
            # 向量检索分数（归一化）
            result_map[doc_id]['vector_score'] = result.get('similarity', 0)
            result_map[doc_id]['keyword_score'] = 0.0

        # 合并关键词检索结果
        for result in keyword_results:
            doc_id = result['id']
            if doc_id in result_map:
                # 更新关键词分数
                result_map[doc_id]['keyword_score'] = result.get('keyword_score', 0)
            else:
                # 添加新结果
                result_map[doc_id] = result.copy()
                result_map[doc_id]['vector_score'] = 0.0
                result_map[doc_id]['keyword_score'] = result.get('keyword_score', 0)

        # 计算混合分数
        keyword_weight = self.config.keyword_weight
        vector_weight = 1.0 - keyword_weight

        for doc_id, result in result_map.items():
            result['hybrid_score'] = (
                vector_weight * result['vector_score'] +
                keyword_weight * result['keyword_score']
            )
            # 更新相似度为混合分数
            result['similarity'] = result['hybrid_score']

        # 按混合分数排序
        sorted_results = sorted(
            result_map.values(),
            key=lambda x: x['hybrid_score'],
            reverse=True
        )

        return sorted_results[:top_k]


def main():
    """测试检索器"""
    from config import DEFAULT_CONFIG
    from src.ingestion import EmbeddingModel

    # 创建向量存储（需要先有数据）
    from .vector_store import VectorStore
    vector_store = VectorStore(DEFAULT_CONFIG.chroma)

    # 创建嵌入模型
    embedding_model = EmbeddingModel(DEFAULT_CONFIG.embedding)

    # 创建检索器
    retriever = LegalRetriever(
        vector_store=vector_store,
        embedding_model=embedding_model,
        config=DEFAULT_CONFIG.retrieval
    )

    # 测试检索
    results = retriever.retrieve("邯郸市居住证条例", top_k=3)

    print(f"\n检索结果: {len(results)} 个")


if __name__ == "__main__":
    main()
