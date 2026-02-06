# RAGFlow 评估工具 - 技术操作手册

**版本**: v1.0
**更新日期**: 2026-02-03
**适用对象**: 研发工程师, 运维工程师, 交付实施工程师

---

## 1. 项目概览 (Overview)

### 1.1 项目定位
本工具 (`auto-ragas`) 是一个基于 Python 的自动化评估框架，旨在量化评估 RAGFlow 知识库的问答质量。它通过生成对抗网络（GAN）的思想，自动从原始 FAQ 文档中生成测试问题，并利用 RAGAS 框架从五个维度（忠实度、相关性、精确度等）对 RAGFlow 的回答进行打分。

### 1.2 核心功能
*   **Auto-Generation (自动生成)**: 从 Excel/CSV 知识库自动生成发散性测试问题集。
*   **RAGFlow Integration (对接)**: 自动调用 RAGFlow API 发起提问并获取检索上下文。
*   **Dual-Evaluation (双重评估)**: 
    *   **Ground Truth 对比**: 验证回答 factual correctness。
    *   **RAGAS Metrics**: 评估 Context 质量和 Hallucination（幻觉）。
*   **Reporting (报告)**: 生成 HTML/CSV 可视化测试报告。

### 1.3 数据流向
```mermaid
graph LR
    A[FAQ Excel源文件] -->|ExcelParser| B(QuestionGenerator)
    B -->|LLM生成| C[测试问题集 Question Set]
    C -->|HTTP请求| D[RAGFlow System]
    D -->|Retrieved Context + Answer| E(RAGASEvaluator)
    E -->|Ragas打分| F[Evaluation Report]
```

---

## 2. 环境与前置准备 (Prerequisites)

在运行本工具前，请确保满足以下硬性条件。

### 2.1 系统环境
*   **OS**: Windows 10+, macOS, Linux (推荐 Ubuntu 22.04)
*   **Python**: 3.10 或更高版本 (强烈推荐使用 `uv` 进行环境管理)
*   **Network**: 必须能够访问 OpenAI API (api.openai.com) 用于评估打分。

### 2.2 核心依赖安装
项目使用 `pyproject.toml` 管理依赖。

```bash
# 1. 克隆项目
git clone <repository_url>
cd auto-ragas

# 2. 创建并激活虚拟环境 (推荐使用 uv)
pip install uv
uv venv
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 3. 安装依赖
uv pip install -e .
```

### 2.3 关键服务准备
你需要提前准备以下两个服务的接入凭证：

1.  **OpenAI API (用于评估打分)**:
    *   **API Key**: `sk-xxxx`
    *   **Base URL**: 如果使用国内中转，需准备中转地址 (如 `https://api.deepseek.com/v1`)
    
2.  **RAGFlow 服务 (被测对象)**:
    *   **Server URL**: RAGFlow 的 API 地址 (如 `http://192.168.1.100`)
    *   **API Key**: 在 RAGFlow 用户设置页面获取 (`ragflow-xxxx`)
    *   **Chat ID**: 你要测试的对话助手 ID (在 RAGFlow 对话窗口 URL 中获取)

---

## 3. 快速上手 (Quick Start)

### Step 1: 准备配置文件
复制示例配置并修改：

```bash
cp config.yaml my_config.yaml
```

编辑 `my_config.yaml` 填入你的 Key：

```yaml
llm:
  api_key: "sk-your-openai-key"
  base_url: "https://api.openai.com/v1"  # 可选

ragflow:
  api_key: "ragflow-your-key"
  host: "http://localhost:9380"
```

### Step 2: 准备测试数据
准备一个 CSV 文件 (例如 `test.csv`)，至少包含两列：
*   `question` (问题)
*   `answer` (标准答案)

### Step 3: 运行评估
```bash
python -m src evaluate --config my_config.yaml --chat-id <your-chat-id> --file test.csv
```

### Step 4: 查看报告
运行完成后，`reports/` 目录下会生成 HTML 和 CSV 格式的评估报告。

---

## 4. 全量配置详解 (Configuration Reference)

`config.yaml` 是项目的核心控制文件，所有参数均支持通过环境变量覆盖（环境变量前缀 `AUTO_RAGAS_`）。

### 4.1 LLM 配置 (`llm`)
用于评估打分和问题生成的大模型配置。

| 参数名 | 类型 | 必填 | 说明 | 示例 |
| :--- | :--- | :--- | :--- | :--- |
| `api_key` | string | **是** | OpenAI 格式的 API Key | `sk-xxxx` |
| `base_url` | string | 否 | API 接口地址，默认 OpenAI 官方 | `https://api.deepseek.com` |
| `model` | string | 否 | 用于评估的主模型，建议用 GPT-4 | `gpt-4` |
| `temperature` | float | 否 | 随机度，评估时建议设为 0 | `0.0` |

### 4.2 RAGFlow 配置 (`ragflow`)
对接被测 RAGFlow 系统的参数。

| 参数名 | 类型 | 必填 | 说明 | 示例 |
| :--- | :--- | :--- | :--- | :--- |
| `api_key` | string | **是** | RAGFlow 系统 API Key | `ragflow-xxxx` |
| `host` | string | 否 | RAGFlow 服务地址 | `http://192.168.1.100:80` |
| `timeout` | int | 否 | 请求超时时间（秒） | `60` |

### 4.3 RAGAS 配置 (`ragas`)
评估指标和 Embedding 模型的选择。

| 参数名 | 类型 | 默认值 | 说明 |
| :--- | :--- | :--- | :--- |
| `metrics` | list | [faithfulness, ...] | 启用的评估指标列表，可选值：`faithfulness`, `answer_relevancy`, `context_precision`, `context_recall`, `answer_correctness` |
| `embedding_model` | string | text-embedding-ada-002 | 用于计算相关性的向量模型。**注意：如果使用非 OpenAI，需确保 base_url 支持该 embedding 模型** |

---

## 5. CLI 指令集 (Command Reference)

所有命令均通过 `python -m src <command>` 执行。

### 5.1 `evaluate` - 执行评估
核心命令，执行完整的“生成-评估-报告”流程。

**参数列表**:
*   `--chat-id` (必需): RAGFlow 中的 Chat ID。
*   `--file`: 本地测试文件路径 (Excel/CSV)。如果不传，需确保 `config.yaml` 中配置了 `test_data.input_file`。
*   `--config`: 配置文件路径，默认为 `config.yaml`。
*   `--limit`: 限制评估的问题数量（用于快速测试），例如 `--limit 5`。
*   `--no-cache`: 禁用缓存，强制重新生成问题和评估。

**示例**:
```bash
# 评估指定文件，限制跑前 5 条，使用自定义配置
python -m src evaluate \
  --chat-id c1df3-xxxx \
  --file ./data/my_faq.xlsx \
  --config production.yaml \
  --limit 5
```

### 5.2 `list-chats` - 列出助手
查看当前 RAGFlow 账号下所有可用的 Chat ID。

```bash
python -m src list-chats
```

### 5.3 `list-datasets` - 列出知识库
查看当前 RAGFlow 账号下所有的知识库 ID (Dataset ID)。

```bash
python -m src list-datasets
```

---

## 6. 常见故障排查 (Troubleshooting)

### Q1: `ConnectionError: Verify that RAGFlow server is running`
*   **原因**: 无法连接到 RAGFlow 服务。
*   **解决**: 
    1. 检查 `config.yaml` 中的 `ragflow.host` 是否正确。
    2. 如果是 Docker 部署，确保网络畅通（例如 localhost vs 容器 IP）。
    3. 尝试 `curl <host>/api/v1` 看看是否联通。

### Q2: `RateLimitError: You exceeded your current quota`
*   **原因**: LLM (OpenAI) 额度耗尽或速率受限。
*   **解决**:
    1. 检查 LLM `api_key` 余额。
    2. 如果使用免费 API，尝试在代码中增加请求间隔 (delay)。
    3. 切换到其他供应商的 API (修改 `base_url`)。

### Q3: `ExcelParseError: 需要 '问题' 和 '答案' 列`
*   **原因**: 上传的 Excel/CSV 表头无法识别。
*   **解决**: 确保文件中至少包含“问题/Question”和“答案/Answer”两列。系统支持多种常见表头别名（如“标题”、“内容”等），但建议使用标准命名。

### Q4: 评分全是 0 分或 `nan`？
*   **原因**:
    1. RAGFlow 返回了“欢迎使用”等非业务回答（系统会自动跳过，但如果配置不对可能导致）。
    2. 检索没召回任何内容 (`contexts` 为空)，导致无法计算 Faithfulness。
*   **解决**:
    1. 检查 RAGFlow 知识库解析是否成功（Chunk 数是否 > 0）。
    2. 检查 `ragas.embedding_model` 是否可用。
