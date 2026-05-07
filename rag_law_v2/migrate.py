"""
文档迁移脚本

将旧系统的法律文档复制到新系统
"""

import os
import shutil
from pathlib import Path

# 项目根目录
project_root = Path(__file__).parent

# 旧系统的文档目录
old_data_dir = project_root.parent / "rag_law" / "text"

# 新系统的文档目录
new_data_dir = project_root / "data" / "raw"


def migrate_documents():
    """迁移文档"""
    print("=" * 60)
    print("文档迁移工具")
    print("=" * 60)

    # 检查旧系统目录是否存在
    if not old_data_dir.exists():
        print(f"\n❌ 旧系统文档目录不存在: {old_data_dir}")
        print("\n请手动将法律文档复制到 data/raw/ 目录")
        return False

    # 创建新系统目录
    new_data_dir.mkdir(parents=True, exist_ok=True)

    # 获取旧系统文档列表
    old_docs = list(old_data_dir.glob("*.docx")) + \
               list(old_data_dir.glob("*.txt")) + \
               list(old_data_dir.glob("*.pdf"))

    if not old_docs:
        print(f"\n❌ 旧系统文档目录为空: {old_data_dir}")
        return False

    print(f"\n找到 {len(old_docs)} 个文档:")
    for doc in old_docs:
        print(f"  - {doc.name}")

    # 复制文档
    print(f"\n正在复制文档到: {new_data_dir}")
    copied = 0

    for doc in old_docs:
        dest = new_data_dir / doc.name
        try:
            shutil.copy2(str(doc), str(dest))
            print(f"  ✓ {doc.name}")
            copied += 1
        except Exception as e:
            print(f"  ❌ {doc.name}: {e}")

    print(f"\n成功复制 {copied}/{len(old_docs)} 个文档")

    if copied > 0:
        print("\n" + "=" * 60)
        print("✅ 迁移完成！")
        print("=" * 60)
        print("\n下一步:")
        print("  1. 检查文档: ls data/raw/")
        print("  2. 导入数据: python ingest.py")
        print("  3. 启动系统: python main.py")
        return True
    else:
        print("\n❌ 迁移失败，请手动复制文档")
        return False


def main():
    """主函数"""
    # 迁移文档
    success = migrate_documents()

    if not success:
        print("\n" + "=" * 60)
        print("手动迁移指南")
        print("=" * 60)
        print(f"""
如果自动迁移失败，请手动复制文档：

Windows:
    copy "{old_data_dir}\\*.docx" "{new_data_dir}\\"

Linux/Mac:
    cp "{old_data_dir}"/*.docx "{new_data_dir}/"

然后运行:
    python ingest.py
""")


if __name__ == "__main__":
    main()
