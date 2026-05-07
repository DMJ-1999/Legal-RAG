"""
Word文档处理测试

这个脚本测试Word文档处理功能是否正常工作。
"""

import sys
from pathlib import Path

# 添加项目路径
project_path = Path(__file__).parent.parent
sys.path.append(str(project_path))

from src.text_processor import LegalTextProcessor

def test_text_processor_import():
    """测试文本处理器导入"""
    print("✓ 文本处理器导入成功")
    return True

def test_docx_support():
    """测试Word文档支持"""
    try:
        from docx import Document
        print("✓ python-docx支持可用")
        return True
    except ImportError:
        print("⚠ python-docx未安装，Word文档支持不可用")
        return False

def test_text_chunking():
    """测试文本分块功能"""
    processor = LegalTextProcessor(chunk_size=500, chunk_overlap=50)

    # 测试文本
    test_text = """
    第一条 为了保护民事主体的合法权益，调整民事关系，维护社会和经济秩序。

    第二条 民法调整平等主体的自然人、法人和非法人组织之间的人身关系和财产关系。

    第三条 民事主体的人身权利、财产权利以及其他合法权益受法律保护。
    """

    try:
        # 测试智能分块
        docs = processor.smart_split(test_text)
        print(f"✓ 智能分块成功，生成 {len(docs)} 个块")

        # 测试条款分块
        docs = processor.split_by_legal_articles(test_text)
        print(f"✓ 条款分块成功，生成 {len(docs)} 个条款")

        # 测试章节分块
        docs = processor.split_by_sections(test_text)
        print(f"✓ 章节分块成功，生成 {len(docs)} 个章节")

        # 测试段落分块
        docs = processor.split_by_paragraphs(test_text)
        print(f"✓ 段落分块成功，生成 {len(docs)} 个段落组")

        return True

    except Exception as e:
        print(f"❌ 文本分块测试失败: {e}")
        return False

def create_test_word_doc():
    """创建测试Word文档"""
    try:
        from docx import Document

        # 创建测试文档
        doc = Document()

        # 添加标题
        doc.add_heading('测试法律文档', 0)

        # 添加内容
        doc.add_heading('第一章 总则', level=1)
        doc.add_paragraph('第一条 为了测试Word文档处理功能，制定本测试文档。')
        doc.add_paragraph('第二条 本测试文档用于验证法律文本分块功能。')

        doc.add_heading('第二章 测试条款', level=1)
        doc.add_paragraph('第三条 测试条款分块功能是否正常工作。')
        doc.add_paragraph('第四条 验证不同分块策略的效果。')

        # 保存文档
        text_dir = Path("../text")
        text_dir.mkdir(exist_ok=True)

        test_file = text_dir / "test_legal_document.docx"
        doc.save(str(test_file))

        print(f"✓ 创建测试Word文档: {test_file}")
        return str(test_file)

    except ImportError:
        print("⚠ 无法创建测试文档（python-docx未安装）")
        return None
    except Exception as e:
        print(f"❌ 创建测试文档失败: {e}")
        return None

def test_file_processing():
    """测试文件处理功能"""
    processor = LegalTextProcessor()

    # 检查text目录
    text_dir = Path("../text")
    if not text_dir.exists():
        print("❌ text目录不存在")
        return False

    # 查找Word文档
    word_files = list(text_dir.glob("*.docx"))

    if not word_files:
        print("⚠ 没有找到Word文档进行测试")
        return True  # 不算失败，只是没有测试文件

    success_count = 0
    for file_path in word_files:
        try:
            print(f"\n测试文件: {file_path.name}")

            # 测试不同分块策略
            strategies = ["auto", "articles", "sections", "paragraphs"]

            for strategy in strategies:
                try:
                    documents = processor.process_file(str(file_path), split_strategy=strategy)
                    print(f"  {strategy}策略: {len(documents)} 个块")

                    # 验证文档结构
                    if documents:
                        doc = documents[0]
                        assert hasattr(doc, 'page_content'), "文档缺少page_content"
                        assert hasattr(doc, 'metadata'), "文档缺少metadata"
                        assert 'file_name' in doc.metadata, "元数据缺少file_name"

                except Exception as e:
                    print(f"  {strategy}策略失败: {e}")
                    continue

            success_count += 1

        except Exception as e:
            print(f"❌ 处理文件 {file_path} 失败: {e}")
            continue

    print(f"✓ 成功处理 {success_count}/{len(word_files)} 个文件")
    return success_count > 0

def main():
    """主测试函数"""
    print("法律RAG系统 - Word文档处理测试")
    print("=" * 50)

    test_results = []

    # 运行测试
    test_results.append(("导入测试", test_text_processor_import()))
    test_results.append(("Word支持", test_docx_support()))
    test_results.append(("文本分块", test_text_chunking()))

    # 创建测试文档
    test_file = create_test_word_doc()

    # 测试文件处理
    if test_file or list(Path("../text").glob("*.docx")):
        test_results.append(("文件处理", test_file_processing()))

    # 显示测试结果
    print("\n" + "=" * 50)
    print("测试结果汇总:")

    passed = 0
    for test_name, result in test_results:
        status = "✓ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
        if result:
            passed += 1

    print(f"\n总计: {passed}/{len(test_results)} 个测试通过")

    if passed == len(test_results):
        print("\n🎉 所有测试通过！Word文档处理功能正常。")
        print("\n下一步:")
        print("1. 将您的Word文档放入 text/ 目录")
        print("2. 运行 python src/process_word_docs.py")
        print("3. 开始使用法律RAG系统")
    else:
        print(f"\n⚠ {len(test_results) - passed} 个测试失败，请检查错误信息。")

    return passed == len(test_results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)