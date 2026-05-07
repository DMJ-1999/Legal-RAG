"""
RAG系统启动脚本

快速启动法律RAG问答系统。
"""

import os
import sys
from pathlib import Path

# 添加项目路径
project_path = Path(__file__).parent.parent
sys.path.insert(0, str(project_path))

# 设置镜像
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'


def check_environment():
    """检查环境配置"""
    print("=" * 60)
    print("环境检查")
    print("=" * 60)

    issues = []

    # 1. 检查API密钥（环境变量或代码中的默认值）
    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        # 检查代码中是否有默认API密钥
        print("⚠ 未设置DASHSCOPE_API_KEY环境变量，将使用代码中的默认密钥")
    else:
        print("✓ API密钥已设置")

    # 2. 检查数据库
    chroma_path = project_path / "chroma"
    if not chroma_path.exists():
        issues.append("❌ ChromaDB数据库不存在")
    else:
        print(f"✓ 数据库路径: {chroma_path}")

        # 检查文档数量
        try:
            import chromadb
            from chromadb.config import Settings

            client = chromadb.PersistentClient(
                path=str(chroma_path),
                settings=Settings(anonymized_telemetry=False)
            )

            collections = client.list_collections()
            if collections:
                for col in collections:
                    count = col.count()
                    print(f"✓ 集合 {col.name}: {count} 个文档")
            else:
                issues.append("❌ 数据库中没有集合")

        except Exception as e:
            issues.append(f"❌ 数据库连接失败: {e}")

    # 3. 检查依赖
    try:
        import requests
        print("✓ requests")
    except ImportError:
        issues.append("❌ 缺少 requests 库")

    try:
        import langchain_community
        print("✓ langchain-community")
    except ImportError:
        issues.append("❌ 缺少 langchain-community 库")

    return issues


def show_setup_guide():
    """显示设置指南"""
    print("\n" + "=" * 60)
    print("设置指南")
    print("=" * 60)

    print("""
1. 获取通义千问API密钥
   - 访问: https://dashscope.console.aliyun.com/apiKey
   - 创建并复制API密钥

2. 设置环境变量
   Windows (临时):
   set DASHSCOPE_API_KEY=your-api-key-here

   Windows (永久):
   - 右键"此电脑" -> 属性 -> 高级系统设置
   - 环境变量 -> 新建用户变量
   - 变量名: DASHSCOPE_API_KEY
   - 变量值: your-api-key-here

3. 安装必要依赖
   pip install requests langchain-community sentence-transformers

4. 准备数据
   python src/simple_store.py
   或
   python src/offline_store.py

5. 启动RAG系统
   python src/start_rag.py
""")


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("法律RAG系统")
    print("=" * 60)

    # 检查环境
    issues = check_environment()

    if issues:
        print("\n" + "=" * 60)
        print("发现问题:")
        print("=" * 60)
        for issue in issues:
            print(f"  {issue}")

        print("\n请先解决上述问题，然后重新运行")
        show_setup_guide()
        return

    # 启动RAG系统
    print("\n" + "=" * 60)
    print("启动RAG系统...")
    print("=" * 60)

    try:
        from src.rag_system import LegalRAGSystem

        rag = LegalRAGSystem()
        rag.interactive_chat()

    except Exception as e:
        print(f"\n❌ 启动失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
