"""
问题数据模型
"""
from pydantic import BaseModel, Field


class FAQItem(BaseModel):
    """原始 FAQ 条目"""
    id: str = Field(description="FAQ 唯一标识")
    question: str = Field(description="原始问题")
    answer: str = Field(description="原始答案")
    category: str | None = Field(default=None, description="FAQ 分类")


class Question(BaseModel):
    """测试问题模型"""
    id: str = Field(description="问题唯一标识")
    original_faq_id: str = Field(description="来源 FAQ ID")
    original_question: str = Field(description="原始 FAQ 问题")
    generated_question: str = Field(description="生成的发散式问题")
    ground_truth: str = Field(description="标准答案 (Ground Truth)")
    
    def __str__(self) -> str:
        return f"Question({self.id}): {self.generated_question[:50]}..."
