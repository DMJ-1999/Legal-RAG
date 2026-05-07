"""
Chroma数据库配置文件

这个模块定义了Chroma数据库连接的各种配置选项，
支持本地持久化和远程HTTP连接两种模式。
"""

import os
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class ChromaConfig:
    """Chroma数据库配置类"""

    # 基本配置
    collection_name: str = "legal_documents"
    persist_directory: str = "./rag_law/chroma"

    # HTTP连接配置（可选）
    host: Optional[str] = None
    port: Optional[int] = None
    use_http: bool = False

    # 性能配置
    batch_size: int = 100
    max_connections: int = 10

    # 元数据配置
    collection_metadata: Optional[Dict[str, Any]] = None

    def __post_init__(self):
        """初始化后处理"""
        if self.collection_metadata is None:
            self.collection_metadata = {
                "description": "法律文档向量数据库",
                "created_by": "legal_rag_system",
                "hnsw:space": "cosine",
                "hnsw:construction_ef": 100,
                "hnsw:search_ef": 10
            }

    @classmethod
    def from_env(cls) -> 'ChromaConfig':
        """从环境变量创建配置"""
        return cls(
            collection_name=os.getenv('CHROMA_COLLECTION_NAME', 'legal_documents'),
            persist_directory=os.getenv('CHROMA_PERSIST_DIR', './rag_law/chroma'),
            host=os.getenv('CHROMA_HOST'),
            port=int(os.getenv('CHROMA_PORT', 0)) if os.getenv('CHROMA_PORT') else None,
            use_http=os.getenv('CHROMA_USE_HTTP', 'false').lower() == 'true',
            batch_size=int(os.getenv('CHROMA_BATCH_SIZE', 100)),
            max_connections=int(os.getenv('CHROMA_MAX_CONNECTIONS', 10))
        )

    @classmethod
    def local_dev(cls) -> 'ChromaConfig':
        """本地开发环境配置"""
        return cls(
            collection_name="legal_dev",
            persist_directory="./rag_law/chroma_dev",
            use_http=False,
            batch_size=50
        )

    @classmethod
    def production(cls) -> 'ChromaConfig':
        """生产环境配置"""
        return cls(
            collection_name="legal_production",
            persist_directory="/data/legal_rag/chroma",
            use_http=True,
            host="chroma-server.example.com",
            port=8000,
            batch_size=200,
            max_connections=20
        )

    def get_connection_params(self) -> Dict[str, Any]:
        """获取连接参数字典"""
        return {
            'collection_name': self.collection_name,
            'persist_directory': self.persist_directory,
            'host': self.host,
            'port': self.port,
            'use_http': self.use_http
        }


# 预定义配置实例
CONFIG_LOCAL = ChromaConfig.local_dev()
CONFIG_PRODUCTION = ChromaConfig.production()
CONFIG_DEFAULT = ChromaConfig()
