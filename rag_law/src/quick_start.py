"""
法律RAG系统快速开始指南

这个脚本提供了使用法律RAG系统的最简单方法，
包含安装、配置和使用的完整流程。
"""

import os
import sys
import subprocess
from pathlib import Path


def check_environment():
    """检查运行环境"""
    print("=== 环境检查 ===")

    # 检查Python版本
    import platform
    python_version = platform.python_version()
    print(f"Python版本: {python_version}")

    if sys.version_info < (3, 8):
        print("❌ Python版本过低，需要Python 3.8+")
        return False

    # 检查必要目录
    required_dirs = [
        "rag_law/chroma",
        "rag_law/data",
        "rag_law/text"
    ]

    for dir_path in required_dirs:
        if not Path(dir_path).exists():
            Path(dir_path).mkdir(parents=True, exist_ok=True)
            print(f"✓ 创建目录: {dir_path}")

    return True


def install_dependencies():
    """安装依赖包"""
    print("\n=== 安装依赖 ===")

    requirements_file = "rag_law/requirements.txt"

    if not Path(requirements_file).exists():
        print(f"❌ 找不到依赖文件: {requirements_file}")
        return False

    try:
        print("正在安装依赖包...")
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", requirements_file
        ], capture_output=True, text=True)

        if result.returncode == 0:
            print("✓ 依赖安装成功")
            return True
        else:
            print(f"❌ 依赖安装失败: {result.stderr}")
            return False

    except Exception as e:
        print(f"❌ 安装过程中出错: {e}")
        return False


def test_basic_functionality():
    """测试基本功能"""
    print("\n=== 基本功能测试 ===")

    try:
        # 测试ChromaDB
        try:
            import chromadb
            print("✓ ChromaDB导入成功")
        except ImportError:
            print("❌ ChromaDB未安装")
            return False

        # 测试LangChain核心
        try:
            from langchain_core.documents import Document
            print("✓ LangChain核心导入成功")
        except ImportError:
            print("❌ LangChain核心未安装")
            return False

        # 测试文本分块器
        try:
            from langchain_text_splitters import RecursiveCharacterTextSplitter
            print("✓ 文本分块器导入成功")
        except ImportError:
            print("❌ 文本分块器未安装")
            return False

        return True

    except Exception as e:
        print(f"❌ 功能测试失败: {e}")
        return False


def run_demo():
    """运行演示"""
    print("\n=== 运行演示 ===")

    # 检查演示文件
    demo_files = [
        "src/test_chroma_connection.py",
        "src/legal_rag_demo.py"
    ]

    for demo_file in demo_files:
        if not Path(demo_file).exists():
            print(f"❌ 找不到演示文件: {demo_file}")
            return False

    print("选择要运行的演示:")
    print("1. Chroma连接测试")
    print("2. 完整RAG演示")
    print("3. 两者都运行")

    choice = input("\n请输入选择 (1-3, 直接回车跳过): ").strip()

    if choice == "1":
        print("\n运行Chroma连接测试...")
        result = subprocess.run([sys.executable, "src/test_chroma_connection.py"])
        return result.returncode == 0

    elif choice == "2":
        print("\n运行完整RAG演示...")
        result = subprocess.run([sys.executable, "src/legal_rag_demo.py"])
        return result.returncode == 0

    elif choice == "3":
        print("\n运行Chroma连接测试...")
        result1 = subprocess.run([sys.executable, "src/test_chroma_connection.py"])

        print("\n运行完整RAG演示...")
        result2 = subprocess.run([sys.executable, "src/legal_rag_demo.py"])

        return result1.returncode == 0 and result2.returncode == 0

    else:
        print("跳过演示")
        return True


def create_sample_data():
    """创建示例数据"""
    print("\n=== 创建示例数据 ===")

    sample_data = """
    中华人民共和国民法典（示例）

    第一编 总则

    第一章 基本规定

    第一条 为了保护民事主体的合法权益，调整民事关系，维护社会和经济秩序，适应中国特色社会主义发展要求，弘扬社会主义核心价值观，根据宪法，制定本法。

    第二条 民法调整平等主体的自然人、法人和非法人组织之间的人身关系和财产关系。

    第三条 民事主体的人身权利、财产权利以及其他合法权益受法律保护，任何组织或者个人不得侵犯。

    第四条 中华人民共和国领域内的民事活动，适用中华人民共和国法律。法律对民事活动另有规定的，依照其规定。

    第五条 民事主体从事民事活动，应当遵循自愿原则，按照自己的意思设立、变更、终止民事法律关系。

    第六条 民事主体从事民事活动，应当遵循公平原则，合理确定各方的权利和义务。

    第七条 民事主体从事民事活动，应当遵循诚信原则，秉持诚实，恪守承诺。

    第八条 民事主体从事民事活动，不得违反法律，不得违背公序良俗。

    第九条 民事主体从事民事活动，应当有利于节约资源、保护生态环境。
    """

    sample_file = Path("rag_law/data/sample_civil_law.txt")
    with open(sample_file, 'w', encoding='utf-8') as f:
        f.write(sample_data)

    print(f"✓ 创建示例文件: {sample_file}")
    return str(sample_file)


def show_usage_examples():
    """显示使用示例"""
    print("\n=== 使用示例 ===")

    print("""
# 1. 基本使用
from src.chroma_client import ChromaDBManager
from config.chroma_config import ChromaConfig

# 创建配置
config = ChromaConfig(collection_name="my_legal_docs")

# 初始化管理器
chroma_manager = ChromaDBManager(**config.get_connection_params())

# 添加文档
chroma_manager.add_documents(
    documents=["法律文档内容..."],
    embeddings=[[0.1, 0.2, ...]],  # 嵌入向量
    metadatas=[{"law": "民法典", "article": 1}]
)

# 查询
results = chroma_manager.query(
    query_embedding=[0.1, 0.2, ...],
    n_results=5
)

# 关闭连接
chroma_manager.close()


# 2. 文本处理
from src.text_processor import LegalTextProcessor

# 创建处理器
processor = LegalTextProcessor(chunk_size=1000, chunk_overlap=200)

# 处理文件
documents = processor.process_file("legal_document.txt", split_strategy="auto")

# 智能分块
documents = processor.smart_split(legal_text)


# 3. 完整RAG流程
try:
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from src.chroma_client import LangChainChromaWrapper

    # 创建嵌入模型
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    # 创建LangChain Chroma
    langchain_chroma = LangChainChromaWrapper(chroma_manager, embeddings)

    # 添加文档
    doc_ids = langchain_chroma.add_documents(documents)

    # 相似性搜索
    results = langchain_chroma.similarity_search("查询文本", k=5)

    # 作为检索器
    retriever = langchain_chroma.as_retriever()
    relevant_docs = retriever.get_relevant_documents("法律问题")

except ImportError:
    print("需要安装 sentence-transformers")
""")


def show_next_steps():
    """显示后续步骤"""
    print("\n=== 后续步骤 ===")

    print("""
🎉 恭喜！您已经成功设置了法律RAG系统基础环境。

下一步建议:

1. **准备数据**
   - 收集法律文档（PDF、Word、文本格式）
   - 整理文档元数据（法律名称、条款号、年份等）
   - 考虑数据清洗和预处理

2. **优化配置**
   - 调整分块大小和重叠参数
   - 选择合适的嵌入模型
   - 配置生产环境参数

3. **扩展功能**
   - 添加Web界面或API
   - 实现用户查询接口
   - 添加结果排序和过滤
   - 集成更多法律数据源

4. **性能优化**
   - 使用GPU加速嵌入计算
   - 优化数据库索引
   - 实现缓存机制
   - 考虑分布式部署

5. **生产部署**
   - 配置远程Chroma服务器
   - 设置监控和日志
   - 实现数据备份
   - 考虑安全性配置

参考资源:
- ChromaDB文档: https://docs.trychroma.com/
- LangChain文档: https://python.langchain.com/
- Sentence Transformers: https://www.sbert.net/

项目文件说明:
- src/chroma_client.py: Chroma数据库管理器
- src/text_processor.py: 法律文本处理器
- src/legal_rag_demo.py: 完整演示程序
- config/chroma_config.py: 配置文件
- requirements.txt: 依赖包列表
- README.md: 详细文档
""")


def main():
    """主函数"""
    print("法律RAG系统 - 快速开始指南")
    print("=" * 50)

    # 1. 环境检查
    if not check_environment():
        print("❌ 环境检查失败，请解决问题后重试")
        return

    # 2. 安装依赖
    if not install_dependencies():
        print("❌ 依赖安装失败，请检查网络连接")
        return

    # 3. 功能测试
    if not test_basic_functionality():
        print("❌ 基本功能测试失败")
        return

    # 4. 创建示例数据
    create_sample_data()

    # 5. 运行演示
    run_demo()

    # 6. 显示使用示例
    show_usage_examples()

    # 7. 显示后续步骤
    show_next_steps()

    print("\n✅ 快速开始指南完成！")
    print("您现在可以开始使用法律RAG系统了。")


if __name__ == "__main__":
    main()