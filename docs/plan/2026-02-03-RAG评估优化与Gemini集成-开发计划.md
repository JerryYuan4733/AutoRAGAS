# RAG评估优化与Gemini集成 - 开发计划

**编号**: PLAN-002  
**功能**: RAG评估优化与Gemini集成  
**状态**: Draft  
**创建日期**: 2026-02-03  
**关联文档**:
- 需求规格: [SPEC-002](../demand/2026-02-03-1540-RAG评估优化与Gemini集成-需求规格.md)
- 架构设计: [ARCH-002](../architecture/2026-02-03-RAG评估优化与Gemini集成-架构设计-V2.md)

---

## 1. MVP 定义

### 1.1 必须实现 (P0)

| 功能点 | 需求编号 | 说明 |
|--------|----------|------|
| LLM 工厂模式 | REQ-LLM-02 | `BaseLLMClient` Protocol + Factory |
| Gemini 客户端 | REQ-LLM-01 | `google-genai` SDK 集成 |
| 并发评估 | REQ-EVAL-01 | `asyncio.Semaphore` 并发控制 |
| `max_concurrency` 配置 | REQ-EVAL-02 | 配置文件支持并发数设置 |
| Markdown 报告 | REQ-RPT-01 | `Reporter.output_markdown()` |
| CLI 格式参数增强 | REQ-RPT-03 | `--format html,md` 逗号分隔 |

### 1.2 应该实现 (P1)

| 功能点 | 需求编号 | 说明 |
|--------|----------|------|
| AI 智能总结 | REQ-RPT-04 | `SummaryGenerator` 模块 |
| `original_question` 字段 | REQ-DATA-01 | 数据模型增强 |
| CSV 报告增强 | REQ-RPT-02 | 包含原问题列 |

### 1.3 可延后 (P2)

| 功能点 | 说明 |
|--------|------|
| Gemini Embedding 支持 | RAGAS 评估暂仍使用 OpenAI Embedding |
| 报告可视化图表 | 未来可添加评分趋势图 |
| 批量配置文件 | 支持多 Chat ID 批量评估 |

---

## 2. 里程碑

```mermaid
gantt
    title RAG评估优化与Gemini集成 - 开发进度
    dateFormat  YYYY-MM-DD
    section M1 LLM工厂
        LLM Protocol定义     :m1a, 2026-02-03, 0.5h
        OpenAI客户端迁移     :m1b, after m1a, 0.5h
        Gemini客户端实现     :m1c, after m1b, 0.5h
        工厂方法实现         :m1d, after m1c, 0.5h
    section M2 并发评估
        配置模型扩展         :m2a, after m1d, 0.5h
        Semaphore并发控制    :m2b, after m2a, 1h
        重试机制集成         :m2c, after m2b, 0.5h
    section M3 报告增强
        Markdown报告实现     :m3a, after m2c, 1h
        CSV报告增强          :m3b, after m3a, 0.5h
    section M4 智能总结
        SummaryGenerator实现 :m4a, after m3b, 1h
        Evaluator集成        :m4b, after m4a, 0.5h
    section M5 CLI增强
        格式参数解析         :m5a, after m4b, 0.5h
    section M6 测试集成
        单元测试             :m6a, after m5a, 1h
        集成测试             :m6b, after m6a, 0.5h
```

### 里程碑详情

| 里程碑 | 目标 | 预计工时 | 交付物 |
|--------|------|----------|--------|
| **M1** | LLM 工厂模式 + Gemini 客户端 | 2h | `src/infra/llm/` 包 |
| **M2** | 并发评估实现 | 2h | `RAGASEvaluator.evaluate_concurrent()` |
| **M3** | Markdown 报告 + CSV 增强 | 1.5h | `Reporter.output_markdown()` |
| **M4** | AI 智能总结 | 1.5h | `SummaryGenerator` 模块 |
| **M5** | CLI 格式参数增强 | 0.5h | `--format html,md` 支持 |
| **M6** | 集成测试 + 文档 | 1.5h | 测试用例 + README 更新 |
| **总计** | | **9h** | |

---

## 3. 工时估算

### 3.1 按阶段拆分

| 阶段 | 任务 | 预计工时 | 备注 |
|------|------|----------|------|
| **⑤ 任务分配** | 任务拆分、进度表 | 0.5h | 本文档 |
| **⑥ 执行开发** | 代码实现 (M1-M5) | 7.5h | TDD 流程 |
| **⑦ 单元测试** | 测试编写 | 1h | 覆盖率 > 80% |
| **⑧ 集成测试** | 端到端测试 | 0.5h | Gemini + OpenAI |
| **总计** | | **9.5h** | |

### 3.2 按模块拆分

| 模块 | 文件 | 工时 | 复杂度 |
|------|------|------|--------|
| **LLM 基础设施** | `src/infra/llm/*.py` | 2h | 中 |
| **并发评估** | `src/domain/ragas_evaluator.py` | 2h | 高 |
| **报告生成** | `src/domain/reporter.py` | 1.5h | 低 |
| **智能总结** | `src/domain/summary_generator.py` | 1.5h | 中 |
| **CLI** | `src/cli/main.py` | 0.5h | 低 |
| **配置** | `src/core/config.py`, `constants.py` | 0.5h | 低 |
| **测试** | `tests/` | 1.5h | 中 |

---

## 4. 任务清单

### M1: LLM 工厂模式 (2h)

| # | 任务 | 文件 | 状态 |
|---|------|------|------|
| 1.1 | 创建 `src/infra/llm/` 包结构 | `__init__.py` | ⬜ |
| 1.2 | 定义 `BaseLLMClient` Protocol | `base.py` | ⬜ |
| 1.3 | 迁移 `LLMClient` 到 `OpenAIClient` | `openai_client.py` | ⬜ |
| 1.4 | 实现 `GeminiClient` | `gemini_client.py` | ⬜ |
| 1.5 | 实现 `LLMClientFactory.create()` | `factory.py` | ⬜ |
| 1.6 | 添加 `LLMProviders` 常量 | `constants.py` | ⬜ |
| 1.7 | 单元测试: 工厂模式 | `tests/test_llm_factory.py` | ⬜ |

### M2: 并发评估 (2h)

| # | 任务 | 文件 | 状态 |
|---|------|------|------|
| 2.1 | `ExecutionConfig` 新增 `max_concurrency` | `config.py` | ⬜ |
| 2.2 | 实现 `evaluate_concurrent()` | `ragas_evaluator.py` | ⬜ |
| 2.3 | 集成 `tenacity` 重试装饰器 | `ragas_evaluator.py` | ⬜ |
| 2.4 | 更新 `Evaluator` 调用并发方法 | `evaluator.py` | ⬜ |
| 2.5 | 单元测试: 并发控制 | `tests/test_concurrent_eval.py` | ⬜ |

### M3: 报告增强 (1.5h)

| # | 任务 | 文件 | 状态 |
|---|------|------|------|
| 3.1 | `OutputFormats` 新增 `MD` | `constants.py` | ⬜ |
| 3.2 | 实现 `output_markdown()` | `reporter.py` | ⬜ |
| 3.3 | 实现 `_generate_markdown()` | `reporter.py` | ⬜ |
| 3.4 | `EvaluationResult` 新增 `original_question` | `evaluation.py` | ⬜ |
| 3.5 | CSV 报告增加原问题列 | `reporter.py` | ⬜ |
| 3.6 | 更新 `output()` 方法支持 MD | `reporter.py` | ⬜ |

### M4: AI 智能总结 (1.5h)

| # | 任务 | 文件 | 状态 |
|---|------|------|------|
| 4.1 | 创建 `SummaryGenerator` 类 | `summary_generator.py` | ⬜ |
| 4.2 | 实现 `generate()` 方法 | `summary_generator.py` | ⬜ |
| 4.3 | 设计 Prompt 模板 | `summary_generator.py` | ⬜ |
| 4.4 | 集成到 `Evaluator.run()` | `evaluator.py` | ⬜ |
| 4.5 | 保存 `summary_*.md` 文件 | `evaluator.py` | ⬜ |

### M5: CLI 增强 (0.5h)

| # | 任务 | 文件 | 状态 |
|---|------|------|------|
| 5.1 | `--format` 支持逗号分隔 | `main.py` | ⬜ |
| 5.2 | 更新 help 文档 | `main.py` | ⬜ |

### M6: 测试与文档 (1.5h)

| # | 任务 | 文件 | 状态 |
|---|------|------|------|
| 6.1 | Gemini 集成测试 | `tests/integration/` | ⬜ |
| 6.2 | 更新 README.md | `README.md` | ⬜ |
| 6.3 | 更新配置示例 | `config.yaml` | ⬜ |
| 6.4 | 验收测试执行 | - | ⬜ |

---

## 5. 风险识别

| 风险 | 概率 | 影响 | 应对措施 |
|------|------|------|----------|
| Gemini API Rate Limit | 高 | 中 | `tenacity` 指数退避，`max_concurrency` 默认 5 |
| RAGAS 与 Gemini 兼容性 | 中 | 高 | RAGAS 仍用 OpenAI，仅问题生成/总结用 Gemini |
| `google-genai` SDK 不稳定 | 低 | 中 | 锁定版本 `>=1.0.0`，关注 changelog |
| 并发过高导致内存问题 | 低 | 中 | Semaphore 限流，单次最大 20 并发 |
| 报告文件过大 | 低 | 低 | 详情字段截断处理 (200 字符) |

---

## 6. 依赖项

| 依赖 | 负责方 | 状态 | 阻塞 |
|------|--------|------|------|
| `google-genai` PyPI 包 | Google | ✅ 已就绪 | 否 |
| `tenacity` PyPI 包 | 开源社区 | ✅ 已就绪 | 否 |
| Gemini API Key | 用户 | ⏳ 待确认 | 否 (可用 OpenAI 测试) |
| RAGFlow 测试环境 | 基础设施 | ✅ 已就绪 | 否 |

---

## 7. 验收标准检查表

| 验收标准 | 对应任务 | 验证方法 |
|----------|----------|----------|
| Gemini 配置后能成功生成问题 | M1 | 修改 `provider: gemini`，执行评估 |
| 并发评估耗时减少 50%+ | M2 | 对比 `max_concurrency: 1` vs `5` |
| HTML/MD/CSV 报告均生成 | M3 | `--format html,md,csv` |
| 报告包含 "Original Question" 列 | M3.4 | 检查生成的报告文件 |
| 生成 `summary_*.md` 文件 | M4 | 检查 reports 目录 |
| CLI `--format html,md` 执行成功 | M5 | 执行命令验证 |

---

## 8. 开发顺序建议

```mermaid
flowchart LR
    M1[M1: LLM工厂] --> M2[M2: 并发评估]
    M2 --> M3[M3: 报告增强]
    M3 --> M4[M4: 智能总结]
    M4 --> M5[M5: CLI增强]
    M5 --> M6[M6: 测试集成]
    
    style M1 fill:#e1f5fe
    style M2 fill:#e1f5fe
    style M3 fill:#fff3e0
    style M4 fill:#fff3e0
    style M5 fill:#e8f5e9
    style M6 fill:#e8f5e9
```

**建议**:
1. **M1 → M2** 是核心链路，优先完成
2. **M3 → M4** 是报告增强，可并行开发
3. **M5 → M6** 是收尾工作，最后完成

---

## 附录: 快速命令参考

```bash
# 安装新依赖
uv add google-genai tenacity

# 运行单元测试
uv run pytest tests/ -v

# 运行集成测试 (Gemini)
uv run python -m src evaluate --config config_gemini.yaml --chat-id xxx --format html,md --limit 5

# 运行集成测试 (OpenAI，兼容性验证)
uv run python -m src evaluate --config config.yaml --chat-id xxx --format all --limit 5
```
