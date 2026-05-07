# 法律RAG系统 - Chroma数据库集成

这是一个基于LangChain和Chroma的法律检索增强生成（RAG）系统，专门用于处理法律文档的向量存储和检索。

## 项目结构

```
rag_law/
├── chroma/                 # Chroma数据库持久化目录
├── text/                   # 文本文件存储目录
├── data/                   # 原始数据目录
├── src/                    # 源代码目录
│   ├── chroma_client.py    # Chroma数据库管理器
│   ├── chroma_example.py   # 使用示例
│   ├── test_chroma_connection.py  # 连接测试
│   └── __init__.py
├── config/                 # 配置文件目录
│   ├── chroma_config.py    # Chroma配置管理
│   └── __init__.py
├── requirements.txt        # 依赖包列表
└── README.md              # 项目说明
```

## 快速开始

### 1. 环境准备

```bash
# 创建虚拟环境
python -m venv rag_law_env

# 激活虚拟环境
# Windows:
rag_law_env\Scripts\activate
# Linux/Mac:
source rag_law_env/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 测试Chroma连接

```bash
# 运行连接测试
python src/test_chroma_connection.py
```

### 3. 查看使用示例

```bash
# 运行示例程序
python src/chroma_example.py
```

## 核心功能

### ChromaDBManager

主要的Chroma数据库管理器，提供以下功能：

- **本地持久化**: 将向量数据存储在本地文件系统
- **远程连接**: 支持连接远程Chroma服务器
- **集合管理**: 自动创建和管理文档集合
- **CRUD操作**: 完整的增删改查功能
- **条件查询**: 支持基于元数据的过滤查询

### 基本用法

```python
from src.chroma_client import ChromaDBManager
from config.chroma_config import ChromaConfig

# 1. 创建配置
config = ChromaConfig(
    collection_name="legal_documents",
    persist_directory="./rag_law/chroma"
)

# 2. 初始化管理器
chroma_manager = ChromaDBManager(**config.get_connection_params())

# 3. 添加文档
doc_ids = chroma_manager.add_documents(
    documents=["法律文档内容..."],
    embeddings=[[0.1, 0.2, ...]],  # 嵌入向量
    metadatas=[{"law": "民法典", "article": 1}]
)

# 4. 查询文档
results = chroma_manager.query(
    query_embedding=[0.1, 0.2, ...],
    n_results=5,
    where={"law": "民法典"}  # 可选过滤条件
)

# 5. 关闭连接
chroma_manager.close()
```

### LangChain集成

```python
from langchain_community.embeddings import HuggingFaceEmbeddings
from src.chroma_client import LangChainChromaWrapper

# 1. 创建嵌入模型
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

# 2. 创建LangChain包装器
langchain_chroma = LangChainChromaWrapper(chroma_manager, embeddings)

# 3. 添加LangChain文档
doc_ids = langchain_chroma.add_documents(documents)

# 4. 相似性搜索
similar_docs = langchain_chroma.similarity_search("查询文本", k=5)

# 5. 作为检索器使用
retriever = langchain_chroma.as_retriever()
results = retriever.get_relevant_documents("法律问题")
```

## 配置选项

### 环境配置

支持三种配置方式：

1. **代码配置**:
```python
config = ChromaConfig(
    collection_name="my_collection",
    persist_directory="./data/chroma"
)
```

2. **环境变量**:
```bash
export CHROMA_COLLECTION_NAME="legal_docs"
export CHROMA_PERSIST_DIR="./chroma_data"
export CHROMA_USE_HTTP="true"
export CHROMA_HOST="localhost"
export CHROMA_PORT="8000"
```

3. **预定义配置**:
```python
from config.chroma_config import CONFIG_LOCAL, CONFIG_PRODUCTION

# 使用本地开发配置
config = CONFIG_LOCAL

# 使用生产环境配置  
config = CONFIG_PRODUCTION
```

### 性能调优

```python
config = ChromaConfig(
    # 批量处理大小
    batch_size=200,
    
    # 连接池大小
    max_connections=20,
    
    # HNSW索引参数
    collection_metadata={
        "hnsw:space": "cosine",        # 距离度量
        "hnsw:construction_ef": 100,   # 构建时搜索范围
        "hnsw:search_ef": 10           # 查询时搜索范围
    }
)
```

## 法律文档处理建议

### 文档分块策略

对于法律文档，建议使用以下分块策略：

1. **按条款分块**: 将每个法律条款作为单独的文档
2. **按章节分块**: 将整个章节作为一个文档
3. **重叠分块**: 在相邻块之间保持适当的重叠

### 元数据设计

建议为每个法律文档添加以下元数据：

```python
metadata = {
    "law": "民法典",           # 法律名称
    "chapter": "合同编",       # 章节
    "article": 500,           # 条款号
    "type": "civil",          # 法律类型
    "year": 2020,            # 颁布年份
    "source": "官方文本",      # 来源
    "jurisdiction": "中国"    # 司法管辖区
}
```

### 查询优化

```python
# 按法律类型过滤
results = chroma_manager.query(
    query_embedding=embedding,
    where={"type": "criminal"}
)

# 按年份范围过滤
results = chroma_manager.query(
    query_embedding=embedding,
    where={"year": {"$gte": 2020}}
)

# 多条件过滤
results = chroma_manager.query(
    query_embedding=embedding,
    where={"law": "民法典", "type": "civil"}
)
```

## 故障排除

### 常见问题

1. **连接失败**:
   - 检查ChromaDB是否正确安装
   - 确认持久化目录有写权限
   - 检查磁盘空间是否充足

2. **性能问题**:
   - 增加 `batch_size` 参数
   - 调整HNSW索引参数
   - 考虑使用SSD存储

3. **内存不足**:
   - 减少批量处理大小
   - 使用流式处理大文档
   - 增加系统内存或使用磁盘缓存

### 日志查看

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 后续开发计划

- [ ] 集成更多文本分块策略
- [ ] 添加文档预处理管道
- [ ] 实现增量更新机制
- [ ] 添加Web API接口
- [ ] 集成更多嵌入模型
- [ ] 添加监控和性能分析

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交Issue或联系项目维护者。