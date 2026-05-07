"""
数据库诊断脚本

检查数据库中的实际内容
"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from config import DEFAULT_CONFIG
from src.retrieval.vector_store import VectorStore
from src.ingestion.embedder import EmbeddingModel


def diagnose_database():
    """诊断数据库"""
    print("=" * 60)
    print("数据库诊断")
    print("=" * 60)

    # 1. 检查数据库状态
    print("\n[1] 数据库状态:")
    store = VectorStore(DEFAULT_CONFIG.chroma)
    stats = store.get_collection_stats()
    print(f"  集合名称: {stats['name']}")
    print(f"  文档数量: {stats['count']}")

    # 2. 查看文档示例
    if stats['count'] > 0:
        print("\n[2] 文档示例:")
        results = store.collection.get(limit=5)
        for i, (doc_id, doc, metadata) in enumerate(zip(
            results['ids'],
            results['documents'],
            results['metadatas']
        ), 1):
            print(f"\n  文档 {i}:")
            print(f"    ID: {doc_id}")
            print(f"    内容: {doc[:100]}...")
            print(f"    元数据: {metadata}")

        # 3. 检查是否有嵌入向量
        print("\n[3] 检查嵌入向量:")
        has_embeddings = results.get('embeddings') is not None
        print(f"  是否有嵌入向量: {has_embeddings}")

        if has_embeddings and results['embeddings']:
            print(f"  向量维度: {len(results['embeddings'][0])}")
    else:
        print("\n❌ 数据库为空，需要先导入数据")
        print("  运行: python ingest.py --clear")
        return

    # 4. 测试检索
    print("\n[4] 测试检索功能:")

    # 初始化嵌入模型
    embedder = EmbeddingModel(DEFAULT_CONFIG.embedding)

    # 测试查询
    test_queries = [
        "邯郸市居住证条例",
        "刑法第一条",
        "民事诉讼法"
    ]

    for query in test_queries:
        print(f"\n  查询: {query}")

        # 生成查询向量
        query_embedding = embedder.embed_query(query)

        # 执行检索
        results = store.collection.query(
            query_embeddings=[query_embedding],
            n_results=3
        )

        if results['ids'] and results['ids'][0]:
            print(f"  找到 {len(results['ids'][0])} 个结果:")
            for i, (doc_id, doc, distance) in enumerate(zip(
                results['ids'][0],
                results['documents'][0],
                results['distances'][0]
            ), 1):
                similarity = 1 - distance
                print(f"    {i}. 相似度: {similarity:.2%}")
                print(f"       内容: {doc[:60]}...")
        else:
            print("  ❌ 未找到结果")

    # 5. 检查相似度阈值
    print("\n[5] 当前检索配置:")
    print(f"  top_k: {DEFAULT_CONFIG.retrieval.top_k}")
    print(f"  min_similarity: {DEFAULT_CONFIG.retrieval.min_similarity}")
    print(f"  use_keyword_search: {DEFAULT_CONFIG.retrieval.use_keyword_search}")

    print("\n" + "=" * 60)
    print("诊断完成")
    print("=" * 60)


if __name__ == "__main__":
    try:
        diagnose_database()
    except Exception as e:
        print(f"\n❌ 诊断失败: {e}")
        import traceback
        traceback.print_exc()
