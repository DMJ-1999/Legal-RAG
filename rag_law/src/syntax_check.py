"""
语法检查脚本

这个脚本用于检查所有Python文件的语法是否正确，
无需安装所有依赖即可运行。
"""

import ast
import sys
from pathlib import Path

def check_syntax(file_path):
    """检查单个Python文件的语法"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            source = f.read()

        # 解析Python代码
        ast.parse(source)
        print(f"[OK] {file_path} 语法正确")
        return True
    except SyntaxError as e:
        print(f"[ERROR] {file_path} 语法错误: {e}")
        return False
    except Exception as e:
        print(f"[ERROR] {file_path} 检查失败: {e}")
        return False

def main():
    """检查所有Python文件"""
    print("法律RAG系统 - 语法检查")
    print("=" * 40)

    # 要检查的文件列表
    python_files = [
        "src/chroma_client.py",
        "src/text_processor.py",
        "src/chroma_example.py",
        "src/test_chroma_connection.py",
        "src/legal_rag_demo.py",
        "src/quick_start.py",
        "src/process_word_docs.py",
        "src/test_word_processing.py",
        "config/chroma_config.py"
    ]

    success_count = 0
    total_count = len(python_files)

    for file_path in python_files:
        if Path(file_path).exists():
            if check_syntax(file_path):
                success_count += 1
        else:
            print(f"[WARN] {file_path} 文件不存在，跳过")
            total_count -= 1

    print(f"\n语法检查完成: {success_count}/{total_count} 个文件通过")

    if success_count == total_count:
        print("\n[OK] 所有文件语法正确！")
        print("\n下一步:")
        print("1. 安装依赖: pip install -r requirements.txt")
        print("2. 运行测试: python src/test_chroma_connection.py")
        print("3. 开始使用系统")
        return True
    else:
        print(f"\n[ERROR] {total_count - success_count} 个文件有语法错误")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)