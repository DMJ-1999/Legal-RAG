"""
导入测试脚本

验证所有模块是否能正确导入
"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("=" * 60)
print("导入测试")
print("=" * 60)

errors = []

# 测试配置模块
try:
    print("\n测试配置模块...")
    from config import DEFAULT_CONFIG, RAGConfig
    print("  ✓ 配置模块导入成功")
except Exception as e:
    errors.append(f"配置模块导入失败: {e}")
    print(f"  ❌ 配置模块导入失败: {e}")

# 测试数据摄入模块
try:
    print("\n测试数据摄入模块...")
    from src.ingestion.loader import DocumentLoader, Document
    from src.ingestion.splitter import LegalTextSplitter, TextChunk
    from src.ingestion.embedder import EmbeddingModel
    print("  ✓ 数据摄入模块导入成功")
except Exception as e:
    errors.append(f"数据摄入模块导入失败: {e}")
    print(f"  ❌ 数据摄入模块导入失败: {e}")

# 测试检索模块
try:
    print("\n测试检索模块...")
    from src.retrieval.vector_store import VectorStore
    from src.retrieval.retriever import LegalRetriever
    print("  ✓ 检索模块导入成功")
except Exception as e:
    errors.append(f"检索模块导入失败: {e}")
    print(f"  ❌ 检索模块导入失败: {e}")

# 测试生成模块
try:
    print("\n测试生成模块...")
    from src.generation.llm import QwenLLM
    print("  ✓ 生成模块导入成功")
except Exception as e:
    errors.append(f"生成模块导入失败: {e}")
    print(f"  ❌ 生成模块导入失败: {e}")

# 测试RAG模块
try:
    print("\n测试RAG模块...")
    from src.rag.pipeline import LegalRAGPipeline
    print("  ✓ RAG模块导入成功")
except Exception as e:
    errors.append(f"RAG模块导入失败: {e}")
    print(f"  ❌ RAG模块导入失败: {e}")

# 显示结果
print("\n" + "=" * 60)
if errors:
    print("❌ 导入测试失败")
    print("=" * 60)
    for error in errors:
        print(f"  - {error}")
else:
    print("✅ 所有模块导入成功")
    print("=" * 60)
    print("\n现在可以运行:")
    print("  python ingest.py  # 导入数据")
    print("  python main.py    # 启动系统")
