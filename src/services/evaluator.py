"""
评估编排器模块

编排完整的评估流程
"""
import time

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn

from src.core.config import Config
from src.core.exceptions import AutoRagasError
from src.domain.question_generator import QuestionGenerator
from src.domain.ragflow_client import RAGFlowClient
from src.domain.ragas_evaluator import RAGASEvaluator
from src.domain.reporter import Reporter
from src.domain.summary_generator import SummaryGenerator
from src.infra.llm import LLMClientFactory, BaseLLMClient
from src.schemas.question import Question
from src.schemas.evaluation import RAGResponse, EvaluationResult
from src.schemas.report import EvaluationReport


class Evaluator:
    """评估编排器"""
    
    def __init__(self, config: Config):
        """
        初始化评估器
        
        Args:
            config: 配置对象
        """
        self.config = config
        self.console = Console()
    
    async def run(self) -> EvaluationReport:
        """
        执行完整评估流程
        
        Returns:
            评估报告
        """
        start_time = time.time()
        
        self._print_header()
        
        # 初始化组件
        llm_client = LLMClientFactory.create(self.config.llm)
        
        ragflow_client = RAGFlowClient(
            base_url=self.config.ragflow.base_url,
            api_key=self.config.ragflow.api_key,
            chat_id=self.config.ragflow.chat_id,
            timeout=self.config.execution.timeout,
        )
        
        question_generator = QuestionGenerator(llm_client)
        ragas_evaluator = RAGASEvaluator(
            api_key=self.config.llm.api_key,
            base_url=self.config.llm.base_url,
            model=self.config.llm.model,
            embedding_model=self.config.llm.embedding_model,
            max_concurrency=self.config.execution.max_concurrency,
        )
        reporter = Reporter(self.config.output.dir)
        
        try:
            # 1. 生成测试问题
            self.console.print("\n[bold cyan]📝 生成测试问题...[/bold cyan]")
            questions = await question_generator.generate_from_excel(
                excel_path=self.config.source.excel_path,
                variants_per_faq=self.config.source.question_variants,
                max_questions=self.config.source.max_questions,
            )
            self.console.print(f"  ✅ 生成 [green]{len(questions)}[/green] 个测试问题")
            
            # 2. 调用 RAGFlow 获取回答
            self.console.print("\n[bold cyan]🔄 调用 RAGFlow API...[/bold cyan]")
            responses = await self._get_ragflow_responses(
                ragflow_client, questions
            )
            
            # 3. RAGAS 评估
            self.console.print("\n[bold cyan]📊 执行 RAGAS 评估...[/bold cyan]")
            results = await self._evaluate_with_ragas(
                ragas_evaluator, questions, responses
            )
            
            # 4. 生成报告
            duration = time.time() - start_time
            report = EvaluationReport.from_results(
                chat_id=self.config.ragflow.chat_id,
                results=results,
                duration_seconds=duration,
            )
            
            # 5. 输出报告
            self.console.print("\n[bold cyan]📁 生成报告...[/bold cyan]")
            output_paths = reporter.output(report, self.config.output.formats)
            
            # 6. 生成 AI 智能总结
            self.console.print("\n[bold cyan]🧠 生成 AI 智能总结...[/bold cyan]")
            summary_path = await self._generate_summary(llm_client, report)
            if summary_path:
                output_paths["summary"] = summary_path
            
            self._print_footer(report, output_paths)
            
            return report
            
        finally:
            # 清理资源
            await llm_client.close()
            await ragflow_client.close()
    
    async def _get_ragflow_responses(
        self,
        client: RAGFlowClient,
        questions: list[Question],
    ) -> list[RAGResponse]:
        """获取 RAGFlow 响应"""
        responses = []
        params = self.config.ragflow.chat_params.to_api_params()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=self.console,
        ) as progress:
            task = progress.add_task("调用 RAGFlow...", total=len(questions))
            
            for question in questions:
                try:
                    # 重置会话，每个问题独立
                    client.reset_session()
                    
                    response = await client.chat(
                        question=question.generated_question,
                        params=params,
                        use_session=True,  # 使用会话保持上下文
                        skip_greeting=True,  # 跳过欢迎语，获取真正的知识库回答
                    )
                    responses.append(response)
                    
                except Exception as e:
                    # 创建错误响应
                    responses.append(RAGResponse(
                        question=question.generated_question,
                        answer=f"[ERROR] {str(e)}",
                        chunks=[],
                    ))
                
                progress.advance(task)
        
        return responses
    
    async def _evaluate_with_ragas(
        self,
        evaluator: RAGASEvaluator,
        questions: list[Question],
        responses: list[RAGResponse],
    ) -> list[EvaluationResult]:
        """执行 RAGAS 评估（并发模式）"""
        max_concurrency = self.config.execution.max_concurrency
        self.console.print(f"  并发数: [yellow]{max_concurrency}[/yellow]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console,
        ) as progress:
            task = progress.add_task("RAGAS 并发评估中...", total=None)
            
            # 使用并发评估方法
            results = await evaluator.evaluate_concurrent(questions, responses)
            
            progress.update(task, completed=True)
        
        success_count = sum(1 for r in results if r.is_success)
        self.console.print(f"  ✅ 评估完成: [green]{success_count}[/green]/{len(results)}")
        
        return results
    
    async def _generate_summary(
        self,
        llm_client: BaseLLMClient,
        report: EvaluationReport,
    ) -> str | None:
        """生成 AI 智能总结"""
        try:
            summary_generator = SummaryGenerator(
                llm_client=llm_client,
                output_dir=self.config.output.dir,
            )
            
            path = await summary_generator.generate_and_save(report)
            self.console.print(f"  ✅ 智能总结: [blue]{path}[/blue]")
            return path
            
        except Exception as e:
            self.console.print(f"  ⚠️ 总结生成失败: [yellow]{str(e)}[/yellow]")
            return None
    
    def _print_header(self) -> None:
        """打印头部信息"""
        from src.core.constants import VERSION, APP_NAME
        
        self.console.print()
        self.console.print(f"[bold cyan]🚀 {APP_NAME} v{VERSION}[/bold cyan]")
        self.console.print("━" * 50)
        self.console.print(f"  Chat ID: [green]{self.config.ragflow.chat_id}[/green]")
        self.console.print(f"  源文件: [blue]{self.config.source.excel_path}[/blue]")
        self.console.print(f"  输出目录: [blue]{self.config.output.dir}[/blue]")
    
    def _print_footer(
        self,
        report: EvaluationReport,
        output_paths: dict[str, str],
    ) -> None:
        """打印尾部信息"""
        self.console.print()
        self.console.print("[bold green]✨ 评估完成！[/bold green]")
        self.console.print(f"  耗时: [yellow]{report.duration_seconds:.2f}s[/yellow]")
        
        if output_paths:
            self.console.print("\n[bold]📁 报告文件:[/bold]")
            for fmt, path in output_paths.items():
                self.console.print(f"  [{fmt}] {path}")
