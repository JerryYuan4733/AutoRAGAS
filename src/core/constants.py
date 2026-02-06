"""
常量定义模块
"""

# 版本信息
VERSION = "1.0.0"
APP_NAME = "auto-ragas"
APP_DESCRIPTION = "RAGFlow + RAGAS 自动化评估工具"

# RAGAS 评估指标名称
class RagasMetrics:
    """RAGAS 评估指标常量"""
    FAITHFULNESS = "faithfulness"
    ANSWER_RELEVANCY = "answer_relevancy"
    CONTEXT_PRECISION = "context_precision"
    CONTEXT_RECALL = "context_recall"
    ANSWER_CORRECTNESS = "answer_correctness"
    
    # 所有指标列表
    ALL = [
        FAITHFULNESS,
        ANSWER_RELEVANCY,
        CONTEXT_PRECISION,
        CONTEXT_RECALL,
        ANSWER_CORRECTNESS,
    ]
    
    # 需要 Ground Truth 的指标
    REQUIRES_GROUND_TRUTH = [
        CONTEXT_RECALL,
        ANSWER_CORRECTNESS,
    ]

# 默认配置值
class Defaults:
    """默认配置常量"""
    CONFIG_FILE = "config.yaml"
    OUTPUT_DIR = "./reports"
    MAX_RETRIES = 3
    RETRY_DELAY = 1.0
    TIMEOUT = 60
    QUESTION_VARIANTS = 1

# 输出格式
class OutputFormats:
    """输出格式常量"""
    CONSOLE = "console"
    JSON = "json"
    CSV = "csv"
    HTML = "html"
    MD = "md"
    ALL = [CONSOLE, JSON, CSV, HTML, MD]


# LLM Provider
class LLMProviders:
    """LLM Provider 常量"""
    OPENAI = "openai"
    GEMINI = "gemini"
    ALL = [OPENAI, GEMINI]

# RAGFlow API 端点
class RAGFlowEndpoints:
    """RAGFlow API 端点常量"""
    DATASETS = "/api/v1/datasets"
    CHATS = "/api/v1/chats"
    CHAT_COMPLETIONS = "/api/v1/chats/{chat_id}/completions"
    RETRIEVAL = "/api/v1/retrieval"
