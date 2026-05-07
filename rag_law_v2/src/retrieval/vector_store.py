"""
向量存储模块

使用ChromaDB存储和检索向量
"""

from typing import List, Dict, Any, Optional
from pathlib import Path

# 添加项目路径
import sys
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from config import ChromaConfig
from ..ingestion.splitter import TextChunk


class VectorStore:
    """向量存储"""

    def __init__(self, config: Optional[ChromaConfig] = None):
        """
        初始化向量存储

        Args:
            config: ChromaDB配置
        """
        self.config = config or ChromaConfig()
        self.client = None
        self.collection = None

        self._init_chroma()

    def _init_chroma(self):
        """初始化ChromaDB"""
        import chromadb
        from chromadb.config import Settings

        # 创建持久化目录
        Path(self.config.persist_directory).mkdir(parents=True, exist_ok=True)

        # 创建客户端
        self.client = chromadb.PersistentClient(
            path=self.config.persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )

        # 获取或创建集合
        collections = self.client.list_collections()
        collection_names = [col.name for col in collections]

        if self.config.collection_name in collection_names:
            self.collection = self.client.get_collection(self.config.collection_name)
            print(f"✓ 连接到现有集合: {self.config.collection_name}")
            print(f"  文档数量: {self.collection.count()}")
        else:
            self.collection = self.client.create_collection(
                name=self.config.collection_name,
                metadata={"description": "法律文档向量数据库", "hnsw:space": self.config.distance_metric}
            )
            print(f"✓ 创建新集合: {self.config.collection_name}")

    def add_chunks(
        self,
        chunks: List[TextChunk],
        embeddings: List[List[float]],
        batch_size: int = 100
    ):
        """
        添加文本块到向量存储

        Args:
            chunks: 文本块列表
            embeddings: 嵌入向量列表
            batch_size: 批处理大小
        """
        if len(chunks) != len(embeddings):
            raise ValueError("文本块数量和嵌入向量数量不匹配")

        total_to_add = len(chunks)
        print(f"正在添加 {total_to_add} 个文本块到向量存储...")

        # 获取当前文档数量作为起始ID
        start_id = self.collection.count()
        print(f"  当前已有文档: {start_id} 个")

        # 批量添加
        added_count = 0
        for batch_start in range(0, total_to_add, batch_size):
            batch_end = min(batch_start + batch_size, total_to_add)
            batch_chunks = chunks[batch_start:batch_end]
            batch_embeddings = embeddings[batch_start:batch_end]

            # 准备数据 - 使用全局唯一ID
            ids = [f"doc_{start_id + batch_start + j}" for j in range(len(batch_chunks))]
            documents = [chunk.content for chunk in batch_chunks]
            metadatas = [chunk.metadata for chunk in batch_chunks]

            try:
                # 添加到集合
                self.collection.add(
                    ids=ids,
                    documents=documents,
                    embeddings=batch_embeddings,
                    metadatas=metadatas
                )
                added_count += len(batch_chunks)

            except Exception as e:
                error_msg = str(e)
                if "dimension" in error_msg.lower() or "expecting embedding" in error_msg.lower():
                    print(f"\n❌ 错误: 向量维度不匹配")
                    print(f"  错误信息: {error_msg}")
                    print(f"\n原因: 当前使用的嵌入模型与数据库中的向量维度不一致")
                    print(f"解决方案: 请使用 --clear 参数清空数据库重新导入")
                    print(f"\n命令: python ingest.py --clear")
                    raise Exception("向量维度不匹配，需要清空数据重新导入")
                else:
                    print(f"\n❌ 添加批次失败: {e}")
                    raise

            # 显示进度
            if added_count % 500 == 0 or batch_end == total_to_add:
                current_count = self.collection.count()
                print(f"  已添加 {added_count}/{total_to_add} 个文本块，当前总数: {current_count}")

        # 最终统计
        final_count = self.collection.count()
        print(f"✓ 成功添加 {added_count} 个文本块")
        print(f"  最终总文档数: {final_count}")

        # 验证
        if final_count != start_id + total_to_add:
            print(f"\n⚠️  警告: 文档数量异常")
            print(f"  预期: {start_id + total_to_add}")
            print(f"  实际: {final_count}")

    def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        where_filter: Optional[Dict] = None
    ) -> List[Dict[str, Any]]:
        """
        搜索相似文档

        Args:
            query_embedding: 查询向量
            top_k: 返回结果数量
            where_filter: 元数据过滤条件

        Returns:
            搜索结果列表
        """
        # 构建查询参数
        query_params = {
            "query_embeddings": [query_embedding],
            "n_results": top_k
        }

        if where_filter:
            query_params["where"] = where_filter

        # 执行查询
        results = self.collection.query(**query_params)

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
                # 计算相似度（假设使用余弦距离）
                doc["similarity"] = 1 - doc["distance"]
                documents.append(doc)

        return documents

    def get_collection_stats(self) -> Dict[str, Any]:
        """获取集合统计信息"""
        return {
            "name": self.collection.name,
            "count": self.collection.count(),
            "metadata": self.collection.metadata
        }

    def clear_collection(self):
        """清空集合"""
        # 删除并重建集合
        self.client.delete_collection(self.config.collection_name)
        self.collection = self.client.create_collection(
            name=self.config.collection_name,
            metadata={"description": "法律文档向量数据库", "hnsw:space": self.config.distance_metric}
        )
        print(f"✓ 已清空集合: {self.config.collection_name}")


def main():
    """测试向量存储"""
    from config import DEFAULT_CONFIG
    from src.ingestion import TextChunk

    # 创建向量存储
    store = VectorStore(DEFAULT_CONFIG.chroma)

    # 创建测试数据
    test_chunks = [
        TextChunk(
            content="中华人民共和国刑法第一条规定：为了惩罚犯罪，保护人民，根据宪法，制定本法。",
            metadata={"file_name": "test.txt", "article_number": "一"}
        ),
        TextChunk(
            content="邯郸市居住证条例第一条规定：为了规范居住证管理，保障居住证持有人合法权益。",
            metadata={"file_name": "test.txt", "article_number": "一"}
        )
    ]

    # 简单的嵌入向量（测试用）
    test_embeddings = [
        [0.1] * 384,
        [0.2] * 384
    ]

    # 添加数据
    store.add_chunks(test_chunks, test_embeddings)

    # 获取统计信息
    stats = store.get_collection_stats()
    print(f"\n集合统计信息: {stats}")


if __name__ == "__main__":
    main()
