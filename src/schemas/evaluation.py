"""
评估数据模型
"""
from pydantic import BaseModel, Field


class Chunk(BaseModel):
    """检索片段模型"""
    id: str = Field(description="片段 ID")
    content: str = Field(description="片段内容")
    similarity: float = Field(description="相似度分数")
    document_name: str = Field(default="", description="来源文档名")
    document_id: str = Field(default="", description="来源文档 ID")


class RAGResponse(BaseModel):
    """RAGFlow 响应模型"""
    question: str = Field(description="原始问题")
    answer: str = Field(description="生成的回答")
    chunks: list[Chunk] = Field(default_factory=list, description="检索的片段列表")
    session_id: str | None = Field(default=None, description="会话 ID")
    
    @property
    def contexts(self) -> list[str]:
        """返回上下文内容列表，用于 RAGAS 评估"""
        return [chunk.content for chunk in self.chunks]


class EvaluationResult(BaseModel):
    """单题评估结果"""
    question_id: str = Field(description="问题 ID")
    original_question: str = Field(default="", description="原始 FAQ 问题")
    question: str = Field(description="生成的发散问题")
    answer: str = Field(description="RAG 回答")
    ground_truth: str = Field(description="标准答案")
    contexts: list[str] = Field(default_factory=list, description="检索的上下文")
    
    # RAGAS 评估指标
    faithfulness: float | None = Field(default=None, description="忠实度")
    answer_relevancy: float | None = Field(default=None, description="回答相关性")
    context_precision: float | None = Field(default=None, description="上下文精确度")
    context_recall: float | None = Field(default=None, description="上下文召回率")
    answer_correctness: float | None = Field(default=None, description="回答正确性")
    
    # 错误信息
    error: str | None = Field(default=None, description="评估错误信息")
    
    @property
    def is_success(self) -> bool:
        """是否评估成功"""
        return self.error is None
    
    @property
    def scores(self) -> dict[str, float]:
        """返回所有有效的评估分数"""
        result = {}
        for field in ["faithfulness", "answer_relevancy", "context_precision", 
                      "context_recall", "answer_correctness"]:
            value = getattr(self, field)
            if value is not None:
                result[field] = value
        return result
