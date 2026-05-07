# 文本分块位置说明

## 📍 文本块在哪里？

### 默认情况
`text_processor.py` 生成的文本块存储在**内存**中，作为 Python 对象返回，**不会自动保存到文件**。

```python
from src.text_processor import LegalTextProcessor

processor = LegalTextProcessor()
documents = processor.process_file("your_file.docx")

# documents 是 Document 对象列表，只存在于内存中
# 程序结束后就会消失
```

### 🎯 如何保存文本块

我为您创建了一个专门的脚本 `save_chunks.py`，它会将文本块保存到文件：

#### 方法1：使用保存脚本（推荐）

```bash
# 运行保存脚本
python src/save_chunks.py
```

这会创建：
1. **`output_chunks/`** 目录 - 包含单独的文本文件
2. **`chunks.json`** 文件 - JSON格式的所有文本块

#### 方法2：在代码中直接保存

```python
from src.text_processor import LegalTextProcessor
import json

processor = LegalTextProcessor()
documents = processor.process_file("text/your_file.docx")

# 选项1: 保存为JSON
chunks_data = []
for i, doc in enumerate(documents):
    chunks_data.append({
        "id": i + 1,
        "content": doc.page_content,
        "metadata": doc.metadata
    })

with open("chunks.json", "w", encoding="utf-8") as f:
    json.dump(chunks_data, f, ensure_ascii=False, indent=2)

# 选项2: 保存为单独文件
from pathlib import Path
output_dir = Path("output_chunks")
output_dir.mkdir(exist_ok=True)

for i, doc in enumerate(documents):
    file_path = output_dir / f"chunk_{i+1}.txt"
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(doc.page_content)
```

## 📂 输出文件结构

### `output_chunks/` 目录
```
output_chunks/
├── chunk_001_article.txt    # 第一个文档块
├── chunk_002_article.txt    # 第二个文档块
├── chunk_003_section.txt    # 第三个文档块
└── ...
```

每个文件包含：
- 文档块编号
- 元数据信息（类型、来源等）
- 实际内容

### `chunks.json` 文件
```json
[
  {
    "id": 1,
    "content": "第一条 为了保护民事主体的合法权益...",
    "metadata": {
      "chunk_type": "article",
      "article_number": "第一条",
      "file_name": "民法典.docx",
      "file_type": "docx"
    },
    "content_length": 150
  },
  ...
]
```

## 🔧 Document 对象结构

每个文本块是一个 `Document` 对象：

```python
Document(
    page_content="文本内容...",
    metadata={
        "chunk_type": "article",      # 分块类型
        "article_number": "第一条",    # 条款号（如果是条款）
        "section_number": "第一章",    # 章节号（如果是章节）
        "file_name": "民法典.docx",    # 来源文件
        "file_path": "text/民法典.docx", # 完整路径
        "file_size": 12345,           # 文件大小
        "file_type": "docx",          # 文件类型
        "source": "legal_text"        # 来源标记
    }
)
```

## 💡 使用示例

### 示例1：查看所有文本块

```python
from src.text_processor import LegalTextProcessor

processor = LegalTextProcessor()
documents = processor.process_file("text/your_file.docx")

# 打印所有文档块
for i, doc in enumerate(documents):
    print(f"块 {i+1}: {doc.page_content[:100]}...")
    print(f"类型: {doc.metadata.get('chunk_type')}")
    print()
```

### 示例2：过滤特定类型的块

```python
# 只获取条款块
articles = [doc for doc in documents
            if doc.metadata.get('chunk_type') == 'article']

# 只获取某个文件的块
file_chunks = [doc for doc in documents
               if doc.metadata.get('file_name') == '民法典.docx']
```

### 示例3：统计信息

```python
# 计算平均长度
avg_length = sum(len(doc.page_content) for doc in documents) / len(documents)
print(f"平均块长度: {avg_length:.0f} 字符")

# 按类型统计
from collections import Counter
types = Counter(doc.metadata.get('chunk_type') for doc in documents)
print(f"类型分布: {types}")
```

### 示例4：直接用于RAG

```python
from src.chroma_client import ChromaDBManager, LangChainChromaWrapper
from src.text_processor import LegalTextProcessor

# 1. 处理文档
processor = LegalTextProcessor()
documents = processor.process_file("text/law.docx")

# 2. 向量化并存储（需要嵌入模型）
from langchain_community.embeddings import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

chroma_manager = ChromaDBManager(collection_name="legal_docs")
langchain_chroma = LangChainChromaWrapper(chroma_manager, embeddings)

# 3. 添加到向量数据库
doc_ids = langchain_chroma.add_documents(documents)

# 4. 查询
results = langchain_chroma.similarity_search("保护民事权益", k=5)
```

## 🎯 推荐工作流程

### 步骤1：处理文档
```bash
python src/save_chunks.py
```

### 步骤2：查看结果
```bash
# 查看输出目录
ls output_chunks/

# 查看JSON文件
cat chunks.json
```

### 步骤3：质量检查
- 检查分块是否合理
- 调整分块参数（chunk_size, chunk_overlap）
- 选择合适的分块策略

### 步骤4：用于RAG系统
- 使用生成的文档块进行向量化
- 存储到Chroma数据库
- 实现检索功能

## 📊 输出示例

运行 `python src/save_chunks.py` 后：

```
法律RAG系统 - 文本分块保存工具
============================================================
✓ 找到 2 个文档

处理: 民法典.docx
  生成 15 个文档块

处理: 刑法.docx
  生成 12 个文档块

============================================================
处理完成，共生成 27 个文档块

文档块预览 (共 27 个)
============================================================

--- 文档块 #1 ---
类型: article
条款: 第一条
来源: 民法典.docx

内容预览:
第一条 为了保护民事主体的合法权益，调整民事关系...

--- 文档块 #2 ---
类型: article
条款: 第二条
来源: 民法典.docx

内容预览:
第二条 民法调整平等主体的自然人...

============================================================
文档块统计信息
============================================================

总块数: 27
平均长度: 245 字符
最短: 85 字符
最长: 520 字符

按类型分布:
  article: 27 个 (100.0%)

保存文档块...
正在保存 27 个文档块到 output_chunks/
  ✓ 保存: chunk_001_article.txt
  ✓ 保存: chunk_002_article.txt
  ...
✓ 所有文档块已保存到 output_chunks/
✓ 已保存 27 个文档块到 chunks.json

============================================================
✅ 处理完成！

输出文件:
  - 单独文本文件: output_chunks/
  - JSON格式: chunks.json

下一步:
  1. 查看 output_chunks/ 目录中的文本文件
  2. 查看 chunks.json 文件
  3. 使用这些文档块进行向量化和RAG处理
```

## 🔍 快速定位

- **文本块存储位置**: 内存中（需要手动保存）
- **保存脚本**: `src/save_chunks.py`
- **输出目录**: `output_chunks/`
- **JSON文件**: `chunks.json`

现在您知道了文本块的位置和如何保存它们！运行 `python src/save_chunks.py` 即可查看和保存所有文本块。