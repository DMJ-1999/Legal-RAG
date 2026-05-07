"""
Chroma数据库连接管理模块

这个模块提供了与Chroma向量数据库的连接和管理功能，
专门为法律RAG系统设计。
"""

import os
import logging
from typing import List, Dict, Any, Optional, Union
from pathlib import Path

import chromadb
from chromadb.config import Settings
from chromadb.api.types import Embeddings, Documents, IDs
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings as LangchainEmbeddings

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ChromaDBManager:
    """Chroma数据库管理器

    提供与Chroma向量数据库的连接、集合管理和基本操作功能。
    专为法律文档的向量存储和检索优化。
    """

    def __init__(
        self,
        persist_directory: str = None,
        collection_name: str = "legal_documents",
        host: str = None,
        port: int = None,
        use_http: bool = False
    ):
        """初始化Chroma数据库连接

        Args:
            persist_directory: 本地持久化目录路径
            collection_name: 集合名称
            host: Chroma服务器主机地址（用于HTTP模式）
            port: Chroma服务器端口（用于HTTP模式）
            use_http: 是否使用HTTP模式连接远程Chroma服务器
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory or "./rag_law/chroma"
        self.host = host
        self.port = port
        self.use_http = use_http

        # 确保持久化目录存在
        Path(self.persist_directory).mkdir(parents=True, exist_ok=True)

        # 初始化客户端
        self.client = self._initialize_client()

        # 获取或创建集合
        self.collection = self._get_or_create_collection()

        logger.info(f"ChromaDB连接初始化完成，集合: {collection_name}")

    def _initialize_client(self) -> chromadb.Client:
        """初始化Chroma客户端

        Returns:
            chromadb.Client: 初始化后的Chroma客户端
        """
        try:
            if self.use_http and self.host and self.port:
                # HTTP模式 - 连接远程Chroma服务器
                client = chromadb.HttpClient(
                    host=self.host,
                    port=self.port,
                    settings=Settings(
                        anonymized_telemetry=False,
                        allow_reset=True
                    )
                )
                logger.info(f"连接到远程Chroma服务器: {self.host}:{self.port}")
            else:
                # 本地模式 - 持久化到文件系统
                client = chromadb.PersistentClient(
                    path=self.persist_directory,
                    settings=Settings(
                        anonymized_telemetry=False,
                        allow_reset=True
                    )
                )
                logger.info(f"使用本地持久化Chroma，路径: {self.persist_directory}")

            return client

        except Exception as e:
            logger.error(f"Chroma客户端初始化失败: {str(e)}")
            raise

    def _get_or_create_collection(self) -> chromadb.Collection:
        """获取或创建集合

        Returns:
            chromadb.Collection: Chroma集合对象
        """
        try:
            # 检查集合是否已存在
            existing_collections = [col.name for col in self.client.list_collections()]

            if self.collection_name in existing_collections:
                collection = self.client.get_collection(self.collection_name)
                logger.info(f"使用现有集合: {self.collection_name}")
            else:
                collection = self.client.create_collection(
                    name=self.collection_name,
                    metadata={
                        "description": "法律文档向量数据库",
                        "created_by": "legal_rag_system",
                        "hnsw:space": "cosine"  # 使用余弦相似度
                    }
                )
                logger.info(f"创建新集合: {self.collection_name}")

            return collection

        except Exception as e:
            logger.error(f"集合获取/创建失败: {str(e)}")
            raise

    def add_documents(
        self,
        documents: List[str],
        embeddings: Embeddings,
        metadatas: List[Dict[str, Any]] = None,
        ids: List[str] = None
    ) -> List[str]:
        """添加文档到集合

        Args:
            documents: 文档文本列表
            embeddings: 对应的嵌入向量列表
            metadatas: 元数据列表
            ids: ID列表（如果为None则自动生成）

        Returns:
            添加的文档ID列表
        """
        try:
            if ids is None:
                ids = [f"doc_{i}_{hash(doc)}" for i, doc in enumerate(documents)]

            if metadatas is None:
                metadatas = [{"source": "unknown", "type": "legal_document"} for _ in documents]

            self.collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )

            logger.info(f"成功添加 {len(documents)} 个文档到集合")
            return ids

        except Exception as e:
            logger.error(f"添加文档失败: {str(e)}")
            raise

    def query(
        self,
        query_embedding: List[float],
        n_results: int = 5,
        where: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """查询相似文档

        Args:
            query_embedding: 查询嵌入向量
            n_results: 返回结果数量
            where: 过滤条件

        Returns:
            查询结果字典
        """
        try:
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where
            )

            return {
                "ids": results["ids"][0] if results["ids"] else [],
                "documents": results["documents"][0] if results["documents"] else [],
                "metadatas": results["metadatas"][0] if results["metadatas"] else [],
                "distances": results["distances"][0] if results["distances"] else []
            }

        except Exception as e:
            logger.error(f"查询失败: {str(e)}")
            raise

    def delete_documents(self, ids: List[str]) -> None:
        """删除指定ID的文档

        Args:
            ids: 要删除的文档ID列表
        """
        try:
            self.collection.delete(ids=ids)
            logger.info(f"成功删除 {len(ids)} 个文档")
        except Exception as e:
            logger.error(f"删除文档失败: {str(e)}")
            raise

    def get_collection_info(self) -> Dict[str, Any]:
        """获取集合信息

        Returns:
            集合信息字典
        """
        try:
            count = self.collection.count()
            metadata = self.collection.metadata

            return {
                "name": self.collection_name,
                "count": count,
                "metadata": metadata,
                "persist_directory": self.persist_directory
            }
        except Exception as e:
            logger.error(f"获取集合信息失败: {str(e)}")
            raise

    def reset_collection(self) -> None:
        """重置集合（删除所有文档）"""
        try:
            self.client.delete_collection(self.collection_name)
            self.collection = self._get_or_create_collection()
            logger.info(f"集合 {self.collection_name} 已重置")
        except Exception as e:
            logger.error(f"重置集合失败: {str(e)}")
            raise

    def close(self) -> None:
        """关闭连接"""
        try:
            # Chroma客户端会自动管理连接，这里主要是清理资源
            logger.info("Chroma连接已关闭")
        except Exception as e:
            logger.error(f"关闭连接时出错: {str(e)}")


class LangChainChromaWrapper:
    """LangChain Chroma包装器

    提供与LangChain兼容的Chroma接口，方便集成到RAG流程中。
    """

    def __init__(
        self,
        chroma_manager: ChromaDBManager,
        embedding_function: LangchainEmbeddings
    ):
        """初始化LangChain Chroma包装器

        Args:
            chroma_manager: ChromaDBManager实例
            embedding_function: LangChain嵌入函数
        """
        self.chroma_manager = chroma_manager
        self.embedding_function = embedding_function

        # 创建LangChain Chroma实例
        self.vectorstore = Chroma(
            client=chroma_manager.client,
            collection_name=chroma_manager.collection_name,
            embedding_function=embedding_function,
            persist_directory=chroma_manager.persist_directory
        )

    def add_documents(self, documents: List[Document], **kwargs) -> List[str]:
        """添加LangChain文档

        Args:
            documents: LangChain Document对象列表

        Returns:
            添加的文档ID列表
        """
        return self.vectorstore.add_documents(documents, **kwargs)

    def similarity_search(
        self,
        query: str,
        k: int = 4,
        filter: Dict[str, Any] = None
    ) -> List[Document]:
        """相似性搜索

        Args:
            query: 查询文本
            k: 返回结果数量
            filter: 过滤条件

        Returns:
            相似文档列表
        """
        return self.vectorstore.similarity_search(query, k=k, filter=filter)

    def as_retriever(self, **kwargs) -> Any:
        """作为LangChain检索器

        Returns:
            LangChain检索器对象
        """
        return self.vectorstore.as_retriever(**kwargs)


# 使用示例和测试代码
if __name__ == "__main__":
    # 示例用法
    def demo_chroma_connection():
        """演示Chroma连接的基本用法"""

        # 1. 创建本地Chroma管理器
        chroma_manager = ChromaDBManager(
            persist_directory="./rag_law/chroma",
            collection_name="legal_test"
        )

        # 2. 获取集合信息
        info = chroma_manager.get_collection_info()
        print(f"集合信息: {info}")

        # 3. 添加示例文档（需要真实的嵌入向量）
        sample_docs = [
            "《中华人民共和国民法典》第一条：为了保护民事主体的合法权益...",
            "《中华人民共和国刑法》第一条：为了惩罚犯罪，保护人民...",
            "《中华人民共和国合同法》第一条：为了保护合同当事人的合法权益..."
        ]

        # 注意：这里需要真实的嵌入向量，示例中使用占位符
        sample_embeddings = [
            [0.1] * 384,  # 384维嵌入向量
            [0.2] * 384,
            [0.3] * 384
        ]

        sample_metadatas = [
            {"law": "民法典", "article": 1, "type": "civil"},
            {"law": "刑法", "article": 1, "type": "criminal"},
            {"law": "合同法", "article": 1, "type": "contract"}
        ]

        try:
            doc_ids = chroma_manager.add_documents(
                documents=sample_docs,
                embeddings=sample_embeddings,
                metadatas=sample_metadatas
            )
            print(f"添加文档成功，IDs: {doc_ids}")

            # 4. 查询示例
            query_embedding = [0.15] * 384
            results = chroma_manager.query(
                query_embedding=query_embedding,
                n_results=2
            )
            print(f"查询结果: {results}")

        except Exception as e:
            print(f"操作失败: {e}")

        finally:
            chroma_manager.close()

    # 运行演示
    demo_chroma_connection()
