# RAGFlow 自动化评估工具 - 开发计划

**版本**: V1.0  
**创建日期**: 2026-01-29  
**状态**: 草稿  

---

## 一、MVP 定义

### 必须实现 (P0)

| 功能 | 说明 | 对应模块 |
|------|------|----------|
| ✅ Excel 解析 | 解析知识库源文档 | `infra/excel_parser.py` |
| ✅ 问题生成 | 生成发散式问题 + Ground Truth | `domain/question_generator.py` |
| ✅ RAGFlow 调用 | Chat API 调用获取回答和 Chunks | `domain/ragflow_client.py` |
| ✅ RAGAS 评估 | 5 指标评估 | `domain/ragas_evaluator.py` |
| ✅ 控制台报告 | 实时进度 + 结果汇总 | `domain/reporter.py` |
| ✅ JSON 报告 | 结构化数据导出 | `domain/reporter.py` |
| ✅ CLI 命令 | evaluate 主命令 | `cli/main.py` |
| ✅ 配置管理 | YAML 配置解析验证 | `core/config.py` |

### 可延后 (P1/P2)

| 功能 | 优先级 | 说明 |
|------|--------|------|
| CSV 报告 | P1 | 表格格式输出 |
| HTML 报告 | P1 | 可视化图表 |
| 全部 Chat 参数 | P1 | 目前先支持核心参数 |
| 断点续评 | P2 | 保存进度支持恢复 |
| 异步并发 | P2 | 多问题并行处理 |

---

## 二、技术规格

| 项目 | 规格 |
|------|------|
| **语言/版本** | Python 3.12+ |
| **包管理** | uv (pip 兼容) |
| **主要依赖** | typer, httpx, ragas, pydantic, openpyxl, rich, jinja2 |
| **测试框架** | pytest + pytest-asyncio |
| **目标平台** | Windows + conda LLM 环境 |
| **性能目标** | 20 题评估 < 10 分钟 |

---

## 三、里程碑规划

```mermaid
gantt
    title RAGFlow 自动化评估工具开发计划
    dateFormat  YYYY-MM-DD
    
    section M1 基础框架
    项目初始化         :m1_1, 2026-01-30, 0.5d
    配置管理模块       :m1_2, after m1_1, 0.5d
    
    section M2 核心模块
    Excel解析器        :m2_1, after m1_2, 0.5d
    RAGFlow客户端      :m2_2, after m2_1, 1d
    问题生成器         :m2_3, after m2_2, 1d
    
    section M3 评估与报告
    RAGAS评估器        :m3_1, after m2_3, 1d
    报告生成器         :m3_2, after m3_1, 0.5d
    
    section M4 集成测试
    CLI集成           :m4_1, after m3_2, 0.5d
    端到端测试         :m4_2, after m4_1, 0.5d
```

### 里程碑详情

| 里程碑 | 目标 | 预计完成 | 交付物 |
|--------|------|----------|--------|
| **M1** | 基础框架搭建 | Day 1 | 项目结构、配置管理、CLI 框架 |
| **M2** | 核心模块开发 | Day 2-3 | Excel 解析、RAGFlow 客户端、问题生成器 |
| **M3** | 评估与报告 | Day 4 | RAGAS 评估器、多格式报告 |
| **M4** | 集成与测试 | Day 5 | CLI 集成、端到端测试、文档 |

---

## 四、工时估算

### 按阶段估算

| 阶段 | 任务 | 预计工时 | 说明 |
|------|------|----------|------|
| **⑤ 任务分配** | 任务拆分 | 0.5h | 细化任务清单 |
| **⑥ 执行开发** | 代码实现 | 16h | 核心开发 |
| **⑦ 单元测试** | 测试编写 | 4h | 模块测试 |
| **⑧ 集成测试** | 连调测试 | 2h | 端到端验证 |
| | **合计** | **22.5h** | 约 3 个工作日 |

### 按模块估算

| 模块 | 文件 | 预计工时 | 复杂度 |
|------|------|----------|--------|
| 项目初始化 | pyproject.toml, 目录结构 | 1h | 低 |
| 配置管理 | `core/config.py` | 1.5h | 中 |
| 数据模型 | `schemas/*.py` | 1h | 低 |
| Excel 解析 | `infra/excel_parser.py` | 1h | 低 |
| HTTP 客户端 | `infra/http_client.py` | 1h | 低 |
| LLM 客户端 | `infra/llm_client.py` | 1h | 中 |
| RAGFlow 客户端 | `domain/ragflow_client.py` | 2h | 中 |
| 问题生成器 | `domain/question_generator.py` | 2.5h | 高 |
| RAGAS 评估器 | `domain/ragas_evaluator.py` | 2h | 中 |
| 报告生成器 | `domain/reporter.py` | 2h | 中 |
| CLI 命令 | `cli/main.py` | 1h | 低 |
| 评估编排 | `services/evaluator.py` | 1.5h | 中 |
| 单元测试 | `tests/*.py` | 3h | 中 |
| 端到端测试 | 实际运行验证 | 1.5h | 中 |

---

## 五、源码结构

```text
auto-ragas/
├── src/
│   ├── __init__.py
│   ├── __main__.py              # 入口
│   ├── cli/                     # 接口层
│   │   ├── __init__.py
│   │   └── main.py              # CLI 命令定义
│   ├── services/                # 应用层
│   │   ├── __init__.py
│   │   └── evaluator.py         # 评估编排器
│   ├── domain/                  # 领域层
│   │   ├── __init__.py
│   │   ├── question_generator.py
│   │   ├── ragflow_client.py
│   │   ├── ragas_evaluator.py
│   │   └── reporter.py
│   ├── infra/                   # 基础设施层
│   │   ├── __init__.py
│   │   ├── excel_parser.py
│   │   ├── http_client.py
│   │   ├── llm_client.py
│   │   └── file_io.py
│   ├── core/                    # 核心配置
│   │   ├── __init__.py
│   │   ├── config.py
│   │   ├── constants.py
│   │   └── exceptions.py
│   ├── schemas/                 # 数据模型
│   │   ├── __init__.py
│   │   ├── question.py
│   │   ├── evaluation.py
│   │   └── report.py
│   └── templates/               # 报告模板
│       └── report.html
├── tests/                       # 测试
│   ├── __init__.py
│   ├── test_config.py
│   ├── test_excel_parser.py
│   ├── test_ragflow_client.py
│   ├── test_question_generator.py
│   └── test_ragas_evaluator.py
├── resource/                    # 资源文件
│   └── kb01/
│       └── faqs记录.xlsx
├── reports/                     # 输出目录
├── config.yaml                  # 配置示例
├── pyproject.toml
└── README.md
```

---

## 六、开发顺序

### 推荐开发顺序（依赖关系）

```mermaid
flowchart LR
    A[1. 项目初始化] --> B[2. 配置管理]
    B --> C[3. 数据模型]
    C --> D[4. Excel解析]
    C --> E[5. HTTP客户端]
    E --> F[6. RAGFlow客户端]
    C --> G[7. LLM客户端]
    G --> H[8. 问题生成器]
    F --> I[9. RAGAS评估器]
    G --> I
    I --> J[10. 报告生成器]
    J --> K[11. 评估编排器]
    K --> L[12. CLI命令]
    L --> M[13. 集成测试]
```

### 详细开发任务

| 序号 | 任务 | 依赖 | 产出 |
|------|------|------|------|
| 1 | 项目初始化 | - | pyproject.toml, 目录结构 |
| 2 | 配置管理 | 1 | `core/config.py` |
| 3 | 数据模型 | 1 | `schemas/*.py` |
| 4 | Excel 解析 | 3 | `infra/excel_parser.py` |
| 5 | HTTP 客户端 | 3 | `infra/http_client.py` |
| 6 | RAGFlow 客户端 | 5 | `domain/ragflow_client.py` |
| 7 | LLM 客户端 | 3 | `infra/llm_client.py` |
| 8 | 问题生成器 | 4, 7 | `domain/question_generator.py` |
| 9 | RAGAS 评估器 | 6, 7 | `domain/ragas_evaluator.py` |
| 10 | 报告生成器 | 3 | `domain/reporter.py` |
| 11 | 评估编排器 | 6, 8, 9, 10 | `services/evaluator.py` |
| 12 | CLI 命令 | 2, 11 | `cli/main.py` |
| 13 | 集成测试 | 12 | 端到端验证 |

---

## 七、风险识别

| 风险 | 概率 | 影响 | 应对措施 |
|------|------|------|----------|
| RAGFlow API 响应格式变化 | 低 | 高 | 封装 API 层，添加响应验证 |
| RAGAS 库 API 变更 | 中 | 高 | 锁定版本，阅读变更日志 |
| OpenAI API 调用失败 | 中 | 中 | 重试机制 + 错误日志 |
| Excel 格式不规范 | 中 | 低 | 添加格式验证和错误提示 |
| LLM 生成内容质量不稳定 | 中 | 中 | 设计好提示词，添加后处理 |

---

## 八、依赖项

| 依赖 | 负责方 | 状态 | 阻塞 |
|------|--------|------|------|
| RAGFlow 测试环境 | 运维 | ✅ 已就绪 | 否 |
| RAGFlow API Key | 用户 | ✅ 已提供 | 否 |
| OpenAI API (RAGAS 用) | 云服务 | ✅ 可用 | 否 |
| conda LLM 环境 | 本地 | ✅ 已配置 | 否 |
| 知识库源文档 Excel | 用户 | ✅ 已提供 | 否 |
| RAGFlow Chat ID | 用户 | ⏳ 待提供 | 是（运行时） |

---

## 九、验收标准

### 功能验收

| 验收项 | 验收标准 |
|--------|----------|
| Excel 解析 | 能正确解析 `faqs记录.xlsx` 并提取内容 |
| 问题生成 | 生成的问题风格发散、像真人提问 |
| RAGFlow 调用 | 能成功调用 Chat API 获取回答和 Chunks |
| RAGAS 评估 | 5 个指标全部正常计算并返回分数 |
| 报告输出 | Console + JSON 格式正确输出 |
| CLI 运行 | `python -m auto_ragas evaluate` 命令正常执行 |

### 性能验收

| 验收项 | 验收标准 |
|--------|----------|
| 单题时间 | < 30 秒 |
| 20 题总时间 | < 10 分钟 |
| 内存占用 | < 1GB |

---

## 十、后续计划

### MVP 完成后

1. **P1 功能补充**
   - CSV 报告输出
   - HTML 可视化报告
   - 完整 Chat 参数支持

2. **优化提升**
   - 异步并发处理
   - 断点续评功能
   - 批量知识库评估

3. **文档完善**
   - 用户使用手册
   - API 文档
   - 最佳实践指南

---

**变更记录**:

| 版本 | 日期 | 变更内容 | 作者 |
|------|------|----------|------|
| V1.0 | 2026-01-29 | 初稿 | AI |
