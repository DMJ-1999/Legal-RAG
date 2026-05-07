"""
向量数据库重置脚本

用于清空旧数据并重新创建向量数据库
"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from config import DEFAULT_CONFIG
from src.retrieval.vector_store import VectorStore


def reset_vector_database():
    """重置向量数据库"""
    print("=" * 60)
    print("向量数据库重置工具")
    print("=" * 60)

    print(f"\n将要清空的数据库:")
    print(f"  路径: {DEFAULT_CONFIG.chroma.persist_directory}")
    print(f"  集合: {DEFAULT_CONFIG.chroma.collection_name}")

    # 创建向量存储实例
    vector_store = VectorStore(DEFAULT_CONFIG.chroma)

    # 显示当前数据量
    stats = vector_store.get_collection_stats()
    print(f"\n当前数据库状态:")
    print(f"  文档数量: {stats['count']}")

    if stats['count'] > 0:
        print("\n⚠️  即将清空所有数据!")
        response = input("确认要清空数据库吗? (yes/no): ").strip().lower()

        if response == 'yes':
            print("\n正在清空数据库...")
            vector_store.clear_collection()
            print("✅ 数据库已清空")

            print("\n下一步:")
            print("  运行: python ingest.py")
            print("  导入数据到新的向量数据库")
        else:
            print("\n已取消操作")
    else:
        print("\n数据库已经是空的，无需清空")
        print("\n下一步:")
        print("  运行: python ingest.py")
        print("  导入数据到向量数据库")


if __name__ == "__main__":
    try:
        reset_vector_database()
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
