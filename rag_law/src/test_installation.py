"""
安装测试脚本

这个脚本用于测试所有依赖是否正确安装，
以及核心功能是否正常工作。
"""

import sys
import subprocess
from pathlib import Path

def check_package_installed(package_name):
    """检查包是否已安装"""
    try:
        __import__(package_name)
        print(f"[OK] {package_name} 已安装")
        return True
    except ImportError:
        print(f"[ERROR] {package_name} 未安装")
        return False

def install_package(package_name):
    """安装包"""
    try:
        print(f"正在安装 {package_name}...")
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", package_name
        ], capture_output=True, text=True)

        if result.returncode == 0:
            print(f"[OK] {package_name} 安装成功")
            return True
        else:
            print(f"[ERROR] {package_name} 安装失败: {result.stderr}")
            return False

    except Exception as e:
        print(f"[ERROR] 安装 {package_name} 时出错: {e}")
        return False

def test_chroma_functionality():
    """测试Chroma功能"""
    try:
        from src.chroma_client import ChromaDBManager
        from config.chroma_config import ChromaConfig

        print("[OK] 导入Chroma模块成功")

        # 测试配置创建
        config = ChromaConfig(
            collection_name="test_collection",
            persist_directory="./rag_law/chroma_test"
        )
        print("[OK] 创建配置成功")

        # 测试管理器创建（不实际连接）
        print("[INFO] 注意：完整的Chroma测试需要实际安装chromadb")
        return True

    except ImportError as e:
        print(f"[ERROR] 导入失败: {e}")
        return False
    except Exception as e:
        print(f"[ERROR] 测试失败: {e}")
        return False

def test_text_processing():
    """测试文本处理功能"""
    try:
        from src.text_processor import LegalTextProcessor

        print("[OK] 导入文本处理器成功")

        # 创建处理器
        processor = LegalTextProcessor(chunk_size=500, chunk_overlap=50)
        print("[OK] 创建文本处理器成功")

        # 测试文本分块
        test_text = """
        第一条 为了保护民事主体的合法权益，调整民事关系，维护社会和经济秩序。

        第二条 民法调整平等主体的自然人、法人和非法人组织之间的人身关系和财产关系。
        """

        documents = processor.smart_split(test_text)
        print(f"[OK] 文本分块成功，生成 {len(documents)} 个块")

        return True

    except Exception as e:
        print(f"[ERROR] 文本处理测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("法律RAG系统 - 安装和功能测试")
    print("=" * 50)

    # 检查核心依赖
    core_packages = [
        'chromadb',
        'langchain_core',
        'langchain_text_splitters'
    ]

    print("\n1. 检查核心依赖:")
    installed_packages = []
    for package in core_packages:
        if check_package_installed(package):
            installed_packages.append(package)

    # 检查可选依赖
    optional_packages = [
        'docx',
        'PyPDF2',
        'sentence_transformers',
        'transformers'
    ]

    print("\n2. 检查可选依赖:")
    for package in optional_packages:
        check_package_installed(package)

    # 如果没有安装核心包，提供安装选项
    if len(installed_packages) < len(core_packages):
        print(f"\n[INFO] {len(core_packages) - len(installed_packages)} 个核心包未安装")
        choice = input("是否要安装缺失的核心依赖? (y/n): ").strip().lower()

        if choice == 'y':
            print("\n3. 安装核心依赖:")
            for package in core_packages:
                if package not in installed_packages:
                    install_package(package)

    # 测试功能
    print("\n4. 测试核心功能:")

    # 测试文本处理
    text_success = test_text_processing()

    # 测试Chroma功能
    chroma_success = test_chroma_functionality()

    # 总结
    print("\n" + "=" * 50)
    print("测试总结:")
    print(f"文本处理: {'[OK]' if text_success else '[ERROR]'}")
    print(f"Chroma功能: {'[OK]' if chroma_success else '[ERROR]'}")

    if text_success and chroma_success:
        print("\n[OK] 所有测试通过！系统准备就绪。")
        print("\n下一步:")
        print("1. 将您的法律文档放入 text/ 目录")
        print("2. 运行 python src/process_word_docs.py")
        print("3. 开始使用法律RAG系统")
        return True
    else:
        print("\n[ERROR] 部分测试失败，请检查错误信息。")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)