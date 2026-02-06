"""
RAGAS 评估器模块

使用 RAGAS 框架进行 RAG 系统评估，支持并发执行
"""
import asyncio
import os
import logging

from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall,
    answer_correctness,
)
from datasets import Dataset
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from src.core.constants import RagasMetrics
from src.core.exceptions import EvaluationError
from src.schemas.question import Question
from src.schemas.evaluation import RAGResponse, EvaluationResult

logger = logging.getLogger(__name__)

class RAGASEvaluator:
    """RAGAS 评估器"""
    
    # 评估指标
    METRICS = [
        faithfulness,
        answer_relevancy,
        context_precision,
        context_recall,
        answer_correctness,
    ]
    
    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str = "gpt-4.1",
        embedding_model: str = "text-embedding-ada-002",
        max_concurrency: int = 5,
    ):
        """
        初始化评估器
        
        Args:
            api_key: OpenAI API Key
            base_url: OpenAI API Base URL
            model: 模型名称
            embedding_model: Embedding 模型名称
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url
        self.model = model
        self.embedding_model = embedding_model
        self.max_concurrency = max_concurrency
        self._semaphore: asyncio.Semaphore | None = None
        
        # 显式创建 LLM 和 Embeddings 对象，避免 RAGAS 自动创建时的兼容性问题
        llm_kwargs = {
            "model": model,
            "api_key": self.api_key,
            "temperature": 0,  # 评估时使用确定性输出
        }
        embed_kwargs = {
            "model": embedding_model,
            "api_key": self.api_key,
        }
        
        if base_url:
            llm_kwargs["base_url"] = base_url
            embed_kwargs["base_url"] = base_url
        
        self.llm = ChatOpenAI(**llm_kwargs)
        self.embeddings = OpenAIEmbeddings(**embed_kwargs)
    
    async def evaluate(
        self,
        questions: list[Question],
        responses: list[RAGResponse],
    ) -> list[EvaluationResult]:
        """
        执行 RAGAS 评估
        
        Args:
            questions: 问题列表
            responses: RAGFlow 响应列表
        
        Returns:
            评估结果列表
        """
        if len(questions) != len(responses):
            raise EvaluationError(
                "问题数量与响应数量不匹配",
                f"问题: {len(questions)}, 响应: {len(responses)}"
            )
        
        results = []
        
        for question, response in zip(questions, responses):
            try:
                result = await self._evaluate_single(question, response)
                results.append(result)
            except Exception as e:
                # 记录错误但继续评估其他问题
                error_result = EvaluationResult(
                    question_id=question.id,
                    original_question=question.original_question,
                    question=question.generated_question,
                    answer=response.answer,
                    ground_truth=question.ground_truth,
                    contexts=response.contexts,
                    error=f"评估失败: {str(e)}",
                )
                results.append(error_result)
        
        return results
    
    async def _evaluate_single(
        self,
        question: Question,
        response: RAGResponse,
    ) -> EvaluationResult:
        """
        评估单个问答对 (带重试机制)
        
        Args:
            question: 问题
            response: RAGFlow 响应
        
        Returns:
            评估结果
        """
        # 构建 RAGAS 数据集
        data = {
            "question": [question.generated_question],
            "answer": [response.answer],
            "contexts": [response.contexts],
            "ground_truth": [question.ground_truth],
        }
        
        dataset = Dataset.from_dict(data)
        
        max_retries = 3
        last_exception = None
        
        for attempt in range(max_retries):
            try:
                # 执行评估，显式传递 LLM 和 Embeddings
                eval_result = evaluate(
                    dataset=dataset,
                    metrics=self.METRICS,
                    llm=self.llm,
                    embeddings=self.embeddings,
                    raise_exceptions=False, # 让 RAGAS 内部也不要轻易崩溃，但我们需要检查 NaN
                )
                
                # 提取分数
                scores = eval_result.to_pandas().iloc[0].to_dict()
                
                # 检查是否存在 NaN (RAGAS 失败通常返回 NaN)
                has_nan = False
                for k, v in scores.items():
                    if isinstance(v, float) and (v != v): # check for NaN
                        has_nan = True
                        break
                
                if has_nan:
                    logger.warning(f"评估产生 NaN (尝试 {attempt + 1}/{max_retries}): q_id={question.id}")
                    if attempt < max_retries - 1:
                        await asyncio.sleep(1)
                        continue
                    # 如果最后一次还是 NaN，也只能返回了（或者可以设为 0）
                
                return EvaluationResult(
                    question_id=question.id,
                    original_question=question.original_question,
                    question=question.generated_question,
                    answer=response.answer,
                    ground_truth=question.ground_truth,
                    contexts=response.contexts,
                    faithfulness=scores.get(RagasMetrics.FAITHFULNESS),
                    answer_relevancy=scores.get(RagasMetrics.ANSWER_RELEVANCY),
                    context_precision=scores.get(RagasMetrics.CONTEXT_PRECISION),
                    context_recall=scores.get(RagasMetrics.CONTEXT_RECALL),
                    answer_correctness=scores.get(RagasMetrics.ANSWER_CORRECTNESS),
                )
            
            except Exception as e:
                last_exception = e
                logger.error(f"RAGAS 评估出错 (尝试 {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(1)
                else:
                    raise EvaluationError(f"RAGAS 评估失败 (重试耗尽): {type(e).__name__}", str(e))
        
        # Should not reach here
        raise EvaluationError("RAGAS 评估异常", "Unknown error")
    
    async def evaluate_batch(
        self,
        questions: list[Question],
        responses: list[RAGResponse],
    ) -> list[EvaluationResult]:
        """
        批量评估（使用 RAGAS 批量评估优化）
        
        Args:
            questions: 问题列表
            responses: RAGFlow 响应列表
        
        Returns:
            评估结果列表
        """
        if len(questions) != len(responses):
            raise EvaluationError(
                "问题数量与响应数量不匹配",
                f"问题: {len(questions)}, 响应: {len(responses)}"
            )
        
        # 构建批量数据集
        data = {
            "question": [q.generated_question for q in questions],
            "answer": [r.answer for r in responses],
            "contexts": [r.contexts for r in responses],
            "ground_truth": [q.ground_truth for q in questions],
        }
        
        dataset = Dataset.from_dict(data)
        
        try:
            # 执行批量评估，显式传递 LLM 和 Embeddings
            eval_result = evaluate(
                dataset=dataset,
                metrics=self.METRICS,
                llm=self.llm,
                embeddings=self.embeddings,
            )
            
            # 转换结果
            df = eval_result.to_pandas()
            results = []
            
            for idx, row in df.iterrows():
                result = EvaluationResult(
                    question_id=questions[idx].id,
                    original_question=questions[idx].original_question,
                    question=questions[idx].generated_question,
                    answer=responses[idx].answer,
                    ground_truth=questions[idx].ground_truth,
                    contexts=responses[idx].contexts,
                    faithfulness=row.get(RagasMetrics.FAITHFULNESS),
                    answer_relevancy=row.get(RagasMetrics.ANSWER_RELEVANCY),
                    context_precision=row.get(RagasMetrics.CONTEXT_PRECISION),
                    context_recall=row.get(RagasMetrics.CONTEXT_RECALL),
                    answer_correctness=row.get(RagasMetrics.ANSWER_CORRECTNESS),
                )
                results.append(result)
            
            return results
            
        except Exception as e:
            raise EvaluationError(f"RAGAS 批量评估失败: {type(e).__name__}", str(e))
    
    async def evaluate_concurrent(
        self,
        questions: list[Question],
        responses: list[RAGResponse],
    ) -> list[EvaluationResult]:
        """
        并发评估（使用 Semaphore 控制并发数）
        
        Args:
            questions: 问题列表
            responses: RAGFlow 响应列表
        
        Returns:
            评估结果列表
        """
        if len(questions) != len(responses):
            raise EvaluationError(
                "问题数量与响应数量不匹配",
                f"问题: {len(questions)}, 响应: {len(responses)}"
            )
        
        # 初始化信号量
        self._semaphore = asyncio.Semaphore(self.max_concurrency)
        
        # 创建并发任务
        tasks = [
            self._evaluate_with_semaphore(q, r)
            for q, r in zip(questions, responses)
        ]
        
        # 执行并发评估
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 处理异常结果
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, EvaluationResult):
                processed_results.append(result)
            elif isinstance(result, Exception):
                # 创建错误结果
                error_result = EvaluationResult(
                    question_id=questions[i].id,
                    original_question=questions[i].original_question,
                    question=questions[i].generated_question,
                    answer=responses[i].answer,
                    ground_truth=questions[i].ground_truth,
                    contexts=responses[i].contexts,
                    error=f"并发评估失败: {str(result)}",
                )
                processed_results.append(error_result)
        
        return processed_results
    
    async def _evaluate_with_semaphore(
        self,
        question: Question,
        response: RAGResponse,
    ) -> EvaluationResult:
        """带并发控制的单题评估"""
        async with self._semaphore:
            return await self._evaluate_single(question, response)
