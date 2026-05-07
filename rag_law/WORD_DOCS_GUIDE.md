# Word文档处理指南

本指南介绍如何使用法律RAG系统处理Word文档（.docx格式）。

## 快速开始

### 1. 安装依赖

首先确保安装了处理Word文档所需的依赖：

```bash
# 安装Word文档处理依赖
pip install python-docx

# 安装完整依赖（推荐）
pip install -r requirements.txt
```

### 2. 准备Word文档

将您的Word文档放入 `text/` 目录：

```bash
# 创建text目录（如果不存在）
mkdir -p text

# 将Word文档复制到text目录
cp your_law_document.docx text/
```

### 3. 处理Word文档

#### 方法1：使用处理脚本

```bash
# 运行Word文档处理脚本
python src/process_word_docs.py
```

#### 方法2：在Python代码中使用

```python
from src.text_processor import LegalTextProcessor

# 创建处理器
processor = LegalTextProcessor(chunk_size=1000, chunk_overlap=200)

# 处理Word文档
file_path = "text/your_document.docx"

# 智能分块（推荐）
documents = processor.process_file(file_path, split_strategy="auto")

# 条款分块（专门针对法律条款）
documents = processor.process_file(file_path, split_strategy="articles")

# 章节分块
documents = processor.process_file(file_path, split_strategy="sections")
```

## 分块策略说明

### 1. 智能分块 (auto)
- **适用场景**：不确定文档结构时使用
- **工作原理**：自动检测文档中的法律条款、章节等结构
- **推荐度**：⭐⭐⭐⭐⭐

### 2. 条款分块 (articles)
- **适用场景**：法律条文文档，包含"第X条"格式的内容
- **分块粒度**：按法律条款分块
- **推荐度**：⭐⭐⭐⭐⭐（法律文档专用）

### 3. 章节分块 (sections)
- **适用场景**：有明确章节结构的文档
- **分块粒度**：按章节分块
- **推荐度**：⭐⭐⭐⭐

### 4. 段落分块 (paragraphs)
- **适用场景**：普通文档，按段落组织
- **分块粒度**：按段落分块
- **推荐度**：⭐⭐⭐

### 5. 句子分块 (sentences)
- **适用场景**：需要精细粒度的检索
- **分块粒度**：按句子分块
- **推荐度**：⭐⭐

## 参数调优

### chunk_size（块大小）
- **默认值**：1000字符
- **建议范围**：500-2000字符
- **调整建议**：
  - 较小的值（500-800）：更精确的检索，但可能丢失上下文
  - 较大的值（1500-2000）：保持更多上下文，但检索精度可能降低

### chunk_overlap（块重叠）
- **默认值**：200字符
- **建议范围**：100-400字符
- **调整建议**：
  - 较小的值：减少冗余，但可能断开相关内容的连接
  - 较大的值：保持内容连贯性，但增加存储和计算开销

## 输出格式

处理后的文档以 `Document` 对象列表形式返回，每个对象包含：

```python
{
    "page_content": "文档内容",
    "metadata": {
        "file_name": "文件名",
        "file_path": "文件路径",
        "file_size": 文件大小,
        "file_type": "docx",
        "chunk_type": "分块类型",
        "chunk_index": 块索引,
        # 其他元数据...
    }
}
```

## 实际应用示例

### 示例1：处理民法典文档

```python
from src.text_processor import LegalTextProcessor

processor = LegalTextProcessor(chunk_size=1200, chunk_overlap=200)

# 处理民法典
documents = processor.process_file("text/civil_code.docx", split_strategy="articles")

print(f"民法典分块完成，共 {len(documents)} 个条款块")

# 显示前5个条款
for i, doc in enumerate(documents[:5]):
    article_num = doc.metadata.get('article_number', '未知')
    print(f"第{article_num}条: {doc.page_content[:100]}...")
```

### 示例2：批量处理多个文档

```python
import os
from pathlib import Path
from src.text_processor import LegalTextProcessor

processor = LegalTextProcessor()
text_dir = Path("text")

all_documents = []

# 处理所有Word文档
for file_path in text_dir.glob("*.docx"):
    try:
        documents = processor.process_file(str(file_path))
        all_documents.extend(documents)
        print(f"✓ 处理完成: {file_path.name} -> {len(documents)} 个块")
    except Exception as e:
        print(f"❌ 处理失败 {file_path.name}: {e}")

print(f"总共处理了 {len(all_documents)} 个文档块")
```

### 示例3：集成到RAG系统

```python
from src.text_processor import LegalTextProcessor
from src.chroma_client import ChromaDBManager, LangChainChromaWrapper
from config.chroma_config import ChromaConfig

try:
    from langchain_community.embeddings import HuggingFaceEmbeddings
except ImportError:
    print("需要安装 sentence-transformers")
    exit()

# 1. 处理Word文档
processor = LegalTextProcessor()
documents = processor.process_file("text/law_document.docx")

# 2. 初始化Chroma数据库
config = ChromaConfig(collection_name="legal_docs")
chroma_manager = ChromaDBManager(**config.get_connection_params())

# 3. 创建嵌入模型
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# 4. 创建LangChain Chroma
langchain_chroma = LangChainChromaWrapper(chroma_manager, embeddings)

# 5. 添加文档到向量数据库
doc_ids = langchain_chroma.add_documents(documents)

# 6. 进行相似性搜索
query = "保护民事主体合法权益"
results = langchain_chroma.similarity_search(query, k=5)

for i, doc in enumerate(results):
    print(f"{i+1}. {doc.page_content[:200]}...")

# 7. 清理资源
chroma_manager.close()
```

## 常见问题

### Q1: 如何处理大型Word文档？

**A**: 对于大型文档，建议：
1. 增加 `chunk_size` 参数
2. 使用 `split_strategy="articles"` 按条款分块
3. 考虑分批处理

### Q2: Word文档格式复杂，分块效果不理想？

**A**: 可以：
1. 预处理Word文档，简化格式
2. 调整分块策略和参数
3. 使用自定义分块逻辑

### Q3: 如何处理表格内容？

**A**: 当前版本会提取表格中的文本，但可能会丢失表格结构。
对于重要表格，建议：
1. 单独处理表格内容
2. 添加特殊标记
3. 考虑转换为文本描述

### Q4: 性能优化建议？

**A**: 
1. 使用合适的 `chunk_size` 避免过小的块
2. 批量处理多个文档
3. 考虑使用多线程处理
4. 对于大量文档，考虑增量处理

## 故障排除

### 错误1：python-docx未安装

```bash
# 安装python-docx
pip install python-docx
```

### 错误2：文件编码问题

```python
# 如果遇到编码问题，尝试手动读取
from src.text_processor import LegalTextProcessor

processor = LegalTextProcessor()

# 确保文件是UTF-8编码
try:
    documents = processor.process_file("your_file.docx")
except UnicodeDecodeError:
    print("文件编码问题，请确保文件是UTF-8编码")
```

### 错误3：内存不足

```python
# 对于大文件，减小块大小
processor = LegalTextProcessor(chunk_size=500, chunk_overlap=100)
```

## 最佳实践

1. **预处理文档**：清理不必要的格式和样式
2. **选择合适策略**：根据文档类型选择分块策略
3. **调整参数**：根据实际需求调整 `chunk_size` 和 `chunk_overlap`
4. **验证结果**：检查分块结果是否符合预期
5. **元数据管理**：充分利用元数据字段进行分类和过滤

## 扩展功能

### 自定义分块器

```python
from src.text_processor import LegalTextProcessor

class CustomLegalProcessor(LegalTextProcessor):
    def custom_split(self, text):
        # 实现自定义分块逻辑
        pass
```

### 添加新的文件格式支持

```python
# 在process_file方法中添加新的文件格式处理
if file_extension == '.new_format':
    text = self._read_new_format_file(file_path_obj)
```

通过本指南，您应该能够有效地使用法律RAG系统处理Word文档，并将其集成到您的法律文档检索系统中。