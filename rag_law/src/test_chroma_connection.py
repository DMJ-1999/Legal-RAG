"""
Chroma连接测试脚本

这个脚本用于测试Chroma数据库连接是否正常工作，
包括基本的CRUD操作和错误处理。
"""

import sys
import os
from pathlib import Path

# 添加项目路径
project_path = Path(__file__).parent.parent
sys.path.append(str(project_path))

from src.chroma_client import ChromaDBManager
from config.chroma_config import ChromaConfig


def test_chroma_connection():
    """测试Chroma数据库连接"""
    print("开始测试Chroma数据库连接...")

    try:
        # 1. 创建配置
        config = ChromaConfig(
            collection_name="test_collection",
            persist_directory="./rag_law/chroma_test"
        )

        # 2. 初始化连接
        print("正在初始化Chroma连接...")
        chroma_manager = ChromaDBManager(**config.get_connection_params())
        print("✓ Chroma连接初始化成功")

        # 3. 测试集合信息获取
        print("正在获取集合信息...")
        info = chroma_manager.get_collection_info()
        print(f"✓ 集合信息: {info}")

        # 4. 测试文档添加
        print("正在测试文档添加...")
        test_docs = [
            "测试文档1：这是一条测试内容",
            "测试文档2：这是另一条测试内容"
        ]

        # 简单的测试嵌入向量（使用较小的维度便于测试）
        test_embeddings = [
            [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8] * 10,  # 80维向量
            [0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1] * 10   # 80维向量
        ]

        test_metadatas = [
            {"test": "true", "doc_id": 1},
            {"test": "true", "doc_id": 2}
        ]

        # 生成文档ID
        test_ids = ["test_doc_1", "test_doc_2"]

        doc_ids = chroma_manager.add_documents(
            documents=test_docs,
            embeddings=test_embeddings,
            metadatas=test_metadatas,
            ids=test_ids
        )
        print(f"✓ 成功添加 {len(doc_ids)} 个测试文档")

        # 5. 测试查询
        print("正在测试查询功能...")
        query_embedding = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8] * 10  # 与文档相同的维度
        results = chroma_manager.query(
            query_embedding=query_embedding,
            n_results=2
        )
        print(f"✓ 查询成功，返回 {len(results['documents'])} 个结果")

        # 6. 测试条件查询
        print("正在测试条件查询...")
        filtered_results = chroma_manager.query(
            query_embedding=query_embedding,
            n_results=1,
            where={"test": "true"}
        )
        print(f"✓ 条件查询成功，返回 {len(filtered_results['documents'])} 个结果")

        # 7. 测试文档删除
        print("正在测试文档删除...")
        chroma_manager.delete_documents(doc_ids[:1])
        print("✓ 成功删除测试文档")

        # 8. 验证删除
        remaining_count = chroma_manager.collection.count()
        print(f"✓ 剩余文档数量: {remaining_count}")

        print("\n🎉 所有测试通过！Chroma连接正常工作。")
        return True

    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

    finally:
        # 清理资源
        if 'chroma_manager' in locals():
            try:
                chroma_manager.close()
            except:
                pass


def test_environment_setup():
    """测试环境设置"""
    print("\n测试环境设置...")

    # 检查必要的目录
    required_dirs = [
        "./rag_law/chroma",
        "./rag_law/data",
        "./rag_law/text"
    ]

    for dir_path in required_dirs:
        path = Path(dir_path)
        if path.exists() and path.is_dir():
            print(f"✓ 目录存在: {dir_path}")
        else:
            try:
                path.mkdir(parents=True, exist_ok=True)
                print(f"✓ 创建目录: {dir_path}")
            except Exception as e:
                print(f"❌ 无法创建目录 {dir_path}: {e}")
                return False

    # 检查Python包
    required_packages = [
        'chromadb',
        'langchain_core'
    ]

    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ 包已安装: {package}")
        except ImportError:
            print(f"⚠ 包未安装: {package}")

    return True


def main():
    """主函数"""
    print("法律RAG系统 - Chroma连接测试")
    print("=" * 40)

    # 测试环境设置
    if not test_environment_setup():
        print("❌ 环境设置检查失败")
        return

    # 测试Chroma连接
    success = test_chroma_connection()

    if success:
        print("\n✅ Chroma连接测试全部通过！")
        print("\n下一步操作:")
        print("1. 运行 python src/chroma_example.py 查看更多示例")
        print("2. 安装更多依赖: pip install langchain sentence-transformers")
        print("3. 开始使用真实的法律文档数据")
    else:
        print("\n❌ Chroma连接测试失败，请检查错误信息")
        print("\n可能的问题:")
        print("- ChromaDB未正确安装")
        print("- 磁盘空间不足")
        print("- 权限问题")
        print("- 网络连接问题（如果使用远程Chroma）")


if __name__ == "__main__":
    main()
