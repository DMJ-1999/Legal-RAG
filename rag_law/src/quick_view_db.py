"""
快速查看Chroma数据库 - 最简单的方法

运行这个脚本可以立即查看数据库中的所有内容。
"""

import sys
from pathlib import Path

# 添加项目路径
project_path = Path(__file__).parent.parent
sys.path.append(str(project_path))

from src.chroma_client import ChromaDBManager
from config.chroma_config import ChromaConfig


def quick_view_database():
    """快速查看数据库内容"""
    print("=" * 60)
    print("Chroma数据库快速查看")
    print("=" * 60)

    # 使用绝对路径连接数据库
    from pathlib import Path

    # 获取项目根目录的绝对路径
    project_root = Path(__file__).parent.parent
    chroma_path = project_root / "chroma"

    print(f"\n数据库路径: {chroma_path}")

    # 连接数据库（使用绝对路径）
    config = ChromaConfig(
        persist_directory=str(chroma_path)
    )
    chroma_manager = ChromaDBManager(**config.get_connection_params())

    try:
        # 1. 基本信息
        info = chroma_manager.get_collection_info()
        print(f"\n📊 数据库信息:")
        print(f"  集合名称: {info['name']}")
        print(f"  文档总数: {info['count']}")

        if info['count'] == 0:
            print("\n⚠️ 数据库为空，没有存储任何文档")
            print("\n要添加文档，请运行:")
            print("  python src/quick_store_fixed.py")
            return

        # 2. 获取所有文档
        print(f"\n📄 文档列表:")
        print("-" * 60)

        results = chroma_manager.collection.get()

        for i in range(min(len(results['ids']), 10)):  # 最多显示10个
            doc_id = results['ids'][i]
            content = results['documents'][i] if results['documents'] else ""
            metadata = results['metadatas'][i] if results['metadatas'] else {}

            print(f"\n文档 #{i+1}:")
            print(f"  ID: {doc_id}")

            # 显示关键元数据
            if metadata:
                key_info = []
                for key in ['file_name', 'article_number', 'chunk_type']:
                    if key in metadata:
                        key_info.append(f"{key}={metadata[key]}")
                if key_info:
                    print(f"  元数据: {', '.join(key_info)}")

            # 显示内容预览
            preview = content[:100] + "..." if len(content) > 100 else content
            print(f"  内容: {preview}")

        if len(results['ids']) > 10:
            print(f"\n... 还有 {len(results['ids']) - 10} 个文档")

        # 3. 简单统计
        print(f"\n📈 统计信息:")
        print("-" * 60)

        # 文件分布
        if results['metadatas']:
            from collections import Counter
            files = Counter(m.get('file_name', '未知') for m in results['metadatas'])
            print(f"\n按文件分布:")
            for file_name, count in files.most_common():
                print(f"  {file_name}: {count} 个")

            # 类型分布
            types = Counter(m.get('chunk_type', '未知') for m in results['metadatas'])
            print(f"\n按类型分布:")
            for chunk_type, count in types.most_common():
                print(f"  {chunk_type}: {count} 个")

        # 4. 导出选项
        print(f"\n💾 导出选项:")
        print("-" * 60)
        export = input("是否导出到文件? (y/n, 默认n): ").strip().lower()

        if export == 'y':
            import json

            export_data = []
            for i in range(len(results['ids'])):
                export_data.append({
                    "id": results['ids'][i],
                    "content": results['documents'][i] if results['documents'] else "",
                    "metadata": results['metadatas'][i] if results['metadatas'] else {}
                })

            output_file = "database_content.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)

            print(f"✓ 已导出到 {output_file}")

    finally:
        chroma_manager.close()

    print("\n✅ 查看完成!")


def view_specific_collection():
    """查看特定的集合"""
    print("\n选择要查看的集合:")
    print("1. legal_documents (默认)")
    print("2. legal_demo")
    print("3. legal_offline")
    print("4. 自定义")

    choice = input("\n选择 (1-4): ").strip() or "1"

    collection_name = {
        "1": "legal_documents",
        "2": "legal_demo",
        "3": "legal_offline"
    }.get(choice, "legal_documents")

    if choice == "4":
        collection_name = input("输入集合名称: ").strip()

    # 创建查看器
    config = ChromaConfig(collection_name=collection_name)
    chroma_manager = ChromaDBManager(**config.get_connection_params())

    try:
        info = chroma_manager.get_collection_info()
        print(f"\n集合: {info['name']}")
        print(f"文档数: {info['count']}")

        if info['count'] > 0:
            # 显示前5个文档
            results = chroma_manager.collection.get(limit=5)

            print(f"\n前5个文档:")
            for i in range(len(results['ids'])):
                content = results['documents'][i][:80] if results['documents'] else ""
                print(f"  {i+1}. {content}...")

    finally:
        chroma_manager.close()


if __name__ == "__main__":
    print("\n查看模式:")
    print("1. 快速查看所有内容")
    print("2. 查看特定集合")

    mode = input("\n选择 (1-2, 默认1): ").strip() or "1"

    if mode == "1":
        quick_view_database()
    else:
        view_specific_collection()