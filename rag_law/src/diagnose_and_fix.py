"""
数据库存储诊断和修复脚本

这个脚本诊断为什么数据库为空，并提供解决方案。
"""

import sys
from pathlib import Path
import os

# 设置镜像
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

# 获取项目路径
project_path = Path(__file__).parent.parent
sys.path.insert(0, str(project_path))


def full_diagnosis():
    """完整诊断"""
    print("=" * 60)
    print("数据库存储问题诊断")
    print("=" * 60)

    # 1. 检查路径一致性
    print("\n1. 检查路径一致性...")
    print(f"项目路径: {project_path}")
    print(f"工作目录: {Path.cwd()}")

    chroma_path = project_path / "chroma"
    print(f"数据库路径: {chroma_path}")

    if chroma_path.exists():
        files = list(chroma_path.glob("*"))
        print(f"✓ chroma目录存在，包含 {len(files)} 个文件")
        for f in files[:10]:
            print(f"  - {f.name} ({f.stat().st_size} bytes)")
    else:
        print("❌ chroma目录不存在")

    # 2. 检查ChromaDB集合
    print("\n2. 检查所有ChromaDB集合...")
    try:
        import chromadb
        from chromadb.config import Settings

        client = chromadb.PersistentClient(
            path=str(chroma_path),
            settings=Settings(anonymized_telemetry=False, allow_reset=True)
        )

        collections = client.list_collections()
        print(f"\n找到 {len(collections)} 个集合:")

        for col in collections:
            count = col.count()
            print(f"\n集合: {col.name}")
            print(f"  文档数: {count}")

            if count > 0:
                # 显示文档示例
                results = col.get(limit=3)
                print(f"  示例文档:")
                for i, (doc_id, content) in enumerate(zip(results['ids'], results['documents'])):
                    preview = content[:60] + "..." if len(content) > 60 else content
                    print(f"    {i+1}. {preview}")

    except Exception as e:
        print(f"❌ 检查失败: {e}")
        import traceback
        traceback.print_exc()
        return

    # 3. 测试存储
    print("\n" + "=" * 60)
    print("3. 测试存储功能")
    print("=" * 60)

    test_choice = input("\n是否要测试存储一个简单文档? (y/n): ").strip().lower()

    if test_choice == 'y':
        test_storage(chroma_path)


def test_storage(chroma_path):
    """测试存储功能"""
    import chromadb
    from chromadb.config import Settings

    print("\n开始测试存储...")

    # 创建测试集合
    test_collection_name = "test_collection"

    try:
        client = chromadb.PersistentClient(
            path=str(chroma_path),
            settings=Settings(anonymized_telemetry=False, allow_reset=True)
        )

        # 删除已存在的测试集合
        try:
            client.delete_collection(test_collection_name)
        except:
            pass

        # 创建新集合
        collection = client.create_collection(
            name=test_collection_name,
            metadata={"test": "true"}
        )

        print(f"✓ 创建测试集合: {test_collection_name}")

        # 创建测试数据
        test_docs = [
            "这是第一个测试文档",
            "这是第二个测试文档",
            "这是第三个测试文档"
        ]

        test_embeddings = [
            [0.1, 0.2, 0.3, 0.4, 0.5] * 20,  # 100维向量
            [0.2, 0.3, 0.4, 0.5, 0.6] * 20,
            [0.3, 0.4, 0.5, 0.6, 0.7] * 20
        ]

        test_ids = ["test_1", "test_2", "test_3"]

        print("正在存储测试文档...")

        collection.add(
            documents=test_docs,
            embeddings=test_embeddings,
            ids=test_ids
        )

        print(f"✓ 成功存储 {len(test_docs)} 个测试文档")

        # 验证
        count = collection.count()
        print(f"✓ 集合中文档数: {count}")

        if count > 0:
            results = collection.get()
            print(f"✓ 能读取到 {len(results['ids'])} 个文档")

            print("\n测试文档内容:")
            for i, (doc_id, content) in enumerate(zip(results['ids'], results['documents'])):
                print(f"  {i+1}. ID: {doc_id}, 内容: {content}")

            print("\n✅ 测试成功！数据库存储功能正常")

            # 测试查询
            print("\n测试查询功能...")
            query_result = collection.query(
                query_embeddings=[test_embeddings[0]],
                n_results=2
            )
            print(f"✓ 查询成功，返回 {len(query_result['ids'][0])} 个结果")

        else:
            print("❌ 存储后文档数仍为0")

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()


def check_simple_store_log():
    """检查simple_store的执行情况"""
    print("\n" + "=" * 60)
    print("simple_store.py 执行情况检查")
    print("=" * 60)

    print("\n请确认以下几点:")
    print("1. 运行 simple_store.py 时是否有错误信息?")
    print("2. 是否看到了 '✓ 成功存储 X 个文档' 的消息?")
    print("3. text目录中是否有文档文件?")

    text_dir = project_path / "text"
    if text_dir.exists():
        files = list(text_dir.glob("*.docx")) + list(text_dir.glob("*.txt"))
        print(f"\ntext目录文件数: {len(files)}")
        for f in files:
            print(f"  - {f.name}")
    else:
        print(f"\n❌ text目录不存在: {text_dir}")


def fix_and_store():
    """修复并重新存储"""
    print("\n" + "=" * 60)
    print("修复并重新存储")
    print("=" * 60)

    # 检查text目录
    text_dir = project_path / "text"
    if not text_dir.exists():
        text_dir.mkdir(parents=True)
        print(f"✓ 创建text目录: {text_dir}")

    files = list(text_dir.glob("*.docx")) + list(text_dir.glob("*.txt"))

    if not files:
        print("\n❌ text目录为空")
        print("请先将Word文档(.docx)或文本文件(.txt)放入text目录")
        print(f"目录位置: {text_dir}")
        return

    print(f"\n找到 {len(files)} 个文档文件")

    # 运行存储
    print("\n开始处理和存储...")
    try:
        import chromadb
        from chromadb.config import Settings

        chroma_path = project_path / "chroma"

        client = chromadb.PersistentClient(
            path=str(chroma_path),
            settings=Settings(anonymized_telemetry=False, allow_reset=True)
        )

        # 删除旧集合
        try:
            client.delete_collection("legal_documents")
            print("✓ 删除旧集合")
        except:
            pass

        # 创建新集合
        collection = client.create_collection(
            name="legal_documents",
            metadata={"description": "法律文档向量数据库"}
        )

        all_docs = []
        all_texts = []
        all_embeddings = []
        all_ids = []

        for file_path in files:
            print(f"\n处理: {file_path.name}")

            try:
                # 读取文件
                if file_path.suffix == '.txt':
                    with open(file_path, 'r', encoding='utf-8') as f:
                        text = f.read()
                elif file_path.suffix == '.docx':
                    from docx import Document as DocxDocument
                    doc = DocxDocument(str(file_path))
                    text = '\n\n'.join([p.text for p in doc.paragraphs if p.text.strip()])
                else:
                    continue

                # 简单分块
                paragraphs = [p.strip() for p in text.split('\n\n') if p.strip() and len(p.strip()) > 50]

                print(f"  提取了 {len(paragraphs)} 个段落")

                # 创建嵌入（简单方法）
                import re
                from collections import Counter

                for i, para in enumerate(paragraphs):
                    # 创建简单的嵌入向量
                    words = re.findall(r'[一-鿿]+|[a-zA-Z]+', para.lower())
                    word_set = set(words[:100])  # 限制词数

                    # 创建向量（100维）
                    embedding = [0.0] * 100
                    for j, word in enumerate(word_set):
                        if j < 100:
                            embedding[j] = hash(word) % 100 / 100.0

                    all_docs.append({
                        "id": f"{file_path.stem}_{i}",
                        "text": para,
                        "metadata": {
                            "file_name": file_path.name,
                            "chunk_index": i
                        }
                    })
                    all_texts.append(para)
                    all_embeddings.append(embedding)
                    all_ids.append(f"{file_path.stem}_{i}")

            except Exception as e:
                print(f"  ❌ 处理失败: {e}")
                continue

        if all_docs:
            print(f"\n总共 {len(all_docs)} 个文档块")

            # 存储
            collection.add(
                documents=all_texts,
                embeddings=all_embeddings,
                metadatas=[d["metadata"] for d in all_docs],
                ids=all_ids
            )

            count = collection.count()
            print(f"✓ 存储完成，文档数: {count}")

            # 验证
            results = collection.get(limit=3)
            print("\n示例文档:")
            for i, content in enumerate(results['documents']):
                preview = content[:80] + "..." if len(content) > 80 else content
                print(f"  {i+1}. {preview}")

            print("\n✅ 存储成功！")

        else:
            print("\n❌ 没有生成文档")

    except Exception as e:
        print(f"\n❌ 存储失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("\n选择操作:")
    print("1. 完整诊断")
    print("2. 测试存储功能")
    print("3. 检查simple_store执行情况")
    print("4. 修复并重新存储")

    choice = input("\n请选择 (1-4, 默认1): ").strip() or "1"

    if choice == "1":
        full_diagnosis()
    elif choice == "2":
        chroma_path = project_path / "chroma"
        test_storage(chroma_path)
    elif choice == "3":
        check_simple_store_log()
    elif choice == "4":
        fix_and_store()