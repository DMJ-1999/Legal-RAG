"""
数据摄入模块
"""

from .loader import DocumentLoader, Document
from .splitter import LegalTextSplitter, TextChunk
from .embedder import EmbeddingModel

__all__ = [
    "DocumentLoader",
    "Document",
    "LegalTextSplitter",
    "TextChunk",
    "EmbeddingModel",
]
