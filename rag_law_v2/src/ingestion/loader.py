"""
文档加载器

支持加载多种格式的法律文档
"""

import os
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class Document:
    """文档数据类"""
    content: str
    metadata: Dict[str, Any]

    def __repr__(self):
        return f"Document(content={self.content[:50]}..., metadata={self.metadata})"


class DocumentLoader:
    """文档加载器"""

    def __init__(self, data_dir: Path):
        """
        初始化文档加载器

        Args:
            data_dir: 数据目录路径
        """
        self.data_dir = Path(data_dir)
        if not self.data_dir.exists():
            self.data_dir.mkdir(parents=True, exist_ok=True)

    def load_documents(self) -> List[Document]:
        """
        加载所有文档

        Returns:
            文档列表
        """
        documents = []

        # 遍历数据目录
        for file_path in self.data_dir.rglob("*"):
            if file_path.is_file():
                try:
                    # 根据文件扩展名选择加载方式
                    suffix = file_path.suffix.lower()
                    if suffix == ".docx":
                        docs = self._load_docx(file_path)
                    elif suffix == ".txt":
                        docs = self._load_txt(file_path)
                    elif suffix == ".pdf":
                        docs = self._load_pdf(file_path)
                    else:
                        print(f"⚠ 不支持的文件格式: {file_path}")
                        continue

                    documents.extend(docs)
                    print(f"✓ 加载文档: {file_path.name} ({len(docs)} 个片段)")

                except Exception as e:
                    print(f"❌ 加载文档失败 {file_path.name}: {e}")

        print(f"\n总共加载 {len(documents)} 个文档片段")
        return documents

    def _load_docx(self, file_path: Path) -> List[Document]:
        """加载Word文档"""
        try:
            from docx import Document as DocxDocument
        except ImportError:
            print("❌ 未安装python-docx库，请运行: pip install python-docx")
            return []

        doc = DocxDocument(str(file_path))
        full_text = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])

        if not full_text.strip():
            return []

        return [Document(
            content=full_text,
            metadata={
                "file_name": file_path.name,
                "file_path": str(file_path),
                "file_type": "docx"
            }
        )]

    def _load_txt(self, file_path: Path) -> List[Document]:
        """加载文本文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='gbk') as f:
                content = f.read()

        if not content.strip():
            return []

        return [Document(
            content=content,
            metadata={
                "file_name": file_path.name,
                "file_path": str(file_path),
                "file_type": "txt"
            }
        )]

    def _load_pdf(self, file_path: Path) -> List[Document]:
        """加载PDF文件"""
        try:
            import fitz  # PyMuPDF
        except ImportError:
            print("❌ 未安装PyMuPDF库，请运行: pip install PyMuPDF")
            return []

        doc = fitz.open(str(file_path))
        full_text = ""
        for page in doc:
            full_text += page.get_text()

        if not full_text.strip():
            return []

        return [Document(
            content=full_text,
            metadata={
                "file_name": file_path.name,
                "file_path": str(file_path),
                "file_type": "pdf"
            }
        )]


def main():
    """测试文档加载"""
    from config import RAW_DATA_DIR

    loader = DocumentLoader(RAW_DATA_DIR)
    documents = loader.load_documents()

    print(f"\n加载的文档数量: {len(documents)}")
    if documents:
        print(f"\n第一个文档示例:")
        print(f"内容: {documents[0].content[:200]}...")
        print(f"元数据: {documents[0].metadata}")


if __name__ == "__main__":
    main()
