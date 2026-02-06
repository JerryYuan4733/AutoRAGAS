"""
报告数据模型
"""
from datetime import datetime

from pydantic import BaseModel, Field

from src.schemas.evaluation import EvaluationResult


class ScoreSummary(BaseModel):
    """分数汇总"""
    faithfulness: float = Field(description="平均忠实度")
    answer_relevancy: float = Field(description="平均回答相关性")
    context_precision: float = Field(description="平均上下文精确度")
    context_recall: float = Field(description="平均上下文召回率")
    answer_correctness: float = Field(description="平均回答正确性")


class EvaluationReport(BaseModel):
    """评估报告模型"""
    # 元信息
    timestamp: datetime = Field(default_factory=datetime.now, description="评估时间")
    chat_id: str = Field(description="RAGFlow Chat ID")
    duration_seconds: float = Field(default=0, description="评估耗时(秒)")
    
    # 统计信息
    question_count: int = Field(description="问题总数")
    success_count: int = Field(default=0, description="成功评估数")
    failed_count: int = Field(default=0, description="失败评估数")
    
    # 分数汇总
    avg_scores: ScoreSummary | None = Field(default=None, description="平均分数")
    
    # 详细结果
    details: list[EvaluationResult] = Field(default_factory=list, description="评估详情")
    
    @classmethod
    def from_results(
        cls,
        chat_id: str,
        results: list[EvaluationResult],
        duration_seconds: float = 0
    ) -> "EvaluationReport":
        """从评估结果列表创建报告"""
        success_results = [r for r in results if r.is_success]
        failed_results = [r for r in results if not r.is_success]
        
        # 计算平均分数
        avg_scores = None
        if success_results:
            avg_scores = ScoreSummary(
                faithfulness=cls._avg([r.faithfulness for r in success_results]),
                answer_relevancy=cls._avg([r.answer_relevancy for r in success_results]),
                context_precision=cls._avg([r.context_precision for r in success_results]),
                context_recall=cls._avg([r.context_recall for r in success_results]),
                answer_correctness=cls._avg([r.answer_correctness for r in success_results]),
            )
        
        return cls(
            chat_id=chat_id,
            duration_seconds=duration_seconds,
            question_count=len(results),
            success_count=len(success_results),
            failed_count=len(failed_results),
            avg_scores=avg_scores,
            details=results,
        )
    
    @staticmethod
    def _avg(values: list[float | None]) -> float:
        """计算平均值，忽略 None"""
        valid = [v for v in values if v is not None]
        return sum(valid) / len(valid) if valid else 0.0
