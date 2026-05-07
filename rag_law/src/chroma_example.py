"""
Chroma数据库使用示例

这个脚本展示了如何使用ChromaDBManager和LangChainChromaWrapper
来管理法律文档的向量存储和检索。
"""

import os
import sys
from pathlib import Path

# 添加项目路径到Python路径
project_path = Path(__file__).parent.parent
sys.path.append(str(project_path))

from src.chroma_client import ChromaDBManager, LangChainChromaWrapper
from config.chroma_config import ChromaConfig

try:
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_core.documents import Document
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    EMBEDDINGS_AVAILABLE = False
    print("警告: 未安装LangChain embeddings，部分功能受限")


def create_sample_legal_documents():
    """创建示例法律文档"""
    return [
        {
            "content": "《中华人民共和国民法典》第一条：为了保护民事主体的合法权益，调整民事关系，维护社会和经济秩序，适应中国特色社会主义发展要求，弘扬社会主义核心价值观，根据宪法，制定本法。",
            "metadata": {
                "law": "民法典",
                "article": 1,
                "type": "civil",
                "source": "中华人民共和国民法典",
                "year": 2020
            }
        },
        {
            "content": "《中华人民共和国刑法》第一条：为了惩罚犯罪，保护人民，根据宪法，结合我国同犯罪作斗争的具体经验及实际情况，制定本法。",
            "metadata": {
                "law": "刑法",
                "article": 1,
                "type": "criminal",
                "source": "中华人民共和国刑法",
                "year": 1997
            }
        },
        {
            "content": "《中华人民共和国合同法》第一条：为了保护合同当事人的合法权益，维护社会经济秩序，促进社会主义现代化建设，制定本法。",
            "metadata": {
                "law": "合同法",
                "article": 1,
                "type": "contract",
                "source": "中华人民共和国合同法",
                "year": 1999
            }
        },
        {
            "content": "《中华人民共和国公司法》第一条：为了规范公司的组织和行为，保护公司、股东和债权人的合法权益，维护社会经济秩序，促进社会主义市场经济的发展，制定本法。",
            "metadata": {
                "law": "公司法",
                "article": 1,
                "type": "corporate",
                "source": "中华人民共和国公司法",
                "year": 2005
            }
        },
        {
            "content": "《中华人民共和国劳动法》第一条：为了保护劳动者的合法权益，调整劳动关系，建立和维护适应社会主义市场经济的劳动制度，促进经济发展和社会进步，根据宪法，制定本法。",
            "metadata": {
                "law": "劳动法",
                "article": 1,
                "type": "labor",
                "source": "中华人民共和国劳动法",
                "year": 1994
            }
        }
    ]


def demo_basic_chroma_operations():
    """演示基本的Chroma操作"""
    print("=== 基本Chroma操作演示 ===")

    # 1. 创建配置
    config = ChromaConfig(
        collection_name="legal_demo",
        persist_directory="./rag_law/chroma_demo"
    )

    # 2. 初始化Chroma管理器
    chroma_manager = ChromaDBManager(**config.get_connection_params())

    try:
        # 3. 获取集合信息
        info = chroma_manager.get_collection_info()
        print(f"集合信息: {info}")

        # 4. 创建示例文档
        sample_docs = create_sample_legal_documents()

        # 5. 模拟嵌入向量（实际使用时应使用真实的嵌入模型）
        # 这里使用简单的模拟向量，实际项目中应使用sentence-transformers等
        doc_texts = [doc["content"] for doc in sample_docs]
        doc_metadatas = [doc["metadata"] for doc in sample_docs]

        # 模拟384维嵌入向量（与all-MiniLM-L6-v2模型维度一致）
        import random
        doc_embeddings = [[random.uniform(-1, 1) for _ in range(384)] for _ in sample_docs]

        # 6. 添加文档
        doc_ids = chroma_manager.add_documents(
            documents=doc_texts,
            embeddings=doc_embeddings,
            metadatas=doc_metadatas
        )
        print(f"成功添加 {len(doc_ids)} 个法律文档")

        # 7. 查询示例
        query_embedding = [random.uniform(-1, 1) for _ in range(384)]
        results = chroma_manager.query(
            query_embedding=query_embedding,
            n_results=3
        )

        print(f"\n查询结果:")
        for i, (doc_id, doc, metadata, distance) in enumerate(zip(
            results["ids"], results["documents"], results["metadatas"], results["distances"]
        )):
            print(f"{i+1}. ID: {doc_id}")
            print(f"   相似度: {1 - distance:.4f}")
            print(f"   法律: {metadata.get('law', '未知')}")
            print(f"   内容: {doc[:100]}...")
            print()

        # 8. 条件查询示例
        print("条件查询（只查询民法典相关文档）:")
        civil_results = chroma_manager.query(
            query_embedding=query_embedding,
            n_results=2,
            where={"law": "民法典"}
        )

        for doc in civil_results["documents"]:
            print(f"- {doc[:80]}...")

    except Exception as e:
        print(f"操作失败: {e}")

    finally:
        chroma_manager.close()


def demo_langchain_integration():
    """演示与LangChain的集成"""
    if not EMBEDDINGS_AVAILABLE:
        print("跳过LangChain集成演示（缺少必要的包）")
        return

    print("\n=== LangChain集成演示 ===")

    try:
        # 1. 初始化嵌入模型
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'}
        )

        # 2. 创建Chroma管理器
        config = ChromaConfig(
            collection_name="legal_langchain_demo",
            persist_directory="./rag_law/chroma_langchain"
        )

        chroma_manager = ChromaDBManager(**config.get_connection_params())

        # 3. 创建LangChain包装器
        langchain_chroma = LangChainChromaWrapper(chroma_manager, embeddings)

        # 4. 创建LangChain文档
        sample_docs = create_sample_legal_documents()
        langchain_docs = [
            Document(
                page_content=doc["content"],
                metadata=doc["metadata"]
            ) for doc in sample_docs
        ]

        # 5. 添加文档
        doc_ids = langchain_chroma.add_documents(langchain_docs)
        print(f"成功添加 {len(doc_ids)} 个文档到LangChain Chroma")

        # 6. 相似性搜索
        query = "保护民事主体合法权益的法律"
        similar_docs = langchain_chroma.similarity_search(query, k=3)

        print(f"\n查询: '{query}'")
        print("相似文档:")
        for i, doc in enumerate(similar_docs):
            print(f"{i+1}. 来源: {doc.metadata.get('law', '未知')}")
            print(f"   内容: {doc.page_content[:100]}...")
            print()

        # 7. 作为检索器使用
        retriever = langchain_chroma.as_retriever(search_kwargs={"k": 2})
        retrieved_docs = retriever.get_relevant_documents("刑法相关条款")

        print("作为检索器查询结果:")
        for doc in retrieved_docs:
            print(f"- {doc.page_content[:80]}...")

    except Exception as e:
        print(f"LangChain集成演示失败: {e}")

    finally:
        if 'chroma_manager' in locals():
            chroma_manager.close()


def demo_environment_configs():
    """演示不同环境的配置"""
    print("\n=== 环境配置演示 ===")

    # 1. 默认配置
    default_config = ChromaConfig()
    print(f"默认配置: {default_config.get_connection_params()}")

    # 2. 本地开发配置
    dev_config = ChromaConfig.local_dev()
    print(f"开发配置: {dev_config.get_connection_params()}")

    # 3. 生产环境配置
    prod_config = ChromaConfig.production()
    print(f"生产配置: {prod_config.get_connection_params()}")

    # 4. 从环境变量创建配置
    # 设置一些环境变量用于演示
    os.environ['CHROMA_COLLECTION_NAME'] = 'env_test_collection'
    os.environ['CHROMA_USE_HTTP'] = 'true'

    env_config = ChromaConfig.from_env()
    print(f"环境变量配置: {env_config.get_connection_params()}")


if __name__ == "__main__":
    print("法律RAG系统 - Chroma数据库使用示例")
    print("=" * 50)

    # 运行各种演示
    demo_basic_chroma_operations()
    demo_langchain_integration()
    demo_environment_configs()

    print("\n演示完成！")
    print("\n下一步建议:")
    print("1. 安装必要的依赖: pip install chromadb langchain sentence-transformers")
    print("2. 使用真实的嵌入模型替换模拟向量")
    print("3. 集成到完整的RAG流程中")
    print("4. 根据实际需求调整配置参数")