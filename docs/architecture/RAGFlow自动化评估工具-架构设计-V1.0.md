# RAGFlow 自动化评估工具 - 架构设计 V1.0

**版本**: V1.0  
**创建日期**: 2026-01-29  
**状态**: 草稿  

---

## 一、架构概述

### 1.1 设计目标

| 目标 | 描述 | 度量指标 |
|------|------|----------|
| **易用性** | CLI 工具一键运行 | 配置后单命令执行 |
| **可扩展性** | 支持新增评估指标和输出格式 | 模块化插件设计 |
| **可维护性** | 清晰的模块划分 | 遵循 DDD 分层 |
| **可靠性** | 评估过程健壮稳定 | 自动重试、错误处理 |

### 1.2 架构约束

> 本项目为 **CLI 工具**，非 Web 应用

- [x] 遵循 DDD 分层架构（接口层、应用层、领域层、基础设施层）
- [x] 使用 Python 3.12 + conda LLM 环境
- [x] 配置文件驱动（YAML 格式）
- [ ] ~~前后端一体化部署~~（不适用，CLI 工具）
- [ ] ~~SSO 认证~~（不适用，CLI 工具）

### 1.3 技术选型

| 层级 | 技术 | 版本 | 选型理由 |
|------|------|------|----------|
| **语言** | Python | 3.12+ | 用户环境已配置 |
| **CLI 框架** | Click / Typer | 0.9+ | 现代 CLI 框架，类型安全 |
| **配置管理** | PyYAML + Pydantic | 2.x | YAML 解析 + 配置验证 |
| **HTTP 客户端** | httpx | 0.25+ | 异步支持，现代 API |
| **Excel 解析** | openpyxl | 3.x | Excel 文件读取 |
| **评估框架** | RAGAS | 最新 | RAG 评估标准库 |
| **LLM 客户端** | OpenAI SDK | 1.x | RAGAS 依赖 |
| **报告生成** | Jinja2 + Rich | - | HTML 模板 + 终端美化 |
| **日志** | loguru | 0.7+ | 简洁的日志库 |

---

## 二、系统架构

### 2.1 整体架构图

```mermaid
flowchart TB
    subgraph 用户层
        CLI[CLI 命令行]
        Config[YAML 配置文件]
    end
    
    subgraph 应用层
        Evaluate[评估编排器]
    end
    
    subgraph 领域层
        QGen[问题生成器]
        RAGClient[RAGFlow 客户端]
        RAGASEval[RAGAS 评估器]
        Reporter[报告生成器]
    end
    
    subgraph 基础设施层
        Excel[Excel 解析器]
        HTTP[HTTP 客户端]
        LLM[LLM 客户端]
        FileIO[文件 I/O]
    end
    
    subgraph 外部系统
        RAGFlow[RAGFlow API]
        OpenAI[OpenAI API]
        ExcelFile[(Excel 源文件)]
        Reports[(报告文件)]
    end
    
    CLI --> Config
    CLI --> Evaluate
    Evaluate --> QGen
    Evaluate --> RAGClient
    Evaluate --> RAGASEval
    Evaluate --> Reporter
    
    QGen --> Excel
    QGen --> LLM
    RAGClient --> HTTP
    RAGASEval --> LLM
    Reporter --> FileIO
    
    Excel --> ExcelFile
    HTTP --> RAGFlow
    LLM --> OpenAI
    FileIO --> Reports
```

### 2.2 分层架构

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Interface Layer (接口层)                      │
│                        src/cli/main.py                              │
│                    CLI 命令定义、参数解析                             │
├─────────────────────────────────────────────────────────────────────┤
│                       Application Layer (应用层)                     │
│                      src/services/evaluator.py                      │
│              评估流程编排、模块协调、错误处理                          │
├─────────────────────────────────────────────────────────────────────┤
│                        Domain Layer (领域层)                         │
│         src/domain/question_generator.py (问题生成)                  │
│         src/domain/ragflow_client.py (RAGFlow 交互)                 │
│         src/domain/ragas_evaluator.py (RAGAS 评估)                  │
│         src/domain/reporter.py (报告生成)                            │
├─────────────────────────────────────────────────────────────────────┤
│                     Infrastructure Layer (基础设施层)                │
│         src/infra/excel_parser.py (Excel 解析)                      │
│         src/infra/http_client.py (HTTP 请求)                        │
│         src/infra/llm_client.py (LLM 调用)                          │
│         src/infra/file_io.py (文件读写)                              │
│         src/core/config.py (配置管理)                                │
└─────────────────────────────────────────────────────────────────────┘
```

### 2.3 目录结构

```
auto-ragas/
├── src/
│   ├── __init__.py
│   ├── __main__.py              # 入口：python -m auto_ragas
│   ├── cli/                     # 接口层：CLI 命令
│   │   ├── __init__.py
│   │   └── main.py              # CLI 定义
│   ├── services/                # 应用层：业务编排
│   │   ├── __init__.py
│   │   └── evaluator.py         # 评估编排器
│   ├── domain/                  # 领域层：核心业务
│   │   ├── __init__.py
│   │   ├── question_generator.py # 问题生成
│   │   ├── ragflow_client.py    # RAGFlow 客户端
│   │   ├── ragas_evaluator.py   # RAGAS 评估
│   │   └── reporter.py          # 报告生成
│   ├── infra/                   # 基础设施层
│   │   ├── __init__.py
│   │   ├── excel_parser.py      # Excel 解析
│   │   ├── http_client.py       # HTTP 客户端
│   │   ├── llm_client.py        # LLM 客户端
│   │   └── file_io.py           # 文件 I/O
│   ├── core/                    # 核心配置
│   │   ├── __init__.py
│   │   ├── config.py            # 配置模型
│   │   └── constants.py         # 常量定义
│   ├── schemas/                 # 数据模型
│   │   ├── __init__.py
│   │   ├── question.py          # 问题数据模型
│   │   ├── evaluation.py        # 评估数据模型
│   │   └── report.py            # 报告数据模型
│   └── templates/               # 报告模板
│       └── report.html          # HTML 报告模板
├── resource/                    # 资源文件
│   └── kb01/
│       └── faqs记录.xlsx
├── reports/                     # 输出报告目录
├── tests/                       # 测试目录
│   ├── __init__.py
│   ├── test_question_generator.py
│   ├── test_ragflow_client.py
│   └── test_ragas_evaluator.py
├── config.yaml                  # 配置文件示例
├── pyproject.toml               # 项目配置
└── README.md
```

---

## 三、数据模型设计

### 3.1 核心数据模型

```mermaid
classDiagram
    class Question {
        +str id
        +str original_faq
        +str generated_question
        +str ground_truth
    }
    
    class RAGResponse {
        +str question
        +str answer
        +List~Chunk~ chunks
        +str session_id
    }
    
    class Chunk {
        +str id
        +str content
        +float similarity
        +str document_name
    }
    
    class EvaluationResult {
        +str question_id
        +float faithfulness
        +float answer_relevancy
        +float context_precision
        +float context_recall
        +float answer_correctness
    }
    
    class EvaluationReport {
        +datetime timestamp
        +str chat_id
        +int question_count
        +Dict~str,float~ avg_scores
        +List~EvaluationResult~ details
    }
    
    Question --> RAGResponse : produces
    RAGResponse --> EvaluationResult : evaluates
    EvaluationResult --> EvaluationReport : aggregates
```

### 3.2 Pydantic 模型定义

```python
# src/schemas/question.py
class Question(BaseModel):
    """测试问题模型"""
    id: str
    original_faq: str           # 原始 FAQ 内容
    generated_question: str     # 生成的发散式问题
    ground_truth: str           # 标准答案

# src/schemas/evaluation.py
class Chunk(BaseModel):
    """检索片段模型"""
    id: str
    content: str
    similarity: float
    document_name: str

class RAGResponse(BaseModel):
    """RAGFlow 响应模型"""
    question: str
    answer: str
    chunks: list[Chunk]
    session_id: str | None = None

class EvaluationResult(BaseModel):
    """单题评估结果"""
    question_id: str
    question: str
    answer: str
    ground_truth: str
    faithfulness: float
    answer_relevancy: float
    context_precision: float
    context_recall: float
    answer_correctness: float

class EvaluationReport(BaseModel):
    """评估报告模型"""
    timestamp: datetime
    chat_id: str
    question_count: int
    avg_scores: dict[str, float]
    details: list[EvaluationResult]
```

---

## 四、模块详细设计

### 4.1 问题生成器 (QuestionGenerator)

```mermaid
sequenceDiagram
    participant CLI
    participant QGen as QuestionGenerator
    participant Excel as ExcelParser
    participant LLM as LLMClient
    
    CLI->>QGen: generate(excel_path)
    QGen->>Excel: parse(excel_path)
    Excel-->>QGen: FAQ列表
    loop 每个FAQ
        QGen->>LLM: 生成发散式问题
        LLM-->>QGen: 问题变体
        QGen->>LLM: 生成Ground Truth
        LLM-->>QGen: 标准答案
    end
    QGen-->>CLI: Question列表
```

**核心方法**:
```python
class QuestionGenerator:
    async def generate(self, excel_path: str) -> list[Question]:
        """从Excel生成测试问题和标准答案"""
        
    async def _generate_variants(self, faq: str) -> list[str]:
        """使用LLM生成发散式问题变体"""
        
    async def _generate_ground_truth(self, faq: str, question: str) -> str:
        """生成对应问题的标准答案"""
```

### 4.2 RAGFlow 客户端 (RAGFlowClient)

```mermaid
sequenceDiagram
    participant Eval as Evaluator
    participant Client as RAGFlowClient
    participant HTTP as HTTPClient
    participant RAGFlow as RAGFlow API
    
    Eval->>Client: chat(question, params)
    Client->>HTTP: POST /api/v1/chats/{id}/completions
    HTTP->>RAGFlow: HTTP 请求
    RAGFlow-->>HTTP: 流式响应
    HTTP-->>Client: 解析响应
    Client-->>Eval: RAGResponse
```

**核心方法**:
```python
class RAGFlowClient:
    def __init__(self, base_url: str, api_key: str, chat_id: str):
        """初始化客户端"""
        
    async def chat(
        self, 
        question: str, 
        params: ChatParams | None = None
    ) -> RAGResponse:
        """发送问题并获取响应"""
        
    async def list_datasets(self) -> list[dict]:
        """获取知识库列表"""
        
    async def list_chats(self) -> list[dict]:
        """获取Chat列表"""
```

### 4.3 RAGAS 评估器 (RAGASEvaluator)

```mermaid
sequenceDiagram
    participant Eval as Evaluator
    participant RAGAS as RAGASEvaluator
    participant Lib as ragas库
    participant LLM as OpenAI
    
    Eval->>RAGAS: evaluate(responses, ground_truths)
    RAGAS->>Lib: 构建Dataset
    loop 每个指标
        Lib->>LLM: 评估请求
        LLM-->>Lib: 评分
    end
    Lib-->>RAGAS: 评估结果
    RAGAS-->>Eval: EvaluationResult列表
```

**核心方法**:
```python
class RAGASEvaluator:
    def __init__(self, llm_client: LLMClient):
        """初始化评估器"""
        
    async def evaluate(
        self,
        questions: list[Question],
        responses: list[RAGResponse]
    ) -> list[EvaluationResult]:
        """执行 RAGAS 评估"""
        
    def _build_dataset(self, questions, responses) -> Dataset:
        """构建 RAGAS 数据集"""
```

### 4.4 报告生成器 (Reporter)

**支持格式**:

| 格式 | 实现方式 | 用途 |
|------|----------|------|
| Console | Rich 库 | 实时终端显示 |
| JSON | json 模块 | 结构化数据 |
| CSV | csv 模块 | Excel 分析 |
| HTML | Jinja2 模板 | 可视化报告 |

```python
class Reporter:
    def output_console(self, report: EvaluationReport) -> None:
        """控制台输出"""
        
    def output_json(self, report: EvaluationReport, path: str) -> None:
        """JSON 文件输出"""
        
    def output_csv(self, report: EvaluationReport, path: str) -> None:
        """CSV 文件输出"""
        
    def output_html(self, report: EvaluationReport, path: str) -> None:
        """HTML 报告输出"""
```

---

## 五、API 设计

### 5.1 RAGFlow API 调用

**使用的接口**:

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/datasets` | 获取知识库列表 |
| GET | `/api/v1/chats` | 获取 Chat 列表 |
| POST | `/api/v1/chats/{chat_id}/completions` | 发起对话 |

**Chat 对话请求**:
```json
{
  "question": "用户问题",
  "stream": false,
  "session_id": "可选的会话ID"
}
```

**Chat 对话响应**:
```json
{
  "code": 0,
  "data": {
    "answer": "回答内容",
    "reference": {
      "chunks": [
        {
          "id": "chunk_id",
          "content": "片段内容",
          "similarity": 0.85,
          "document_name": "文档名"
        }
      ]
    },
    "session_id": "会话ID"
  }
}
```

### 5.2 CLI 命令接口

```bash
# 主命令
python -m auto_ragas evaluate [OPTIONS]

# 选项
--config, -c     配置文件路径 (默认: config.yaml)
--chat-id        RAGFlow Chat ID (覆盖配置文件)
--output-dir, -o 报告输出目录 (默认: ./reports)
--format, -f     输出格式: all|json|csv|html (默认: all)
--verbose, -v    详细输出模式
--help           显示帮助
```

---

## 六、配置设计

### 6.1 配置文件结构

```yaml
# config.yaml

# RAGFlow 配置
ragflow:
  base_url: "http://172.30.2.29:80"
  api_key: "ragflow-1MU6k3FaNOqaREG9dK4rvtZSlFykNwxmpf3mHqp11TQ"
  chat_id: ""  # 运行时必填
  
  # Chat 参数 (可选，使用 RAGFlow 默认值)
  chat_params:
    # LLM 参数
    temperature: null
    top_p: null
    presence_penalty: null
    frequency_penalty: null
    # 检索参数
    similarity_threshold: null
    vector_similarity_weight: null
    top_k: null
    use_kg: null
    toc_enhance: null
    rerank_id: null
    keyword: null

# 数据源配置
source:
  excel_path: "resource/kb01/faqs记录.xlsx"
  question_variants: 1  # 每个FAQ生成的问题变体数量

# LLM 配置 (用于问题生成和RAGAS评估)
llm:
  provider: "openai"
  model: "gpt-4.1"
  api_key: null  # 使用环境变量 OPENAI_API_KEY

# 输出配置
output:
  dir: "./reports"
  formats:
    - console
    - json
    - csv
    - html

# 执行配置
execution:
  max_retries: 3
  retry_delay: 1.0
  timeout: 60
```

### 6.2 配置验证 (Pydantic)

```python
# src/core/config.py
class RAGFlowConfig(BaseModel):
    base_url: HttpUrl
    api_key: str
    chat_id: str = ""
    chat_params: ChatParams = ChatParams()

class SourceConfig(BaseModel):
    excel_path: Path
    question_variants: int = Field(default=1, ge=1, le=3)

class Config(BaseModel):
    ragflow: RAGFlowConfig
    source: SourceConfig
    llm: LLMConfig
    output: OutputConfig
    execution: ExecutionConfig
```

---

## 七、错误处理设计

### 7.1 异常层级

```python
# src/core/exceptions.py
class AutoRagasError(Exception):
    """基础异常类"""
    pass

class ConfigError(AutoRagasError):
    """配置错误"""
    pass

class RAGFlowAPIError(AutoRagasError):
    """RAGFlow API 调用错误"""
    pass

class QuestionGenerationError(AutoRagasError):
    """问题生成错误"""
    pass

class EvaluationError(AutoRagasError):
    """评估错误"""
    pass

class ReportError(AutoRagasError):
    """报告生成错误"""
    pass
```

### 7.2 重试策略

```python
# 使用 tenacity 库
@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10),
    retry=retry_if_exception_type(RAGFlowAPIError)
)
async def chat_with_retry(self, question: str) -> RAGResponse:
    """带重试的对话调用"""
```

---

## 八、非功能设计

### 8.1 性能指标

| 指标 | 目标值 | 实现方案 |
|------|--------|----------|
| 单题处理时间 | < 30s | 异步 HTTP 调用 |
| 内存占用 | < 1GB | 流式处理、及时释放 |
| 启动时间 | < 3s | 懒加载模块 |

### 8.2 日志设计

```python
# 使用 loguru
from loguru import logger

logger.add(
    "logs/auto_ragas_{time}.log",
    rotation="10 MB",
    retention="7 days",
    level="DEBUG"
)
```

**日志级别**:
| 级别 | 用途 |
|------|------|
| DEBUG | 详细调试信息 |
| INFO | 正常运行信息 |
| WARNING | 警告但不影响运行 |
| ERROR | 错误需要处理 |

---

## 九、依赖清单

### 9.1 核心依赖

```toml
# pyproject.toml
[project]
name = "auto-ragas"
version = "1.0.0"
requires-python = ">=3.12"

dependencies = [
    "typer>=0.9.0",           # CLI 框架
    "pydantic>=2.0",          # 数据验证
    "pyyaml>=6.0",            # YAML 解析
    "httpx>=0.25.0",          # HTTP 客户端
    "openpyxl>=3.0",          # Excel 解析
    "ragas>=0.1",             # RAG 评估
    "openai>=1.0",            # OpenAI SDK
    "jinja2>=3.0",            # 模板引擎
    "rich>=13.0",             # 终端美化
    "loguru>=0.7",            # 日志库
    "tenacity>=8.0",          # 重试库
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "pytest-asyncio>=0.21",
    "pytest-cov>=4.0",
]
```

---

## 十、附录

### 10.1 技术选型对比

| 方案 | 优点 | 缺点 | 结论 |
|------|------|------|------|
| Click vs Typer | Click 成熟稳定 | Typer 更现代、类型安全 | ✅ Typer |
| requests vs httpx | requests 使用广泛 | httpx 支持异步 | ✅ httpx |
| logging vs loguru | 标准库无依赖 | loguru 更简洁易用 | ✅ loguru |

### 10.2 参考文档

- [需求文档](../demand/demand.md)
- [产品设计](../product/RAGFlow自动化评估工具-产品设计-V1.0.md)
- [RAGFlow API 文档](https://ragflow.io/docs/http_api_reference)
- [RAGAS 文档](https://docs.ragas.io/)

---

**变更记录**:

| 版本 | 日期 | 变更内容 | 作者 |
|------|------|----------|------|
| V1.0 | 2026-01-29 | 初稿 | AI |
