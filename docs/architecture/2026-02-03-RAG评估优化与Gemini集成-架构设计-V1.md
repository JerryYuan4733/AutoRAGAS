# RAG评估优化与Gemini集成 - 架构设计 V1

**创建日期**: 2026-02-03
**状态**: Draft

## 1. 系统架构

本阶段重点对**基础设施层**和**业务逻辑层**进行重构，以支持多模型后端和高并发评估。

```mermaid
graph TB
    subgraph CLI ["Interface Layer"]
        Main[CLI Main]
    end

    subgraph Service ["Service Layer"]
        Orchestrator[Evaluator Service]
    end

    subgraph Domain ["Domain Layer"]
        QGen[Question Generator]
        RAGFlow[RAGFlow Client]
        Ragas[RAGAS Evaluator]
        Repo[Reporter]
        SumGen[Summary Generator]
    end

    subgraph Infra ["Infrastructure Layer"]
        subgraph LLM ["LLM Client Factory"]
            Base[BaseLLMClient]
            OpenAI[OpenAILLMClient]
            Gemini[GeminiLLMClient]
        end
        Excel[Excel Parser]
    end

    Main --> Orchestrator
    Orchestrator --> QGen
    Orchestrator --> RAGFlow
    Orchestrator --> Ragas
    Orchestrator --> Repo
    Orchestrator --> SumGen
    
    QGen --> LLM
    Ragas --> LLM
    SumGen --> LLM
    
    LLM --> Base
    Base <|-- OpenAI
    Base <|-- Gemini
```

### 关键变更点
1.  **多模型支持**: 基础设施层引入 `LLM Client Factory`，屏蔽 OpenAI 和 Gemini 的差异。
2.  **并发评估**: `RAGAS Evaluator` 内部实现并发控制，利用 `asyncio` 并行发送请求。
3.  **智能总结**: 新增 `Summary Generator` 模块，负责调用 LLM 生成自然语言报告。

## 2. 技术选型

| 模块 | 技术 | 选型理由 |
|------|------|----------|
| **LLM SDK** | `google-genai` | Google 官方最新 Python SDK，支持 Gemini 1.5 Flash/Pro 等模型，原生异步支持。 |
| **并发控制** | `asyncio.Semaphore` | Python 原生协程并发控制，适合 I/O 密集型的 LLM API 请求，比多线程更轻量高效。 |
| **重试机制** | `tenacity` | 强大的重试库，用于处理 LLM API 的临时性错误（如 Rate Limit, 502 等）。 |
| **Markdown** | `jinja2` (可选) | 用于生成复杂的 Markdown 报告模板（如果逻辑复杂），简单情况可使用 f-string。 |

## 3. 数据模型设计

### 3.1 实体变更

#### `Question` (src/schemas/question.py)
新增 `original_question` 字段，用于追溯原始 FAQ 问题。
```python
class Question(BaseModel):
    id: str
    original_question: str  # [NEW] 原始问题
    generated_question: str
    ground_truth: str
    ...
```

#### `EvaluationResult` (src/schemas/evaluation.py)
新增 `original_question` 字段，用于报告展示。
```python
class EvaluationResult(BaseModel):
    question_id: str
    original_question: str  # [NEW]
    question: str  # generated_question
    ...
```

## 4. 模块详细设计

### 4.1 LLM Client 重构
将原 `src/infra/llm_client.py` 拆分为包 `src/infra/llm/`：
*   `base.py`: 定义 `BaseLLMClient` 抽象基类 (Protocol)。
*   `openai.py`: 封装 `AsyncOpenAI`。
*   `gemini.py`: 封装 `google.genai.Client`。
*   `factory.py`: 根据 `config.yaml` 实例化对应客户端。

### 4.2 并发评估流程
在 `RAGASEvaluator.evaluate` 中：
1.  创建 `asyncio.Semaphore(max_concurrency)`。
2.  创建所有问题的 `evaluate_single` 任务列表。
3.  使用 `asyncio.gather` 并发执行。
4.  在 `evaluate_single` 内部获取 Semaphore，确保并发数受控。

### 4.3 智能总结生成
`SummaryGenerator` 类：
*   **输入**: `EvaluationReport` 对象（包含分数、通过率、失败案例）。
*   **Prompt**: 
    > "你是一个专业的 QA 测试专家。基于以下 RAG 系统评估数据：平均分...，失败案例...。请生成一份简明的评估总结报告（Markdown格式），包含总体评价、问题分析和优化建议。"
*   **输出**: 字符串，保存为 `summary_{timestamp}.md`。

## 5. API 与配置设计

### 5.1 配置文件更新 (config.yaml)
```yaml
llm:
  provider: "gemini" # 枚举: openai, gemini
  model: "gemini-1.5-flash"
  api_key: "..."
  base_url: "..." # 可选
execution:
  max_concurrency: 5 # [NEW] 并发数量控制
```

### 5.2 命令行接口
更新 `src/cli/main.py`：
*   支持逗号分隔格式：`--format html,md`
*   解析逻辑：`formats = value.split(",")`

## 6. 部署与兼容性
*   **依赖管理**: 添加 `google-genai` 到 pyproject.toml。
*   **兼容性**: 确保 `provider: openai` 时行为与旧版本完全一致。
