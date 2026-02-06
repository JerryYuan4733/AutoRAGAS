# RAG评估优化与Gemini集成 - 架构设计 V2

**编号**: ARCH-002  
**功能**: RAG评估优化与Gemini集成  
**状态**: Draft  
**创建日期**: 2026-02-03  
**版本**: V2.0  
**关联需求**: [SPEC-002](../demand/2026-02-03-1540-RAG评估优化与Gemini集成-需求规格.md)

---

## 1. 架构概述

### 1.1 设计目标

| 目标 | 说明 |
|------|------|
| **多模型支持** | 工厂模式支持 OpenAI / Gemini 动态切换 |
| **并发优化** | 基于 asyncio.Semaphore 实现并发评估 |
| **报告增强** | 支持 MD/CSV/HTML 多格式 + AI 智能总结 |
| **兼容保障** | 完全兼容现有 OpenAI 配置 |

### 1.2 分层架构

```mermaid
graph TB
    subgraph Interface["接口层 (Interface Layer)"]
        CLI["CLI Main<br/>src/cli/main.py"]
    end

    subgraph Application["应用层 (Application Layer)"]
        Evaluator["Evaluator Service<br/>src/services/evaluator.py"]
    end

    subgraph Domain["领域层 (Domain Layer)"]
        QGen["QuestionGenerator<br/>问题生成器"]
        RAGFlow["RAGFlowClient<br/>RAGFlow 客户端"]
        RAGAS["RAGASEvaluator<br/>RAGAS 评估器"]
        Reporter["Reporter<br/>报告生成器"]
        SumGen["SummaryGenerator<br/>智能总结生成器"]
    end

    subgraph Infrastructure["基础设施层 (Infrastructure Layer)"]
        subgraph LLMFactory["LLM 客户端工厂"]
            Base["BaseLLMClient<br/>(Protocol)"]
            OpenAI["OpenAIClient"]
            Gemini["GeminiClient"]
            Factory["LLMClientFactory"]
        end
        FileIO["FileIO<br/>文件读写"]
        ExcelParser["ExcelParser<br/>Excel 解析"]
    end

    CLI --> Evaluator
    Evaluator --> QGen
    Evaluator --> RAGFlow
    Evaluator --> RAGAS
    Evaluator --> Reporter
    Evaluator --> SumGen
    
    QGen --> Factory
    RAGAS --> Factory
    SumGen --> Factory
    
    Factory --> Base
    Base <|-- OpenAI
    Base <|-- Gemini
    
    Reporter --> FileIO
    QGen --> ExcelParser
```

### 1.3 目录结构变更

```
src/
├── cli/
│   └── main.py                 # [修改] 支持逗号分隔 --format
├── core/
│   ├── config.py               # [修改] 新增 max_concurrency
│   └── constants.py            # [修改] 新增 MD 格式常量
├── domain/
│   ├── question_generator.py   # [无变更]
│   ├── ragflow_client.py       # [无变更]
│   ├── ragas_evaluator.py      # [修改] 支持并发评估
│   ├── reporter.py             # [修改] 新增 MD 报告
│   └── summary_generator.py    # [新增] AI 智能总结
├── infra/
│   ├── llm/                    # [新增] LLM 客户端包
│   │   ├── __init__.py
│   │   ├── base.py             # BaseLLMClient Protocol
│   │   ├── openai_client.py    # OpenAI 实现
│   │   ├── gemini_client.py    # Gemini 实现
│   │   └── factory.py          # 工厂方法
│   ├── llm_client.py           # [废弃] 迁移到 llm/ 包
│   └── file_io.py              # [修改] 新增 write_md
├── schemas/
│   ├── question.py             # [无变更] 已有 original_question
│   ├── evaluation.py           # [修改] 新增 original_question
│   └── report.py               # [无变更]
└── services/
    └── evaluator.py            # [修改] 集成 SummaryGenerator
```

---

## 2. 技术选型

| 模块 | 技术 | 版本 | 选型理由 |
|------|------|------|----------|
| **Gemini SDK** | `google-genai` | 1.0+ | Google 官方最新 Python SDK，原生异步支持 |
| **并发控制** | `asyncio.Semaphore` | - | 轻量级协程并发，适合 I/O 密集型 |
| **重试机制** | `tenacity` | 8.0+ | 功能强大的重试库，支持指数退避 |
| **Markdown** | f-string | - | 简单场景直接字符串拼接即可 |

### 2.1 依赖变更

```toml
# pyproject.toml 新增依赖
[project]
dependencies = [
    # ... 现有依赖
    "google-genai>=1.0.0",
    "tenacity>=8.0.0",
]
```

---

## 3. 数据模型设计

### 3.1 配置模型变更

#### ExecutionConfig 扩展

```python
# src/core/config.py
class ExecutionConfig(BaseModel):
    """执行配置"""
    max_retries: int = Field(default=3, ge=0, le=10)
    retry_delay: float = Field(default=1.0, ge=0)
    timeout: int = Field(default=60, ge=10, le=300)
    max_concurrency: int = Field(default=5, ge=1, le=20)  # [NEW] 并发数
```

#### LLMConfig 扩展

```python
# src/core/config.py
class LLMConfig(BaseModel):
    """LLM 配置"""
    provider: str = "openai"  # 枚举: openai, gemini
    model: str = "gpt-4.1"
    embedding_model: str = "text-embedding-ada-002"
    api_key: str | None = None
    base_url: str | None = None
```

### 3.2 评估结果模型变更

```python
# src/schemas/evaluation.py
class EvaluationResult(BaseModel):
    """单题评估结果"""
    question_id: str
    original_question: str  # [NEW] 原始 FAQ 问题
    question: str           # generated_question
    answer: str
    ground_truth: str
    contexts: list[str]
    
    # RAGAS 指标
    faithfulness: float | None = None
    answer_relevancy: float | None = None
    context_precision: float | None = None
    context_recall: float | None = None
    answer_correctness: float | None = None
    
    error: str | None = None
```

### 3.3 配置文件示例

```yaml
# config.yaml
llm:
  provider: "gemini"          # [NEW] 或 "openai"
  model: "gemini-1.5-flash"   # Gemini 模型
  api_key: "AIza..."
  base_url: null              # Gemini 无需设置

execution:
  max_retries: 3
  retry_delay: 1.0
  timeout: 60
  max_concurrency: 5          # [NEW] 并发数

output:
  dir: "./reports"
  formats:
    - console
    - json
    - html
    - md                      # [NEW] Markdown 格式
```

---

## 4. 模块详细设计

### 4.1 LLM 客户端工厂

#### 类图

```mermaid
classDiagram
    class BaseLLMClient {
        <<Protocol>>
        +complete(prompt, system_prompt, temperature, max_tokens) str
        +close() void
    }
    
    class OpenAIClient {
        -client: AsyncOpenAI
        -model: str
        +complete(prompt, system_prompt, temperature, max_tokens) str
        +close() void
    }
    
    class GeminiClient {
        -client: genai.Client
        -model: str
        +complete(prompt, system_prompt, temperature, max_tokens) str
        +close() void
    }
    
    class LLMClientFactory {
        +create(config: LLMConfig) BaseLLMClient
    }
    
    BaseLLMClient <|.. OpenAIClient
    BaseLLMClient <|.. GeminiClient
    LLMClientFactory --> BaseLLMClient
```

#### BaseLLMClient Protocol

```python
# src/infra/llm/base.py
from typing import Protocol

class BaseLLMClient(Protocol):
    """LLM 客户端协议"""
    
    async def complete(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        """生成文本"""
        ...
    
    async def close(self) -> None:
        """关闭客户端"""
        ...
```

#### GeminiClient 实现

```python
# src/infra/llm/gemini_client.py
from google import genai
from google.genai.types import GenerateContentConfig
from tenacity import retry, stop_after_attempt, wait_exponential

class GeminiClient:
    """Gemini LLM 客户端"""
    
    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        self.client = genai.Client(api_key=api_key)
        self.model = model
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        reraise=True
    )
    async def complete(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        config = GenerateContentConfig(
            temperature=temperature,
            max_output_tokens=max_tokens,
            system_instruction=system_prompt,
        )
        
        response = await self.client.aio.models.generate_content(
            model=self.model,
            contents=prompt,
            config=config,
        )
        
        return response.text
    
    async def close(self) -> None:
        pass  # genai.Client 无需显式关闭
```

#### 工厂方法

```python
# src/infra/llm/factory.py
from src.core.config import LLMConfig
from src.infra.llm.base import BaseLLMClient
from src.infra.llm.openai_client import OpenAIClient
from src.infra.llm.gemini_client import GeminiClient

class LLMClientFactory:
    """LLM 客户端工厂"""
    
    PROVIDERS = {
        "openai": OpenAIClient,
        "gemini": GeminiClient,
    }
    
    @classmethod
    def create(cls, config: LLMConfig) -> BaseLLMClient:
        """根据配置创建 LLM 客户端"""
        provider = config.provider.lower()
        
        if provider not in cls.PROVIDERS:
            raise ValueError(f"不支持的 LLM provider: {provider}")
        
        client_class = cls.PROVIDERS[provider]
        
        if provider == "openai":
            return client_class(
                api_key=config.api_key,
                base_url=config.base_url,
                model=config.model,
            )
        elif provider == "gemini":
            return client_class(
                api_key=config.api_key,
                model=config.model,
            )
```

### 4.2 并发评估设计

#### 流程图

```mermaid
sequenceDiagram
    participant E as Evaluator
    participant R as RAGASEvaluator
    participant S as Semaphore
    participant L as LLMClient
    
    E->>R: evaluate_concurrent(questions, responses)
    R->>R: 创建 Semaphore(max_concurrency)
    
    loop 并发任务
        R->>S: acquire()
        R->>L: 评估单个问题
        L-->>R: 返回结果
        R->>S: release()
    end
    
    R-->>E: 汇总所有结果
```

#### 并发评估实现

```python
# src/domain/ragas_evaluator.py (修改)
import asyncio
from tenacity import retry, stop_after_attempt, wait_exponential

class RAGASEvaluator:
    """RAGAS 评估器"""
    
    def __init__(self, ..., max_concurrency: int = 5):
        self.max_concurrency = max_concurrency
        self._semaphore: asyncio.Semaphore | None = None
    
    async def evaluate_concurrent(
        self,
        questions: list[Question],
        responses: list[RAGResponse],
    ) -> list[EvaluationResult]:
        """并发评估"""
        self._semaphore = asyncio.Semaphore(self.max_concurrency)
        
        tasks = [
            self._evaluate_with_semaphore(q, r)
            for q, r in zip(questions, responses)
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 处理异常结果
        return [
            r if isinstance(r, EvaluationResult) 
            else self._create_error_result(questions[i], responses[i], r)
            for i, r in enumerate(results)
        ]
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
    )
    async def _evaluate_with_semaphore(
        self,
        question: Question,
        response: RAGResponse,
    ) -> EvaluationResult:
        """带并发控制的单题评估"""
        async with self._semaphore:
            return await self._evaluate_single(question, response)
```

### 4.3 报告生成器扩展

#### Markdown 报告模板

```python
# src/domain/reporter.py (扩展)
class Reporter:
    """报告生成器"""
    
    def output_markdown(self, report: EvaluationReport) -> str:
        """生成 Markdown 报告"""
        ensure_dir(self.output_dir)
        filename = generate_report_filename("eval", "md")
        path = self.output_dir / filename
        
        md_content = self._generate_markdown(report)
        
        with open(path, "w", encoding="utf-8") as f:
            f.write(md_content)
        
        return str(path)
    
    def _generate_markdown(self, report: EvaluationReport) -> str:
        """生成 Markdown 内容"""
        lines = [
            f"# RAGFlow + RAGAS 评估报告",
            f"",
            f"**评估时间**: {report.timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            f"**Chat ID**: `{report.chat_id}`",
            f"**问题总数**: {report.question_count}",
            f"**成功/失败**: {report.success_count}/{report.failed_count}",
            f"**总耗时**: {report.duration_seconds:.2f}s",
            f"",
            f"## 指标汇总",
            f"",
            f"| 指标 | 平均分 |",
            f"|------|--------|",
        ]
        
        if report.avg_scores:
            lines.extend([
                f"| Faithfulness | {report.avg_scores.faithfulness:.4f} |",
                f"| Answer Relevancy | {report.avg_scores.answer_relevancy:.4f} |",
                f"| Context Precision | {report.avg_scores.context_precision:.4f} |",
                f"| Context Recall | {report.avg_scores.context_recall:.4f} |",
                f"| Answer Correctness | {report.avg_scores.answer_correctness:.4f} |",
            ])
        
        lines.extend([
            f"",
            f"## 详细结果",
            f"",
            f"| ID | 原问题 | 生成问题 | 忠实度 | 相关性 | 正确性 | 状态 |",
            f"|----|--------|----------|--------|--------|--------|------|",
        ])
        
        for r in report.details:
            status = "✅" if r.is_success else f"❌ {r.error}"
            lines.append(
                f"| {r.question_id} | {r.original_question[:20]}... | "
                f"{r.question[:20]}... | {r.faithfulness or 'N/A':.2f} | "
                f"{r.answer_relevancy or 'N/A':.2f} | "
                f"{r.answer_correctness or 'N/A':.2f} | {status} |"
            )
        
        return "\n".join(lines)
```

### 4.4 AI 智能总结生成

#### SummaryGenerator 设计

```python
# src/domain/summary_generator.py (新增)
from src.infra.llm.base import BaseLLMClient
from src.schemas.report import EvaluationReport

SUMMARY_SYSTEM_PROMPT = """
你是一个专业的 QA 测试专家和技术写作者。
你的任务是基于 RAG 系统的评估数据，生成一份简明的自然语言总结报告。
报告应该包含：
1. 总体评价（一句话概括）
2. 关键发现（优势和问题）
3. 优化建议
输出格式为 Markdown。
"""

SUMMARY_PROMPT_TEMPLATE = """
## 评估数据

- **问题总数**: {question_count}
- **成功率**: {success_rate:.1%}
- **平均忠实度**: {faithfulness:.4f}
- **平均回答相关性**: {answer_relevancy:.4f}
- **平均上下文精确度**: {context_precision:.4f}
- **平均上下文召回率**: {context_recall:.4f}
- **平均回答正确性**: {answer_correctness:.4f}

## 失败案例样本 (前3个)

{failed_samples}

请基于以上数据生成评估总结报告。
"""


class SummaryGenerator:
    """AI 智能总结生成器"""
    
    def __init__(self, llm_client: BaseLLMClient):
        self.llm_client = llm_client
    
    async def generate(self, report: EvaluationReport) -> str:
        """生成智能总结"""
        # 构建失败案例样本
        failed_samples = self._format_failed_samples(report)
        
        # 构建 Prompt
        prompt = SUMMARY_PROMPT_TEMPLATE.format(
            question_count=report.question_count,
            success_rate=report.success_count / report.question_count if report.question_count else 0,
            faithfulness=report.avg_scores.faithfulness if report.avg_scores else 0,
            answer_relevancy=report.avg_scores.answer_relevancy if report.avg_scores else 0,
            context_precision=report.avg_scores.context_precision if report.avg_scores else 0,
            context_recall=report.avg_scores.context_recall if report.avg_scores else 0,
            answer_correctness=report.avg_scores.answer_correctness if report.avg_scores else 0,
            failed_samples=failed_samples,
        )
        
        # 调用 LLM 生成总结
        summary = await self.llm_client.complete(
            prompt=prompt,
            system_prompt=SUMMARY_SYSTEM_PROMPT,
            temperature=0.5,
            max_tokens=1500,
        )
        
        return summary
    
    def _format_failed_samples(self, report: EvaluationReport) -> str:
        """格式化失败案例"""
        failed = [r for r in report.details if not r.is_success][:3]
        
        if not failed:
            return "无失败案例"
        
        lines = []
        for r in failed:
            lines.append(f"- **问题**: {r.question[:50]}...")
            lines.append(f"  **错误**: {r.error}")
        
        return "\n".join(lines)
```

---

## 5. 数据流设计

### 5.1 评估流程

```mermaid
flowchart TB
    Start([开始]) --> LoadConfig[加载配置]
    LoadConfig --> CreateFactory[创建 LLM 工厂]
    CreateFactory --> CreateClient{provider?}
    
    CreateClient -->|openai| OpenAI[OpenAIClient]
    CreateClient -->|gemini| Gemini[GeminiClient]
    
    OpenAI --> GenQuestions[生成测试问题]
    Gemini --> GenQuestions
    
    GenQuestions --> CallRAGFlow[调用 RAGFlow API]
    CallRAGFlow --> ConcurrentEval[并发 RAGAS 评估]
    
    ConcurrentEval --> |Semaphore 控制| EvalTask1[评估任务1]
    ConcurrentEval --> |Semaphore 控制| EvalTask2[评估任务2]
    ConcurrentEval --> |Semaphore 控制| EvalTaskN[评估任务N]
    
    EvalTask1 --> Aggregate[汇总结果]
    EvalTask2 --> Aggregate
    EvalTaskN --> Aggregate
    
    Aggregate --> GenReport[生成报告]
    GenReport --> GenSummary[AI 智能总结]
    
    GenReport --> OutputJSON[JSON]
    GenReport --> OutputCSV[CSV]
    GenReport --> OutputHTML[HTML]
    GenReport --> OutputMD[Markdown]
    
    GenSummary --> OutputSummary[summary_*.md]
    
    OutputJSON --> End([结束])
    OutputCSV --> End
    OutputHTML --> End
    OutputMD --> End
    OutputSummary --> End
```

### 5.2 错误处理流程

```mermaid
flowchart TB
    Request[LLM API 请求] --> Check{响应正常?}
    
    Check -->|是| Success[返回结果]
    Check -->|否| Error{错误类型}
    
    Error -->|Rate Limit 429| Backoff[指数退避]
    Error -->|Timeout| Retry[重试]
    Error -->|其他| Log[记录错误]
    
    Backoff --> RetryCheck{重试次数 < 3?}
    Retry --> RetryCheck
    
    RetryCheck -->|是| Request
    RetryCheck -->|否| Fail[标记失败]
    
    Log --> Fail
    Fail --> Continue[继续下一任务]
```

---

## 6. CLI 接口设计

### 6.1 命令行参数

```bash
# 支持逗号分隔格式
python -m src evaluate --format html,md,csv

# 完整示例
python -m src evaluate \
    --config config.yaml \
    --chat-id abc-123 \
    --format html,md \
    --output-dir ./reports \
    --limit 10
```

### 6.2 CLI 代码变更

```python
# src/cli/main.py (修改)
@app.command()
def evaluate(
    # ... 其他参数
    format: Optional[str] = typer.Option(
        None,
        "--format", "-f",
        help="输出格式，逗号分隔: console,json,html,md,csv",
    ),
):
    # ...
    if format:
        if format == "all":
            cfg.output.formats = OutputFormats.ALL.copy()
        else:
            # [NEW] 支持逗号分隔
            cfg.output.formats = [f.strip() for f in format.split(",")]
```

---

## 7. 测试策略

### 7.1 单元测试

| 模块 | 测试重点 |
|------|----------|
| `LLMClientFactory` | 工厂正确实例化不同 Provider |
| `GeminiClient` | 异步调用、重试机制 |
| `RAGASEvaluator` | 并发控制、Semaphore 限流 |
| `SummaryGenerator` | Prompt 格式、输出解析 |
| `Reporter.output_markdown` | MD 格式正确性 |

### 7.2 集成测试

```python
# tests/integration/test_gemini_evaluate.py
async def test_gemini_full_flow():
    """Gemini 端到端集成测试"""
    config = Config.from_yaml("config_gemini.yaml")
    evaluator = Evaluator(config)
    report = await evaluator.run()
    
    assert report.success_count > 0
    assert Path("./reports/summary_*.md").exists()
```

---

## 8. 部署与兼容性

### 8.1 兼容性矩阵

| 配置 | 预期行为 |
|------|----------|
| `provider: openai` | 与 v1.0 完全一致 |
| `provider: gemini` | 使用 google-genai SDK |
| `max_concurrency: 1` | 退化为顺序执行 |
| 无 `max_concurrency` | 默认 5 并发 |

### 8.2 环境变量

| 变量名 | 说明 | 优先级 |
|--------|------|--------|
| `OPENAI_API_KEY` | OpenAI API Key | 低于配置文件 |
| `GOOGLE_API_KEY` | Gemini API Key | 低于配置文件 |

---

## 9. 风险与缓解

| 风险 | 缓解措施 |
|------|----------|
| Gemini Rate Limit | tenacity 指数退避重试 |
| 并发过高导致 429 | max_concurrency 可配置，默认保守值 5 |
| RAGAS + Gemini 兼容性 | RAGAS 默认仍用 OpenAI，仅问题生成和总结用 Gemini |
| 报告文件过大 | 详情部分截断处理 |

---

## 10. 里程碑

| 阶段 | 产出 | 预计工时 |
|------|------|----------|
| M1 | LLM 工厂模式 + Gemini 客户端 | 2h |
| M2 | 并发评估实现 | 2h |
| M3 | Markdown 报告 + CSV 增强 | 1.5h |
| M4 | AI 智能总结 | 1.5h |
| M5 | CLI 格式参数增强 | 0.5h |
| M6 | 集成测试 + 文档 | 1.5h |
| **总计** | | **9h** |

---

## 附录 A: 常量定义扩展

```python
# src/core/constants.py (扩展)
class OutputFormats:
    """输出格式常量"""
    CONSOLE = "console"
    JSON = "json"
    CSV = "csv"
    HTML = "html"
    MD = "md"  # [NEW]
    ALL = [CONSOLE, JSON, CSV, HTML, MD]

class LLMProviders:
    """LLM Provider 常量"""
    OPENAI = "openai"
    GEMINI = "gemini"
    ALL = [OPENAI, GEMINI]
```

---

## 附录 B: 配置文件完整示例

```yaml
# config.yaml - Gemini 配置示例
ragflow:
  base_url: "http://ragflow.example.com"
  api_key: "ragflow-xxx"
  chat_id: "your-chat-id"

source:
  excel_path: "resource/test_faqs.csv"
  question_variants: 3
  max_questions: 50

llm:
  provider: "gemini"
  model: "gemini-1.5-flash"
  embedding_model: "text-embedding-ada-002"  # RAGAS 仍用 OpenAI Embedding
  api_key: "AIza..."

output:
  dir: "./reports"
  formats:
    - console
    - json
    - html
    - md

execution:
  max_retries: 3
  retry_delay: 1.0
  timeout: 60
  max_concurrency: 5
```
