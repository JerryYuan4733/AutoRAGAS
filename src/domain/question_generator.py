"""
问题生成器模块

从 FAQ 生成发散式测试问题和 Ground Truth
"""
import uuid

from src.core.exceptions import QuestionGenerationError
from src.infra.excel_parser import ExcelParser
from src.infra.llm_client import LLMClient
from src.schemas.question import FAQItem, Question


# 问题生成系统提示
QUESTION_GENERATION_SYSTEM_PROMPT = """# 角色定义
你是一个专业的问题生成器，负责将标准的FAQ问题转换为更自然、更发散的用户提问方式。

# 任务说明
给定一个原始的FAQ问题，你需要生成一个变体问题，这个问题：
1. 表达同样的意图，但措辞更加口语化、自然
2. 可能包含一些模糊、不精确的表达
3. 像真实用户会提问的那样，而不是标准的FAQ格式
4. 保持核心问题意图不变

# 输出格式
只输出生成的问题，不要包含任何解释或额外内容。"""

QUESTION_GENERATION_PROMPT_TEMPLATE = """原始FAQ问题: {question}

请生成一个更自然、更口语化的变体问题："""

# Ground Truth 生成系统提示
GROUND_TRUTH_SYSTEM_PROMPT = """# 角色定义
你是一个专业的答案生成器，负责根据原始FAQ的答案生成标准答案(Ground Truth)。

# 任务说明
给定一个问题和原始答案，你需要：
1. 保留原始答案的核心信息
2. 确保答案准确、完整
3. 可以适当精简或重组，但不能丢失关键信息

# 输出格式
只输出生成的标准答案，不要包含任何解释或额外内容。"""

GROUND_TRUTH_PROMPT_TEMPLATE = """问题: {question}

原始答案: {answer}

请生成标准答案(Ground Truth)："""


class QuestionGenerator:
    """问题生成器"""
    
    def __init__(self, llm_client: LLMClient):
        """
        初始化问题生成器
        
        Args:
            llm_client: LLM 客户端
        """
        self.llm_client = llm_client
    
    async def generate_from_excel(
        self, 
        excel_path: str,
        variants_per_faq: int = 1,
        max_questions: int | None = None,
    ) -> list[Question]:
        """
        从 Excel 文件生成测试问题
        
        Args:
            excel_path: Excel 文件路径
            variants_per_faq: 每个 FAQ 生成的变体数量
            max_questions: 最大生成问题数量
        
        Returns:
            Question 列表
        """
        # 解析 Excel
        parser = ExcelParser(excel_path)
        faqs = parser.parse()
        
        if max_questions:
            faqs = faqs[:max_questions]
        
        # 生成问题
        questions = []
        for faq in faqs:
            for i in range(variants_per_faq):
                try:
                    question = await self._generate_question(faq, i)
                    questions.append(question)
                except Exception as e:
                    raise QuestionGenerationError(
                        f"生成问题失败: FAQ {faq.id}", str(e)
                    )
        
        return questions
    
    async def _generate_question(
        self, 
        faq: FAQItem, 
        variant_index: int
    ) -> Question:
        """
        从单个 FAQ 生成一个变体问题
        
        Args:
            faq: FAQ 条目
            variant_index: 变体索引
        
        Returns:
            生成的 Question
        """
        # 生成发散式问题
        generated_question = await self.llm_client.complete(
            prompt=QUESTION_GENERATION_PROMPT_TEMPLATE.format(question=faq.question),
            system_prompt=QUESTION_GENERATION_SYSTEM_PROMPT,
            temperature=0.8,  # 较高温度增加多样性
        )
        
        # 生成 Ground Truth
        ground_truth = await self.llm_client.complete(
            prompt=GROUND_TRUTH_PROMPT_TEMPLATE.format(
                question=generated_question,
                answer=faq.answer,
            ),
            system_prompt=GROUND_TRUTH_SYSTEM_PROMPT,
            temperature=0.3,  # 较低温度保持准确性
        )
        
        # 生成唯一 ID
        question_id = f"{faq.id}_v{variant_index}_{uuid.uuid4().hex[:8]}"
        
        return Question(
            id=question_id,
            original_faq_id=faq.id,
            original_question=faq.question,
            generated_question=generated_question,
            ground_truth=ground_truth,
        )
    
    async def generate_from_faqs(
        self, 
        faqs: list[FAQItem],
        variants_per_faq: int = 1,
    ) -> list[Question]:
        """
        从 FAQ 列表生成测试问题
        
        Args:
            faqs: FAQ 列表
            variants_per_faq: 每个 FAQ 生成的变体数量
        
        Returns:
            Question 列表
        """
        questions = []
        for faq in faqs:
            for i in range(variants_per_faq):
                try:
                    question = await self._generate_question(faq, i)
                    questions.append(question)
                except Exception as e:
                    raise QuestionGenerationError(
                        f"生成问题失败: FAQ {faq.id}", str(e)
                    )
        
        return questions
