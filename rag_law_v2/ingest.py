"""
数据摄入脚本

将法律文档导入到向量数据库
"""

import os
import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 设置HuggingFace镜像
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

from config import DEFAULT_CONFIG, RAW_DATA_DIR
from src.ingestion.loader import DocumentLoader
from src.ingestion.splitter import LegalTextSplitter
from src.ingestion.embedder import EmbeddingModel
from src.retrieval.vector_store import VectorStore


def ingest_documents(
    data_dir: Path = None,
    clear_existing: bool = False,
    batch_size: int = 50
):
    """
    导入文档到向量数据库

    Args:
        data_dir: 数据目录
        clear_existing: 是否清空现有数据
        batch_size: 批处理大小
    """
    data_dir = data_dir or RAW_DATA_DIR

    print("=" * 60)
    print("法律文档数据摄入")
    print("=" * 60)

    # 1. 加载文档
    print("\n[步骤1] 加载文档...")
    loader = DocumentLoader(data_dir)
    documents = loader.load_documents()

    if not documents:
        print("\n❌ 未找到文档，请将文档放入 data/raw/ 目录")
        return

    # 2. 文本分块
    print("\n[步骤2] 文本分块...")
    splitter = LegalTextSplitter(DEFAULT_CONFIG.text_splitter)
    chunks = splitter.split_documents(documents)

    if not chunks:
        print("\n❌ 分块失败")
        return

    # 3. 初始化嵌入模型
    print("\n[步骤3] 初始化嵌入模型...")
    embedder = EmbeddingModel(DEFAULT_CONFIG.embedding)

    # 获取嵌入维度
    embedding_dim = embedder.get_embedding_dimension()
    print(f"  嵌入维度: {embedding_dim}")

    # 4. 初始化向量存储
    print("\n[步骤4] 初始化向量存储...")
    vector_store = VectorStore(DEFAULT_CONFIG.chroma)

    # 检查集合维度是否匹配
    stats = vector_store.get_collection_stats()
    if stats['count'] > 0:
        # 检查维度是否匹配
        try:
            # 尝试添加一个测试向量
            test_embedding = embedder.embed_query("测试")
            print(f"  当前集合文档数: {stats['count']}")
            print(f"  嵌入维度: {len(test_embedding)}")

            # 如果集合已有数据且没有明确清空，提示用户
            if not clear_existing:
                print("\n⚠️  检测到集合中已有数据")
                print("  如果之前使用了不同的嵌入模型，需要清空数据重新导入")
                response = input("  是否清空现有数据重新导入? (y/n): ").strip().lower()
                if response == 'y':
                    clear_existing = True
        except Exception as e:
            if "dimension" in str(e).lower() or "expecting embedding" in str(e).lower():
                print(f"\n❌ 维度不匹配错误: {e}")
                print("  需要清空旧数据重新导入")
                clear_existing = True

    # 是否清空现有数据
    if clear_existing:
        print("\n清空现有数据...")
        vector_store.clear_collection()

    # 5. 批量生成嵌入向量
    print(f"\n[步骤5] 批量生成嵌入向量...")
    total_chunks = len(chunks)
    all_embeddings = []

    for i in range(0, total_chunks, batch_size):
        batch_chunks = chunks[i:i + batch_size]

        # 生成嵌入向量
        texts = [chunk.content for chunk in batch_chunks]
        batch_embeddings = embedder.embed_texts(texts)
        all_embeddings.extend(batch_embeddings)

        # 显示进度
        progress = min(i + batch_size, total_chunks)
        if progress % 100 == 0 or progress == total_chunks:
            print(f"  已生成嵌入: {progress}/{total_chunks} ({progress/total_chunks*100:.1f}%)")

    print(f"✓ 成功生成 {len(all_embeddings)} 个嵌入向量")

    # 6. 存储到向量数据库
    print(f"\n[步骤6] 存储到向量数据库...")
    vector_store.add_chunks(chunks, all_embeddings, batch_size=batch_size)

    # 7. 完成
    print("\n" + "=" * 60)
    print("✅ 数据摄入完成")
    print("=" * 60)

    # 显示统计信息
    stats = vector_store.get_collection_stats()
    print(f"\n向量数据库统计:")
    print(f"  集合名称: {stats['name']}")
    print(f"  文档总数: {stats['count']}")

    return stats


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="法律文档数据摄入")
    parser.add_argument(
        "--data-dir",
        type=str,
        default=None,
        help="数据目录路径（默认: data/raw/）"
    )
    parser.add_argument(
        "--clear",
        action="store_true",
        help="清空现有数据"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=50,
        help="批处理大小（默认: 50）"
    )

    args = parser.parse_args()

    data_dir = Path(args.data_dir) if args.data_dir else None

    ingest_documents(
        data_dir=data_dir,
        clear_existing=args.clear,
        batch_size=args.batch_size
    )


if __name__ == "__main__":
    main()
