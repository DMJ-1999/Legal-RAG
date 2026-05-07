"""
法律文本处理和分块模块

这个模块提供了专门用于法律文档的文本处理和分块功能，
集成了LangChain的文本分块器，并针对法律文档的特点进行了优化。
"""

import re
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path

try:
    from docx import Document as DocxDocument
    from docx.document import Document as DocxDocumentType
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("python-docx not installed. Word document support disabled.")

try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("PyPDF2 not installed. PDF support disabled.")

from langchain_core.documents import Document
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
    CharacterTextSplitter,
    HTMLHeaderTextSplitter,
    MarkdownHeaderTextSplitter
)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LegalTextProcessor:
    """法律文本处理器

    专门用于处理法律文档的文本处理器，提供多种分块策略
    和针对法律文本特点的优化功能。
    """

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """初始化文本处理器

        Args:
            chunk_size: 每个块的最大字符数
            chunk_overlap: 相邻块之间的重叠字符数
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.default_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", "。", "；", " ", ""]
        )

    def split_by_legal_articles(self, text: str) -> List[Document]:
        """按法律条款分块

        针对法律文档的特点，按条款（第X条）进行分块。

        Args:
            text: 法律文本

        Returns:
            分块后的Document列表
        """
        try:
            # 匹配法律条款格式：第X条、第一条、第XX条等
            article_pattern = r'(第[一二三四五六七八九十百千万0-9]+条[\s\S]*?)(?=第[一二三四五六七八九十百千万0-9]+条|$)'
            articles = re.findall(article_pattern, text)

            documents = []
            for i, article in enumerate(articles):
                # 提取条款号
                article_num_match = re.search(r'第([一二三四五六七八九十百千万0-9]+)条', article)
                article_num = article_num_match.group(1) if article_num_match else f"未知_{i+1}"

                # 清理文本
                cleaned_article = article.strip()

                metadata = {
                    "chunk_type": "article",
                    "article_number": article_num,
                    "source": "legal_text",
                    "chunk_index": i
                }

                doc = Document(
                    page_content=cleaned_article,
                    metadata=metadata
                )
                documents.append(doc)

            logger.info(f"按条款分块完成，共 {len(documents)} 个条款")
            return documents

        except Exception as e:
            logger.error(f"按条款分块失败: {str(e)}")
            # 降级到默认分块
            return self.default_split(text)

    def split_by_sections(self, text: str) -> List[Document]:
        """按章节分块

        按章节标题进行分块，适用于有明确章节结构的法律文档。

        Args:
            text: 法律文本

        Returns:
            分块后的Document列表
        """
        try:
            # 匹配章节格式：第一章、第一节、第X章等
            section_pattern = r'(第[一二三四五六七八九十百千万0-9]+[章节][\s\S]*?)(?=第[一二三四五六七八九十百千万0-9]+[章节]|$)'
            sections = re.findall(section_pattern, text)

            if len(sections) <= 1:
                # 如果没有找到章节，使用段落分块
                return self.split_by_paragraphs(text)

            documents = []
            for i, section in enumerate(sections):
                # 提取章节号
                section_num_match = re.search(r'第([一二三四五六七八九十百千万0-9]+[章节])', section)
                section_num = section_num_match.group(1) if section_num_match else f"章节_{i+1}"

                # 清理文本
                cleaned_section = section.strip()

                metadata = {
                    "chunk_type": "section",
                    "section_number": section_num,
                    "source": "legal_text",
                    "chunk_index": i
                }

                doc = Document(
                    page_content=cleaned_section,
                    metadata=metadata
                )
                documents.append(doc)

            logger.info(f"按章节分块完成，共 {len(documents)} 个章节")
            return documents

        except Exception as e:
            logger.error(f"按章节分块失败: {str(e)}")
            return self.default_split(text)

    def split_by_paragraphs(self, text: str) -> List[Document]:
        """按段落分块

        按段落进行分块，适用于没有明确条款结构的法律文档。

        Args:
            text: 法律文本

        Returns:
            分块后的Document列表
        """
        try:
            # 按空行分割段落
            paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]

            if len(paragraphs) <= 1:
                # 如果段落太少，使用句子分块
                return self.split_by_sentences(text)

            documents = []
            current_chunk = ""
            chunk_index = 0

            for i, paragraph in enumerate(paragraphs):
                # 如果添加当前段落后超过块大小，创建新块
                if len(current_chunk) + len(paragraph) > self.chunk_size and current_chunk:
                    if current_chunk.strip():
                        doc = Document(
                            page_content=current_chunk.strip(),
                            metadata={
                                "chunk_type": "paragraph_group",
                                "start_paragraph": chunk_index,
                                "end_paragraph": i - 1,
                                "source": "legal_text"
                            }
                        )
                        documents.append(doc)

                    # 开始新块，保留一些重叠
                    overlap_start = max(0, len(current_chunk) - self.chunk_overlap)
                    current_chunk = current_chunk[overlap_start:] + "\n\n" + paragraph
                    chunk_index = i
                else:
                    if current_chunk:
                        current_chunk += "\n\n" + paragraph
                    else:
                        current_chunk = paragraph

            # 添加最后一个块
            if current_chunk.strip():
                doc = Document(
                    page_content=current_chunk.strip(),
                    metadata={
                        "chunk_type": "paragraph_group",
                        "start_paragraph": chunk_index,
                        "end_paragraph": len(paragraphs) - 1,
                        "source": "legal_text"
                    }
                )
                documents.append(doc)

            logger.info(f"按段落分块完成，共 {len(documents)} 个块")
            return documents

        except Exception as e:
            logger.error(f"按段落分块失败: {str(e)}")
            return self.default_split(text)

    def split_by_sentences(self, text: str) -> List[Document]:
        """按句子分块

        按句子进行分块，适用于需要精细粒度的场景。

        Args:
            text: 法律文本

        Returns:
            分块后的Document列表
        """
        try:
            # 使用更复杂的句子分割
            sentences = re.split(r'[。！？；\n]+', text)
            sentences = [s.strip() for s in sentences if s.strip()]

            documents = []
            current_chunk = ""
            sentence_indices = []

            for i, sentence in enumerate(sentences):
                # 如果添加当前句子后超过块大小，创建新块
                if len(current_chunk) + len(sentence) > self.chunk_size and current_chunk:
                    if current_chunk.strip():
                        doc = Document(
                            page_content=current_chunk.strip(),
                            metadata={
                                "chunk_type": "sentence_group",
                                "sentence_indices": sentence_indices,
                                "source": "legal_text"
                            }
                        )
                        documents.append(doc)

                    # 开始新块，保留重叠
                    current_chunk = sentence
                    sentence_indices = [i]
                else:
                    if current_chunk:
                        current_chunk += "。" + sentence
                    else:
                        current_chunk = sentence
                    sentence_indices.append(i)

            # 添加最后一个块
            if current_chunk.strip():
                doc = Document(
                    page_content=current_chunk.strip(),
                    metadata={
                        "chunk_type": "sentence_group",
                        "sentence_indices": sentence_indices,
                        "source": "legal_text"
                    }
                )
                documents.append(doc)

            logger.info(f"按句子分块完成，共 {len(documents)} 个块")
            return documents

        except Exception as e:
            logger.error(f"按句子分块失败: {str(e)}")
            return self.default_split(text)

    def default_split(self, text: str) -> List[Document]:
        """默认分块方法

        使用LangChain的递归字符分块器进行分块。

        Args:
            text: 法律文本

        Returns:
            分块后的Document列表
        """
        try:
            chunks = self.default_splitter.split_text(text)
            documents = []

            for i, chunk in enumerate(chunks):
                doc = Document(
                    page_content=chunk,
                    metadata={
                        "chunk_type": "default",
                        "chunk_index": i,
                        "source": "legal_text"
                    }
                )
                documents.append(doc)

            logger.info(f"默认分块完成，共 {len(documents)} 个块")
            return documents

        except Exception as e:
            logger.error(f"默认分块失败: {str(e)}")
            # 最后降级：单个文档
            return [Document(page_content=text, metadata={"chunk_type": "fallback", "source": "legal_text"})]

    def _read_text_file(self, file_path: Path) -> str:
        """读取文本文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            # 尝试其他编码
            with open(file_path, 'r', encoding='gbk') as f:
                return f.read()

    def _read_docx_file(self, file_path: Path) -> str:
        """读取Word文档"""
        if not DOCX_AVAILABLE:
            raise ImportError("python-docx not installed. Please install with: pip install python-docx")

        try:
            doc = DocxDocument(str(file_path))
            text_parts = []

            # 读取段落
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text.strip())

            # 读取表格中的文本
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text_parts.append(cell.text.strip())

            return "\n\n".join(text_parts)
        except Exception as e:
            logger.error(f"读取Word文档失败 {file_path}: {str(e)}")
            raise

    def _read_pdf_file(self, file_path: Path) -> str:
        """读取PDF文档"""
        if not PDF_AVAILABLE:
            raise ImportError("PyPDF2 not installed. Please install with: pip install PyPDF2")

        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text_parts = []

                for page in pdf_reader.pages:
                    text = page.extract_text()
                    if text.strip():
                        text_parts.append(text.strip())

                return "\n\n".join(text_parts)
        except Exception as e:
            logger.error(f"读取PDF文档失败 {file_path}: {str(e)}")
            raise

    def smart_split(self, text: str) -> List[Document]:
        """智能分块

        根据文本特征自动选择最合适的分块策略。

        Args:
            text: 法律文本

        Returns:
            分块后的Document列表
        """
        try:
            # 分析文本特征
            has_articles = bool(re.search(r'第[一二三四五六七八九十百千万0-9]+条', text))
            has_sections = bool(re.search(r'第[一二三四五六七八九十百千万0-9]+[章节]', text))
            paragraph_count = len([p for p in text.split('\n\n') if p.strip()])

            logger.info(f"文本分析: 条款={has_articles}, 章节={has_sections}, 段落数={paragraph_count}")

            # 根据特征选择分块策略
            if has_articles:
                logger.info("使用条款分块策略")
                return self.split_by_legal_articles(text)
            elif has_sections:
                logger.info("使用章节分块策略")
                return self.split_by_sections(text)
            elif paragraph_count > 3:
                logger.info("使用段落分块策略")
                return self.split_by_paragraphs(text)
            else:
                logger.info("使用句子分块策略")
                return self.split_by_sentences(text)

        except Exception as e:
            logger.error(f"智能分块失败: {str(e)}")
            return self.default_split(text)

    def process_file(self, file_path: str, split_strategy: str = "auto") -> List[Document]:
        """处理文件

        读取文件并应用指定的分块策略。

        Args:
            file_path: 文件路径
            split_strategy: 分块策略 ("auto", "articles", "sections", "paragraphs", "sentences")

        Returns:
            分块后的Document列表
        """
        try:
            file_path_obj = Path(file_path)
            if not file_path_obj.exists():
                raise FileNotFoundError(f"文件不存在: {file_path_obj}")

            # 根据文件扩展名选择读取方式
            file_extension = file_path_obj.suffix.lower()

            if file_extension == '.txt':
                text = self._read_text_file(file_path_obj)
            elif file_extension == '.docx':
                text = self._read_docx_file(file_path_obj)
            elif file_extension == '.pdf':
                text = self._read_pdf_file(file_path_obj)
            else:
                raise ValueError(f"不支持的文件格式: {file_path_obj.suffix}。支持格式: .txt, .docx, .pdf")

            # 添加文件级别的元数据
            file_metadata = {
                "file_name": file_path_obj.name,
                "file_path": str(file_path_obj),
                "file_size": file_path_obj.stat().st_size,
                "file_type": file_path_obj.suffix[1:]  # 去掉点号
            }

            # 选择分块策略
            if split_strategy == "auto":
                documents = self.smart_split(text)
            elif split_strategy == "articles":
                documents = self.split_by_legal_articles(text)
            elif split_strategy == "sections":
                documents = self.split_by_sections(text)
            elif split_strategy == "paragraphs":
                documents = self.split_by_paragraphs(text)
            elif split_strategy == "sentences":
                documents = self.split_by_sentences(text)
            else:
                documents = self.default_split(text)

            # 添加文件元数据到每个文档
            for doc in documents:
                doc.metadata.update(file_metadata)

            logger.info(f"文件处理完成: {file_path_obj}, 生成 {len(documents)} 个文档块")
            return documents

        except Exception as e:
            logger.error(f"文件处理失败 {file_path_obj}: {str(e)}")
            raise


# 使用示例和测试
if __name__ == "__main__":
    def demo_text_processing():
        """演示文本处理功能"""

        # 示例法律文本
        sample_text = """
        第一章 总则

        第一条 为了保护民事主体的合法权益，调整民事关系，维护社会和经济秩序，适应中国特色社会主义发展要求，弘扬社会主义核心价值观，根据宪法，制定本法。

        第二条 民法调整平等主体的自然人、法人和非法人组织之间的人身关系和财产关系。

        第三条 民事主体的人身权利、财产权利以及其他合法权益受法律保护，任何组织或者个人不得侵犯。

        第二章 自然人

        第一节 民事权利能力和民事行为能力

        第十三条 自然人从出生时起到死亡时止，具有民事权利能力，依法享有民事权利，承担民事义务。

        第十四条 自然人的民事权利能力一律平等。
        """

        # 创建处理器
        processor = LegalTextProcessor(chunk_size=500, chunk_overlap=50)

        print("=== 文本处理演示 ===")

        # 1. 智能分块
        print("\n1. 智能分块结果:")
        docs = processor.smart_split(sample_text)
        for i, doc in enumerate(docs):
            print(f"文档 {i+1} ({doc.metadata['chunk_type']}): {doc.page_content[:100]}...")

        # 2. 条款分块
        print("\n2. 条款分块结果:")
        docs = processor.split_by_legal_articles(sample_text)
        for i, doc in enumerate(docs):
            print(f"条款 {doc.metadata.get('article_number', 'N/A')}: {doc.page_content[:80]}...")

        # 3. 章节分块
        print("\n3. 章节分块结果:")
        docs = processor.split_by_sections(sample_text)
        for i, doc in enumerate(docs):
            print(f"章节 {doc.metadata.get('section_number', 'N/A')}: {doc.page_content[:80]}...")

    # 运行演示
    demo_text_processing()


def demo_file_processing():
    """演示文件处理功能"""
    print("\n=== 文件处理演示 ===")

    processor = LegalTextProcessor(chunk_size=500, chunk_overlap=50)

    # 检查text目录中的文件
    text_dir = Path("../text")
    if text_dir.exists():
        files = list(text_dir.glob("*.docx")) + list(text_dir.glob("*.txt")) + list(text_dir.glob("*.pdf"))

        if files:
            print(f"在text目录中找到 {len(files)} 个文件")
            for file_path in files[:3]:  # 最多处理3个文件
                try:
                    print(f"\n处理文件: {file_path.name}")
                    documents = processor.process_file(str(file_path), split_strategy="auto")
                    print(f"生成 {len(documents)} 个文档块")

                    # 显示前2个块的内容
                    for i, doc in enumerate(documents[:2]):
                        print(f"  块 {i+1}: {doc.page_content[:100]}...")

                except Exception as e:
                    print(f"处理文件 {file_path} 失败: {e}")
        else:
            print("text目录中没有找到支持的文件 (.docx, .txt, .pdf)")
    else:
        print("text目录不存在")


if __name__ == "__main__":
    demo_text_processing()
    demo_file_processing()
