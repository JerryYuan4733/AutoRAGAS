# RAGFlow 知识库管理后台设计方案 V1.0

## 1. 背景与目标

当前 RAGFlow 原生控制台对于非技术背景的运营人员过于复杂，存在以下痛点：
1. **参数复杂**：解析参数（Chunk Token、Delimiter）需由技术人员配置。
2. **权限宽泛**：缺乏细粒度的部门级隔离。
3. **操作繁琐**：上传 -> 改配置 -> 解析，流程割裂。

**本方案目标**：
构建一个**极简**的“上传即用”管理后台，通过预设策略自动完成配置，让运营人员仅需“上传文件”一步操作即可完成知识入库。

---

## 2. 总体架构

采用 **Streamlit** 快速构建 MVP（最小可行性产品），后端直连 RAGFlow API。

```mermaid
graph TD
    User[运营人员] -->|Web UI| Streamlit[管理后台 (Streamlit)]
    Admin[管理员] -->|Web UI| Streamlit
    
    subgraph "管理后台内部逻辑"
        Auth[权限模块]
        Strategy[策略匹配引擎]
        DB[(SQLite配置库)]
    end
    
    Streamlit --> Auth
    Streamlit --> Strategy
    Strategy <--> DB
    
    Streamlit -->|HTTP API| RAGFlow[RAGFlow Server]
    
    RAGFlow -->|存储| KB[知识库]
```

### 2.1 核心实体关系
- **User (用户)**: 本地存储，关联 `Department`。
- **Department (部门)**: 对应 RAGFlow 中的 `Dataset ID`。
- **ParserTemplate (解析模板)**: 预设的解析配置，Key 为文件扩展名/类型，Value 为 RAGFlow `parser_config` JSON。

---

## 3. 核心功能设计

### 3.1 权限与登录
- **机制**：简单的本地 RBAC。
- **流程**：用户登录 -> 查表获取 `department_id` -> Session 中缓存该 ID。
- **隔离**：后续所有 RAGFlow API 调用（List, Upload）均强制透传该 `dataset_id`，确保用户只能操作自己部门的知识库。

### 3.2 智能上传（核心之核心）
运营人员视角的“一步操作”，后台实际执行的“四步走”：

**Sequence Diagram:**
```mermaid
sequenceDiagram
    participant User as 运营人员
    participant Sys as 管理后台
    participant DB as 配置库
    participant API as RAGFlow API

    User->>Sys: 上传文件 (e.g., policy.pdf)
    Sys->>DB: 查询 .pdf 默认配置 (Template)
    DB-->>Sys: 返回配置 (Manual, 512 token)
    
    Sys->>API: 1. Upload File (POST /documents)
    API-->>Sys: 返回 document_id
    
    Sys->>API: 2. Update Document Config (PUT /documents/{id})
    Note right of Sys: 应用预设的 parser_config
    
    Sys->>API: 3. Start Parsing (POST /chunks)
    
    Sys-->>User: 提示"上传成功，正在解析中..."
```

### 3.3 效果测试（简化版）
- 提供一个简单的聊天窗口。
- 强制设置 `chat_id` 为该部门关联的 Chat。
- 展示：用户问题 + AI 回答 + **命中引文（Top 3 Chunks）**。
- **目的**：让运营快速验证刚上传的文件是否生效，不追求复杂的 Debug。

---

## 4. 详细设计

### 4.1 数据库模式 (SQLite)

**Table: users**
| Column | Type | Description |
| :--- | :--- | :--- |
| id | int | PK |
| username | str | 登录名 |
| password_hash | str | 密码 |
| role | str | admin / operator |
| department_id | str | RAGFlow Dataset ID |

**Table: parser_templates**
| Column | Type | Description |
| :--- | :--- | :--- |
| id | int | PK |
| file_ext | str | 文件后缀 (.pdf, .xlsx) 或 业务类型 (FAQ) |
| chunk_method | str | naive, manual, table, qa |
| parser_config | json | 具体的配置参数 (e.g., `{"chunk_token_num": 512}`) |

### 4.2 默认预设策略 (Initial Data)

| 文件类型 | 方法 (Method) | 配置 (Config) | 适用场景 |
| :--- | :--- | :--- | :--- |
| **.xlsx (FAQ)** | `qa` | `{}` | 标准问答对 Excel |
| **.pdf (通用)** | `naive` | `{"chunk_token_num": 512}` | 普通文档 |
| **.docx (通用)** | `naive` | `{"chunk_token_num": 512}` | 普通文档 |
| **.pdf (高精)** | `manual` | `{}` | 需要手动调优的复杂文档 |

---

## 5. 开发计划

1. **环境准备**：搭建 Streamlit + SQLite 环境。
2. **Phase 1 (基础)**：
   - 实现 RAGFlow API Wrapper (复用现有 `ragflow_client.py` 并扩展)。
   - 实现简易登录页。
3. **Phase 2 (核心)**：
   - 数据库建表与预设数据初始化。
   - 实现“智能上传”逻辑（Upload -> Update -> Parse）。
4. **Phase 3 (测试)**：
   - 实现简化版“检索测试”页面。

---

## 6. 附录：关键 API 映射

| 功能 | RAGFlow API | 方法 |
| :--- | :--- | :--- |
| 上传文件 | `/api/v1/datasets/{id}/documents` | POST |
| 更新配置 | `/api/v1/datasets/{id}/documents/{doc_id}` | PUT |
| 触发解析 | `/api/v1/datasets/{id}/chunks` | POST |
| 检索测试 | `/api/v1/datasets/{id}/retrieval` (需确认) 或 Chat | POST |
