"""
法律RAG系统完整演示

这个脚本展示了如何将文本处理和Chroma数据库集成，
创建一个完整的法律文档检索系统。
"""

import sys
import os
from pathlib import Path

# 添加项目路径
project_path = Path(__file__).parent.parent
sys.path.append(str(project_path))

from src.chroma_client import ChromaDBManager, LangChainChromaWrapper
from src.text_processor import LegalTextProcessor
from config.chroma_config import ChromaConfig

try:
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_core.documents import Document
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    EMBEDDINGS_AVAILABLE = False
    print("警告: 未安装LangChain embeddings，使用模拟嵌入")


def create_sample_legal_data():
    """创建示例法律数据"""

    legal_documents = [
        {
            "title": "中华人民共和国民法典（节选）",
            "content": """
            第一章 总则

            第一条 为了保护民事主体的合法权益，调整民事关系，维护社会和经济秩序，适应中国特色社会主义发展要求，弘扬社会主义核心价值观，根据宪法，制定本法。

            第二条 民法调整平等主体的自然人、法人和非法人组织之间的人身关系和财产关系。

            第三条 民事主体的人身权利、财产权利以及其他合法权益受法律保护，任何组织或者个人不得侵犯。

            第四条 中华人民共和国领域内的民事活动，适用中华人民共和国法律。法律对民事活动另有规定的，依照其规定。

            第五条 民事主体从事民事活动，应当遵循自愿原则，按照自己的意思设立、变更、终止民事法律关系。
            """,
            "metadata": {
                "law": "民法典",
                "chapter": "总则",
                "year": 2020,
                "type": "civil",
                "jurisdiction": "中国"
            }
        },
        {
            "title": "中华人民共和国刑法（节选）",
            "content": """
            第一章 刑法的任务、基本原则和适用范围

            第一条 为了惩罚犯罪，保护人民，根据宪法，结合我国同犯罪作斗争的具体经验及实际情况，制定本法。

            第二条 中华人民共和国刑法的任务，是用刑罚同一切犯罪行为作斗争，以保卫国家安全，保卫人民民主专政的政权和社会主义制度，保护国有财产和劳动群众集体所有的财产，保护公民私人所有的财产，保护公民的人身权利、民主权利和其他权利，维护社会秩序、经济秩序，保障社会主义建设事业的顺利进行。

            第三条 法律明文规定为犯罪行为的，依照法律定罪处刑；法律没有明文规定为犯罪行为的，不得定罪处刑。

            第四条 对任何人犯罪，在适用法律上一律平等。不允许任何人有超越法律的特权。
            """,
            "metadata": {
                "law": "刑法",
                "chapter": "总则",
                "year": 1997,
                "type": "criminal",
                "jurisdiction": "中国"
            }
        },
        {
            "title": "中华人民共和国合同法（节选）",
            "content": """
            第一章 一般规定

            第一条 为了保护合同当事人的合法权益，维护社会经济秩序，促进社会主义现代化建设，制定本法。

            第二条 本法所称合同是平等主体的自然人、法人、其他组织之间设立、变更、终止民事权利义务关系的协议。婚姻、收养、监护等有关身份关系的协议，适用其他法律的规定。

            第三条 合同当事人的法律地位平等，一方不得将自己的意志强加给另一方。

            第四条 当事人依法享有自愿订立合同的权利，任何单位和个人不得非法干预。

            第五条 当事人应当遵循公平原则确定各方的权利和义务。
            """,
            "metadata": {
                "law": "合同法",
                "chapter": "总则",
                "year": 1999,
                "type": "contract",
                "jurisdiction": "中国"
            }
        }
    ]

    return legal_documents


def demo_complete_legal_rag():
    """演示完整的法律RAG系统"""

    print("=== 法律RAG系统完整演示 ===")
    print("步骤 1: 初始化组件...")

    # 1. 初始化文本处理器
    text_processor = LegalTextProcessor(chunk_size=800, chunk_overlap=100)
    print("✓ 文本处理器初始化完成")

    # 2. 初始化Chroma数据库
    config = ChromaConfig(
        collection_name="legal_rag_demo",
        persist_directory="./rag_law/chroma_demo"
    )

    chroma_manager = ChromaDBManager(**config.get_connection_params())
    print("✓ Chroma数据库连接建立")

    try:
        # 3. 创建或获取嵌入模型
        if EMBEDDINGS_AVAILABLE:
            embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                model_kwargs={'device': 'cpu'}
            )
            langchain_chroma = LangChainChromaWrapper(chroma_manager, embeddings)
            print("✓ 使用真实嵌入模型")
        else:
            # 模拟嵌入函数（仅用于演示）
            class MockEmbeddings:
                def embed_documents(self, texts):
                    import random
                    return [[random.uniform(-1, 1) for _ in range(384)] for _ in texts]

                def embed_query(self, text):
                    import random
                    return [random.uniform(-1, 1) for _ in range(384)]

            embeddings = MockEmbeddings()
            print("⚠ 使用模拟嵌入（仅演示）")

        # 4. 准备示例数据
        print("\n步骤 2: 处理法律文档...")
        legal_docs = create_sample_legal_data()

        all_documents = []
        for doc_info in legal_docs:
            # 处理每个法律文档
            documents = text_processor.smart_split(doc_info["content"])

            # 添加文档级别的元数据
            for doc in documents:
                doc.metadata.update(doc_info["metadata"])
                doc.metadata["title"] = doc_info["title"]

            all_documents.extend(documents)
            print(f"✓ 处理完成: {doc_info['title']} -> {len(documents)} 个块")

        print(f"总共处理了 {len(all_documents)} 个文档块")

        # 5. 添加到向量数据库
        print("\n步骤 3: 添加到向量数据库...")

        if EMBEDDINGS_AVAILABLE:
            # 使用LangChain集成
            doc_ids = langchain_chroma.add_documents(all_documents)
            print(f"✓ 成功添加 {len(doc_ids)} 个文档到向量数据库")

            # 6. 演示查询
            print("\n步骤 4: 演示查询功能...")

            # 查询1: 民法典相关条款
            query1 = "保护民事主体合法权益"
            print(f"\n查询: '{query1}'")
            results1 = langchain_chroma.similarity_search(query1, k=3)

            for i, doc in enumerate(results1):
                print(f"{i+1}. [{doc.metadata.get('law', '未知')}] {doc.page_content[:100]}...")

            # 查询2: 刑法相关条款
            query2 = "犯罪行为的惩罚"
            print(f"\n查询: '{query2}'")
            results2 = langchain_chroma.similarity_search(query2, k=2)

            for i, doc in enumerate(results2):
                print(f"{i+1}. [{doc.metadata.get('law', '未知')}] {doc.page_content[:100]}...")

            # 查询3: 使用过滤器
            query3 = "合同当事人的权利"
            print(f"\n查询: '{query3}' (只搜索合同法)")
            results3 = langchain_chroma.similarity_search(
                query3, k=2, filter={"law": "合同法"}
            )

            for i, doc in enumerate(results3):
                print(f"{i+1}. {doc.page_content[:100]}...")

        else:
            # 使用基础Chroma功能（需要手动嵌入）
            print("⚠ 跳过向量数据库操作（缺少嵌入模型）")

        # 7. 展示数据库统计信息
        print("\n步骤 5: 数据库统计信息...")
        collection_info = chroma_manager.get_collection_info()
        print(f"集合名称: {collection_info['name']}")
        print(f"文档数量: {collection_info['count']}")
        print(f"持久化目录: {collection_info['persist_directory']}")

        print("\n🎉 法律RAG系统演示完成！")
        print("\n系统功能总结:")
        print("✓ 法律文档智能分块")
        print("✓ 向量数据库存储")
        print("✓ 相似性检索")
        print("✓ 元数据过滤")
        print("✓ 持久化存储")

    except Exception as e:
        print(f"❌ 演示过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        # 清理资源
        chroma_manager.close()


def demo_text_chunking_strategies():
    """演示不同的文本分块策略"""

    print("\n=== 文本分块策略演示 ===")

    # 示例文本
    sample_text = """
    第一条 为了保护民事主体的合法权益，调整民事关系，维护社会和经济秩序。

    第二条 民法调整平等主体的自然人、法人和非法人组织之间的人身关系和财产关系。

    第三条 民事主体的人身权利、财产权利以及其他合法权益受法律保护。

    第四条 中华人民共和国领域内的民事活动，适用中华人民共和国法律。
    """

    processor = LegalTextProcessor(chunk_size=300, chunk_overlap=50)

    print("原始文本:")
    print(sample_text)
    print("\n" + "="*50)

    # 1. 智能分块
    print("\n1. 智能分块:")
    docs = processor.smart_split(sample_text)
    for i, doc in enumerate(docs):
        print(f"块 {i+1} ({doc.metadata['chunk_type']}):")
        print(f"  内容: {doc.page_content}")
        print(f"  元数据: {doc.metadata}")
        print()

    # 2. 条款分块
    print("2. 条款分块:")
    docs = processor.split_by_legal_articles(sample_text)
    for i, doc in enumerate(docs):
        print(f"条款 {doc.metadata.get('article_number', 'N/A')}:")
        print(f"  内容: {doc.page_content}")
        print()

    # 3. 段落分块
    print("3. 段落分块:")
    docs = processor.split_by_paragraphs(sample_text)
    for i, doc in enumerate(docs):
        print(f"段落组 {i+1}:")
        print(f"  内容: {doc.page_content}")
        print()


def create_sample_legal_file():
    """创建一个示例法律文件用于演示"""

    sample_content = """
    中华人民共和国民法典（节选）

    第一编 总则

    第一章 基本规定

    第一条 为了保护民事主体的合法权益，调整民事关系，维护社会和经济秩序，适应中国特色社会主义发展要求，弘扬社会主义核心价值观，根据宪法，制定本法。

    第二条 民法调整平等主体的自然人、法人和非法人组织之间的人身关系和财产关系。

    第三条 民事主体的人身权利、财产权利以及其他合法权益受法律保护，任何组织或者个人不得侵犯。

    第四条 中华人民共和国领域内的民事活动，适用中华人民共和国法律。法律对民事活动另有规定的，依照其规定。

    第五条 民事主体从事民事活动，应当遵循自愿原则，按照自己的意思设立、变更、终止民事法律关系。

    第六条 民事主体从事民事活动，应当遵循公平原则，合理确定各方的权利和义务。

    第二章 自然人

    第一节 民事权利能力和民事行为能力

    第十三条 自然人从出生时起到死亡时止，具有民事权利能力，依法享有民事权利，承担民事义务。

    第十四条 自然人的民事权利能力一律平等。

    第十五条 自然人的出生时间和死亡时间，以出生证明、死亡证明记载的时间为准；没有出生证明、死亡证明的，以户籍登记或者其他有效身份登记记载的时间为准。有其他证据足以推翻以上记载时间的，以该证据证明的时间为准。
    """

    # 保存示例文件
    sample_file = Path("./rag_law/data/sample_law.txt")
    sample_file.parent.mkdir(parents=True, exist_ok=True)

    with open(sample_file, 'w', encoding='utf-8') as f:
        f.write(sample_content)

    print(f"✓ 创建示例文件: {sample_file}")
    return str(sample_file)


if __name__ == "__main__":
    print("法律RAG系统演示程序")
    print("=" * 50)

    # 创建示例文件
    sample_file = create_sample_legal_file()

    # 演示文本分块策略
    demo_text_chunking_strategies()

    # 演示完整的RAG系统
    demo_complete_legal_rag()

    print("\n演示总结:")
    print("1. 文本分块支持多种策略：条款、章节、段落、句子")
    print("2. Chroma数据库提供向量存储和相似性检索")
    print("3. 支持元数据过滤和条件查询")
    print("4. 完整的RAG流程：文档处理 -> 向量化 -> 存储 -> 检索")
    print("\n下一步建议:")
    print("1. 安装完整依赖: pip install -r requirements.txt")
    print("2. 准备真实法律文档数据")
    print("3. 调整分块参数以适应具体需求")
    print("4. 集成到Web应用或API服务")