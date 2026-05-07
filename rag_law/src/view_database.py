"""
Chroma数据库查看工具

这个脚本提供多种方式查看Chroma向量数据库的内容，
包括文档列表、统计信息、搜索功能等。
"""

import sys
import json
from pathlib import Path
from typing import Optional, List
from collections import Counter

# 添加项目路径
project_path = Path(__file__).parent.parent
sys.path.append(str(project_path))

from src.chroma_client import ChromaDBManager
from config.chroma_config import ChromaConfig


class ChromaDatabaseViewer:
    """Chroma数据库查看器

    提供多种方式查看和分析数据库内容。
    """

    def __init__(
        self,
        collection_name: str = "legal_documents",
        persist_directory: str = "./rag_law/chroma"
    ):
        """初始化查看器

        Args:
            collection_name: 集合名称
            persist_directory: 数据库路径
        """
        self.config = ChromaConfig(
            collection_name=collection_name,
            persist_directory=persist_directory
        )
        self.chroma_manager = ChromaDBManager(**self.config.get_connection_params())
        self.collection = self.chroma_manager.collection

        print(f"✓ 已连接到数据库: {collection_name}")

    def get_basic_info(self):
        """获取数据库基本信息"""
        info = self.chroma_manager.get_collection_info()

        print("\n" + "=" * 60)
        print("数据库基本信息")
        print("=" * 60)
        print(f"集合名称: {info['name']}")
        print(f"文档总数: {info['count']}")
        print(f"存储路径: {info['persist_directory']}")
        print(f"元数据: {info['metadata']}")

        return info

    def list_all_documents(self, limit: Optional[int] = None):
        """列出所有文档

        Args:
            limit: 限制返回数量，None表示返回所有
        """
        try:
            count = self.collection.count()

            if count == 0:
                print("\n数据库为空，没有文档")
                return []

            print("\n" + "=" * 60)
            print(f"文档列表 (共 {count} 个文档)")
            print("=" * 60)

            # 获取所有文档
            results = self.collection.get(
                limit=limit or count
            )

            documents = []
            for i in range(len(results['ids'])):
                doc_info = {
                    "id": results['ids'][i],
                    "content": results['documents'][i] if results['documents'] else "",
                    "metadata": results['metadatas'][i] if results['metadatas'] else {}
                }
                documents.append(doc_info)

                # 显示文档信息
                print(f"\n文档 #{i+1}")
                print("-" * 60)
                print(f"ID: {doc_info['id']}")

                # 显示关键元数据
                metadata = doc_info['metadata']
                if metadata:
                    print("元数据:")
                    for key, value in metadata.items():
                        print(f"  {key}: {value}")

                # 显示内容预览
                content = doc_info['content']
                preview = content[:200] + "..." if len(content) > 200 else content
                print(f"\n内容预览:")
                print(f"  {preview}")

            return documents

        except Exception as e:
            print(f"获取文档列表失败: {e}")
            return []

    def get_statistics(self):
        """获取统计信息"""
        try:
            results = self.collection.get()
            count = len(results['ids'])

            if count == 0:
                print("\n数据库为空")
                return

            print("\n" + "=" * 60)
            print("数据库统计信息")
            print("=" * 60)

            # 基本统计
            print(f"\n总文档数: {count}")

            # 内容长度统计
            lengths = [len(doc) for doc in results['documents']]
            print(f"\n内容长度统计:")
            print(f"  平均长度: {sum(lengths) / len(lengths):.0f} 字符")
            print(f"  最短: {min(lengths)} 字符")
            print(f"  最长: {max(lengths)} 字符")
            print(f"  总字符数: {sum(lengths):,} 字符")

            # 元数据统计
            if results['metadatas']:
                print(f"\n元数据分析:")

                # 按文件统计
                file_counts = Counter(
                    meta.get('file_name', '未知')
                    for meta in results['metadatas']
                )
                print(f"\n按文件分布:")
                for file_name, count in file_counts.most_common():
                    print(f"  {file_name}: {count} 个文档")

                # 按类型统计
                type_counts = Counter(
                    meta.get('chunk_type', '未知')
                    for meta in results['metadatas']
                )
                print(f"\n按类型分布:")
                for chunk_type, count in type_counts.most_common():
                    percentage = (count / len(results['metadatas'])) * 100
                    print(f"  {chunk_type}: {count} 个 ({percentage:.1f}%)")

                # 按条款统计（如果有）
                articles = [meta.get('article_number') for meta in results['metadatas']
                           if meta.get('article_number')]
                if articles:
                    print(f"\n条款统计:")
                    print(f"  包含条款的文档: {len(articles)} 个")

        except Exception as e:
            print(f"获取统计信息失败: {e}")

    def search_documents(self, query_text: str, n_results: int = 5):
        """搜索文档（需要嵌入向量）

        Args:
            query_text: 查询文本
            n_results: 返回结果数量
        """
        print("\n" + "=" * 60)
        print(f"搜索: '{query_text}'")
        print("=" * 60)

        print("\n⚠ 注意: 搜索功能需要嵌入模型")
        print("如果没有嵌入向量，无法进行语义搜索")
        print("\n建议:")
        print("  1. 使用 ID 查看特定文档")
        print("  2. 按元数据过滤查看")

    def filter_by_metadata(self, key: str, value: str):
        """按元数据过滤文档

        Args:
            key: 元数据键
            value: 元数据值
        """
        try:
            results = self.collection.get(
                where={key: value}
            )

            count = len(results['ids'])

            print("\n" + "=" * 60)
            print(f"过滤结果: {key} = {value}")
            print("=" * 60)
            print(f"找到 {count} 个文档")

            for i in range(min(count, 10)):  # 最多显示10个
                print(f"\n文档 #{i+1}")
                print("-" * 40)
                print(f"ID: {results['ids'][i]}")
                if results['metadatas']:
                    print(f"元数据: {results['metadatas'][i]}")
                if results['documents']:
                    content = results['documents'][i][:150]
                    print(f"内容: {content}...")

            if count > 10:
                print(f"\n... 还有 {count - 10} 个文档未显示")

        except Exception as e:
            print(f"过滤失败: {e}")

    def export_to_json(self, output_file: str = "database_export.json"):
        """导出数据库到JSON文件

        Args:
            output_file: 输出文件名
        """
        try:
            results = self.collection.get()
            count = len(results['ids'])

            if count == 0:
                print("数据库为空，无法导出")
                return

            export_data = []
            for i in range(count):
                doc_data = {
                    "id": results['ids'][i],
                    "content": results['documents'][i] if results['documents'] else "",
                    "metadata": results['metadatas'][i] if results['metadatas'] else {}
                }
                export_data.append(doc_data)

            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)

            print(f"\n✓ 已导出 {count} 个文档到 {output_file}")
            print(f"  文件大小: {Path(output_file).stat().st_size / 1024:.1f} KB")

        except Exception as e:
            print(f"导出失败: {e}")

    def export_to_txt(self, output_dir: str = "database_export"):
        """导出数据库到文本文件

        Args:
            output_dir: 输出目录
        """
        try:
            results = self.collection.get()
            count = len(results['ids'])

            if count == 0:
                print("数据库为空，无法导出")
                return

            # 创建输出目录
            output_path = Path(output_dir)
            output_path.mkdir(exist_ok=True)

            print(f"\n正在导出 {count} 个文档到 {output_dir}/")

            for i in range(count):
                doc_id = results['ids'][i]
                content = results['documents'][i] if results['documents'] else ""
                metadata = results['metadatas'][i] if results['metadatas'] else {}

                # 创建文件名
                file_name = f"doc_{i+1:03d}_{doc_id[:8]}.txt"
                file_path = output_path / file_name

                # 写入文件
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(f"文档ID: {doc_id}\n")
                    f.write("=" * 60 + "\n\n")

                    f.write("元数据:\n")
                    for key, value in metadata.items():
                        f.write(f"  {key}: {value}\n")

                    f.write("\n" + "-" * 60 + "\n\n")
                    f.write("内容:\n")
                    f.write(content)
                    f.write("\n")

            print(f"✓ 已导出所有文档到 {output_dir}/")

        except Exception as e:
            print(f"导出失败: {e}")

    def peek_random_documents(self, n: int = 5):
        """随机查看几个文档

        Args:
            n: 查看数量
        """
        try:
            count = self.collection.count()
            if count == 0:
                print("\n数据库为空")
                return

            # 获取前n个文档
            results = self.collection.get(limit=min(n, count))

            print("\n" + "=" * 60)
            print(f"随机预览 (显示 {len(results['ids'])} 个文档)")
            print("=" * 60)

            for i in range(len(results['ids'])):
                print(f"\n文档 #{i+1}")
                print("-" * 40)
                print(f"ID: {results['ids'][i]}")

                if results['metadatas']:
                    metadata = results['metadatas'][i]
                    print("元数据:")
                    for key, value in list(metadata.items())[:5]:  # 显示前5个元数据
                        print(f"  {key}: {value}")

                if results['documents']:
                    content = results['documents'][i]
                    preview = content[:200] + "..." if len(content) > 200 else content
                    print(f"\n内容预览:\n{preview}")

        except Exception as e:
            print(f"预览失败: {e}")

    def close(self):
        """关闭连接"""
        self.chroma_manager.close()


def interactive_viewer():
    """交互式查看器"""
    print("Chroma数据库查看工具")
    print("=" * 60)

    # 选择数据库
    print("\n可用的数据库集合:")
    print("1. legal_documents (默认)")
    print("2. legal_demo")
    print("3. legal_offline")
    print("4. 自定义")

    choice = input("\n选择数据库 (1-4, 默认1): ").strip() or "1"

    collection_name = "legal_documents"
    if choice == "2":
        collection_name = "legal_demo"
    elif choice == "3":
        collection_name = "legal_offline"
    elif choice == "4":
        collection_name = input("输入集合名称: ").strip()

    # 创建查看器
    viewer = ChromaDatabaseViewer(collection_name=collection_name)

    try:
        while True:
            print("\n" + "=" * 60)
            print("选择操作:")
            print("1. 查看基本信息")
            print("2. 查看所有文档")
            print("3. 查看统计信息")
            print("4. 随机预览文档")
            print("5. 按元数据过滤")
            print("6. 导出为JSON")
            print("7. 导出为TXT")
            print("8. 退出")

            action = input("\n请选择 (1-8): ").strip()

            if action == "1":
                viewer.get_basic_info()

            elif action == "2":
                limit = input("输入显示数量 (回车显示全部): ").strip()
                limit = int(limit) if limit.isdigit() else None
                viewer.list_all_documents(limit)

            elif action == "3":
                viewer.get_statistics()

            elif action == "4":
                n = input("输入预览数量 (默认5): ").strip()
                n = int(n) if n.isdigit() else 5
                viewer.peek_random_documents(n)

            elif action == "5":
                key = input("输入元数据键名: ").strip()
                value = input("输入元数据值: ").strip()
                if key and value:
                    viewer.filter_by_metadata(key, value)

            elif action == "6":
                filename = input("输入文件名 (默认database_export.json): ").strip()
                filename = filename or "database_export.json"
                viewer.export_to_json(filename)

            elif action == "7":
                dirname = input("输入目录名 (默认database_export): ").strip()
                dirname = dirname or "database_export"
                viewer.export_to_txt(dirname)

            elif action == "8":
                print("\n退出查看器")
                break

            else:
                print("无效选择")

    finally:
        viewer.close()


def quick_view():
    """快速查看数据库"""
    print("快速查看模式")
    print("=" * 60)

    viewer = ChromaDatabaseViewer()

    try:
        # 1. 基本信息
        viewer.get_basic_info()

        # 2. 统计信息
        viewer.get_statistics()

        # 3. 预览几个文档
        viewer.peek_random_documents(3)

        # 4. 导出选项
        print("\n" + "=" * 60)
        export = input("\n是否导出数据库? (y/n): ").strip().lower()
        if export == 'y':
            viewer.export_to_json()

    finally:
        viewer.close()


if __name__ == "__main__":
    print("\n选择模式:")
    print("1. 交互式查看器")
    print("2. 快速查看")

    mode = input("\n请选择 (1-2, 默认1): ").strip() or "1"

    if mode == "1":
        interactive_viewer()
    else:
        quick_view()