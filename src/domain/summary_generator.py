"""
AI 智能总结生成器模块

使用 LLM 生成评估报告的自然语言总结
"""
from pathlib import Path

from src.infra.llm.base import BaseLLMClient
from src.infra.file_io import generate_report_filename, ensure_dir
from src.schemas.report import EvaluationReport


# 系统提示词
SUMMARY_SYSTEM_PROMPT = """你是一个专业的 QA 测试专家和技术写作者。
你的任务是基于 RAG 系统的评估数据，生成一份简明的自然语言总结报告。

报告应该包含：
1. **总体评价**：用一句话概括整体表现
2. **关键发现**：指出优势和问题点
3. **优化建议**：针对问题提出具体改进建议

输出格式为 Markdown，语言简洁专业。"""

# 用户提示词模板
SUMMARY_PROMPT_TEMPLATE = """## 评估数据

- **问题总数**: {question_count}
- **成功率**: {success_rate:.1%}
- **平均忠实度 (Faithfulness)**: {faithfulness:.4f}
- **平均回答相关性 (Answer Relevancy)**: {answer_relevancy:.4f}
- **平均上下文精确度 (Context Precision)**: {context_precision:.4f}
- **平均上下文召回率 (Context Recall)**: {context_recall:.4f}
- **平均回答正确性 (Answer Correctness)**: {answer_correctness:.4f}

## 失败案例样本 (前3个)

{failed_samples}

## 低分案例样本 (正确性 < 0.5 的前3个)

{low_score_samples}

请基于以上数据生成评估总结报告。"""


class SummaryGenerator:
    """
    AI 智能总结生成器
    
    调用 LLM 生成评估报告的自然语言总结
    """
    
    def __init__(
        self,
        llm_client: BaseLLMClient,
        output_dir: str = "./reports",
    ):
        """
        初始化总结生成器
        
        Args:
            llm_client: LLM 客户端实例
            output_dir: 输出目录
        """
        self.llm_client = llm_client
        self.output_dir = Path(output_dir)
    
    async def generate(self, report: EvaluationReport) -> str:
        """
        生成智能总结
        
        Args:
            report: 评估报告
        
        Returns:
            生成的总结内容
        """
        # 构建失败案例样本
        failed_samples = self._format_failed_samples(report)
        
        # 构建低分案例样本
        low_score_samples = self._format_low_score_samples(report)
        
        # 计算成功率
        success_rate = report.success_count / report.question_count if report.question_count > 0 else 0
        
        # 构建 Prompt
        prompt = SUMMARY_PROMPT_TEMPLATE.format(
            question_count=report.question_count,
            success_rate=success_rate,
            faithfulness=report.avg_scores.faithfulness if report.avg_scores else 0,
            answer_relevancy=report.avg_scores.answer_relevancy if report.avg_scores else 0,
            context_precision=report.avg_scores.context_precision if report.avg_scores else 0,
            context_recall=report.avg_scores.context_recall if report.avg_scores else 0,
            answer_correctness=report.avg_scores.answer_correctness if report.avg_scores else 0,
            failed_samples=failed_samples,
            low_score_samples=low_score_samples,
        )
        
        # 调用 LLM 生成总结
        summary = await self.llm_client.complete(
            prompt=prompt,
            system_prompt=SUMMARY_SYSTEM_PROMPT,
            temperature=0.5,
            max_tokens=1500,
        )
        
        return summary
    
    async def generate_and_save(self, report: EvaluationReport) -> str:
        """
        生成总结并保存到文件
        
        Args:
            report: 评估报告
        
        Returns:
            保存的文件路径
        """
        ensure_dir(self.output_dir)
        
        # 生成总结
        summary_content = await self.generate(report)
        
        # 构建完整的总结报告
        full_content = self._build_full_summary(report, summary_content)
        
        # 保存文件
        filename = generate_report_filename("summary", "md")
        path = self.output_dir / filename
        
        with open(path, "w", encoding="utf-8") as f:
            f.write(full_content)
        
        return str(path)
    
    def _format_failed_samples(self, report: EvaluationReport) -> str:
        """格式化失败案例"""
        failed = [r for r in report.details if not r.is_success][:3]
        
        if not failed:
            return "无失败案例"
        
        lines = []
        for r in failed:
            q = r.question[:80] + "..." if len(r.question) > 80 else r.question
            lines.append(f"- **问题**: {q}")
            lines.append(f"  **错误**: {r.error}")
            lines.append("")
        
        return "\n".join(lines)
    
    def _format_low_score_samples(self, report: EvaluationReport) -> str:
        """格式化低分案例"""
        # 筛选正确性低于 0.5 的案例
        low_scores = [
            r for r in report.details 
            if r.is_success and r.answer_correctness is not None and r.answer_correctness < 0.5
        ][:3]
        
        if not low_scores:
            return "无低分案例"
        
        lines = []
        for r in low_scores:
            q = r.question[:80] + "..." if len(r.question) > 80 else r.question
            lines.append(f"- **问题**: {q}")
            lines.append(f"  **正确性**: {r.answer_correctness:.2f}")
            lines.append(f"  **忠实度**: {r.faithfulness:.2f if r.faithfulness else 'N/A'}")
            lines.append("")
        
        return "\n".join(lines)
    
    def _build_full_summary(self, report: EvaluationReport, ai_summary: str) -> str:
        """构建完整的总结报告"""
        lines = [
            "# RAG 评估智能总结报告",
            "",
            f"**评估时间**: {report.timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            f"**Chat ID**: `{report.chat_id}`",
            "",
            "---",
            "",
            ai_summary,
            "",
            "---",
            "",
            "*本报告由 AI 自动生成，仅供参考。*",
        ]
        
        return "\n".join(lines)
