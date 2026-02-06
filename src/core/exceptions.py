"""
异常类定义模块
"""


class AutoRagasError(Exception):
    """自动评估工具基础异常类"""
    
    def __init__(self, message: str, details: str | None = None):
        super().__init__(message)
        self.message = message
        self.details = details
    
    def __str__(self) -> str:
        if self.details:
            return f"{self.message}: {self.details}"
        return self.message


class ConfigError(AutoRagasError):
    """配置错误异常"""
    pass


class ExcelParseError(AutoRagasError):
    """Excel 解析错误异常"""
    pass


class QuestionGenerationError(AutoRagasError):
    """问题生成错误异常"""
    pass


class RAGFlowAPIError(AutoRagasError):
    """RAGFlow API 调用错误异常"""
    
    def __init__(
        self, 
        message: str, 
        status_code: int | None = None,
        response_body: str | None = None
    ):
        super().__init__(message, response_body)
        self.status_code = status_code
        self.response_body = response_body
    
    def __str__(self) -> str:
        parts = [self.message]
        if self.status_code:
            parts.append(f"status_code={self.status_code}")
        if self.response_body:
            parts.append(f"response={self.response_body[:200]}")
        return ", ".join(parts)


class LLMError(AutoRagasError):
    """LLM 调用错误异常"""
    pass


class EvaluationError(AutoRagasError):
    """评估错误异常"""
    pass


class ReportError(AutoRagasError):
    """报告生成错误异常"""
    pass
