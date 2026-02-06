# RAGFlow 自动化评估工具 - 测试用例

## 测试概述

| 项目 | 说明 |
|------|------|
| 功能模块 | RAGFlow + RAGAS 自动化评估 |
| 需求版本 | V1.0 |
| 用例数量 | 15 |
| 编写日期 | 2026-01-29 |
| 测试 Chat ID | e50f05bffc3511f098770242ac150004 |

---

## 测试范围

### 覆盖需求

- [x] REQ-001: Excel 源文档解析
- [x] REQ-002: 发散式问题生成
- [x] REQ-003: RAGFlow Chat API 调用
- [x] REQ-004: RAGAS 5 指标评估
- [x] REQ-005: 多格式报告输出
- [x] REQ-006: CLI 命令行工具

### 不测试范围

- 异步并发处理（P2 功能）
- 断点续评（P2 功能）
- 批量知识库评估（后续版本）

---

## 冒烟测试

### TC-001: CLI 帮助命令

| 属性 | 值 |
|------|------|
| 优先级 | P0 |
| 类型 | 冒烟测试 |
| 关联需求 | REQ-006 |

**前置条件**：
1. 已安装项目依赖 `pip install -e .`

**测试步骤**：

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1 | 运行 `python -m src --help` | 显示命令帮助信息 |
| 2 | 检查输出内容 | 包含 evaluate、list-chats、list-datasets 命令 |

**测试结果**: ✅ 通过

---

### TC-002: 列出 Chat 列表

| 属性 | 值 |
|------|------|
| 优先级 | P0 |
| 类型 | 冒烟测试 |
| 关联需求 | REQ-003 |

**前置条件**：
1. RAGFlow 服务可访问
2. config.yaml 已配置正确的 API Key

**测试步骤**：

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1 | 运行 `python -m src list-chats` | 成功连接 RAGFlow |
| 2 | 检查输出 | 显示 Chat 列表，包含 Chat ID 和名称 |

**测试结果**: ✅ 通过

---

### TC-003: 列出知识库列表

| 属性 | 值 |
|------|------|
| 优先级 | P0 |
| 类型 | 冒烟测试 |
| 关联需求 | REQ-003 |

**前置条件**：
1. RAGFlow 服务可访问

**测试步骤**：

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1 | 运行 `python -m src list-datasets` | 成功连接 RAGFlow |
| 2 | 检查输出 | 显示知识库列表 |

**测试结果**: ✅ 通过

---

## 功能测试

### TC-004: 配置文件加载

| 属性 | 值 |
|------|------|
| 优先级 | P0 |
| 类型 | 功能测试 |
| 关联需求 | REQ-006 |

**前置条件**：
1. config.yaml 存在且格式正确

**测试步骤**：

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1 | 加载 config.yaml | 配置正确解析 |
| 2 | 验证必填字段 | ragflow.base_url、ragflow.api_key 存在 |
| 3 | 验证默认值 | 未配置项使用默认值 |

**测试代码**：
```python
# tests/test_config.py
from src.core.config import Config

def test_config_load():
    config = Config.from_yaml("config.yaml")
    assert config.ragflow.base_url is not None
    assert config.ragflow.api_key is not None
```

---

### TC-005: Excel 文件解析

| 属性 | 值 |
|------|------|
| 优先级 | P0 |
| 类型 | 功能测试 |
| 关联需求 | REQ-001 |

**前置条件**：
1. Excel 源文件存在

**测试步骤**：

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1 | 解析 Excel 文件 | 成功读取内容 |
| 2 | 提取 FAQ 条目 | 返回 FAQItem 列表 |
| 3 | 验证数据完整性 | 问题和答案字段非空 |

**测试代码**：
```python
# tests/test_excel_parser.py
from src.infra.excel_parser import ExcelParser

def test_excel_parser():
    parser = ExcelParser("resource/kb01/faqs记录.xlsx")
    faqs = parser.parse()
    assert len(faqs) > 0
    for faq in faqs:
        assert faq.question
        assert faq.answer
```

---

### TC-006: RAGFlow Chat 调用

| 属性 | 值 |
|------|------|
| 优先级 | P0 |
| 类型 | 功能测试 |
| 关联需求 | REQ-003 |

**前置条件**：
1. RAGFlow 服务可访问
2. Chat ID: e50f05bffc3511f098770242ac150004

**测试步骤**：

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1 | 发送问题到 Chat API | API 返回 200 |
| 2 | 解析响应 | 包含 answer 和 chunks |
| 3 | 验证 chunks | chunks 列表非空 |

**测试代码**：
```python
# tests/test_ragflow_client.py
import asyncio
from src.domain.ragflow_client import RAGFlowClient

async def test_ragflow_chat():
    client = RAGFlowClient(
        base_url="http://172.30.2.29:80",
        api_key="ragflow-xxx",
        chat_id="e50f05bffc3511f098770242ac150004",
    )
    response = await client.chat("公司的试用期是多长时间？")
    assert response.answer
    assert len(response.chunks) > 0
    await client.close()
```

---

### TC-007: RAGAS 评估指标计算

| 属性 | 值 |
|------|------|
| 优先级 | P0 |
| 类型 | 功能测试 |
| 关联需求 | REQ-004 |

**前置条件**：
1. RAGAS 库已安装
2. OpenAI API Key 已配置

**测试步骤**：

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1 | 准备测试数据 | Question + RAGResponse |
| 2 | 调用 RAGAS 评估 | 返回评估结果 |
| 3 | 验证指标 | 5 个指标都有分数 |

**评估指标**：
- faithfulness (忠实度)
- answer_relevancy (回答相关性)
- context_precision (上下文精确度)
- context_recall (上下文召回率)
- answer_correctness (回答正确性)

---

### TC-008: 报告生成 - Console

| 属性 | 值 |
|------|------|
| 优先级 | P0 |
| 类型 | 功能测试 |
| 关联需求 | REQ-005 |

**前置条件**：
1. 有评估结果数据

**测试步骤**：

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1 | 调用 console 输出 | 终端显示格式化表格 |
| 2 | 验证内容 | 包含指标名称和分数 |

---

### TC-009: 报告生成 - JSON

| 属性 | 值 |
|------|------|
| 优先级 | P0 |
| 类型 | 功能测试 |
| 关联需求 | REQ-005 |

**前置条件**：
1. 有评估结果数据

**测试步骤**：

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1 | 调用 JSON 输出 | 生成 .json 文件 |
| 2 | 验证内容 | JSON 格式正确，包含完整数据 |

---

## 边界测试

### TC-010: 空 Excel 文件

| 属性 | 值 |
|------|------|
| 优先级 | P1 |
| 类型 | 边界测试 |
| 关联需求 | REQ-001 |

**测试步骤**：

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1 | 解析空 Excel | 抛出 ExcelParseError |
| 2 | 错误信息 | 提示"无有效数据" |

---

### TC-011: 无效 Chat ID

| 属性 | 值 |
|------|------|
| 优先级 | P1 |
| 类型 | 边界测试 |
| 关联需求 | REQ-003 |

**测试步骤**：

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1 | 使用无效 Chat ID 调用 | 抛出 RAGFlowAPIError |
| 2 | 错误信息 | 提示 Chat ID 无效 |

---

## 异常测试

### TC-012: 配置文件不存在

| 属性 | 值 |
|------|------|
| 优先级 | P1 |
| 类型 | 异常测试 |
| 关联需求 | REQ-006 |

**测试步骤**：

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1 | 加载不存在的配置文件 | 抛出 ConfigError |
| 2 | 错误信息 | 提示文件不存在 |

---

### TC-013: API 连接超时

| 属性 | 值 |
|------|------|
| 优先级 | P1 |
| 类型 | 异常测试 |
| 关联需求 | REQ-003 |

**测试步骤**：

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1 | 设置极短超时时间 | 触发超时 |
| 2 | 验证重试 | 自动重试 3 次 |
| 3 | 最终结果 | 抛出 RAGFlowAPIError |

---

## 端到端测试

### TC-014: 完整评估流程

| 属性 | 值 |
|------|------|
| 优先级 | P0 |
| 类型 | 端到端测试 |
| 关联需求 | 全部 |

**前置条件**：
1. 所有配置正确
2. RAGFlow 服务可访问
3. Chat ID: e50f05bffc3511f098770242ac150004

**测试步骤**：

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1 | 运行评估命令 | 命令启动成功 |
| 2 | 问题生成 | 从 Excel 生成测试问题 |
| 3 | RAGFlow 调用 | 获取回答和 chunks |
| 4 | RAGAS 评估 | 计算 5 个指标 |
| 5 | 报告生成 | 输出 console 和 JSON 报告 |
| 6 | 验证报告 | 报告内容完整正确 |

**测试命令**：
```bash
python -m src evaluate --chat-id e50f05bffc3511f098770242ac150004
```

---

### TC-015: 命令行参数覆盖

| 属性 | 值 |
|------|------|
| 优先级 | P1 |
| 类型 | 端到端测试 |
| 关联需求 | REQ-006 |

**测试步骤**：

| 步骤 | 操作 | 预期结果 |
|------|------|----------|
| 1 | 指定 --output-dir | 报告输出到指定目录 |
| 2 | 指定 --format json | 只生成 JSON 格式 |
| 3 | 验证文件 | 文件路径和格式正确 |

**测试命令**：
```bash
python -m src evaluate --chat-id e50f05bffc3511f098770242ac150004 -o ./test_reports -f json
```

---

## 测试数据

测试数据文件位置: `tests/data/test_faqs.json`

```json
{
  "chat_id": "e50f05bffc3511f098770242ac150004",
  "test_cases": [
    {"id": "tc_001", "question": "公司的试用期是多长时间？"},
    {"id": "tc_002", "question": "如何申请年假？"},
    {"id": "tc_003", "question": "报销流程是怎样的？"},
    {"id": "tc_004", "question": "新员工入职需要准备什么材料？"},
    {"id": "tc_005", "question": "加班如何计算补贴？"}
  ]
}
```

---

## 变更记录

| 版本 | 日期 | 变更内容 | 作者 |
|------|------|----------|------|
| V1.0 | 2026-01-29 | 初稿 | AI |
