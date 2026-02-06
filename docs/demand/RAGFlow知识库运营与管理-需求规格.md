# Feature Specification: RAGFlow 知识库运营与管理 (ragflow-ops-training)

**Feature Branch**: `N/A (Docs Only)`
**Created**: 2026-02-02
**Status**: Draft
**Input**: 用户需求文档及澄清记录

## User Scenarios & Testing

### User Story 1 - 业务人员自学知识库运营 (Priority: P1)

非技术背景的业务人员（运营、销售等）需要一份通俗易懂的手册，了解如何从零开始搭建和维护知识库，以便独立管理部门知识资产。

**Why this priority**: 赋能业务部门，减少技术支持成本，是当前最迫切的需求。

**Independent Test**: 
- 将手册分发给一名无 RAGFlow 经验的运营人员，观察其是否能独立完成“知识库创建 -> 文件上传 -> 效果验证”的全流程。

**Acceptance Scenarios**:
1. **Given** 业务人员拿到手册, **When** 阅读“如何上传文件”章节, **Then** 能理解支持的文件类型及上传步骤。
2. **Given** 业务人员遇到检索效果不佳, **When** 查阅“效果调优”章节, **Then** 能找到对应的优化建议（如补充问答对）。

---

### User Story 2 - 运营人员傻瓜式上传文件 (Priority: P1)

运营人员在管理后台上传文件时，系统应自动根据文件类型或场景应用最佳解析配置，无需人工干预复杂参数。

**Why this priority**: 降低使用门槛，避免因配置错误导致的效果差，实现“上传即用”。

**Independent Test**: 
- 在管理后台上传一个 PDF 和一个 Excel，验证系统后台是否自动应用了不同的解析参数（如 PDF 用 manual/chunk_token 512, Excel 用 table）。

**Acceptance Scenarios**:
1. **Given** 运营人员登录管理后台, **When** 点击“上传文件”并选择一个 PDF, **Then** 系统提示上传成功，后台自动应用 PDF 预设解析配置。
2. **Given** 完成解析, **When** 进行简单测试, **Then** 能检索到文件内容。

---

### User Story 3 - 管理员维护解析配置模板 (Priority: P2)

技术管理员可以在后台配置不同部门、不同文件类型的默认解析参数模板，以便灵活调整策略。

**Why this priority**: 支撑 User Story 2 的核心逻辑，保证系统的可扩展性。

**Independent Test**: 
- 数据库中修改配置模板，再次上传文件，验证新配置是否生效。

**Acceptance Scenarios**:
1. **Given** 管理员更新了 Excel 的解析模板（如开启 html4excel）, **When** 运营人员上传新 Excel, **Then** 新文件应用开启 html4excel 的配置。

## Requirements

### Functional Requirements

**培训手册 (Doc)**
- **FR-001**: 必须产出 Markdown 格式的《RAGFlow 知识库运营培训手册》。
- **FR-002**: 手册内容必须包含：知识库能力介绍、文件加工录入规范、效果评估与调优、BadCase 处理流程。
- **FR-003**: 手册必须针对 RAGFlow 的不同解析模式（General, Manual, Table 等）提供业务视角的解释和选择指南。

**管理后台 (System Design)**
- **FR-004**: 系统必须提供独立于 RAGFlow 原生控制台的简化版 Web 界面。
- **FR-005**: 系统必须实现基于部门的用户权限隔离（每个部门只能看到自己的知识库）。
- **FR-006**: 系统必须支持“预设配置管理”，允许管理员定义 FileExtension -> ParserConfig 的映射规则。
- **FR-007**: 文件上传流程必须是：上传 -> 自动匹配预设配置 -> 调用 RAGFlow API 更新文档配置 -> 调用 RAGFlow API 触发解析。
- **FR-008**: 系统必须提供简化的“效果测试”功能，允许用户输入问题并查看 Top N 匹配结果。

### Key Entities

- **Department (部门)**: 对应 RAGFlow 中的一个或多个 Dataset，是权限隔离的边界。
- **ParserTemplate (解析模板)**: 定义特定文件类型或业务场景下的 RAGFlow 解析参数集合（如 chunk_method, parser_config）。
- **RAGUser (运营用户)**: 归属于某个 Department，拥有简化后台的登录权限。

## Success Criteria

### Measurable Outcomes

- **SC-001**: **手册易读性** - 非技术人员阅读手册后，能在 30 分钟内完成在一个已建好的 Knowledge Base 中上传并正确解析 3 个不同类型的文件。
- **SC-002**: **操作效率** - 运营人员在管理后台上传文件并开始解析的操作步数不超过 3 步（登录 -> 上传 -> 确认）。
- **SC-003**: **配置自动化** - 100% 的上传文件能根据后缀名或预选类型自动匹配到对应的 RAGFlow 解析参数，无需人工手动填写 JSON 配置。
