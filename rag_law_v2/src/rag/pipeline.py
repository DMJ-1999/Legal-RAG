"""
RAG核心流程

整合检索和生成，实现完整的RAG流程
"""

from typing import List, Dict, Any, Optional

# 添加项目路径
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from config import RAGConfig, DEFAULT_CONFIG
from ..ingestion.embedder import EmbeddingModel
from ..retrieval.vector_store import VectorStore
from ..retrieval.retriever import LegalRetriever
from ..generation.llm import QwenLLM


class LegalRAGPipeline:
    """法律RAG流程"""

    def __init__(self, config: Optional[RAGConfig] = None):
        """
        初始化RAG流程

        Args:
            config: RAG配置
        """
        self.config = config or DEFAULT_CONFIG

        print("=" * 60)
        print("法律RAG系统初始化")
        print("=" * 60)

        # 1. 初始化嵌入模型
        print("\n1. 初始化嵌入模型...")
        self.embedding_model = EmbeddingModel(self.config.embedding)

        # 2. 初始化向量存储
        print("\n2. 初始化向量存储...")
        self.vector_store = VectorStore(self.config.chroma)

        # 3. 初始化检索器
        print("\n3. 初始化检索器...")
        self.retriever = LegalRetriever(
            vector_store=self.vector_store,
            embedding_model=self.embedding_model,
            config=self.config.retrieval
        )

        # 4. 初始化LLM
        print("\n4. 初始化LLM...")
        self.llm = QwenLLM(self.config.llm)

        print("\n" + "=" * 60)
        print("✅ RAG系统初始化完成")
        print("=" * 60)

    def query(
        self,
        question: str,
        top_k: Optional[int] = None,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        执行RAG查询

        Args:
            question: 用户问题
            top_k: 检索文档数量
            verbose: 是否显示详细信息

        Returns:
            查询结果（包含答案和来源）
        """
        if verbose:
            print("\n" + "=" * 60)
            print(f"问题: {question}")
            print("=" * 60)

        # 1. 检索相关文档
        if verbose:
            print("\n[步骤1] 检索相关法律文档...")

        retrieved_docs = self.retriever.retrieve(
            query=question,
            top_k=top_k or self.config.retrieval.top_k,
            verbose=verbose
        )

        if not retrieved_docs:
            if verbose:
                print("\n⚠ 未检索到相关文档")
            return {
                "question": question,
                "answer": "抱歉，未在数据库中找到相关的法律文档。请确认该文档是否已导入到系统中。",
                "sources": [],
                "context": ""
            }

        # 2. 构建上下文
        if verbose:
            print("\n[步骤2] 构建上下文...")

        context = self._build_context(retrieved_docs)

        if verbose:
            print(f"  上下文长度: {len(context)} 字符")

        # 3. LLM生成答案
        if verbose:
            print("\n[步骤3] 调用通义千问生成答案...")

        answer = self.llm.generate_answer(question, context)

        if verbose:
            print("\n" + "=" * 60)
            print("答案:")
            print("-" * 60)
            print(answer)
            print("=" * 60)

        return {
            "question": question,
            "answer": answer,
            "sources": retrieved_docs,
            "context": context
        }

    def _build_context(self, documents: List[Dict[str, Any]]) -> str:
        """
        构建上下文

        Args:
            documents: 检索到的文档列表

        Returns:
            上下文字符串
        """
        context_parts = []

        for i, doc in enumerate(documents, 1):
            source = doc['metadata'].get('file_name', '未知文档')
            article_num = doc['metadata'].get('article_number', '')
            content = doc['content']

            # 添加文档信息
            header = f"【文档{i}】来源: {source}"
            if article_num:
                header += f" (第{article_num}条)"

            context_parts.append(f"{header}\n{content}")

        return "\n\n".join(context_parts)

    def interactive_chat(self):
        """交互式问答"""
        print("\n" + "=" * 60)
        print("法律RAG系统 - 交互式问答")
        print("=" * 60)
        print("\n使用说明:")
        print("  - 输入您的法律问题")
        print("  - 输入 'quit' 或 'exit' 退出")
        print("  - 输入 'clear' 清屏")
        print("  - 输入 'stats' 查看数据库统计")
        print("=" * 60)

        while True:
            print("\n" + "-" * 60)
            question = input("\n请输入您的问题: ").strip()

            if not question:
                continue

            if question.lower() in ['quit', 'exit', '退出']:
                print("\n再见！")
                break

            if question.lower() == 'clear':
                import os
                os.system('cls' if os.name == 'nt' else 'clear')
                continue

            if question.lower() == 'stats':
                stats = self.vector_store.get_collection_stats()
                print("\n" + "=" * 60)
                print("数据库统计信息:")
                print("=" * 60)
                for key, value in stats.items():
                    print(f"  {key}: {value}")
                continue

            try:
                result = self.query(question, verbose=True)

                # 可选：显示详细来源
                show_sources = input("\n是否查看来源详情? (y/n): ").strip().lower()
                if show_sources == 'y':
                    print("\n" + "=" * 60)
                    print("参考文档详情:")
                    print("=" * 60)
                    for i, doc in enumerate(result['sources'], 1):
                        print(f"\n文档 {i}:")
                        print(f"来源: {doc['metadata'].get('file_name', '未知')}")
                        print(f"相似度: {doc.get('similarity', 0):.2%}")
                        print(f"内容: {doc['content'][:200]}...")

            except Exception as e:
                print(f"\n❌ 查询失败: {e}")
                import traceback
                traceback.print_exc()


def main():
    """测试RAG流程"""
    # 创建RAG流程
    rag = LegalRAGPipeline()

    # 启动交互式问答
    rag.interactive_chat()


if __name__ == "__main__":
    main()
