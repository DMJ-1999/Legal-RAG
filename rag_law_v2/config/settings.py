"""
RAG系统配置文件
"""

from pathlib import Path
from dataclasses import dataclass
from typing import Optional


# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"


@dataclass
class ChromaConfig:
    """ChromaDB配置"""
    persist_directory: str = str(PROJECT_ROOT / "chroma_db")
    collection_name: str = "legal_documents_v2"
    distance_metric: str = "cosine"  # cosine, l2, ip


@dataclass
class EmbeddingConfig:
    """嵌入模型配置"""
    # 使用更适合中文的模型
    model_name: str = "shibing624/text2vec-base-chinese"
    device: str = "cpu"
    # 备用模型（如果主模型加载失败）
    fallback_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


@dataclass
class TextSplitterConfig:
    """文本分块配置"""
    # 按法律条文分块
    chunk_size: int = 500  # 每个块最大字符数
    chunk_overlap: int = 50  # 块之间的重叠字符数
    # 法律文档特殊处理
    split_by_article: bool = True  # 按条文分块
    preserve_structure: bool = True  # 保持文档结构


@dataclass
class RetrievalConfig:
    """检索配置"""
    top_k: int = 5  # 检索文档数量
    min_similarity: float = 0.15  # 最小相似度阈值（降低到15%以获取更多结果）
    # 混合检索参数
    use_keyword_search: bool = True  # 是否使用关键词检索
    keyword_weight: float = 0.3  # 关键词检索权重


@dataclass
class LLMConfig:
    """LLM配置"""
    api_key: str = "sk-c427cc4e4aa04fc3854019a3e1e747e0"
    model: str = "qwen-plus"  # qwen-turbo, qwen-plus, qwen-max
    temperature: float = 0.7
    max_tokens: int = 2000
    api_url: str = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"


@dataclass
class RAGConfig:
    """RAG系统总配置"""
    chroma: ChromaConfig = None
    embedding: EmbeddingConfig = None
    text_splitter: TextSplitterConfig = None
    retrieval: RetrievalConfig = None
    llm: LLMConfig = None

    def __post_init__(self):
        if self.chroma is None:
            self.chroma = ChromaConfig()
        if self.embedding is None:
            self.embedding = EmbeddingConfig()
        if self.text_splitter is None:
            self.text_splitter = TextSplitterConfig()
        if self.retrieval is None:
            self.retrieval = RetrievalConfig()
        if self.llm is None:
            self.llm = LLMConfig()


# 默认配置
DEFAULT_CONFIG = RAGConfig()
