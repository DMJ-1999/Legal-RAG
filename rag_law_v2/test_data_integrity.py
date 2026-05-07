"""
测试数据导入

验证数据是否正确导入到向量数据库
"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from config import DEFAULT_CONFIG
from src.retrieval.vector_store import VectorStore


def test_data_import():
    """测试数据导入"""
    print("=" * 60)
    print("数据导入测试")
    print("=" * 60)

    # 1. 检查数据库状态
    store = VectorStore(DEFAULT_CONFIG.chroma)
    stats = store.get_collection_stats()

    print(f"\n数据库状态:")
    print(f"  集合名称: {stats['name']}")
    print(f"  文档数量: {stats['count']}")

    # 预期文档数量
    expected_min = 1000

    if stats['count'] < expected_min:
        print(f"\n❌ 数据不足: 预期 >{expected_min}，实际 {stats['count']}")
        print("\n问题诊断:")
        print("  1. 可能数据未完整导入（ID重复导致覆盖）")
        print("  2. 需要重新运行: python ingest.py --clear")
        return False

    print(f"\n✅ 数据充足: {stats['count']} 个文档")

    # 2. 检查文档ID是否重复
    print(f"\n检查文档ID唯一性...")
    results = store.collection.get(limit=stats['count'])
    ids = results['ids']

    unique_ids = set(ids)
    if len(unique_ids) != len(ids):
        print(f"  ❌ 发现重复ID: {len(ids) - len(unique_ids)} 个")
        print("  需要重新导入数据")
        return False

    print(f"  ✅ 所有ID唯一: {len(unique_ids)} 个")

    # 3. 检查文档来源分布
    print(f"\n文档来源分布:")
    source_count = {}
    for metadata in results['metadatas']:
        source = metadata.get('file_name', '未知')
        source_count[source] = source_count.get(source, 0) + 1

    for source, count in sorted(source_count.items(), key=lambda x: x[1], reverse=True):
        print(f"  {source}: {count} 个")

    # 4. 测试检索
    print(f"\n测试检索功能...")
    from src.ingestion.embedder import EmbeddingModel

    embedder = EmbeddingModel(DEFAULT_CONFIG.embedding)
    query_embedding = embedder.embed_query("邯郸市居住证条例")

    results = store.collection.query(
        query_embeddings=[query_embedding],
        n_results=3
    )

    if results['ids'] and results['ids'][0]:
        print(f"  ✅ 检索成功，找到 {len(results['ids'][0])} 个结果:")
        for i, (doc, metadata, distance) in enumerate(zip(
            results['documents'][0],
            results['metadatas'][0],
            results['distances'][0]
        ), 1):
            similarity = 1 - distance
            source = metadata.get('file_name', '未知')
            print(f"    {i}. {source} (相似度: {similarity:.2%})")
            print(f"       {doc[:60]}...")
    else:
        print("  ❌ 检索失败")
        return False

    print("\n" + "=" * 60)
    print("✅ 所有测试通过！数据导入正确")
    print("=" * 60)
    return True


if __name__ == "__main__":
    try:
        success = test_data_import()
        if not success:
            print("\n" + "=" * 60)
            print("修复步骤:")
            print("=" * 60)
            print("1. 运行: python ingest.py --clear")
            print("2. 运行: python test_data_integrity.py 验证")
            print("3. 运行: python main.py 启动系统")
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
