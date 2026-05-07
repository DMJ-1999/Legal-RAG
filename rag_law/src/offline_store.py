"""
离线模式解决方案 - 使用本地嵌入模型

这个脚本提供了离线模式下的文档存储解决方案，
解决无法连接HuggingFace的问题。
"""

import sys
from pathlib import Path
from typing import List, Optional

# 添加项目路径
project_path = Path(__file__).parent.parent
sys.path.append(str(project_path))

from src.text_processor import LegalTextProcessor
from src.chroma_client import ChromaDBManager
from config.chroma_config import ChromaConfig
from langchain_core.documents import Document


class OfflineLegalRAGStorage:
    """离线法律文档RAG存储管理器

    使用本地模型或简单嵌入方法，避免网络连接问题。
    """

    def __init__(
        self,
        collection_name: str = "legal_documents",
        persist_directory: str = "./rag_law/chroma",
        use_local_model: bool = True,
        model_path: Optional[str] = None,
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ):
        """初始化离线存储管理器

        Args:
            collection_name: ChromaDB集合名称
            persist_directory: ChromaDB持久化目录
            use_local_model: 是否使用本地模型
            model_path: 本地模型路径（如果使用本地模型）
            chunk_size: 文本分块大小
            chunk_overlap: 分块重叠大小
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        self.use_local_model = use_local_model

        # 初始化文本处理器
        self.text_processor = LegalTextProcessor(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

        # 初始化ChromaDB
        self.config = ChromaConfig(
            collection_name=collection_name,
            persist_directory=persist_directory
        )
        self.chroma_manager = ChromaDBManager(**self.config.get_connection_params())

        # 初始化嵌入方法
        self.embeddings = None
        self._initialize_embeddings(model_path)

        print(f"✓ ChromaDB初始化完成，集合: {collection_name}")
        print(f"✓ 使用{'本地' if use_local_model else '在线'}嵌入模式")

    def _initialize_embeddings(self, model_path: Optional[str] = None):
        """初始化嵌入模型

        Args:
            model_path: 本地模型路径
        """
        if self.use_local_model:
            try:
                # 尝试使用本地模型
                from langchain_community.embeddings import HuggingFaceEmbeddings

                if model_path:
                    # 使用指定的本地模型路径
                    print(f"正在加载本地模型: {model_path}")
                    self.embeddings = HuggingFaceEmbeddings(
                        model_name=model_path,
                        model_kwargs={'device': 'cpu', 'local_files_only': True}
                    )
                else:
                    # 尝试从缓存加载
                    print("正在从缓存加载模型...")
                    self.embeddings = HuggingFaceEmbeddings(
                        model_name="sentence-transformers/all-MiniLM-L6-v2",
                        model_kwargs={
                            'device': 'cpu',
                            'local_files_only': True  # 只使用本地文件
                        }
                    )

                print("✓ 本地嵌入模型加载成功")

            except Exception as e:
                print(f"⚠ 本地模型加载失败: {e}")
                print("使用简单嵌入方法...")
                self.embeddings = None
                self._use_simple_embeddings = True
        else:
            print("使用简单嵌入方法（不依赖外部模型）")
            self.embeddings = None
            self._use_simple_embeddings = True

    def _create_simple_embeddings(self, texts: List[str]) -> List[List[float]]:
        """创建简单的嵌入向量（用于测试）

        这是一个简单的TF-IDF风格的嵌入，仅用于测试目的。
        实际使用时建议下载模型。

        Args:
            texts: 文本列表

        Returns:
            嵌入向量列表
        """
        import numpy as np
        from collections import Counter
        import re

        # 简单的分词
        def tokenize(text):
            # 中文分词（简单按字符）
            words = re.findall(r'[一-鿿]+|[a-zA-Z]+|\d+', text.lower())
            return words

        # 构建词汇表
        vocab = set()
        for text in texts:
            words = tokenize(text)
            vocab.update(words)

        vocab_list = sorted(list(vocab))
        vocab_dict = {word: i for i, word in enumerate(vocab_list)}

        # 创建TF向量
        embeddings = []
        for text in texts:
            words = tokenize(text)
            word_counts = Counter(words)

            # 创建向量（维度固定为较小值）
            vector_size = min(len(vocab_list), 384)
            vector = [0.0] * vector_size

            for word, count in word_counts.items():
                if word in vocab_dict:
                    idx = vocab_dict[word] % vector_size
                    vector[idx] = count / len(words) if words else 0

            # 归一化
            norm = sum(x * x for x in vector) ** 0.5
            if norm > 0:
                vector = [x / norm for x in vector]

            embeddings.append(vector)

        return embeddings

    def process_and_store_file(
        self,
        file_path: str,
        split_strategy: str = "auto",
        additional_metadata: Optional[dict] = None
    ) -> List[str]:
        """处理文件并存储到数据库

        Args:
            file_path: 文件路径
            split_strategy: 分块策略
            additional_metadata: 额外的元数据

        Returns:
            存储的文档ID列表
        """
        try:
            print(f"\n处理文件: {file_path}")

            # 1. 处理文档
            print("  步骤1: 文本分块...")
            documents = self.text_processor.process_file(
                file_path,
                split_strategy=split_strategy
            )
            print(f"  ✓ 生成 {len(documents)} 个文档块")

            # 2. 添加额外元数据
            if additional_metadata:
                for doc in documents:
                    doc.metadata.update(additional_metadata)

            # 3. 创建嵌入向量
            print("  步骤2: 创建嵌入向量...")
            texts = [doc.page_content for doc in documents]

            if self.embeddings:
                # 使用模型嵌入
                embeddings = self.embeddings.embed_documents(texts)
            elif hasattr(self, '_use_simple_embeddings') and self._use_simple_embeddings:
                # 使用简单嵌入
                embeddings = self._create_simple_embeddings(texts)
                print(f"  ⚠ 使用简单嵌入方法（精度较低，建议下载模型）")
            else:
                raise ValueError("无法创建嵌入向量")

            print(f"  ✓ 创建了 {len(embeddings)} 个嵌入向量")

            # 4. 存储到数据库
            print("  步骤3: 存储到数据库...")
            doc_ids = self.chroma_manager.add_documents(
                documents=texts,
                embeddings=embeddings,
                metadatas=[doc.metadata for doc in documents]
            )
            print(f"  ✓ 成功存储 {len(doc_ids)} 个文档")

            return doc_ids

        except Exception as e:
            print(f"  ❌ 处理失败: {e}")
            import traceback
            traceback.print_exc()
            raise

    def search(
        self,
        query: str,
        k: int = 5
    ) -> List[Document]:
        """搜索相似文档

        Args:
            query: 查询文本
            k: 返回结果数量

        Returns:
            相似文档列表
        """
        # 创建查询嵌入
        if self.embeddings:
            query_embedding = self.embeddings.embed_query(query)
        elif hasattr(self, '_use_simple_embeddings') and self._use_simple_embeddings:
            query_embeddings = self._create_simple_embeddings([query])
            query_embedding = query_embeddings[0]
        else:
            raise ValueError("无法创建查询嵌入")

        # 查询数据库
        results = self.chroma_manager.query(
            query_embedding=query_embedding,
            n_results=k
        )

        # 转换为Document对象
        documents = []
        for i in range(len(results["ids"])):
            doc = Document(
                page_content=results["documents"][i],
                metadata=results["metadatas"][i] if results["metadatas"] else {}
            )
            documents.append(doc)

        return documents

    def get_database_info(self) -> dict:
        """获取数据库信息"""
        return self.chroma_manager.get_collection_info()

    def close(self):
        """关闭数据库连接"""
        self.chroma_manager.close()


def demo_offline_storage():
    """演示离线存储"""
    print("=" * 60)
    print("离线模式 - 法律文档存储演示")
    print("=" * 60)

    # 创建离线存储管理器
    storage = OfflineLegalRAGStorage(
        collection_name="legal_offline",
        persist_directory="./rag_law/chroma_offline",
        use_local_model=True  # 使用本地模式
    )

    try:
        # 检查text目录
        text_dir = Path("../text")
        if not text_dir.exists():
            print(f"\n❌ text目录不存在")
            print("请创建text目录并放入Word文档")
            return

        # 查找文档
        files = list(text_dir.glob("*.docx")) + list(text_dir.glob("*.txt"))

        if not files:
            print("\n❌ 没有找到文档文件")
            return

        print(f"\n找到 {len(files)} 个文档文件")

        # 处理第一个文件
        file_path = files[0]
        doc_ids = storage.process_and_store_file(
            str(file_path),
            split_strategy="articles"
        )

        print(f"\n✓ 成功存储 {len(doc_ids)} 个文档")

        # 测试搜索
        print("\n测试搜索功能:")
        query = "保护民事权益"
        results = storage.search(query, k=3)

        print(f"查询: '{query}'")
        print(f"找到 {len(results)} 个相关文档:\n")

        for i, doc in enumerate(results):
            print(f"{i+1}. 内容: {doc.page_content[:100]}...")
            print(f"   来源: {doc.metadata.get('file_name', '未知')}")
            print()

        # 显示数据库信息
        db_info = storage.get_database_info()
        print(f"数据库信息:")
        print(f"  集合: {db_info['name']}")
        print(f"  文档数: {db_info['count']}")

    finally:
        storage.close()


def show_network_solutions():
    """显示网络问题的解决方案"""
    print("\n" + "=" * 60)
    print("网络连接问题解决方案")
    print("=" * 60)

    print("""
如果您遇到网络连接问题，可以尝试以下解决方案：

方案1: 使用国内镜像（推荐）
------------------------
export HF_ENDPOINT=https://hf-mirror.com
# 或在Python代码中：
import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

方案2: 手动下载模型
------------------
1. 访问镜像网站: https://hf-mirror.com/sentence-transformers/all-MiniLM-L6-v2
2. 下载所有文件到本地目录
3. 在代码中使用本地路径:
   embeddings = HuggingFaceEmbeddings(
       model_name="/path/to/local/model",
       model_kwargs={'local_files_only': True}
   )

方案3: 使用代理
--------------
export HTTP_PROXY=http://your-proxy:port
export HTTPS_PROXY=http://your-proxy:port

方案4: 使用更简单的模型
----------------------
pip install -U sentence-transformers
# 让模型自动下载到缓存

方案5: 使用离线模式（当前脚本）
------------------------------
运行此脚本，它会自动使用简单的嵌入方法
（注意：精度较低，仅用于测试）
""")


def main():
    """主函数"""
    print("法律RAG系统 - 离线模式解决方案")
    print("=" * 60)

    print("\n选择模式:")
    print("1. 运行离线存储演示")
    print("2. 显示网络问题解决方案")
    print("3. 退出")

    choice = input("\n请输入选择 (1-3, 默认1): ").strip() or "1"

    if choice == "1":
        demo_offline_storage()
    elif choice == "2":
        show_network_solutions()
    else:
        print("退出")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n用户中断")
    except Exception as e:
        print(f"\n❌ 程序错误: {e}")
        import traceback
        traceback.print_exc()