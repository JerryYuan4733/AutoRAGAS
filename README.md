# RAGFlow + RAGAS 自动化评估工具

一个自动化评估 RAGFlow RAG 系统的命令行工具，使用 RAGAS 框架进行多维度评估。

## 功能特性

- 📝 **自动问题生成**: 从 Excel 知识库文档生成发散式测试问题
- 🔗 **RAGFlow 集成**: 调用 RAGFlow Chat API 获取回答和检索内容
- 📊 **RAGAS 评估**: 支持 5 个核心评估指标
- 📋 **多格式报告**: Console、JSON、CSV、HTML、Markdown 多种输出格式
- 🚀 **并发评估**: 支持多线程并发评估，大幅提升效率
- 🤖 **多模型支持**: 支持 OpenAI 和 Google Gemini 模型
- 🧠 **AI 智能总结**: 自动生成自然语言评估总结报告

## 评估指标

| 指标 | 说明 |
|------|------|
| Faithfulness | 回答是否忠于检索内容 |
| Answer Relevancy | 回答与问题的相关程度 |
| Context Precision | 检索内容中相关信息的比例 |
| Context Recall | 相关信息被检索到的比例 |
| Answer Correctness | 回答与标准答案的一致程度 |

## 安装

```bash
# 使用 pip 安装
pip install -e .

# 或使用 uv
uv pip install -e .
```

## 配置

复制并编辑配置文件:

```bash
cp config.yaml my_config.yaml
```

关键配置项:
- `ragflow.base_url`: RAGFlow 服务地址
- `ragflow.api_key`: RAGFlow API 密钥
- `ragflow.chat_id`: 要评估的 Chat ID
- `source.excel_path`: 知识库源文档路径

## 使用

提示：

Q1：当前项目需要用户提供 QA 问题吗？
需要提供，但只需要提供“种子”数据。

您不需要编写用于测试的“Prompt”或“测试用例”，而是需要提供一份 Excel 或 CSV 格式的知识库源文件（FAQ 列表）。

QuestionGenerator
（问题生成器）模块会自动为您做剩下的工作：

读取源文件：解析您提供的 Excel/CSV。
自动生成测试集：利用大模型（LLM）基于您的原始问题，生成多个变体问题（模拟真实用户各种口语化、模糊的提问方式）。
生成标准答案：将您源文件中的答案作为真值 (Ground Truth) 的基础。
支持的文件格式 (
src/infra/excel_parser.py
)：

格式：.xlsx, .xls, .csv
必需列：必须包含问题列（表头如 
Question
, 问题, 标题）和答案列（表头如 Answer, 答案, 内容）。


```bash
# 基本用法
python -m src evaluate --config config.yaml --chat-id YOUR_CHAT_ID

# 指定输出目录
python -m src evaluate --config config.yaml --chat-id YOUR_CHAT_ID -o ./my_reports

# 指定输出格式 (支持逗号分隔多种格式)
python -m src evaluate --config config.yaml --chat-id YOUR_CHAT_ID -f html,md,csv

# 使用 Gemini 模型
python -m src evaluate --config config_gemini.yaml --chat-id YOUR_CHAT_ID
```

## 参数说明

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `--config` | `-c` | 配置文件路径 | `config.yaml` |
| `--chat-id` | | RAGFlow Chat ID | 必填 |
| `--output-dir` | `-o` | 报告输出目录 | `./reports` |
| `--format` | `-f` | 输出格式 | `all` |
| `--verbose` | `-v` | 详细输出 | `false` |

## 输出示例

```
🚀 RAGFlow + RAGAS 自动化评估工具 v1.0
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 评估结果汇总
┌────────────────────┬──────────┐
│ 指标               │ 平均分   │
├────────────────────┼──────────┤
│ Faithfulness       │ 0.85     │
│ Answer Relevancy   │ 0.78     │
│ Context Precision  │ 0.82     │
│ Context Recall     │ 0.75     │
│ Answer Correctness │ 0.80     │
└────────────────────┴──────────┘
```





## 开发

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 运行测试并生成覆盖率报告
pytest --cov=src
```

## 许可证

MIT License
