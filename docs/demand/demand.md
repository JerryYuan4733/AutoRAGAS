# RAGFlow + RAGAS 自动化评估需求文档

## 需求概述

构建一个自动化评估流程，通过调用 RAGFlow API 获取 RAG 系统的回答和检索的 Chunks，然后使用 RAGAS 框架进行评估，验证指定知识库和 Chat 的效果。

## 背景

当前 RAGFlow 测试环境中存在多个知识库 (Dataset) 和配置好的对话 (Chat)。需要实现使用 RAGAS 标准自动化评估指定的知识库和 Chat。同时用户可以通过 API 自由配置 Chat 的各项参数。

---

## 核心功能需求

### 1. 测试问题自动生成

**需求**：从知识库源文档自动生成测试问题集和对应的标准答案 (Ground Truth)

**源文件位置**：`resource/kb01/faqs记录.xlsx`

**生成要求**：
- 问题风格要发散、模糊，像真人提问一样
- 不能太简单直接，要有变化和多样性
- 同时生成对应的标准答案 (Ground Truth)

### 2. RAGAS 评估指标

**全部 5 个指标都需要**：

| 指标 | 说明 | 需要 Ground Truth |
|------|------|------------------|
| Faithfulness | 回答是否忠于检索内容 | ❌ |
| Answer Relevancy | 回答与问题的相关性 | ❌ |
| Context Precision | 检索内容的精确度 | ❌ |
| Context Recall | 检索内容的召回率 | ✅ |
| Answer Correctness | 回答的正确性 | ✅ |

### 3. Chat 参数自由配置

**支持所有 RAGFlow API 参数的自由组合**：

**LLM 参数**：
- `model_name` - 模型名称
- `temperature` - 温度
- `top_p` - 核采样
- `presence_penalty` - 存在惩罚
- `frequency_penalty` - 频率惩罚

**检索参数**：
- `similarity_threshold` - 相似度阈值
- `vector_similarity_weight` - 向量相似度权重
- `top_n` / `top_k` - 检索数量
- `use_kg` - 是否使用知识图谱
- `toc_enhance` - TOC 增强
- `rerank_id` - Rerank 模型
- `keyword` - 关键词搜索
- `cross_languages` - 跨语言搜索

### 4. 知识库与 Chat 选择

**方式**：通过 ID 直接指定

### 5. 评估报告输出

**支持所有格式**：
- 控制台直接打印
- JSON 文件
- CSV/Excel 文件
- HTML 可视化报告

### 6. 执行模式

**少量问题（< 20）**，顺序执行即可

---

## 环境配置

### RAGFlow 配置

- **测试环境地址**：`http://172.30.2.29:80/`
- **API-Key**：`ragflow-1MU6k3FaNOqaREG9dK4rvtZSlFykNwxmpf3mHqp11TQ`

### RAGFlow 默认模型配置

| 类型 | 模型 |
|------|------|
| LLM | gpt-4.1 |
| Embedding | text-embedding-3-large |
| Rerank | gte-rerank |
| VLM | 未配置 |
| ASR | 未配置 |
| TTS | 未配置 |

### 本地开发环境

- **Python 环境**：conda 的 LLM 环境
- **依赖**：ragas 已安装

---

## 数据流程

```mermaid
flowchart LR
    A[知识库源文档<br/>faqs记录.xlsx] --> B[自动生成问题<br/>+ Ground Truth]
    B --> C[调用 RAGFlow API]
    C --> D[获取 Chunks + Answer]
    D --> E[RAGAS 5指标评估]
    E --> F[多格式报告输出]
```

---

## RAGAS 数据字段映射

| RAGAS 字段 | 来源 |
|-----------|------|
| User Input (Query) | 自动生成的测试问题 |
| Retrieved Context (Contexts) | RAGFlow API `reference.chunks` |
| Response (Answer) | RAGFlow API `answer` |
| Ground Truth (Reference) | 自动生成的标准答案 |

---

## 参考资料

- RAGAS：https://github.com/vibrantlabsai/ragas
- RAGFlow 官方 API 文档：https://ragflow.io/docs/http_api_reference
