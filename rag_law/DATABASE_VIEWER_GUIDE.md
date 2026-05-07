# Chroma数据库查看指南

## 🎯 快速查看（推荐）

### 最简单的方法

```bash
cd d:\Project\VSCode\langchain-master\rag_law

# 快速查看数据库内容
python src/quick_view_db.py
```

这会显示：
- ✅ 数据库基本信息
- ✅ 文档列表（前10个）
- ✅ 统计信息
- ✅ 可选导出到JSON

## 📊 完整查看工具

### 交互式查看器

```bash
python src/view_database.py
```

**功能列表**：
1. 查看基本信息
2. 查看所有文档
3. 查看统计信息
4. 随机预览文档
5. 按元数据过滤
6. 导出为JSON
7. 导出为TXT文件

## 💻 在代码中查看

### 方法1: 基本查看

```python
from src.chroma_client import ChromaDBManager
from config.chroma_config import ChromaConfig

# 连接数据库
config = ChromaConfig()
chroma_manager = ChromaDBManager(**config.get_connection_params())

# 获取基本信息
info = chroma_manager.get_collection_info()
print(f"文档总数: {info['count']}")

# 获取所有文档
results = chroma_manager.collection.get()

# 查看文档
for i, doc_id in enumerate(results['ids']):
    print(f"文档 {i+1}: {results['documents'][i][:100]}...")

chroma_manager.close()
```

### 方法2: 按条件查看

```python
from src.chroma_client import ChromaDBManager
from config.chroma_config import ChromaConfig

chroma_manager = ChromaDBManager()

# 只查看特定文件的文档
results = chroma_manager.collection.get(
    where={"file_name": "民法典.docx"}
)

print(f"找到 {len(results['ids'])} 个文档")

# 只查看条款类型的文档
results = chroma_manager.collection.get(
    where={"chunk_type": "article"}
)

chroma_manager.close()
```

### 方法3: 使用查看器类

```python
from src.view_database import ChromaDatabaseViewer

# 创建查看器
viewer = ChromaDatabaseViewer(
    collection_name="legal_documents",
    persist_directory="./rag_law/chroma"
)

# 查看基本信息
viewer.get_basic_info()

# 查看统计信息
viewer.get_statistics()

# 列出所有文档
documents = viewer.list_all_documents(limit=10)

# 随机预览
viewer.peek_random_documents(5)

# 导出到JSON
viewer.export_to_json("my_data.json")

# 按元数据过滤
viewer.filter_by_metadata("file_name", "民法典.docx")

viewer.close()
```

## 📋 查看选项对比

| 方法 | 命令 | 优点 | 适用场景 |
|------|------|------|----------|
| 快速查看 | `python src/quick_view_db.py` | 最简单，一键查看 | 日常检查 |
| 交互式 | `python src/view_database.py` | 功能最全 | 详细分析 |
| 代码查看 | 在Python代码中使用 | 最灵活 | 集成应用 |

## 🔍 常用查看操作

### 1. 查看数据库是否为空

```python
from src.chroma_client import ChromaDBManager
from config.chroma_config import ChromaConfig

chroma_manager = ChromaDBManager()
info = chroma_manager.get_collection_info()

if info['count'] == 0:
    print("数据库为空")
else:
    print(f"数据库有 {info['count']} 个文档")

chroma_manager.close()
```

### 2. 查看所有文件来源

```python
from src.view_database import ChromaDatabaseViewer
from collections import Counter

viewer = ChromaDatabaseViewer()
results = viewer.collection.get()

# 统计文件来源
files = Counter(
    meta.get('file_name', '未知')
    for meta in results['metadatas']
)

print("文件来源分布:")
for file_name, count in files.most_common():
    print(f"  {file_name}: {count} 个文档")

viewer.close()
```

### 3. 查看特定条款

```python
from src.chroma_client import ChromaDBManager

chroma_manager = ChromaDBManager()

# 查看第一条
results = chroma_manager.collection.get(
    where={"article_number": "第一条"}
)

for i, doc in enumerate(results['documents']):
    print(f"文档 {i+1}: {doc[:100]}...")

chroma_manager.close()
```

### 4. 导出数据库到文件

```python
from src.view_database import ChromaDatabaseViewer

viewer = ChromaDatabaseViewer()

# 导出为JSON
viewer.export_to_json("backup.json")

# 导出为多个TXT文件
viewer.export_to_txt("exported_docs")

viewer.close()
```

## 📊 输出示例

### 快速查看输出

```
============================================================
Chroma数据库快速查看
============================================================

📊 数据库信息:
  集合名称: legal_documents
  文档总数: 25

📄 文档列表:
------------------------------------------------------------

文档 #1:
  ID: doc_0_abc123
  元数据: file_name=民法典.docx, article_number=第一条, chunk_type=article
  内容: 第一条 为了保护民事主体的合法权益，调整民事关系，维护社会和经济秩序...

文档 #2:
  ID: doc_1_def456
  元数据: file_name=民法典.docx, article_number=第二条, chunk_type=article
  内容: 第二条 民法调整平等主体的自然人、法人和非法人组织之间的人身关系...

📈 统计信息:
------------------------------------------------------------

按文件分布:
  民法典.docx: 15 个
  刑法.docx: 10 个

按类型分布:
  article: 25 个
```

## 🛠️ 高级查看技巧

### 1. 查看最大的文档

```python
from src.chroma_client import ChromaDBManager

chroma_manager = ChromaDBManager()
results = chroma_manager.collection.get()

# 找到最长的文档
lengths = [(len(doc), i) for i, doc in enumerate(results['documents'])]
max_len, idx = max(lengths)

print(f"最长文档 (索引{idx}):")
print(f"  长度: {max_len} 字符")
print(f"  内容: {results['documents'][idx][:200]}...")

chroma_manager.close()
```

### 2. 查看元数据字段

```python
from src.chroma_client import ChromaDBManager
from collections import Counter

chroma_manager = ChromaDBManager()
results = chroma_manager.collection.get()

# 查看所有元数据字段
all_fields = set()
for meta in results['metadatas']:
    all_fields.update(meta.keys())

print("可用的元数据字段:")
for field in sorted(all_fields):
    print(f"  - {field}")

chroma_manager.close()
```

### 3. 批量导出特定内容

```python
from src.chroma_client import ChromaDBManager

chroma_manager = ChromaDBManager()

# 只导出民法典的第一条到第十条
results = chroma_manager.collection.get(
    where={
        "$and": [
            {"file_name": "民法典.docx"},
            {"article_number": {"$in": ["第一条", "第二条", "第三条"]}}
        ]
    }
)

with open("民法典前三条.txt", 'w', encoding='utf-8') as f:
    for doc in results['documents']:
        f.write(doc + "\n\n")

chroma_manager.close()
```

## 🎯 推荐工作流程

### 日常查看

```bash
# 快速检查
python src/quick_view_db.py
```

### 详细分析

```bash
# 交互式查看
python src/view_database.py

# 选择操作:
# 1. 查看统计信息
# 2. 按文件过滤
# 3. 导出到JSON
```

### 数据备份

```python
from src.view_database import ChromaDatabaseViewer

viewer = ChromaDatabaseViewer()

# 导出JSON备份
viewer.export_to_json(f"backup_{datetime.now():%Y%m%d}.json")

# 导出TXT备份
viewer.export_to_txt(f"backup_{datetime.now():%Y%m%d}")

viewer.close()
```

## ❓ 常见问题

### Q: 数据库显示为空？

**A**: 检查以下几点：
1. 确认是否已运行存储脚本
2. 检查集合名称是否正确
3. 确认数据库路径

```bash
# 运行存储
python src/quick_store_fixed.py

# 再次查看
python src/quick_view_db.py
```

### Q: 如何删除数据库？

**A**:
```python
from src.chroma_client import ChromaDBManager

chroma_manager = ChromaDBManager()
chroma_manager.reset_collection()  # 清空集合
# 或删除整个数据库目录
```

### Q: 如何查看多个集合？

**A**:
```python
from src.view_database import ChromaDatabaseViewer

# 查看不同的集合
viewer1 = ChromaDatabaseViewer(collection_name="legal_docs")
viewer2 = ChromaDatabaseViewer(collection_name="legal_demo")

viewer1.get_basic_info()
viewer2.get_basic_info()
```

## 📚 相关文档

- **CHROMA_STORAGE_GUIDE.md** - 如何存储文档
- **NETWORK_FIX_GUIDE.md** - 网络问题解决
- **CHUNKS_LOCATION_GUIDE.md** - 文本块位置

---

**现在就试试**：

```bash
cd d:\Project\VSCode\langchain-master\rag_law
python src/quick_view_db.py
```