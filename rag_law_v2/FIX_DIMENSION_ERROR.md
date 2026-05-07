# 向量维度不匹配问题解决方案

## ❌ 遇到的错误

```
chromadb.errors.InvalidArgumentError: Collection expecting embedding with dimension of 172, got 768
```

## 🔍 问题原因

**错误原因：** 向量维度不匹配

- **旧数据库**：使用172维的嵌入向量（可能是之前的简单嵌入方法）
- **新模型**：`text2vec-base-chinese` 生成768维的嵌入向量
- **冲突**：ChromaDB要求同一个集合中的向量维度必须一致

## ✅ 解决方案

### 方案1：清空数据重新导入（推荐）

直接使用 `--clear` 参数清空旧数据：

```bash
python ingest.py --clear
```

这会：
1. 删除旧的向量数据
2. 重新创建集合
3. 使用新的中文嵌入模型导入数据

### 方案2：手动确认后清空

运行导入脚本，会自动检测并提示：

```bash
python ingest.py
```

输出：
```
⚠️  检测到集合中已有数据
  如果之前使用了不同的嵌入模型，需要清空数据重新导入
  是否清空现有数据重新导入? (y/n):
```

输入 `y` 确认清空。

### 方案3：使用重置脚本

运行专门的数据库重置脚本：

```bash
python fix_dimension.py
```

按照提示操作：
```
确认要清空数据库吗? (yes/no): yes
```

然后运行：
```bash
python ingest.py
```

## 📊 验证修复

修复后，重新运行导入：

```bash
python ingest.py --clear
```

应该看到：
```
============================================================
法律文档数据摄入
============================================================

[步骤1] 加载文档...
总共加载 7 个文档片段

[步骤2] 文本分块...
✓ 文档分块完成: 7 个文档 -> 1426 个文本块

[步骤3] 初始化嵌入模型...
正在加载嵌入模型: shibing624/text2vec-base-chinese
✓ 成功加载嵌入模型: shibing624/text2vec-base-chinese
  嵌入维度: 768

[步骤4] 初始化向量存储...
✓ 创建新集合: legal_documents_v2

[步骤5] 批量嵌入和存储...
正在添加 1426 个文本块到向量存储...
✓ 成功添加 1426 个文本块
  当前总文档数: 1426
```

## 🎯 为什么会出现这个问题？

1. **第一次运行**：使用了默认的简单嵌入方法（172维）
2. **第二次运行**：使用了中文专用嵌入模型（768维）
3. **ChromaDB限制**：同一个集合中所有向量必须维度一致

## 🔧 预防措施

在 `ingest.py` 中已添加自动检测：
- 检测向量维度是否匹配
- 自动提示用户清空数据
- 提供清晰的错误信息

## 📝 相关文件

- **ingest.py** - 数据导入脚本（已添加维度检查）
- **fix_dimension.py** - 数据库重置工具
- **vector_store.py** - 向量存储模块（已改进错误处理）

## 💡 技术说明

### 嵌入向量维度对比

| 嵌入方法 | 维度 | 用途 |
|---------|------|------|
| 简单TF-IDF嵌入 | 172 | v1的备用方案 |
| all-MiniLM-L6-v2 | 384 | 英文模型 |
| text2vec-base-chinese | **768** | **v2推荐的中文模型** |
| paraphrase-multilingual-MiniLM-L12-v2 | 384 | 多语言备用模型 |

### 如何选择嵌入模型？

在 `config/settings.py` 中修改：

```python
@dataclass
class EmbeddingConfig:
    # 主模型：中文专用
    model_name: str = "shibing624/text2vec-base-chinese"

    # 备用模型：多语言
    fallback_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
```

## 🚀 下一步

修复后，继续使用RAG系统：

```bash
# 启动交互式问答
python main.py
```

测试检索效果：
```
请输入您的问题: 邯郸市居住证条例的立法目的是什么？

预期效果：
  - 检索到正确的文档
  - 相似度 > 85%
  - 答案准确引用法律条文
```

---

**问题已解决？** 如果还有其他问题，请查看 [README.md](README.md) 或运行 `python QUICKSTART.py` 获取帮助。
