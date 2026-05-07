"""
独立版 - 文档存储到ChromaDB（无导入依赖问题）

这个脚本完全独立，不需要从其他模块导入。
直接运行即可存储文档到数据库。
"""

# 第一步：设置镜像
import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

import sys
from pathlib import Path
from typing import List, Optional, Dict, Any

# 获取项目路径
project_path = Path(__file__).parent.parent
sys.path.insert(0, str(project_path))


def simple_store_documents():
    """简单存储文档到ChromaDB"""

    print("=" * 60)
    print("法律文档存储到ChromaDB")
    print("=" * 60)

    # 1. 检查text目录
    print("\n步骤1: 检查文档...")
    text_dir = project_path / "text"

    if not text_dir.exists():
        print(f"❌ text目录不存在: {text_dir}")
        print("\n创建text目录...")
        text_dir.mkdir(parents=True, exist_ok=True)
        print(f"✓ 已创建: {text_dir}")
        print("\n请将您的Word文档(.docx)放入text目录，然后重新运行此脚本")
        return

    # 查找文档
    files = list(text_dir.glob("*.docx")) + list(text_dir.glob("*.txt"))

    if not files:
        print(f"❌ text目录中没有找到文档")
        print(f"目录位置: {text_dir}")
        print("\n请将Word文档(.docx)或文本文件(.txt)放入text目录")
        return

    print(f"✓ 找到 {len(files)} 个文档:")
    for f in files:
        print(f"  - {f.name}")

    # 2. 导入必要模块
    print("\n步骤2: 加载依赖...")

    try:
        from langchain_core.documents import Document
        print("✓ langchain_core")
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请运行: pip install langchain-core")
        return

    try:
        import chromadb
        from chromadb.config import Settings
        print("✓ chromadb")
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请运行: pip install chromadb")
        return

    try:
        from langchain_community.embeddings import HuggingFaceEmbeddings
        print("✓ sentence-transformers")
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请运行: pip install sentence-transformers langchain-community")
        return

    # 3. 初始化ChromaDB
    print("\n步骤3: 初始化ChromaDB...")

    persist_dir = str(project_path / "chroma")
    Path(persist_dir).mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(
        path=persist_dir,
        settings=Settings(
            anonymized_telemetry=False,
            allow_reset=True
        )
    )

    collection_name = "legal_documents"
    collections = [col.name for col in client.list_collections()]

    if collection_name in collections:
        collection = client.get_collection(collection_name)
        print(f"✓ 使用现有集合: {collection_name}")
    else:
        collection = client.create_collection(
            name=collection_name,
            metadata={
                "description": "法律文档向量数据库",
                "created_by": "legal_rag_system"
            }
        )
        print(f"✓ 创建新集合: {collection_name}")

    # 4. 加载嵌入模型
    print("\n步骤4: 加载嵌入模型...")
    print("这可能需要几分钟（首次运行会下载模型）...")

    try:
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'}
        )
        print("✓ 嵌入模型加载成功")

    except Exception as e:
        print(f"⚠ 嵌入模型加载失败: {e}")
        print("\n使用离线模式...")
        embeddings = None

    # 5. 处理文档
    print("\n步骤5: 处理文档...")

    all_documents = []
    all_texts = []

    for file_path in files:
        print(f"\n处理: {file_path.name}")

        try:
            # 读取文件
            if file_path.suffix.lower() == '.txt':
                with open(file_path, 'r', encoding='utf-8') as f:
                    text = f.read()
            elif file_path.suffix.lower() == '.docx':
                # 尝试读取Word文档
                try:
                    from docx import Document as DocxDocument
                    doc = DocxDocument(str(file_path))
                    text = '\n\n'.join([p.text for p in doc.paragraphs if p.text.strip()])
                    print(f"  ✓ Word文档读取成功")
                except ImportError:
                    print(f"  ⚠ 无法读取Word文档（缺少python-docx）")
                    continue
            else:
                continue

            # 简单分块（按段落）
            paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]

            for i, para in enumerate(paragraphs):
                if len(para) < 50:  # 跳过过短的段落
                    continue

                doc = Document(
                    page_content=para,
                    metadata={
                        "file_name": file_path.name,
                        "file_type": file_path.suffix[1:],
                        "chunk_index": i,
                        "source": "legal_document"
                    }
                )
                all_documents.append(doc)
                all_texts.append(para)

            print(f"  ✓ 生成 {len(paragraphs)} 个段落")

        except Exception as e:
            print(f"  ❌ 处理失败: {e}")
            continue

    if not all_documents:
        print("\n❌ 没有生成任何文档")
        return

    print(f"\n总共生成 {len(all_documents)} 个文档块")

    # 6. 创建嵌入向量
    print("\n步骤6: 创建嵌入向量...")

    if embeddings:
        try:
            print("正在向量化（可能需要几分钟）...")
            embedding_vectors = embeddings.embed_documents(all_texts)
            print(f"✓ 成功创建 {len(embedding_vectors)} 个向量")
        except Exception as e:
            print(f"❌ 向量化失败: {e}")
            return
    else:
        # 使用简单的嵌入方法
        print("使用简单嵌入方法...")
        embedding_vectors = create_simple_embeddings(all_texts)
        print(f"✓ 创建了 {len(embedding_vectors)} 个简单向量")

    # 7. 存储到数据库
    print("\n步骤7: 存储到数据库...")

    try:
        # 生成ID
        doc_ids = [f"doc_{i}_{hash(text)}" for i, text in enumerate(all_texts)]

        # 添加到集合
        collection.add(
            documents=all_texts,
            embeddings=embedding_vectors,
            metadatas=[doc.metadata for doc in all_documents],
            ids=doc_ids
        )

        print(f"✓ 成功存储 {len(doc_ids)} 个文档")

    except Exception as e:
        print(f"❌ 存储失败: {e}")
        import traceback
        traceback.print_exc()
        return

    # 8. 验证
    print("\n步骤8: 验证存储...")

    count = collection.count()
    print(f"✓ 数据库文档总数: {count}")

    # 显示几个示例
    print("\n示例文档:")
    results = collection.get(limit=3)
    for i, (doc_id, content) in enumerate(zip(results['ids'], results['documents'])):
        preview = content[:80] + "..." if len(content) > 80 else content
        print(f"  {i+1}. {preview}")

    print("\n" + "=" * 60)
    print("✅ 存储完成！")
    print("=" * 60)
    print("\n现在您可以:")
    print("  1. 查看数据库: python src/quick_view_db.py")
    print("  2. 添加更多文档")
    print("  3. 进行相似性搜索")


def create_simple_embeddings(texts: List[str]) -> List[List[float]]:
    """创建简单的嵌入向量（备用方案）"""
    import re
    from collections import Counter

    # 构建词汇表
    vocab = set()
    for text in texts:
        words = re.findall(r'[一-鿿]+|[a-zA-Z]+', text.lower())
        vocab.update(words)

    vocab_list = sorted(list(vocab))[:384]  # 限制维度
    vocab_dict = {word: i for i, word in enumerate(vocab_list)}

    embeddings = []
    for text in texts:
        words = re.findall(r'[一-鿿]+|[a-zA-Z]+', text.lower())
        word_counts = Counter(words)

        # 创建向量
        vector = [0.0] * len(vocab_list)
        for word, count in word_counts.items():
            if word in vocab_dict:
                vector[vocab_dict[word]] = count / len(words) if words else 0

        # 归一化
        norm = sum(x * x for x in vector) ** 0.5
        if norm > 0:
            vector = [x / norm for x in vector]

        embeddings.append(vector)

    return embeddings


if __name__ == "__main__":
    try:
        simple_store_documents()
    except KeyboardInterrupt:
        print("\n\n用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()