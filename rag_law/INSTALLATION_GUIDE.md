# 法律RAG系统安装和故障排除指南

## 📋 问题总结

您遇到的 `test_chroma_connection.py` 代码报错是因为缺少必要的依赖包。这是正常的，因为我们在创建代码时还没有安装所有依赖。

## 🔧 修复步骤

### 1. 安装核心依赖

```bash
# 进入项目目录
cd rag_law

# 安装所有依赖
pip install -r requirements.txt
```

### 2. 验证安装

```bash
# 运行安装测试
python src/test_installation.py

# 运行语法检查（不依赖外部包）
python src/syntax_check.py
```

### 3. 测试Chroma连接

```bash
# 安装依赖后运行连接测试
python src/test_chroma_connection.py
```

## 📦 依赖包说明

### 核心依赖（必须安装）
- `chromadb>=0.4.0`: 向量数据库
- `langchain>=0.1.0`: LangChain框架
- `langchain-community>=0.0.10`: LangChain社区组件

### 嵌入模型依赖（必须安装）
- `sentence-transformers>=2.2.0`: 文本嵌入模型
- `transformers>=4.30.0`: Transformers库
- `torch>=2.0.0`: PyTorch（嵌入模型需要）

### 文档处理依赖（推荐安装）
- `python-docx>=0.8.11`: Word文档处理
- `PyPDF2>=3.0.0`: PDF文档处理

### 可选依赖
- `fastapi>=0.100.0`: Web API框架
- `uvicorn>=0.23.0`: ASGI服务器

## 🚀 快速开始流程

### 步骤1：环境准备

```bash
# 创建虚拟环境
python -m venv rag_law_env

# 激活虚拟环境
# Windows:
rag_law_env\Scripts\activate
# Linux/Mac:
source rag_law_env/bin/activate

# 更新pip
pip install --upgrade pip
```

### 步骤2：安装依赖

```bash
cd rag_law

# 安装所有依赖
pip install -r requirements.txt

# 如果网络较慢，可以逐个安装
pip install chromadb
pip install langchain
pip install sentence-transformers
pip install python-docx
```

### 步骤3：验证安装

```bash
# 运行安装测试
python src/test_installation.py

# 应该看到类似输出：
# [OK] chromadb 已安装
# [OK] langchain_core 已安装
# [OK] 文本处理: [OK]
# [OK] Chroma功能: [OK]
```

### 步骤4：准备数据

```bash
# 创建text目录（如果不存在）
mkdir -p text

# 将您的Word文档放入text目录
# 例如: text/民法典.docx, text/刑法.docx 等
```

### 步骤5：测试Word文档处理

```bash
# 运行Word文档处理测试
python src/test_word_processing.py

# 运行Word文档处理演示
python src/process_word_docs.py
```

### 步骤6：测试Chroma连接

```bash
# 运行Chroma连接测试
python src/test_chroma_connection.py

# 应该看到类似输出：
# ✓ Chroma连接初始化成功
# ✓ 成功添加 2 个测试文档
# ✓ 查询成功，返回 2 个结果
# 🎉 所有测试通过！
```

## 🛠️ 常见问题解决

### 问题1：pip安装失败

**症状**：`pip install -r requirements.txt` 失败

**解决方案**：
```bash
# 逐个安装依赖
pip install chromadb
pip install langchain
pip install langchain-community
pip install sentence-transformers
pip install python-docx

# 如果仍然失败，尝试使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

### 问题2：torch/cuda相关错误

**症状**：安装sentence-transformers时出现cuda错误

**解决方案**：
```bash
# 安装CPU版本的torch
pip install torch --index-url https://download.pytorch.org/whl/cpu

# 然后安装sentence-transformers
pip install sentence-transformers
```

### 问题3：内存不足

**症状**：处理大文件时出现内存错误

**解决方案**：
```python
# 在代码中减小块大小
processor = LegalTextProcessor(chunk_size=500, chunk_overlap=100)

# 或者使用更简单的分块策略
processor = LegalTextProcessor(chunk_size=300, chunk_overlap=50)
```

### 问题4：Word文档读取失败

**症状**：处理Word文档时出错

**解决方案**：
```bash
# 确保安装了python-docx
pip install python-docx

# 检查文档格式
# 确保是.docx格式，不是.doc格式
```

## 📊 功能验证清单

### ✅ 基础功能
- [ ] 语法检查通过
- [ ] 所有依赖安装成功
- [ ] 文本处理器正常工作
- [ ] Word文档读取正常

### ✅ 核心功能
- [ ] Chroma连接正常
- [ ] 文档添加功能正常
- [ ] 查询功能正常
- [ ] 条件查询正常

### ✅ 高级功能
- [ ] 法律条款分块正常
- [ ] 章节分块正常
- [ ] 元数据管理正常
- [ ] 多文档处理正常

## 🎯 预期输出示例

### 成功安装后：
```
法律RAG系统 - 安装和功能测试
==================================================

1. 检查核心依赖:
[OK] chromadb 已安装
[OK] langchain_core 已安装
[OK] langchain_text_splitters 已安装

2. 检查可选依赖:
[OK] docx 已安装
[OK] PyPDF2 已安装
[OK] sentence_transformers 已安装

4. 测试核心功能:
[OK] 导入文本处理器成功
[OK] 创建文本处理器成功
[OK] 文本分块成功，生成 2 个块
[OK] 导入Chroma模块成功
[OK] 创建配置成功

[OK] 所有测试通过！系统准备就绪。
```

### Word文档处理成功：
```
=== Word文档处理示例 ===
✓ 找到 1 个Word文档

📄 处理文件: 民法典.docx

策略1: 智能分块
  生成 15 个文档块
  块 1 (article): 为了保护民事主体的合法权益，调整民事关系，维护社会和经济秩序...
  块 2 (article): 民法调整平等主体的自然人、法人和非法人组织之间的人身关系...

策略2: 条款分块
  生成 12 个条款块
  条款 第一条: 为了保护民事主体的合法权益，调整民事关系...
  条款 第二条: 民法调整平等主体的自然人、法人和非法人组织...
```

## 🔄 后续步骤

1. **数据准备**：收集您的法律文档，放入 `text/` 目录
2. **参数调优**：根据文档特点调整分块参数
3. **系统集成**：将处理后的文档集成到完整的RAG系统中
4. **性能优化**：根据需要优化性能和存储
5. **界面开发**：开发用户界面或API接口

## 📞 获取帮助

如果在安装或使用过程中遇到问题：

1. 查看错误信息，对照本指南的故障排除部分
2. 运行 `python src/syntax_check.py` 检查代码语法
3. 运行 `python src/test_installation.py` 检查依赖安装
4. 参考 `README.md` 和 `WORD_DOCS_GUIDE.md` 获取详细使用说明

通过以上步骤，您应该能够成功安装和运行法律RAG系统。