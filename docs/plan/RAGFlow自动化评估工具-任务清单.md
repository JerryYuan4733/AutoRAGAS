# RAGFlow 自动化评估工具 - 任务清单

**版本**: V1.0  
**创建日期**: 2026-01-29  
**状态**: 待执行  

---

## 概览

| 项目 | 数值 |
|------|------|
| 总任务数 | 32 |
| 可并行 | 12 |
| 预计工时 | 22.5h |

---

## Phase 1: 项目初始化 (Setup)

**目标**: 项目结构搭建和基础配置

| 任务ID | 任务 | 复杂度 | 并行 | 文件 | 状态 |
|--------|------|--------|------|------|------|
| T-001 | 创建项目结构 | S | - | 目录结构 | ⬜ |
| T-002 | 初始化 pyproject.toml | S | ✅ | `pyproject.toml` | ⬜ |
| T-003 | 创建示例配置文件 | S | ✅ | `config.yaml` | ⬜ |
| T-004 | 创建 README 文档 | S | ✅ | `README.md` | ⬜ |

### 详细任务

- [ ] [S] **T-001**: 创建项目目录结构 - `src/`, `tests/`, `resource/`, `reports/`
  - 验收标准: 目录结构与架构设计一致
  
- [ ] [P][S] **T-002**: 初始化 pyproject.toml 配置依赖 - `pyproject.toml`
  - 验收标准: 包含所有必需依赖，可用 uv/pip 安装
  
- [ ] [P][S] **T-003**: 创建示例配置文件 - `config.yaml`
  - 验收标准: 包含完整配置项和注释说明
  
- [ ] [P][S] **T-004**: 创建 README 文档 - `README.md`
  - 验收标准: 包含安装、配置、使用说明

**检查点**: 项目结构完成，可安装依赖

---

## Phase 2: 基础设施层 (Foundational)

**目标**: 核心基础设施模块开发

| 任务ID | 任务 | 复杂度 | 并行 | 文件 | 状态 |
|--------|------|--------|------|------|------|
| T-005 | 常量定义 | S | ✅ | `src/core/constants.py` | ⬜ |
| T-006 | 异常类定义 | S | ✅ | `src/core/exceptions.py` | ⬜ |
| T-007 | 配置模型定义 | M | - | `src/core/config.py` | ⬜ |
| T-008 | 数据模型 - Question | S | ✅ | `src/schemas/question.py` | ⬜ |
| T-009 | 数据模型 - Evaluation | S | ✅ | `src/schemas/evaluation.py` | ⬜ |
| T-010 | 数据模型 - Report | S | ✅ | `src/schemas/report.py` | ⬜ |

### 详细任务

- [ ] [P][S] **T-005**: 定义常量 - `src/core/constants.py`
  - 验收标准: RAGAS 指标名称、默认配置值等常量定义
  
- [ ] [P][S] **T-006**: 定义异常类 - `src/core/exceptions.py`
  - 验收标准: AutoRagasError 基类及各模块异常类
  
- [ ] [M] **T-007**: 配置管理模块 (依赖 T-005, T-006) - `src/core/config.py`
  - 验收标准: Pydantic 配置模型，支持 YAML 加载和验证
  
- [ ] [P][S] **T-008**: Question 数据模型 - `src/schemas/question.py`
  - 验收标准: Question Pydantic 模型定义
  
- [ ] [P][S] **T-009**: Evaluation 数据模型 - `src/schemas/evaluation.py`
  - 验收标准: Chunk, RAGResponse, EvaluationResult 模型定义
  
- [ ] [P][S] **T-010**: Report 数据模型 - `src/schemas/report.py`
  - 验收标准: EvaluationReport 模型定义

**检查点**: 基础设施层完成，可进行业务模块开发

---

## Phase 3: US-001 Excel 解析与问题生成

**目标**: 从 Excel 解析 FAQ 并生成测试问题和 Ground Truth

**独立测试**: 能解析 Excel 并生成问题列表

| 任务ID | 任务 | 复杂度 | 并行 | 文件 | 状态 |
|--------|------|--------|------|------|------|
| T-011 | Excel 解析器 | S | - | `src/infra/excel_parser.py` | ⬜ |
| T-012 | LLM 客户端 | M | ✅ | `src/infra/llm_client.py` | ⬜ |
| T-013 | 问题生成器 | L | - | `src/domain/question_generator.py` | ⬜ |
| T-014 | 问题生成器单元测试 | M | - | `tests/test_question_generator.py` | ⬜ |

### 详细任务

- [ ] [S] **T-011**: Excel 解析器 (依赖 T-008) - `src/infra/excel_parser.py`
  - 验收标准: 能解析 `faqs记录.xlsx` 提取 FAQ 条目
  
- [ ] [P][M] **T-012**: LLM 客户端封装 - `src/infra/llm_client.py`
  - 验收标准: OpenAI API 调用封装，支持异步调用
  
- [ ] [L] **T-013**: 问题生成器 (依赖 T-011, T-012) - `src/domain/question_generator.py`
  - 验收标准: 生成发散式问题 + Ground Truth，问题风格像真人
  
- [ ] [M] **T-014**: 问题生成器测试 (依赖 T-013) - `tests/test_question_generator.py`
  - 验收标准: 测试问题生成逻辑，mock LLM 调用

**检查点**: US-001 完成，能独立运行问题生成

---

## Phase 4: US-002 RAGFlow API 调用

**目标**: 调用 RAGFlow Chat API 获取回答和 Chunks

**独立测试**: 能调用 API 获取响应

| 任务ID | 任务 | 复杂度 | 并行 | 文件 | 状态 |
|--------|------|--------|------|------|------|
| T-015 | HTTP 客户端 | S | - | `src/infra/http_client.py` | ⬜ |
| T-016 | RAGFlow 客户端 | M | - | `src/domain/ragflow_client.py` | ⬜ |
| T-017 | RAGFlow 客户端单元测试 | M | - | `tests/test_ragflow_client.py` | ⬜ |

### 详细任务

- [ ] [S] **T-015**: HTTP 客户端封装 - `src/infra/http_client.py`
  - 验收标准: httpx 异步客户端封装，支持重试
  
- [ ] [M] **T-016**: RAGFlow 客户端 (依赖 T-009, T-015) - `src/domain/ragflow_client.py`
  - 验收标准: Chat API 调用，解析响应获取 answer 和 chunks
  
- [ ] [M] **T-017**: RAGFlow 客户端测试 (依赖 T-016) - `tests/test_ragflow_client.py`
  - 验收标准: 测试 API 调用和响应解析，mock HTTP 请求

**检查点**: US-002 完成，能独立调用 RAGFlow API

---

## Phase 5: US-003 RAGAS 评估

**目标**: 使用 RAGAS 框架进行 5 指标评估

**独立测试**: 能计算评估指标

| 任务ID | 任务 | 复杂度 | 并行 | 文件 | 状态 |
|--------|------|--------|------|------|------|
| T-018 | RAGAS 评估器 | M | - | `src/domain/ragas_evaluator.py` | ⬜ |
| T-019 | RAGAS 评估器单元测试 | M | - | `tests/test_ragas_evaluator.py` | ⬜ |

### 详细任务

- [ ] [M] **T-018**: RAGAS 评估器 (依赖 T-009, T-012) - `src/domain/ragas_evaluator.py`
  - 验收标准: 5 个指标全部评估，返回 EvaluationResult 列表
  
- [ ] [M] **T-019**: RAGAS 评估器测试 (依赖 T-018) - `tests/test_ragas_evaluator.py`
  - 验收标准: 测试评估逻辑，mock RAGAS 库调用

**检查点**: US-003 完成，能独立进行 RAGAS 评估

---

## Phase 6: US-004 报告生成

**目标**: 多格式报告输出

**独立测试**: 能生成各种格式报告

| 任务ID | 任务 | 复杂度 | 并行 | 文件 | 状态 |
|--------|------|--------|------|------|------|
| T-020 | 文件 I/O 工具 | S | ✅ | `src/infra/file_io.py` | ⬜ |
| T-021 | HTML 报告模板 | S | ✅ | `src/templates/report.html` | ⬜ |
| T-022 | 报告生成器 | M | - | `src/domain/reporter.py` | ⬜ |

### 详细任务

- [ ] [P][S] **T-020**: 文件 I/O 工具 - `src/infra/file_io.py`
  - 验收标准: JSON/CSV 文件写入封装
  
- [ ] [P][S] **T-021**: HTML 报告模板 - `src/templates/report.html`
  - 验收标准: Jinja2 模板，包含指标图表和详情列表
  
- [ ] [M] **T-022**: 报告生成器 (依赖 T-010, T-020, T-021) - `src/domain/reporter.py`
  - 验收标准: Console/JSON/CSV/HTML 四种格式输出

**检查点**: US-004 完成，能独立生成报告

---

## Phase 7: 应用层与 CLI 集成

**目标**: 编排所有模块，提供 CLI 入口

| 任务ID | 任务 | 复杂度 | 并行 | 文件 | 状态 |
|--------|------|--------|------|------|------|
| T-023 | 评估编排器 | M | - | `src/services/evaluator.py` | ⬜ |
| T-024 | CLI 主命令 | M | - | `src/cli/main.py` | ⬜ |
| T-025 | 程序入口 | S | - | `src/__main__.py` | ⬜ |
| T-026 | 模块初始化 | S | ✅ | `src/**/__init__.py` | ⬜ |

### 详细任务

- [ ] [M] **T-023**: 评估编排器 (依赖 T-013, T-016, T-018, T-022) - `src/services/evaluator.py`
  - 验收标准: 编排完整评估流程，错误处理和进度显示
  
- [ ] [M] **T-024**: CLI 主命令 (依赖 T-007, T-023) - `src/cli/main.py`
  - 验收标准: evaluate 命令，支持所有参数选项
  
- [ ] [S] **T-025**: 程序入口 - `src/__main__.py`
  - 验收标准: `python -m auto_ragas` 可运行
  
- [ ] [P][S] **T-026**: 模块初始化文件 - `src/**/__init__.py`
  - 验收标准: 所有模块正确导出

**检查点**: CLI 可运行，能执行完整评估流程

---

## Phase 8: 集成测试与文档

**目标**: 端到端验证和文档完善

| 任务ID | 任务 | 复杂度 | 并行 | 文件 | 状态 |
|--------|------|--------|------|------|------|
| T-027 | 配置测试 | S | ✅ | `tests/test_config.py` | ⬜ |
| T-028 | Excel 解析测试 | S | ✅ | `tests/test_excel_parser.py` | ⬜ |
| T-029 | 端到端测试 | L | - | 手动验证 | ⬜ |
| T-030 | 更新 README | S | - | `README.md` | ⬜ |
| T-031 | 测试初始化 | S | - | `tests/__init__.py` | ⬜ |
| T-032 | pytest 配置 | S | ✅ | `pyproject.toml` | ⬜ |

### 详细任务

- [ ] [P][S] **T-027**: 配置模块测试 - `tests/test_config.py`
  - 验收标准: 测试配置加载和验证
  
- [ ] [P][S] **T-028**: Excel 解析器测试 - `tests/test_excel_parser.py`
  - 验收标准: 测试 Excel 解析逻辑
  
- [ ] [L] **T-029**: 端到端测试 (依赖所有模块) - 手动验证
  - 验收标准: 完整流程运行成功，生成报告
  
- [ ] [S] **T-030**: 更新 README 文档 - `README.md`
  - 验收标准: 包含完整使用说明和示例
  
- [ ] [S] **T-031**: 测试模块初始化 - `tests/__init__.py`
  - 验收标准: pytest 可发现测试
  
- [ ] [P][S] **T-032**: pytest 配置 - `pyproject.toml`
  - 验收标准: pytest 配置正确

**检查点**: 所有测试通过，文档完善

---

## 依赖关系图

```mermaid
flowchart TD
    subgraph Phase1[Phase 1: Setup]
        T001[T-001 项目结构]
        T002[T-002 pyproject.toml]
        T003[T-003 config.yaml]
        T004[T-004 README]
    end
    
    subgraph Phase2[Phase 2: 基础设施]
        T005[T-005 常量]
        T006[T-006 异常]
        T007[T-007 配置管理]
        T008[T-008 Question模型]
        T009[T-009 Evaluation模型]
        T010[T-010 Report模型]
    end
    
    subgraph Phase3[Phase 3: 问题生成]
        T011[T-011 Excel解析]
        T012[T-012 LLM客户端]
        T013[T-013 问题生成器]
    end
    
    subgraph Phase4[Phase 4: RAGFlow]
        T015[T-015 HTTP客户端]
        T016[T-016 RAGFlow客户端]
    end
    
    subgraph Phase5[Phase 5: RAGAS]
        T018[T-018 RAGAS评估器]
    end
    
    subgraph Phase6[Phase 6: 报告]
        T020[T-020 文件IO]
        T021[T-021 HTML模板]
        T022[T-022 报告生成器]
    end
    
    subgraph Phase7[Phase 7: 集成]
        T023[T-023 评估编排器]
        T024[T-024 CLI命令]
    end
    
    T001 --> T002
    T001 --> T005
    T001 --> T006
    T005 --> T007
    T006 --> T007
    T001 --> T008
    T001 --> T009
    T001 --> T010
    
    T008 --> T011
    T011 --> T013
    T012 --> T013
    
    T009 --> T015
    T015 --> T016
    
    T009 --> T018
    T012 --> T018
    
    T010 --> T022
    T020 --> T022
    T021 --> T022
    
    T013 --> T023
    T016 --> T023
    T018 --> T023
    T022 --> T023
    
    T007 --> T024
    T023 --> T024
```

---

## 执行策略

### 推荐执行顺序

1. **Day 1 上午**: Phase 1 + Phase 2 (T-001 ~ T-010)
2. **Day 1 下午**: Phase 3 (T-011 ~ T-014)
3. **Day 2 上午**: Phase 4 (T-015 ~ T-017)
4. **Day 2 下午**: Phase 5 (T-018, T-019)
5. **Day 3 上午**: Phase 6 (T-020 ~ T-022)
6. **Day 3 下午**: Phase 7 (T-023 ~ T-026)
7. **Day 4**: Phase 8 (T-027 ~ T-032)

### 并行机会

- **Phase 1**: T-002, T-003, T-004 可并行
- **Phase 2**: T-005, T-006, T-008, T-009, T-010 可并行
- **Phase 3**: T-011 和 T-012 可并行
- **Phase 6**: T-020, T-021 可并行
- **Phase 8**: T-027, T-028, T-032 可并行

---

## 验收清单

- [ ] 项目可通过 `pip install -e .` 安装
- [ ] 配置文件正确加载并验证
- [ ] Excel 文件正确解析
- [ ] 问题生成器能生成发散式问题
- [ ] RAGFlow API 调用成功
- [ ] RAGAS 5 指标全部计算
- [ ] Console 输出格式正确
- [ ] JSON 报告格式正确
- [ ] `python -m auto_ragas evaluate` 命令可执行
- [ ] 端到端流程运行成功

---

**变更记录**:

| 版本 | 日期 | 变更内容 | 作者 |
|------|------|----------|------|
| V1.0 | 2026-01-29 | 初稿 | AI |
