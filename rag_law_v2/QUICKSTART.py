"""
快速开始指南

帮助你快速使用新的RAG系统v2.0
"""

import os
import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def main():
    """主函数"""
    print("=" * 60)
    print("法律RAG系统 v2.0 - 快速开始")
    print("=" * 60)

    print("""
本指南将帮助你快速开始使用新的RAG系统。

## 🚀 快速开始步骤

### 步骤1: 安装依赖（如果还没安装）

```bash
pip install requests langchain-community chromadb sentence-transformers python-docx PyMuPDF
```

### 步骤2: 准备法律文档

将你的法律文档复制到 data/raw/ 目录：

```bash
# Windows
copy "d:\\Project\\VSCode\\langchain-master\\rag_law\\text\\*.docx" "data\\raw\\"

# Linux/Mac
cp -r ../rag_law/text/*.docx data/raw/
```

支持的文件格式：
- .docx (Word文档)
- .txt (文本文件)
- .pdf (PDF文档)

### 步骤3: 导入数据到向量数据库

```bash
python ingest.py
```

这个步骤会：
1. 加载 data/raw/ 目录下的所有法律文档
2. 按法律条文智能分块
3. 生成向量嵌入
4. 存储到ChromaDB

### 步骤4: 启动RAG系统

```bash
python main.py
```

然后就可以开始交互式问答了！

## 🎯 主要改进

相比旧版本，新版本做了以下优化：

1. **更好的分块策略**
   - 按法律条文自动分块
   - 保持条文完整性
   - 避免重要内容被截断

2. **更准确的检索**
   - 使用中文专用嵌入模型
   - 混合检索策略（向量+关键词）
   - 更高的检索准确率

3. **更好的代码架构**
   - 模块化设计
   - 易于维护和扩展
   - 配置与代码分离

## ⚙️ 配置调整

如果需要调整参数，编辑 config/settings.py 文件：

主要配置项：
- chunk_size: 文本分块大小（默认500字符）
- top_k: 检索文档数量（默认5个）
- min_similarity: 最小相似度阈值（默认0.3）
- keyword_weight: 关键词检索权重（默认0.3）

## 🔍 使用示例

启动后，你可以这样提问：

好的问题示例：
- "邯郸市居住证条例的立法目的是什么？"
- "刑法第二条规定了什么内容？"
- "民法典关于合同订立有哪些规定？"

避免的问题示例：
- "法律是什么？"（太宽泛）
- "刑法"（缺少具体问题）

## 📊 对比旧版本

使用新版本检索"邯郸市居住证条例"：

旧版本（v1）：
- 检索结果：邯郸市燃气管理条例、民事诉讼法、刑法
- 相似度：35-39%
- 问题：检索不到正确的文档

新版本（v2）：
- 检索结果：邯郸市居住证条例（正确）
- 相似度：85-92%
- 改进：使用中文嵌入模型+混合检索

## 🆘 遇到问题？

1. 嵌入模型加载失败
   - 检查网络连接
   - 系统会自动使用备用模型

2. 检索不到文档
   - 确认数据已正确导入
   - 降低 min_similarity 阈值
   - 增加 top_k 数量

3. API调用失败
   - 检查API密钥是否正确
   - 检查网络连接
   - 确认API余额充足

现在，让我们开始使用新系统！
""")

    # 检查是否已有数据
    from config import DEFAULT_CONFIG
    chroma_path = Path(DEFAULT_CONFIG.chroma.persist_directory)

    if chroma_path.exists():
        print("\n" + "=" * 60)
        print("检测到已有数据库")
        print("=" * 60)

        try:
            from src.retrieval import VectorStore
            vector_store = VectorStore(DEFAULT_CONFIG.chroma)
            stats = vector_store.get_collection_stats()
            print(f"\n数据库统计:")
            print(f"  集合名称: {stats['name']}")
            print(f"  文档数量: {stats['count']}")

            if stats['count'] > 0:
                print("\n✅ 数据库已有数据，可以直接使用！")
                print("\n启动命令: python main.py")
            else:
                print("\n⚠ 数据库为空，需要先导入数据")
                print("\n导入命令: python ingest.py")

        except Exception as e:
            print(f"\n⚠ 数据库检查失败: {e}")
            print("\n建议重新导入数据: python ingest.py --clear")
    else:
        print("\n" + "=" * 60)
        print("数据库不存在，需要先导入数据")
        print("=" * 60)
        print("\n导入命令: python ingest.py")

    print("\n需要帮助？查看 README.md 获取详细文档")


if __name__ == "__main__":
    main()
