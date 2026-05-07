"""
Word文档处理示例

这个脚本演示如何使用LegalTextProcessor处理Word文档，
并将其分块用于法律RAG系统。
"""

import sys
from pathlib import Path

# 添加项目路径
project_path = Path(__file__).parent.parent
sys.path.append(str(project_path))

from src.text_processor import LegalTextProcessor

def process_word_documents():
    """处理Word文档示例"""

    print("=== Word文档处理示例 ===")

    # 创建文本处理器
    processor = LegalTextProcessor(
        chunk_size=1000,  # 每个块1000字符
        chunk_overlap=200  # 200字符重叠
    )

    # 检查text目录
    text_dir = Path("../text")
    if not text_dir.exists():
        print(f"❌ text目录不存在: {text_dir}")
        print("请创建text目录并放入Word文档 (.docx)")
        return

    # 查找Word文档
    word_files = list(text_dir.glob("*.docx"))

    if not word_files:
        print(f"❌ 在text目录中没有找到Word文档 (.docx)")
        print("请放入一些Word文档到text目录中")
        return

    print(f"✓ 找到 {len(word_files)} 个Word文档")

    # 处理每个Word文档
    for file_path in word_files:
        print(f"\n📄 处理文件: {file_path.name}")

        try:
            # 1. 使用智能分块策略
            print("\n策略1: 智能分块")
            documents = processor.process_file(str(file_path), split_strategy="auto")
            print(f"  生成 {len(documents)} 个文档块")

            for i, doc in enumerate(documents[:3]):  # 显示前3个块
                chunk_type = doc.metadata.get('chunk_type', 'unknown')
                print(f"  块 {i+1} ({chunk_type}): {doc.page_content[:150]}...")

            # 2. 使用条款分块策略
            print("\n策略2: 条款分块")
            documents = processor.process_file(str(file_path), split_strategy="articles")
            print(f"  生成 {len(documents)} 个条款块")

            for i, doc in enumerate(documents[:2]):  # 显示前2个条款
                article_num = doc.metadata.get('article_number', '未知')
                print(f"  条款 {article_num}: {doc.page_content[:100]}...")

            # 3. 使用章节分块策略
            print("\n策略3: 章节分块")
            documents = processor.process_file(str(file_path), split_strategy="sections")
            print(f"  生成 {len(documents)} 个章节块")

            for i, doc in enumerate(documents[:2]):  # 显示前2个章节
                section_num = doc.metadata.get('section_number', '未知')
                print(f"  章节 {section_num}: {doc.page_content[:100]}...")

            # 显示文件元数据
            if documents:
                print(f"\n文件元数据:")
                metadata = documents[0].metadata
                for key, value in metadata.items():
                    if key not in ['chunk_type', 'chunk_index']:
                        print(f"  {key}: {value}")

        except Exception as e:
            print(f"❌ 处理文件失败: {e}")
            import traceback
            traceback.print_exc()

    print(f"\n✅ Word文档处理完成！")
    print(f"\n下一步建议:")
    print(f"1. 查看生成的文档块")
    print(f"2. 使用这些文档块进行向量化和存储")
    print(f"3. 集成到完整的RAG系统中")


def create_sample_word_doc():
    """创建示例Word文档（如果python-docx可用）"""
    try:
        from docx import Document
        from docx.shared import Inches

        # 创建示例文档
        doc = Document()

        # 添加标题
        doc.add_heading('中华人民共和国民法典（示例）', 0)

        # 添加章节
        doc.add_heading('第一编 总则', level=1)
        doc.add_heading('第一章 基本规定', level=2)

        # 添加条款
        doc.add_paragraph('第一条 为了保护民事主体的合法权益，调整民事关系，维护社会和经济秩序，适应中国特色社会主义发展要求，弘扬社会主义核心价值观，根据宪法，制定本法。')

        doc.add_paragraph('第二条 民法调整平等主体的自然人、法人和非法人组织之间的人身关系和财产关系。')

        doc.add_paragraph('第三条 民事主体的人身权利、财产权利以及其他合法权益受法律保护，任何组织或者个人不得侵犯。')

        # 添加另一个章节
        doc.add_heading('第二章 自然人', level=2)
        doc.add_heading('第一节 民事权利能力和民事行为能力', level=3)

        doc.add_paragraph('第十三条 自然人从出生时起到死亡时止，具有民事权利能力，依法享有民事权利，承担民事义务。')

        doc.add_paragraph('第十四条 自然人的民事权利能力一律平等。')

        # 保存文档
        text_dir = Path("../text")
        text_dir.mkdir(exist_ok=True)

        sample_file = text_dir / "sample_civil_law.docx"
        doc.save(str(sample_file))

        print(f"✓ 创建示例Word文档: {sample_file}")
        return str(sample_file)

    except ImportError:
        print("⚠ python-docx未安装，跳过示例文档创建")
        return None
    except Exception as e:
        print(f"❌ 创建示例文档失败: {e}")
        return None


if __name__ == "__main__":
    print("法律RAG系统 - Word文档处理工具")
    print("=" * 50)

    # 创建示例文档
    sample_file = create_sample_word_doc()

    # 处理Word文档
    process_word_documents()

    print(f"\n💡 提示:")
    print(f"- 将您的Word文档 (.docx) 放入 text/ 目录")
    print(f"- 确保已安装必要的依赖: pip install python-docx")
    print(f"- 可以使用不同的分块策略: auto, articles, sections, paragraphs, sentences")
    print(f"- 分块后的文档可以直接用于向量化和RAG系统")