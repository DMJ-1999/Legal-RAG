"""
快速验证数据库内容

使用绝对路径确保能正确读取数据。
"""

import sys
from pathlib import Path

# 获取项目根目录
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

print(f"项目根目录: {project_root}")

# 使用绝对路径
chroma_path = project_root / "chroma"
print(f"数据库路径: {chroma_path}")

if not chroma_path.exists():
    print("❌ 数据库目录不存在")
    sys.exit(1)

# 连接数据库
import chromadb
from chromadb.config import Settings

client = chromadb.PersistentClient(
    path=str(chroma_path),
    settings=Settings(anonymized_telemetry=False)
)

# 列出所有集合
collections = client.list_collections()
print(f"\n找到 {len(collections)} 个集合:")

for col in collections:
    count = col.count()
    print(f"\n集合: {col.name}")
    print(f"  文档数: {count}")

    if count > 0:
        # 显示前5个文档
        results = col.get(limit=5)
        print(f"  示例文档:")
        for i, (doc_id, content) in enumerate(zip(results['ids'], results['documents'])):
            preview = content[:80] + "..." if len(content) > 80 else content
            print(f"    {i+1}. {preview}")

        # 显示元数据示例
        if results['metadatas']:
            print(f"\n  元数据示例:")
            for key, value in list(results['metadatas'][0].items())[:5]:
                print(f"    {key}: {value}")

print("\n✅ 验证完成")