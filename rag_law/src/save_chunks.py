"""
保存和查看文本分块结果

这个脚本演示如何保存text_processor生成的文本块到文件，
并提供多种查看和使用方式。
"""

import sys
import json
from pathlib import Path

# 添加项目路径
project_path = Path(__file__).parent.parent
sys.path.append(str(project_path))

from src.text_processor import LegalTextProcessor


def save_chunks_to_files(documents, output_dir="output_chunks"):
    """将文档块保存到单独的文件

    Args:
        documents: Document对象列表
        output_dir: 输出目录
    """
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    print(f"正在保存 {len(documents)} 个文档块到 {output_dir}/")

    for i, doc in enumerate(documents):
        # 创建文件名
        chunk_type = doc.metadata.get('chunk_type', 'unknown')
        file_name = f"chunk_{i+1:03d}_{chunk_type}.txt"

        # 保存内容
        file_path = output_path / file_name
        with open(file_path, 'w', encoding='utf-8') as f:
            # 写入元数据
            f.write("=" * 60 + "\n")
            f.write(f"文档块 #{i+1}\n")
            f.write("=" * 60 + "\n\n")

            # 写入元数据信息
            f.write("元数据:\n")
            for key, value in doc.metadata.items():
                f.write(f"  {key}: {value}\n")
            f.write("\n" + "-" * 60 + "\n\n")

            # 写入内容
            f.write("内容:\n")
            f.write(doc.page_content)
            f.write("\n")

        print(f"  ✓ 保存: {file_name}")

    print(f"\n✓ 所有文档块已保存到 {output_dir}/")
    return output_path


def save_chunks_to_json(documents, output_file="chunks.json"):
    """将文档块保存为JSON格式

    Args:
        documents: Document对象列表
        output_file: 输出JSON文件名
    """
    chunks_data = []

    for i, doc in enumerate(documents):
        chunk_data = {
            "id": i + 1,
            "content": doc.page_content,
            "metadata": doc.metadata,
            "content_length": len(doc.page_content)
        }
        chunks_data.append(chunk_data)

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(chunks_data, f, ensure_ascii=False, indent=2)

    print(f"✓ 已保存 {len(documents)} 个文档块到 {output_file}")


def display_chunks_preview(documents, num_preview=5):
    """在控制台预览文档块

    Args:
        documents: Document对象列表
        num_preview: 预览数量
    """
    print(f"\n{'='*60}")
    print(f"文档块预览 (共 {len(documents)} 个)")
    print(f"{'='*60}\n")

    for i, doc in enumerate(documents[:num_preview]):
        print(f"--- 文档块 #{i+1} ---")
        print(f"类型: {doc.metadata.get('chunk_type', 'unknown')}")

        # 显示关键元数据
        if 'article_number' in doc.metadata:
            print(f"条款: 第{doc.metadata['article_number']}条")
        if 'section_number' in doc.metadata:
            print(f"章节: 第{doc.metadata['section_number']}")
        if 'file_name' in doc.metadata:
            print(f"来源: {doc.metadata['file_name']}")

        print(f"\n内容预览:")
        content = doc.page_content
        if len(content) > 200:
            print(content[:200] + "...")
        else:
            print(content)
        print()


def get_chunks_statistics(documents):
    """获取文档块统计信息"""
    print(f"\n{'='*60}")
    print("文档块统计信息")
    print(f"{'='*60}\n")

    # 基本信息
    print(f"总块数: {len(documents)}")

    # 内容长度统计
    lengths = [len(doc.page_content) for doc in documents]
    print(f"平均长度: {sum(lengths) / len(lengths):.0f} 字符")
    print(f"最短: {min(lengths)} 字符")
    print(f"最长: {max(lengths)} 字符")

    # 按类型统计
    type_counts = {}
    for doc in documents:
        chunk_type = doc.metadata.get('chunk_type', 'unknown')
        type_counts[chunk_type] = type_counts.get(chunk_type, 0) + 1

    print(f"\n按类型分布:")
    for chunk_type, count in type_counts.items():
        percentage = (count / len(documents)) * 100
        print(f"  {chunk_type}: {count} 个 ({percentage:.1f}%)")

    # 文件来源统计
    file_counts = {}
    for doc in documents:
        file_name = doc.metadata.get('file_name', 'unknown')
        file_counts[file_name] = file_counts.get(file_name, 0) + 1

    if len(file_counts) > 1:
        print(f"\n按文件分布:")
        for file_name, count in file_counts.items():
            print(f"  {file_name}: {count} 个块")


def main():
    """主函数 - 处理Word文档并保存结果"""
    print("法律RAG系统 - 文本分块保存工具")
    print("=" * 60)

    # 创建处理器
    processor = LegalTextProcessor(chunk_size=1000, chunk_overlap=200)

    # 检查text目录
    text_dir = Path("../text")
    if not text_dir.exists():
        print(f"❌ text目录不存在: {text_dir}")
        print("请创建text目录并放入Word文档")
        return

    # 查找Word文档
    word_files = list(text_dir.glob("*.docx")) + list(text_dir.glob("*.txt"))

    if not word_files:
        print(f"❌ 在text目录中没有找到文档 (.docx, .txt)")
        return

    print(f"✓ 找到 {len(word_files)} 个文档\n")

    # 处理所有文档
    all_documents = []

    for file_path in word_files:
        print(f"\n处理: {file_path.name}")
        try:
            # 处理文档
            documents = processor.process_file(str(file_path), split_strategy="auto")
            all_documents.extend(documents)

            print(f"  生成 {len(documents)} 个文档块")

        except Exception as e:
            print(f"  ❌ 处理失败: {e}")
            continue

    if not all_documents:
        print("\n❌ 没有生成任何文档块")
        return

    print(f"\n{'='*60}")
    print(f"处理完成，共生成 {len(all_documents)} 个文档块")

    # 1. 显示预览
    display_chunks_preview(all_documents, num_preview=3)

    # 2. 显示统计信息
    get_chunks_statistics(all_documents)

    # 3. 保存到文件
    print(f"\n{'='*60}")
    print("保存文档块...")

    # 保存为单独的文本文件
    output_dir = save_chunks_to_files(all_documents, "output_chunks")

    # 保存为JSON格式
    save_chunks_to_json(all_documents, "chunks.json")

    print(f"\n{'='*60}")
    print("✅ 处理完成！")
    print(f"\n输出文件:")
    print(f"  - 单独文本文件: {output_dir}/")
    print(f"  - JSON格式: chunks.json")
    print(f"\n下一步:")
    print(f"  1. 查看 output_chunks/ 目录中的文本文件")
    print(f"  2. 查看 chunks.json 文件")
    print(f"  3. 使用这些文档块进行向量化和RAG处理")


if __name__ == "__main__":
    main()