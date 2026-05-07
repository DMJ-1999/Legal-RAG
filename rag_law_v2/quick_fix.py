"""
快速检查和修复脚本

检查数据库状态，如果数据不正确则重新导入
"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from config import DEFAULT_CONFIG
from src.retrieval.vector_store import VectorStore


def check_and_fix():
    """检查并修复数据库"""
    print("=" * 60)
    print("数据库状态检查")
    print("=" * 60)

    # 检查数据库状态
    store = VectorStore(DEFAULT_CONFIG.chroma)
    stats = store.get_collection_stats()

    print(f"\n当前数据库状态:")
    print(f"  集合名称: {stats['name']}")
    print(f"  文档数量: {stats['count']}")

    # 预期文档数量
    expected_count = 1000  # 至少应该有1000+个文档块

    if stats['count'] < expected_count:
        print(f"\n⚠️  数据库文档数量不足（预期 >{expected_count}，实际 {stats['count']}）")
        print("可能原因：")
        print("  1. 数据未完整导入")
        print("  2. 使用了旧版本的嵌入模型（维度不匹配）")
        print("  3. 数据导入过程中断")

        print("\n建议解决方案：")
        print("  运行: python ingest.py --clear")
        print("  这会清空数据库并重新导入所有数据")

        response = input("\n是否现在运行数据导入? (y/n): ").strip().lower()
        if response == 'y':
            print("\n开始导入数据...")
            import subprocess
            subprocess.run([sys.executable, "ingest.py", "--clear"])
        else:
            print("\n请手动运行: python ingest.py --clear")
    else:
        print(f"\n✅ 数据库状态正常（{stats['count']} 个文档）")
        print("\n可以开始使用RAG系统:")
        print("  python main.py")


if __name__ == "__main__":
    try:
        check_and_fix()
    except Exception as e:
        print(f"\n❌ 检查失败: {e}")
        import traceback
        traceback.print_exc()
