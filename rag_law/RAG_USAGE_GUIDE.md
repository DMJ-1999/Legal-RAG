# 法律RAG + 通义千问 使用指南

## 🎯 系统概述

这是一个完整的法律RAG（检索增强生成）系统，结合了：
- **ChromaDB** - 向量数据库存储和检索
- **通义千问** - 阿里云大语言模型
- **Sentence Transformers** - 文本嵌入模型

## 📋 系统架构

```
用户问题
    ↓
[文本嵌入]
    ↓
[向量检索] ← ChromaDB (1092个法律文档)
    ↓
[上下文构建]
    ↓
[LLM生成] ← 通义千问API
    ↓
答案输出
```

## 🚀 快速开始

### 步骤1: 获取API密钥

1. 访问 [通义千问控制台](https://dashscope.console.aliyun.com/apiKey)
2. 创建并复制API密钥

### 步骤2: 设置环境变量

**Windows (临时):**
```bash
set DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxx
```

**Windows (永久):**
1. 右键"此电脑" → 属性 → 高级系统设置
2. 环境变量 → 新建用户变量
3. 变量名: `DASHSCOPE_API_KEY`
4. 变量值: `your-api-key`

**Linux/Mac:**
```bash
export DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxx
# 添加到 ~/.bashrc 或 ~/.zshrc 永久生效
echo 'export DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxx' >> ~/.bashrc
```

### 步骤3: 安装依赖

```bash
pip install requests
pip install langchain-community
pip install sentence-transformers
```

### 步骤4: 启动RAG系统

```bash
cd d:\Project\VSCode\langchain-master\rag_law

# 启动系统
python src/start_rag.py
```

## 💬 使用示例

### 交互式问答

```bash
python src/start_rag.py
```

**示例对话：**

```
============================================================
法律RAG系统 - 交互式问答
============================================================

请输入您的问题: 刑法的立法目的是什么？

============================================================
问题: 刑法的立法目的是什么？
============================================================

[步骤1] 检索相关法律文档...
✓ 找到 3 个相关文档:
  1. 刑法.docx (相似度: 85.32%)
     第二条　中华人民共和国刑法的任务，是用刑罚同一切犯罪行为作斗争...
  2. 刑法.docx (相似度: 79.15%)
     第一条　为了惩罚犯罪，保护人民...
  3. 民法典.docx (相似度: 45.23%)
     为了保护民事主体的合法权益...

[步骤2] 构建提示词...

[步骤3] 调用通义千问生成答案...

============================================================
答案:
------------------------------------------------------------
根据《中华人民共和国刑法》的相关规定，刑法的立法目的主要包括：

1. **惩罚犯罪**：刑法第一条明确规定，为了惩罚犯罪，保护人民...

2. **保护人民**：用刑罚同一切犯罪行为作斗争，保护人民的合法权益...

3. **维护秩序**：保卫国家安全，保卫人民民主专政的政权和社会主义制度...

这些目的体现了刑法作为国家基本法律的重要地位。
============================================================

是否查看来源详情? (y/n): y

文档 1:
来源: 刑法.docx
内容: 第二条　中华人民共和国刑法的任务，是用刑罚同一切犯罪行为作斗争，
以保卫国家安全，保卫人民民主专政的政权和社会主义制度...
```

### 在代码中使用

```python
import os
os.environ['DASHSCOPE_API_KEY'] = 'your-api-key'

from src.rag_system import LegalRAGSystem

# 创建RAG系统
rag = LegalRAGSystem()

# 查询
result = rag.query("什么是民事权利能力？")

# 获取答案
print(result['answer'])

# 获取来源文档
for doc in result['sources']:
    print(f"来源: {doc['metadata']['file_name']}")
    print(f"内容: {doc['content']}")
```

## 🎛️ 高级配置

### 调整检索参数

```python
# 检索更多文档
result = rag.query("问题", k=5)  # 默认k=3

# 关闭详细输出
result = rag.query("问题", verbose=False)
```

### 选择不同的模型

```python
from src.rag_system import LegalRAGSystem

# 使用不同的通义千问模型
rag = LegalRAGSystem(
    model="qwen-max"  # 可选: qwen-turbo, qwen-plus, qwen-max
)
```

**模型对比：**

| 模型 | 速度 | 质量 | 成本 |
|------|------|------|------|
| qwen-turbo | 最快 | 良好 | 最低 |
| qwen-plus | 中等 | 优秀 | 中等 |
| qwen-max | 较慢 | 最佳 | 最高 |

### 自定义提示词

```python
from src.qwen_api import QwenAPI

qwen = QwenAPI()

# 自定义系统提示
system_prompt = """你是一个专业的法律顾问。
请用简单易懂的语言解释法律条文。
必要时提供实际案例说明。"""

question = "什么是善意取得？"
context = "相关法律条文..."

# 使用自定义提示
answer = qwen.chat([
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": f"参考：{context}\n\n问题：{question}"}
])
```

## 📊 性能优化

### 1. 调整检索数量

```python
# 简单问题：少检索
result = rag.query("刑法第一条是什么？", k=2)

# 复杂问题：多检索
result = rag.query("盗窃罪的构成要件是什么？", k=5)
```

### 2. 缓存嵌入向量

```python
# 嵌入向量会被自动缓存
# 第一次查询较慢，后续查询更快
```

### 3. 使用GPU加速

```python
# 如果有GPU，可以加速嵌入计算
from langchain_community.embeddings import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={'device': 'cuda'}  # 使用GPU
)
```

## 🔧 故障排除

### 问题1: API密钥无效

```
错误: API调用失败: 401 Unauthorized
```

**解决方案：**
1. 检查API密钥是否正确
2. 确认环境变量已设置
3. 验证密钥是否有余额

### 问题2: 模型加载失败

```
错误: 无法加载嵌入模型
```

**解决方案：**
```bash
# 设置镜像
export HF_ENDPOINT=https://hf-mirror.com

# 或手动下载模型
```

### 问题3: 检索不到相关文档

```
找到 0 个相关文档
```

**解决方案：**
```bash
# 检查数据库
python src/verify_data.py

# 确认文档数量 > 0
```

### 问题4: 内存不足

```
错误: MemoryError
```

**解决方案：**
```python
# 减少检索文档数
result = rag.query("问题", k=1)
```

## 📚 相关文档

- **DATABASE_VIEWER_GUIDE.md** - 查看数据库内容
- **CHROMA_STORAGE_GUIDE.md** - 存储文档到数据库
- **NETWORK_FIX_GUIDE.md** - 网络问题解决

## 🎯 最佳实践

### 1. 问题优化

**不好的问题：**
```
刑法是什么？
```

**好的问题：**
```
刑法第二条规定的刑法任务是什么？
```

### 2. 迭代优化

```python
# 第一次查询
result1 = rag.query("盗窃罪")

# 根据结果细化
result2 = rag.query("盗窃罪的量刑标准是什么？", k=5)
```

### 3. 验证答案

```python
result = rag.query("问题")

# 检查来源
for doc in result['sources']:
    if doc['distance'] > 0.5:  # 相似度低
        print("⚠️ 警告：相关度较低")
```

## 🚦 下一步

1. **添加更多法律文档** - 提高覆盖面
2. **调整分块策略** - 优化检索效果
3. **集成Web界面** - 提供更好的用户体验
4. **添加历史记录** - 支持多轮对话

---

**立即开始：**

```bash
# 1. 设置API密钥
set DASHSCOPE_API_KEY=your-key

# 2. 启动系统
python src/start_rag.py

# 3. 开始提问！
```