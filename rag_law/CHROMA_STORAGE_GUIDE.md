# 文档分块存储到ChromaDB完整指南

## 🎯 目标

将 `text_processor.py` 生成的文档分块，经过向量化后存储到 ChromaDB 数据库中，实现语义搜索功能。

## 📋 前提条件

### 1. 安装依赖

```bash
# 核心依赖
pip install chromadb
pip install langchain
pip install langchain-community

# 嵌入模型依赖
pip install sentence-transformers
pip install torch
```

### 2. 准备文档

将您的Word文档放入 `text/` 目录：

```bash
mkdir -p text
# 将您的法律文档放入text目录
# 例如: text/民法典.docx, text/刑法.docx
```

## 🚀 快速开始

### 最简单的方法（推荐）

```bash
# 运行快速存储脚本
python src/quick_store.py
```

### 自定义使用

```python
from src.store_to_chroma import LegalRAGStorage

# 1. 创建存储管理器
storage = LegalRAGStorage(
    collection_name="my_legal_docs",
    persist_directory="./rag_law/chroma",
    chunk_size=1000,
    chunk_overlap=200
)

# 2. 处理并存储文件
doc_ids = storage.process_and_store_file(
    "text/民法典.docx",
    split_strategy="articles"
)

# 3. 搜索
results = storage.search("保护民事权益", k=5)

# 4. 关闭连接
storage.close()
```

## 📊 完整工作流程

### 步骤1: 文本处理和分块

```python
from src.text_processor import LegalTextProcessor

# 创建文本处理器
processor = LegalTextProcessor(chunk_size=1000, chunk_overlap=200)

# 处理文档
documents = processor.process_file(
    "text/民法典.docx",
    split_strategy="articles"  # 条款分块
)

# documents 是 Document 对象列表
print(f"生成了 {len(documents)} 个文档块")
```

**输出示例**:
```
生成了 15 个文档块
每个块包含:
- page_content: 文本内容
- metadata: 元数据（条款号、文件名等）
```

### 步骤2: 初始化嵌入模型

```python
from langchain_community.embeddings import HuggingFaceEmbeddings

# 创建嵌入模型
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={'device': 'cpu'}
)

# 嵌入模型会将文本转换为向量
# 例如: "保护民事权益" -> [0.1, 0.2, 0.3, ...]
```

### 步骤3: 初始化ChromaDB

```python
from src.chroma_client import ChromaDBManager, LangChainChromaWrapper
from config.chroma_config import ChromaConfig

# 创建配置
config = ChromaConfig(
    collection_name="legal_documents",
    persist_directory="./rag_law/chroma"
)

# 初始化管理器
chroma_manager = ChromaDBManager(**config.get_connection_params())

# 创建LangChain包装器
langchain_chroma = LangChainChromaWrapper(
    chroma_manager,
    embeddings
)
```

### 步骤4: 存储文档

```python
# 添加文档到数据库
doc_ids = langchain_chroma.add_documents(documents)

print(f"成功存储 {len(doc_ids)} 个文档")
# 输出: 成功存储 15 个文档
```

### 步骤5: 搜索

```python
# 相似性搜索
query = "保护民事主体的合法权益"
results = langchain_chroma.similarity_search(query, k=5)

for i, doc in enumerate(results):
    print(f"{i+1}. {doc.page_content[:100]}...")
    print(f"   来源: {doc.metadata.get('file_name')}")
    print(f"   条款: {doc.metadata.get('article_number')}")
```

## 💡 三种使用方式

### 方式1: 一行代码存储（最简单）

```python
from src.store_to_chroma import LegalRAGStorage

storage = LegalRAGStorage()
storage.process_and_store_file("text/民法典.docx")
```

### 方式2: 批量处理目录

```python
from src.store_to_chroma import LegalRAGStorage

storage = LegalRAGStorage()

# 处理整个目录
results = storage.process_directory(
    directory="text",
    file_patterns=['*.docx', '*.txt']
)

print(f"处理了 {results['success']} 个文件")
print(f"存储了 {results['total_documents']} 个文档")
```

### 方式3: 完整控制（高级用户）

```python
from src.text_processor import LegalTextProcessor
from src.chroma_client import ChromaDBManager, LangChainChromaWrapper
from langchain_community.embeddings import HuggingFaceEmbeddings

# 1. 处理文档
processor = LegalTextProcessor()
documents = processor.process_file("text/民法典.docx")

# 2. 自定义处理
for doc in documents:
    # 添加自定义元数据
    doc.metadata["custom_field"] = "自定义值"

    # 过滤或修改内容
    if len(doc.page_content) < 100:
        continue  # 跳过过短的块

# 3. 向量化
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# 4. 存储
chroma_manager = ChromaDBManager(collection_name="legal_docs")
langchain_chroma = LangChainChromaWrapper(chroma_manager, embeddings)
doc_ids = langchain_chroma.add_documents(documents)

# 5. 搜索
results = langchain_chroma.similarity_search("查询文本", k=5)
```

## 🔍 高级功能

### 1. 带过滤条件的搜索

```python
# 只搜索民法典
results = storage.search(
    query="保护权益",
    filter={"file_name": "民法典.docx"}
)

# 只搜索特定条款
results = storage.search(
    query="合同",
    filter={"article_number": "第一条"}
)

# 多条件过滤
results = storage.search(
    query="权益",
    filter={
        "file_type": "docx",
        "category": "民事法律"
    }
)
```

### 2. 添加自定义元数据

```python
storage.process_and_store_file(
    "text/民法典.docx",
    additional_metadata={
        "category": "民事法律",
        "importance": "high",
        "jurisdiction": "中国",
        "version": "2020版"
    }
)
```

### 3. 批量导入多个文件

```python
from pathlib import Path

text_dir = Path("text")
all_results = []

for file_path in text_dir.glob("*.docx"):
    doc_ids = storage.process_and_store_file(
        str(file_path),
        additional_metadata={
            "batch_id": "import_001",
            "import_date": "2024-01-01"
        }
    )
    all_results.extend(doc_ids)

print(f"总共存储了 {len(all_results)} 个文档")
```

### 4. 作为LangChain检索器使用

```python
# 获取检索器
retriever = storage.langchain_chroma.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 3}
)

# 在LangChain链中使用
from langchain.chains import RetrievalQA
from langchain_community.llms import OpenAI

qa_chain = RetrievalQA.from_chain_type(
    llm=OpenAI(),
    retriever=retriever,
    return_source_documents=True
)

result = qa_chain({"query": "什么是民事权利？"})
```

## 📁 数据存储位置

```
rag_law/
├── chroma/                     # ChromaDB数据库文件
│   ├── chroma.sqlite3         # SQLite数据库
│   └── ...                    # 向量索引文件
├── text/                       # 原始文档
│   ├── 民法典.docx
│   └── 刑法.docx
└── chunks.json                 # 可选：导出的文本块
```

## 🎯 实际应用示例

### 示例1: 法律问答系统

```python
from src.store_to_chroma import LegalRAGStorage

# 初始化
storage = LegalRAGStorage(
    collection_name="legal_qa",
    chunk_size=800
)

# 导入法律文档
storage.process_directory("text")

# 问答
def answer_question(question: str) -> str:
    # 搜索相关条款
    results = storage.search(question, k=3)

    # 组合答案
    answer = "根据相关法律条款：\n\n"
    for i, doc in enumerate(results):
        law = doc.metadata.get('file_name', '法律')
        article = doc.metadata.get('article_number', '条款')
        content = doc.page_content

        answer += f"{i+1}. {law} 第{article}条：\n{content}\n\n"

    return answer

# 使用
answer = answer_question("如何保护民事权益？")
print(answer)
```

### 示例2: 条款引用系统

```python
def find_related_articles(article_content: str) -> list:
    """查找相关条款"""
    results = storage.search(article_content, k=5)

    related = []
    for doc in results:
        related.append({
            "law": doc.metadata.get('file_name'),
            "article": doc.metadata.get('article_number'),
            "content": doc.page_content[:200]
        })

    return related

# 使用
related = find_related_articles("保护民事主体的合法权益")
```

## ⚡ 性能优化建议

### 1. 批量处理
```python
# 推荐：批量处理多个文件
results = storage.process_directory("text")

# 不推荐：单个文件循环处理
for file in files:
    storage.process_and_store_file(file)
```

### 2. 调整分块大小
```python
# 小文档：较小的分块
storage = LegalRAGStorage(chunk_size=500, chunk_overlap=100)

# 大文档：较大的分块
storage = LegalRAGStorage(chunk_size=1500, chunk_overlap=300)
```

### 3. 使用GPU加速
```python
# 如果有GPU
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={'device': 'cuda'}
)
```

## 🔧 故障排除

### 问题1: 内存不足
```python
# 减小分块大小
storage = LegalRAGStorage(chunk_size=500)

# 或使用GPU
embeddings = HuggingFaceEmbeddings(
    model_kwargs={'device': 'cuda'}
)
```

### 问题2: 向量化速度慢
```python
# 使用更小的模型
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/paraphrase-MiniLM-L3-v2"
)
```

### 问题3: 搜索结果不准确
```python
# 增加结果数量
results = storage.search(query, k=10)

# 使用更精确的分块策略
storage.process_and_store_file(
    file_path,
    split_strategy="articles"  # 而不是 "auto"
)
```

## 📊 监控和统计

```python
# 获取数据库信息
db_info = storage.get_database_info()
print(f"文档总数: {db_info['count']}")
print(f"集合名称: {db_info['name']}")

# 查看存储的文档类型
from collections import Counter
results = storage.search("", k=1000)  # 获取大量结果
types = Counter(doc.metadata.get('chunk_type') for doc in results)
print(f"文档类型分布: {types}")
```

## 🎉 完成！

现在您知道如何：

1. ✅ 将Word文档处理成文本块
2. ✅ 将文本块向量化
3. ✅ 存储到ChromaDB
4. ✅ 进行相似性搜索
5. ✅ 使用高级功能

**立即开始**：
```bash
# 1. 准备文档
mkdir text
# 放入您的Word文档

# 2. 运行存储
python src/quick_store.py

# 3. 或运行完整示例
python src/store_to_chroma.py
```

您的法律文档现在已经可以在ChromaDB中进行语义搜索了！