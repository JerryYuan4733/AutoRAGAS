"""
报告生成器模块

多格式报告输出
"""
from pathlib import Path

from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel

from src.core.constants import OutputFormats
from src.core.exceptions import ReportError
from src.infra.file_io import write_json, write_csv, generate_report_filename, ensure_dir
from src.schemas.report import EvaluationReport


class Reporter:
    """报告生成器"""
    
    def __init__(self, output_dir: str = "./reports"):
        """
        初始化报告生成器
        
        Args:
            output_dir: 输出目录
        """
        self.output_dir = Path(output_dir)
        self.console = Console()
    
    def output(
        self,
        report: EvaluationReport,
        formats: list[str] | None = None,
    ) -> dict[str, str]:
        """
        输出报告
        
        Args:
            report: 评估报告
            formats: 输出格式列表
        
        Returns:
            格式到文件路径的映射
        """
        if formats is None:
            formats = [OutputFormats.CONSOLE, OutputFormats.JSON]
        
        output_paths = {}
        
        for fmt in formats:
            if fmt == OutputFormats.CONSOLE:
                self.output_console(report)
            elif fmt == OutputFormats.JSON:
                path = self.output_json(report)
                output_paths[fmt] = path
            elif fmt == OutputFormats.CSV:
                path = self.output_csv(report)
                output_paths[fmt] = path
            elif fmt == OutputFormats.HTML:
                path = self.output_html(report)
                output_paths[fmt] = path
            elif fmt == OutputFormats.MD:
                path = self.output_markdown(report)
                output_paths[fmt] = path
        
        return output_paths
    
    def output_console(self, report: EvaluationReport) -> None:
        """控制台输出"""
        # 标题
        self.console.print()
        self.console.print(
            Panel.fit(
                "[bold cyan]📊 评估结果汇总[/bold cyan]",
                border_style="cyan",
            )
        )
        
        # 基本信息
        self.console.print(f"  Chat ID: [green]{report.chat_id}[/green]")
        self.console.print(f"  问题数量: [yellow]{report.question_count}[/yellow]")
        self.console.print(f"  成功/失败: [green]{report.success_count}[/green]/[red]{report.failed_count}[/red]")
        self.console.print(f"  耗时: [blue]{report.duration_seconds:.2f}s[/blue]")
        self.console.print()
        
        # 分数表格
        if report.avg_scores:
            table = Table(title="RAGAS 评估指标", show_header=True, header_style="bold magenta")
            table.add_column("指标", style="cyan")
            table.add_column("平均分", style="green", justify="right")
            
            table.add_row("Faithfulness (忠实度)", f"{report.avg_scores.faithfulness:.4f}")
            table.add_row("Answer Relevancy (回答相关性)", f"{report.avg_scores.answer_relevancy:.4f}")
            table.add_row("Context Precision (上下文精确度)", f"{report.avg_scores.context_precision:.4f}")
            table.add_row("Context Recall (上下文召回率)", f"{report.avg_scores.context_recall:.4f}")
            table.add_row("Answer Correctness (回答正确性)", f"{report.avg_scores.answer_correctness:.4f}")
            
            self.console.print(table)
        else:
            self.console.print("[red]无有效评估结果[/red]")
        
        self.console.print()
    
    def output_json(self, report: EvaluationReport) -> str:
        """JSON 文件输出"""
        ensure_dir(self.output_dir)
        filename = generate_report_filename("eval", "json")
        path = self.output_dir / filename
        
        write_json(report.model_dump(), path)
        
        self.console.print(f"  📄 JSON 报告: [blue]{path}[/blue]")
        return str(path)
    
    def output_csv(self, report: EvaluationReport) -> str:
        """CSV 文件输出"""
        ensure_dir(self.output_dir)
        filename = generate_report_filename("eval", "csv")
        path = self.output_dir / filename
        
        # 转换为 CSV 格式，包含原问题列
        rows = []
        for result in report.details:
            row = {
                "question_id": result.question_id,
                "original_question": result.original_question[:100] + "..." if len(result.original_question) > 100 else result.original_question,
                "question": result.question[:100] + "..." if len(result.question) > 100 else result.question,
                "answer": result.answer[:200] + "..." if len(result.answer) > 200 else result.answer,
                "ground_truth": result.ground_truth[:200] + "..." if len(result.ground_truth) > 200 else result.ground_truth,
                "faithfulness": result.faithfulness,
                "answer_relevancy": result.answer_relevancy,
                "context_precision": result.context_precision,
                "context_recall": result.context_recall,
                "answer_correctness": result.answer_correctness,
                "error": result.error or "",
            }
            rows.append(row)
        
        write_csv(rows, path)
        
        self.console.print(f"  📊 CSV 报告: [blue]{path}[/blue]")
        return str(path)
    
    def output_html(self, report: EvaluationReport) -> str:
        """HTML 文件输出"""
        ensure_dir(self.output_dir)
        filename = generate_report_filename("eval", "html")
        path = self.output_dir / filename
        
        html_content = self._generate_html(report)
        
        with open(path, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        self.console.print(f"  🌐 HTML 报告: [blue]{path}[/blue]")
        return str(path)
    
    def _generate_html(self, report: EvaluationReport) -> str:
        """生成 HTML 内容"""
        # 简单的 HTML 模板
        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RAGFlow 评估报告</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 40px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 40px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        h1 {{ color: #333; border-bottom: 3px solid #4CAF50; padding-bottom: 10px; }}
        .summary {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 30px 0; }}
        .metric {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px; text-align: center; }}
        .metric h3 {{ margin: 0 0 10px 0; font-size: 14px; opacity: 0.9; }}
        .metric .value {{ font-size: 32px; font-weight: bold; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 30px; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #f8f9fa; font-weight: 600; }}
        tr:hover {{ background: #f5f5f5; }}
        .success {{ color: #4CAF50; }}
        .error {{ color: #f44336; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 RAGFlow + RAGAS 评估报告</h1>
        
        <p><strong>Chat ID:</strong> {report.chat_id}</p>
        <p><strong>评估时间:</strong> {report.timestamp.strftime('%Y-%m-%d %H:%M:%S')}</p>
        <p><strong>问题数量:</strong> {report.question_count} (成功: {report.success_count}, 失败: {report.failed_count})</p>
        
        <h2>指标汇总</h2>
        <div class="summary">
            <div class="metric">
                <h3>Faithfulness</h3>
                <div class="value">{f"{report.avg_scores.faithfulness:.2f}" if report.avg_scores else "N/A"}</div>
            </div>
            <div class="metric">
                <h3>Answer Relevancy</h3>
                <div class="value">{f"{report.avg_scores.answer_relevancy:.2f}" if report.avg_scores else "N/A"}</div>
            </div>
            <div class="metric">
                <h3>Context Precision</h3>
                <div class="value">{f"{report.avg_scores.context_precision:.2f}" if report.avg_scores else "N/A"}</div>
            </div>
            <div class="metric">
                <h3>Context Recall</h3>
                <div class="value">{f"{report.avg_scores.context_recall:.2f}" if report.avg_scores else "N/A"}</div>
            </div>
            <div class="metric">
                <h3>Answer Correctness</h3>
                <div class="value">{f"{report.avg_scores.answer_correctness:.2f}" if report.avg_scores else "N/A"}</div>
            </div>
        </div>
        
        <h2>详细结果</h2>
        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>问题</th>
                    <th>忠实度</th>
                    <th>相关性</th>
                    <th>精确度</th>
                    <th>召回率</th>
                    <th>正确性</th>
                    <th>状态</th>
                </tr>
            </thead>
            <tbody>
"""
        
        for result in report.details:
            status = '<span class="success">✓</span>' if result.is_success else f'<span class="error">✗ {result.error}</span>'
            # 格式化指标值
            faith = f"{result.faithfulness:.2f}" if result.faithfulness is not None else "N/A"
            relevancy = f"{result.answer_relevancy:.2f}" if result.answer_relevancy is not None else "N/A"
            precision = f"{result.context_precision:.2f}" if result.context_precision is not None else "N/A"
            recall = f"{result.context_recall:.2f}" if result.context_recall is not None else "N/A"
            correctness = f"{result.answer_correctness:.2f}" if result.answer_correctness is not None else "N/A"
            html += f"""                <tr>
                    <td>{result.question_id}</td>
                    <td>{result.question[:50]}...</td>
                    <td>{faith}</td>
                    <td>{relevancy}</td>
                    <td>{precision}</td>
                    <td>{recall}</td>
                    <td>{correctness}</td>
                    <td>{status}</td>
                </tr>
"""
        
        html += """            </tbody>
        </table>
    </div>
</body>
</html>"""
        
        return html
    
    def output_markdown(self, report: EvaluationReport) -> str:
        """Markdown 文件输出"""
        ensure_dir(self.output_dir)
        filename = generate_report_filename("eval", "md")
        path = self.output_dir / filename
        
        md_content = self._generate_markdown(report)
        
        with open(path, "w", encoding="utf-8") as f:
            f.write(md_content)
        
        self.console.print(f"  📝 Markdown 报告: [blue]{path}[/blue]")
        return str(path)
    
    def _generate_markdown(self, report: EvaluationReport) -> str:
        """生成 Markdown 内容"""
        lines = [
            "# RAGFlow + RAGAS 评估报告",
            "",
            f"**评估时间**: {report.timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            f"**Chat ID**: `{report.chat_id}`",
            f"**问题总数**: {report.question_count}",
            f"**成功/失败**: {report.success_count}/{report.failed_count}",
            f"**总耗时**: {report.duration_seconds:.2f}s",
            "",
            "## 指标汇总",
            "",
            "| 指标 | 平均分 |",
            "|------|--------|",
        ]
        
        if report.avg_scores:
            lines.extend([
                f"| Faithfulness (忠实度) | {report.avg_scores.faithfulness:.4f} |",
                f"| Answer Relevancy (回答相关性) | {report.avg_scores.answer_relevancy:.4f} |",
                f"| Context Precision (上下文精确度) | {report.avg_scores.context_precision:.4f} |",
                f"| Context Recall (上下文召回率) | {report.avg_scores.context_recall:.4f} |",
                f"| Answer Correctness (回答正确性) | {report.avg_scores.answer_correctness:.4f} |",
            ])
        else:
            lines.append("| (无有效数据) | - |")
        
        lines.extend([
            "",
            "## 详细结果",
            "",
            "| ID | 原问题 | 生成问题 | 忠实度 | 相关性 | 正确性 | 状态 |",
            "|----|--------|----------|--------|--------|--------|------|",
        ])
        
        for r in report.details:
            status = "✅" if r.is_success else f"❌ {r.error[:20] if r.error else ''}..."
            orig_q = r.original_question[:30] + "..." if len(r.original_question) > 30 else r.original_question
            gen_q = r.question[:30] + "..." if len(r.question) > 30 else r.question
            
            faith = f"{r.faithfulness:.2f}" if r.faithfulness is not None else "N/A"
            relev = f"{r.answer_relevancy:.2f}" if r.answer_relevancy is not None else "N/A"
            correct = f"{r.answer_correctness:.2f}" if r.answer_correctness is not None else "N/A"
            
            lines.append(f"| {r.question_id} | {orig_q} | {gen_q} | {faith} | {relev} | {correct} | {status} |")
        
        return "\n".join(lines)
    
    def print_progress(self, current: int, total: int, message: str = "") -> None:
        """打印进度"""
        self.console.print(f"  [{current}/{total}] {message}")
