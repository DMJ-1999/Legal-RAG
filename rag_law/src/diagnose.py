"""
数据库为空问题诊断脚本

这个脚本帮助诊断为什么Chroma数据库显示为空。
"""

import sys
from pathlib import Path
import os

# 添加项目路径
project_path = Path(__file__).parent.parent
sys.path.append(str(project_path))


def diagnose_database_issue():
    """诊断数据库问题"""
    print("=" * 60)
    print("Chroma数据库问题诊断")
    print("=" * 60)

    issues = []
    solutions = []

    # 1. 检查text目录
    print("\n1. 检查text目录...")
    text_dir = Path("../text")
    if not text_dir.exists():
        issues.append("❌ text目录不存在")
        solutions.append("创建text目录并放入Word文档")
    else:
        files = list(text_dir.glob("*.docx")) + list(text_dir.glob("*.txt")) + list(text_dir.glob("*.pdf"))
        if not files:
            issues.append("❌ text目录中没有文档文件")
            solutions.append("将Word文档(.docx)放入text目录")
        else:
            print(f"✓ 找到 {len(files)} 个文档文件")
            for f in files[:5]:
                print(f"  - {f.name}")

    # 2. 检查数据库目录
    print("\n2. 检查数据库目录...")
    chroma_dir = Path("../chroma")
    if not chroma_dir.exists():
        issues.append("❌ chroma数据库目录不存在")
        solutions.append("运行存储脚本来创建数据库")
    else:
        print(f"✓ chroma目录存在")
        # 检查数据库文件
        db_files = list(chroma_dir.glob("*"))
        if not db_files:
            issues.append("❌ chroma目录为空")
            solutions.append("运行存储脚本来填充数据库")
        else:
            print(f"✓ 找到 {len(db_files)} 个数据库文件")

    # 3. 检查ChromaDB集合
    print("\n3. 检查ChromaDB集合...")
    try:
        from src.chroma_client import ChromaDBManager
        from config.chroma_config import ChromaConfig

        # 检查默认集合
        config = ChromaConfig()
        manager = ChromaDBManager(**config.get_connection_params())

        # 列出所有集合
        collections = manager.client.list_collections()
        print(f"\n可用的集合: {len(collections)} 个")
        for col in collections:
            count = col.count()
            print(f"  - {col.name}: {count} 个文档")

        # 检查legal_documents集合
        default_collection = manager.collection
        count = default_collection.count()
        if count == 0:
            issues.append("❌ legal_documents集合为空")
            solutions.append("运行存储脚本来添加文档")
        else:
            print(f"✓ legal_documents集合有 {count} 个文档")

        manager.close()

    except Exception as e:
        issues.append(f"❌ 数据库连接失败: {e}")
        solutions.append("检查ChromaDB是否正确安装")

    # 4. 检查嵌入模型
    print("\n4. 检查嵌入模型...")
    try:
        import os
        os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

        from langchain_community.embeddings import HuggingFaceEmbeddings
        print("✓ 嵌入模型可用")
    except ImportError:
        issues.append("❌ 缺少必要的依赖包")
        solutions.append("运行: pip install sentence-transformers langchain-community")
    except Exception as e:
        issues.append(f"⚠ 嵌入模型可能有问题: {e}")
        solutions.append("使用离线模式: python src/offline_store.py")

    # 5. 检查是否运行过存储脚本
    print("\n5. 检查运行历史...")
    print("请确认是否运行过以下脚本:")
    print("  - python src/quick_store_fixed.py")
    print("  - python src/offline_store.py")
    print("  - python src/store_to_chroma.py")

    # 显示诊断结果
    print("\n" + "=" * 60)
    print("诊断结果")
    print("=" * 60)

    if not issues:
        print("\n✓ 没有发现明显问题")
        print("\n可能的原因:")
        print("  1. 还没有运行存储脚本")
        print("  2. 文档存储到了其他集合")
        print("  3. 网络问题导致存储失败")
    else:
        print("\n发现的问题:")
        for i, issue in enumerate(issues, 1):
            print(f"  {i}. {issue}")

        print("\n解决方案:")
        for i, solution in enumerate(solutions, 1):
            print(f"  {i}. {solution}")

    # 提供具体步骤
    print("\n" + "=" * 60)
    print("推荐操作步骤")
    print("=" * 60)

    print("\n步骤1: 准备文档")
    print("  mkdir -p text")
    print("  # 将您的Word文档放入text目录")

    print("\n步骤2: 运行存储脚本")
    print("  # 方式1: 使用离线模式（推荐，避免网络问题）")
    print("  python src/offline_store.py")
    print("\n  # 方式2: 使用镜像模式")
    print("  python src/quick_store_fixed.py")

    print("\n步骤3: 验证数据")
    print("  python src/quick_view_db.py")

    return len(issues) == 0


def check_specific_collections():
    """检查特定的集合"""
    from src.chroma_client import ChromaDBManager
    from config.chroma_config import ChromaConfig

    print("\n" + "=" * 60)
    print("检查所有集合")
    print("=" * 60)

    config = ChromaConfig()
    manager = ChromaDBManager(**config.get_connection_params())

    collections = manager.client.list_collections()

    if not collections:
        print("\n没有找到任何集合")
        print("请先运行存储脚本创建集合")
    else:
        print(f"\n找到 {len(collections)} 个集合:")
        for col in collections:
            count = col.count()
            print(f"\n集合: {col.name}")
            print(f"  文档数: {count}")
            if count > 0:
                # 显示前几个文档的ID
                results = col.get(limit=3)
                print(f"  示例文档ID:")
                for i, doc_id in enumerate(results['ids'], 1):
                    print(f"    {i}. {doc_id}")

    manager.close()


def test_storage_process():
    """测试存储过程"""
    print("\n" + "=" * 60)
    print("测试存储过程")
    print("=" * 60)

    # 检查text目录
    text_dir = Path("../text")
    files = list(text_dir.glob("*.docx")) + list(text_dir.glob("*.txt"))

    if not files:
        print("\n❌ 没有找到文档文件，无法测试")
        print("请先将Word文档放入text目录")
        return

    print(f"\n✓ 找到 {len(files)} 个文档")
    print(f"测试文件: {files[0].name}")

    # 测试存储
    print("\n是否要测试存储这个文件? (y/n): ", end="")
    choice = input().strip().lower()

    if choice != 'y':
        print("取消测试")
        return

    # 运行离线存储测试
    print("\n运行离线存储...")
    try:
        from src.offline_store import OfflineLegalRAGStorage

        storage = OfflineLegalRAGStorage(
            collection_name="test_storage",
            persist_directory="./rag_law/chroma_test"
        )

        doc_ids = storage.process_and_store_file(
            str(files[0]),
            split_strategy="articles"
        )

        print(f"\n✓ 测试成功! 存储了 {len(doc_ids)} 个文档")

        # 验证
        info = storage.get_database_info()
        print(f"数据库文档数: {info['count']}")

        storage.close()

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("\n选择诊断方式:")
    print("1. 完整诊断")
    print("2. 检查所有集合")
    print("3. 测试存储过程")

    choice = input("\n请选择 (1-3, 默认1): ").strip() or "1"

    if choice == "1":
        diagnose_database_issue()
    elif choice == "2":
        check_specific_collections()
    elif choice == "3":
        test_storage_process()