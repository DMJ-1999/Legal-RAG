# 网络连接问题解决方案指南

## 🔴 问题诊断

您遇到的错误是：
```
[WinError 10061] 由于目标计算机积极拒绝，无法连接。
RuntimeError: Cannot send a request, as the client has been closed.
```

这是典型的**网络连接问题**，无法访问HuggingFace模型仓库。

## ✅ 解决方案（按推荐顺序）

### 方案1: 使用国内镜像（最推荐）⭐⭐⭐⭐⭐

#### Windows CMD:
```cmd
set HF_ENDPOINT=https://hf-mirror.com
python src/store_to_chroma.py
```

#### Windows PowerShell:
```powershell
$env:HF_ENDPOINT="https://hf-mirror.com"
python src/store_to_chroma.py
```

#### 或在代码中设置（推荐）：
```python
import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

from langchain_community.embeddings import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
```

### 方案2: 使用离线模式（立即可用）⭐⭐⭐⭐

我已经创建了离线模式脚本：

```bash
python src/offline_store.py
```

这个脚本会：
- ✅ 自动检测本地模型
- ✅ 使用简单的嵌入方法（无需网络）
- ⚠️ 精度较低，仅用于测试

### 方案3: 手动下载模型 ⭐⭐⭐⭐

#### 步骤1: 访问镜像网站
访问：https://hf-mirror.com/sentence-transformers/all-MiniLM-L6-v2

#### 步骤2: 下载文件
下载以下文件到本地目录（如 `D:\models\all-MiniLM-L6-v2\`）：
- `config.json`
- `pytorch_model.bin`
- `tokenizer.json`
- `vocab.txt`
- `modules.json`（如果有）
- `config_sentence_transformers.json`（如果有）
- `sentence_bert_config.json`（如果有）

#### 步骤3: 使用本地模型
```python
from langchain_community.embeddings import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model_name=r"D:\models\all-MiniLM-L6-v2",
    model_kwargs={'device': 'cpu', 'local_files_only': True}
)
```

### 方案4: 使用缓存模型 ⭐⭐⭐

如果您之前成功运行过，模型可能在缓存中：

```python
from langchain_community.embeddings import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={
        'device': 'cpu',
        'local_files_only': True  # 只使用本地缓存
    }
)
```

### 方案5: 使用更小的模型 ⭐⭐⭐

```python
# 使用更小的模型，下载更快
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/paraphrase-MiniLM-L3-v2",
    model_kwargs={'device': 'cpu'}
)
```

## 🚀 快速修复代码

### 创建一个修复版本的存储脚本

在 `store_to_chroma.py` 中添加镜像设置：

```python
# 在文件开头添加
import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

# 其余代码保持不变
from langchain_community.embeddings import HuggingFaceEmbeddings
...
```

### 完整修复示例

```python
import os
# 设置镜像 - 在导入其他模块之前
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

from src.store_to_chroma import LegalRAGStorage

# 创建存储管理器（会自动使用镜像）
storage = LegalRAGStorage(
    collection_name="legal_docs",
    persist_directory="./rag_law/chroma"
)

# 继续正常使用...
```

## 🔧 修改现有代码

### 修改 `store_to_chroma.py`

在第1行后添加：

```python
"""
将文本分块存储到ChromaDB数据库
"""

# 添加这一行 - 设置HuggingFace镜像
import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

# 其余代码保持不变
import sys
from pathlib import Path
...
```

### 修改 `quick_store.py`

同样在开头添加镜像设置：

```python
"""
快速存储示例
"""
import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

# 其余代码保持不变
...
```

## 📋 测试连接

### 测试脚本

创建 `test_connection.py`:

```python
import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

from langchain_community.embeddings import HuggingFaceEmbeddings

try:
    print("正在测试连接...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    
    # 测试嵌入
    test_text = "测试文本"
    embedding = embeddings.embed_query(test_text)
    
    print(f"✓ 连接成功！")
    print(f"✓ 嵌入向量维度: {len(embedding)}")
    
except Exception as e:
    print(f"❌ 连接失败: {e}")
```

运行测试：
```bash
python test_connection.py
```

## 🌐 其他镜像选项

如果 hf-mirror.com 不可用，可以尝试：

```python
# 阿里云镜像
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.aliyun.com'

# 或清华镜像
os.environ['HF_ENDPOINT'] = 'https://huggingface.tuna.tsinghua.edu.cn'
```

## 💡 推荐工作流程

### 立即可用（现在就试试）

```bash
# 方式1: 使用离线模式
python src/offline_store.py

# 方式2: 使用镜像
$env:HF_ENDPOINT="https://hf-mirror.com"
python src/quick_store.py
```

### 长期解决方案

1. **配置环境变量**（推荐）：
   ```bash
   # Windows - 系统环境变量
   # 添加新的用户变量：
   # 变量名: HF_ENDPOINT
   # 变量值: https://hf-mirror.com
   ```

2. **或创建配置文件**：
   创建 `config.py`:
   ```python
   import os
   
   # 网络配置
   os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
   
   # 可选：代理配置
   # os.environ['HTTP_PROXY'] = 'http://proxy:port'
   # os.environ['HTTPS_PROXY'] = 'http://proxy:port'
   ```

   然后在所有脚本开头导入：
   ```python
   from config import *  # 配置环境变量
   ```

## 🎯 现在就解决

**最快的方法**：

```powershell
# PowerShell
$env:HF_ENDPOINT="https://hf-mirror.com"
python src/offline_store.py
```

这会：
1. 设置国内镜像
2. 运行离线模式脚本
3. 使用简单的嵌入方法（如果镜像也不可用）

## 📞 仍有问题？

如果以上方案都不行：

1. **检查网络**：确保可以访问 https://hf-mirror.com
2. **检查防火墙**：临时关闭防火墙测试
3. **检查代理**：如果使用代理，配置代理设置
4. **使用离线模式**：运行 `python src/offline_store.py`

---

**推荐步骤**：

1. 先试试离线模式：`python src/offline_store.py`
2. 如果可以工作，再配置镜像使用完整功能
3. 配置完成后，运行：`python src/quick_store.py`