"""
法律RAG系统核心模块

这个模块整合了ChromaDB向量检索和通义千问LLM，
实现完整的检索增强生成(RAG)系统。
"""

import os
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional

# 添加项目路径
project_path = Path(__file__).parent.parent
sys.path.insert(0, str(project_path))

# 设置HuggingFace镜像
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'


class LegalRAGSystem:
    """法律RAG系统

    整合向量检索和LLM生成，实现智能法律问答。
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        collection_name: str = "legal_documents",
        persist_directory: Optional[str] = None,
        model: str = "qwen-plus"
    ):
        """初始化RAG系统

        Args:
            api_key: 通义千问API密钥
            collection_name: ChromaDB集合名称
            persist_directory: ChromaDB持久化路径
            model: 通义千问模型名称
        """
        # 设置数据库路径
        if persist_directory is None:
            persist_directory = str(project_path / "chroma")

        print("=" * 60)
        print("法律RAG系统初始化")
        print("=" * 60)

        # 1. 初始化ChromaDB
        print("\n1. 初始化向量数据库...")
        import chromadb
        from chromadb.config import Settings

        self.chroma_client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )

        # 获取集合
        collections = self.chroma_client.list_collections()
        collection_names = [col.name for col in collections]

        if collection_name in collection_names:
            self.collection = self.chroma_client.get_collection(collection_name)
            print(f"✓ 连接集合: {collection_name}")
        else:
            raise ValueError(f"集合 {collection_name} 不存在，请先运行存储脚本")

        doc_count = self.collection.count()
        print(f"✓ 文档总数: {doc_count}")

        if doc_count == 0:
            raise ValueError("数据库为空，请先运行存储脚本添加文档")

        # 2. 初始化嵌入模型
        print("\n2. 初始化嵌入模型...")
        try:
            from langchain_community.embeddings import HuggingFaceEmbeddings

            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                model_kwargs={'device': 'cpu'}
            )
            print("✓ 嵌入模型加载成功")
        except Exception as e:
            print(f"⚠ 嵌入模型加载失败: {e}")
            print("将使用简单嵌入方法")
            self.embeddings = None

        # 3. 初始化通义千问API
        print("\n3. 初始化通义千问API...")
        from src.qwen_api import QwenAPI

        self.llm = QwenAPI(
            api_key=api_key or os.getenv("DASHSCOPE_API_KEY"),
            model=model
        )
        print("✓ 通义千问API初始化成功")

        print("\n" + "=" * 60)
        print("✅ RAG系统初始化完成")
        print("=" * 60)

    def search(self, query: str, k: int = 3) -> List[Dict[str, Any]]:
        """搜索相关文档

        Args:
            query: 查询文本
            k: 返回结果数量

        Returns:
            相关文档列表
        """
        # 创建查询嵌入
        if self.embeddings:
            query_embedding = self.embeddings.embed_query(query)
        else:
            # 使用简单嵌入
            query_embedding = self._create_simple_embedding(query)

        # 查询向量数据库
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k
        )

        # 整理结果
        documents = []
        if results['ids'] and results['ids'][0]:
            for i in range(len(results['ids'][0])):
                doc = {
                    "id": results['ids'][0][i],
                    "content": results['documents'][0][i] if results['documents'] else "",
                    "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                    "distance": results['distances'][0][i] if results['distances'] else 0
                }
                documents.append(doc)

        return documents

    def _create_simple_embedding(self, text: str) -> List[float]:
        """创建简单的嵌入向量"""
        import re
        from collections import Counter

        words = re.findall(r'[一-鿿]+|[a-zA-Z]+', text.lower())
        word_set = set(words[:100])

        embedding = [0.0] * 384
        for i, word in enumerate(word_set):
            if i < 384:
                embedding[i] = hash(word) % 100 / 100.0

        return embedding

    def query(self, question: str, k: int = 3, verbose: bool = True) -> Dict[str, Any]:
        """RAG查询

        Args:
            question: 用户问题
            k: 检索文档数量
            verbose: 是否显示详细信息

        Returns:
            包含答案和来源的结果
        """
        if verbose:
            print("\n" + "=" * 60)
            print(f"问题: {question}")
            print("=" * 60)

        # 1. 检索相关文档
        if verbose:
            print("\n[步骤1] 检索相关法律文档...")

        retrieved_docs = self.search(question, k)

        if verbose:
            print(f"✓ 找到 {len(retrieved_docs)} 个相关文档:")
            for i, doc in enumerate(retrieved_docs, 1):
                source = doc['metadata'].get('file_name', '未知')
                distance = doc.get('distance', 0)
                similarity = 1 - distance
                print(f"  {i}. {source} (相似度: {similarity:.2%})")
                print(f"     {doc['content'][:80]}...")

        # 2. 构建上下文
        if verbose:
            print("\n[步骤2] 构建提示词...")

        context_parts = []
        for i, doc in enumerate(retrieved_docs, 1):
            source = doc['metadata'].get('file_name', '未知文档')
            content = doc['content']
            context_parts.append(f"【文档{i}】来源: {source}\n{content}")

        context = "\n\n".join(context_parts)

        # 3. LLM生成答案
        if verbose:
            print("\n[步骤3] 调用通义千问生成答案...")

        answer = self.llm.simple_chat(question, context)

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

    def interactive_chat(self):
        """交互式问答"""
        print("\n" + "=" * 60)
        print("法律RAG系统 - 交互式问答")
        print("=" * 60)
        print("\n使用说明:")
        print("  - 输入您的法律问题")
        print("  - 输入 'quit' 或 'exit' 退出")
        print("  - 输入 'clear' 清屏")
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
                os.system('cls' if os.name == 'nt' else 'clear')
                continue

            try:
                result = self.query(question, k=3, verbose=True)

                # 可选：显示详细来源
                show_sources = input("\n是否查看来源详情? (y/n): ").strip().lower()
                if show_sources == 'y':
                    print("\n" + "=" * 60)
                    print("参考文档详情:")
                    print("=" * 60)
                    for i, doc in enumerate(result['sources'], 1):
                        print(f"\n文档 {i}:")
                        print(f"来源: {doc['metadata'].get('file_name', '未知')}")
                        print(f"内容: {doc['content'][:200]}...")

            except Exception as e:
                print(f"\n❌ 查询失败: {e}")
                import traceback
                traceback.print_exc()


def main():
    """主函数"""
    # 检查API密钥
    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        print("❌ 未设置通义千问API密钥")
        print("\n设置方法:")
        print("1. 获取密钥: https://dashscope.console.aliyun.com/apiKey")
        print("2. 设置环境变量:")
        print("   Windows: set DASHSCOPE_API_KEY=your-api-key")
        print("   Linux/Mac: export DASHSCOPE_API_KEY=your-api-key")
        return

    try:
        # 创建RAG系统
        rag = LegalRAGSystem(api_key=api_key)

        # 启动交互式问答
        rag.interactive_chat()

    except Exception as e:
        print(f"\n❌ 系统初始化失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()