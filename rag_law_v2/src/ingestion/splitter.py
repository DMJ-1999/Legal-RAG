"""
文本分块器

针对法律文档优化的分块策略
"""

import re
from typing import List, Optional
from dataclasses import dataclass

# 添加项目路径
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from config import TextSplitterConfig
from .loader import Document


@dataclass
class TextChunk:
    """文本块数据类"""
    content: str
    metadata: dict
    chunk_id: Optional[str] = None

    def __repr__(self):
        return f"TextChunk(content={self.content[:50]}..., metadata={self.metadata})"


class LegalTextSplitter:
    """法律文档分块器"""

    def __init__(self, config: Optional[TextSplitterConfig] = None):
        """
        初始化分块器

        Args:
            config: 分块配置
        """
        self.config = config or TextSplitterConfig()

        # 法律条文正则模式
        # 匹配: 第一条、第1条、第一章、第1章等
        self.article_pattern = re.compile(
            r'(第[一二三四五六七八九十百千万零\d]+[条章节款]\s*[\s\S]*?)(?=第[一二三四五六七八九十百千万零\d]+[条章节款]|$)',
            re.MULTILINE
        )

    def split_documents(self, documents: List[Document]) -> List[TextChunk]:
        """
        分块文档列表

        Args:
            documents: 文档列表

        Returns:
            文本块列表
        """
        all_chunks = []

        for doc_idx, document in enumerate(documents):
            # 根据配置选择分块策略
            if self.config.split_by_article:
                chunks = self._split_by_article(document, doc_idx)
            else:
                chunks = self._split_by_size(document, doc_idx)

            all_chunks.extend(chunks)

        print(f"✓ 文档分块完成: {len(documents)} 个文档 -> {len(all_chunks)} 个文本块")
        return all_chunks

    def _split_by_article(self, document: Document, doc_idx: int) -> List[TextChunk]:
        """
        按法律条文分块

        这是针对法律文档的特殊分块方式，保持条文完整性
        """
        chunks = []
        content = document.content
        metadata = document.metadata.copy()

        # 查找所有条文
        articles = self.article_pattern.findall(content)

        if not articles:
            # 如果没有找到条文模式，使用常规分块
            return self._split_by_size(document, doc_idx)

        # 为每个条文创建一个块
        for article_idx, article in enumerate(articles):
            # 提取条文编号（如：第一条、第1条等）
            article_num_match = re.match(r'第([一二三四五六七八九十百千万零\d]+)条', article)
            article_num = article_num_match.group(1) if article_num_match else str(article_idx + 1)

            # 创建块的元数据
            chunk_metadata = metadata.copy()
            chunk_metadata.update({
                "chunk_index": article_idx,
                "article_number": article_num,
                "chunk_type": "article",
                "total_articles": len(articles)
            })

            # 如果条文过长，进一步分割
            if len(article) > self.config.chunk_size:
                sub_chunks = self._split_long_article(article, chunk_metadata)
                chunks.extend(sub_chunks)
            else:
                chunk = TextChunk(
                    content=article.strip(),
                    metadata=chunk_metadata
                )
                chunks.append(chunk)

        return chunks

    def _split_long_article(self, article: str, metadata: dict) -> List[TextChunk]:
        """
        分割过长的条文

        有些法律条文很长，需要进一步分割
        """
        chunks = []

        # 按句子分割
        sentences = re.split(r'([。！？；])', article)
        sentences = [''.join(i) for i in zip(sentences[0::2], sentences[1::2] + [''])]

        current_chunk = ""
        chunk_idx = 0

        for sentence in sentences:
            if len(current_chunk) + len(sentence) <= self.config.chunk_size:
                current_chunk += sentence
            else:
                if current_chunk:
                    chunk_metadata = metadata.copy()
                    chunk_metadata["sub_chunk_index"] = chunk_idx
                    chunks.append(TextChunk(content=current_chunk, metadata=chunk_metadata))
                    chunk_idx += 1
                current_chunk = sentence

        # 添加最后一个块
        if current_chunk:
            chunk_metadata = metadata.copy()
            chunk_metadata["sub_chunk_index"] = chunk_idx
            chunks.append(TextChunk(content=current_chunk, metadata=chunk_metadata))

        return chunks

    def _split_by_size(self, document: Document, doc_idx: int) -> List[TextChunk]:
        """
        按固定大小分块

        通用的文本分块方法
        """
        chunks = []
        content = document.content
        metadata = document.metadata.copy()

        # 按段落分割
        paragraphs = content.split('\n')
        paragraphs = [p.strip() for p in paragraphs if p.strip()]

        current_chunk = ""
        chunk_idx = 0

        for para in paragraphs:
            if len(current_chunk) + len(para) + 1 <= self.config.chunk_size:
                current_chunk += para + "\n"
            else:
                if current_chunk:
                    chunk_metadata = metadata.copy()
                    chunk_metadata["chunk_index"] = chunk_idx
                    chunks.append(TextChunk(content=current_chunk.strip(), metadata=chunk_metadata))
                    chunk_idx += 1
                current_chunk = para + "\n"

        # 添加最后一个块
        if current_chunk:
            chunk_metadata = metadata.copy()
            chunk_metadata["chunk_index"] = chunk_idx
            chunks.append(TextChunk(content=current_chunk.strip(), metadata=chunk_metadata))

        return chunks


def main():
    """测试文本分块"""
    from config import DEFAULT_CONFIG, RAW_DATA_DIR

    # 创建测试文档
    test_doc = Document(
        content="""
第一条　为了惩罚犯罪，保护人民，根据宪法，结合我国同犯罪作斗争的具体经验及实际情况，制定本法。

第二条　中华人民共和国刑法的任务，是用刑罚同一切犯罪行为作斗争，以保卫国家安全，保卫人民民主专政的政权和社会主义制度，保护国有财产和劳动群众集体所有的财产，保护公民私人所有的财产，保护公民的人身权利、民主权利和其他权利，维护社会秩序、经济秩序，保障社会主义建设事业的顺利进行。

第三条　法律明文规定为犯罪行为的，依照法律定罪处刑；法律没有明文规定为犯罪行为的，不得定罪处刑。
""",
        metadata={"file_name": "test.txt", "file_type": "txt"}
    )

    splitter = LegalTextSplitter(DEFAULT_CONFIG.text_splitter)
    chunks = splitter.split_documents([test_doc])

    print(f"\n生成的文本块数量: {len(chunks)}")
    for i, chunk in enumerate(chunks):
        print(f"\n--- 文本块 {i+1} ---")
        print(f"内容: {chunk.content}")
        print(f"元数据: {chunk.metadata}")


if __name__ == "__main__":
    main()
