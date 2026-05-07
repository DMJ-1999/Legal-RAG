"""
法律RAG系统主入口
"""

import os
import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 设置HuggingFace镜像
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

from config import DEFAULT_CONFIG
from src.rag import LegalRAGPipeline


def check_environment():
    """检查环境配置"""
    print("=" * 60)
    print("环境检查")
    print("=" * 60)

    issues = []

    # 1. 检查数据库
    chroma_path = Path(DEFAULT_CONFIG.chroma.persist_directory)
    if not chroma_path.exists():
        issues.append("❌ ChromaDB数据库不存在，请先运行 python ingest.py 导入数据")
    else:
        print(f"✓ 数据库路径: {chroma_path}")

        # 检查文档数量
        try:
            from src.retrieval import VectorStore
            vector_store = VectorStore(DEFAULT_CONFIG.chroma)
            stats = vector_store.get_collection_stats()
            print(f"✓ 集合: {stats['name']}")
            print(f"✓ 文档数: {stats['count']}")

            if stats['count'] == 0:
                issues.append("❌ 数据库为空，请先运行 python ingest.py 导入数据")

        except Exception as e:
            issues.append(f"❌ 数据库连接失败: {e}")

    # 2. 检查依赖
    try:
        import requests
        print("✓ requests")
    except ImportError:
        issues.append("❌ 缺少 requests 库")

    try:
        import langchain_community
        print("✓ langchain-community")
    except ImportError:
        issues.append("❌ 缺少 langchain-community 库")

    try:
        import chromadb
        print("✓ chromadb")
    except ImportError:
        issues.append("❌ 缺少 chromadb 库")

    return issues


def show_usage():
    """显示使用说明"""
    print("""
使用说明:

1. 首次使用，请先导入数据:
   python ingest.py

2. 启动RAG系统:
   python main.py

3. 交互式问答:
   - 输入法律问题
   - 输入 'quit' 或 'exit' 退出
   - 输入 'stats' 查看数据库统计

更多信息请查看 README.md
""")


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("法律RAG系统 v2.0")
    print("=" * 60)

    # 检查环境
    issues = check_environment()

    if issues:
        print("\n" + "=" * 60)
        print("发现问题:")
        print("=" * 60)
        for issue in issues:
            print(f"  {issue}")

        print("\n请先解决上述问题")
        show_usage()
        return

    # 启动RAG系统
    try:
        rag = LegalRAGPipeline(DEFAULT_CONFIG)
        rag.interactive_chat()

    except KeyboardInterrupt:
        print("\n\n用户中断，退出系统")
    except Exception as e:
        print(f"\n❌ 系统启动失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
