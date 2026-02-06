"""
CLI 主命令模块
"""
import asyncio
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console

from src.core.config import Config
from src.core.constants import VERSION, APP_NAME, Defaults, OutputFormats
from src.core.exceptions import AutoRagasError

app = typer.Typer(
    name=APP_NAME,
    help="RAGFlow + RAGAS 自动化评估工具",
    add_completion=False,
)

console = Console()


def version_callback(value: bool) -> None:
    """显示版本信息"""
    if value:
        console.print(f"{APP_NAME} v{VERSION}")
        raise typer.Exit()


@app.command()
def evaluate(
    config: str = typer.Option(
        Defaults.CONFIG_FILE,
        "--config", "-c",
        help="配置文件路径",
    ),
    chat_id: Optional[str] = typer.Option(
        None,
        "--chat-id",
        help="RAGFlow Chat ID (覆盖配置文件)",
    ),
    file: Optional[str] = typer.Option(
        None,
        "--file",
        help="测试数据文件路径 (覆盖配置文件)",
    ),
    limit: Optional[int] = typer.Option(
        None,
        "--limit",
        help="限制测试问题数量 (调试用)",
    ),
    output_dir: Optional[str] = typer.Option(
        None,
        "--output-dir", "-o",
        help="报告输出目录",
    ),
    format: Optional[str] = typer.Option(
        None,
        "--format", "-f",
        help=f"输出格式，逗号分隔: all/{','.join(OutputFormats.ALL)}",
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose", "-v",
        help="详细输出模式",
    ),
    version: bool = typer.Option(
        False,
        "--version", "-V",
        callback=version_callback,
        is_eager=True,
        help="显示版本信息",
    ),
) -> None:
    """
    执行 RAGFlow + RAGAS 自动化评估
    
    示例:
        python -m src evaluate --chat-id abc-123
        python -m src evaluate -c my_config.yaml --chat-id abc-123 -o ./my_reports --file test.csv
    """
    try:
        # 加载配置
        cfg = Config.from_yaml(config)
        
        # 覆盖命令行参数
        if chat_id:
            cfg.ragflow.chat_id = chat_id
        if file:
            cfg.source.excel_path = file
        if limit:
            cfg.source.max_questions = limit
        if output_dir:
            cfg.output.dir = output_dir
        if format:
            if format == "all":
                cfg.output.formats = OutputFormats.ALL.copy()
            else:
                # 支持逗号分隔的多种格式，例如: html,md,csv
                cfg.output.formats = [f.strip() for f in format.split(",")]
        
        # 验证配置
        cfg.validate_for_evaluation()
        
        # 执行评估
        from src.services.evaluator import Evaluator
        
        evaluator = Evaluator(cfg)
        report = asyncio.run(evaluator.run())
        
        # 返回状态码
        if report.failed_count > 0:
            raise typer.Exit(code=1)
        
    except AutoRagasError as e:
        console.print(f"[red]❌ 错误: {e}[/red]")
        if verbose and e.details:
            console.print(f"[dim]{e.details}[/dim]")
        raise typer.Exit(code=1)
    except Exception as e:
        console.print(f"[red]❌ 未知错误: {type(e).__name__}: {e}[/red]")
        if verbose:
            import traceback
            console.print(f"[dim]{traceback.format_exc()}[/dim]")
        raise typer.Exit(code=1)


@app.command()
def list_chats(
    config: str = typer.Option(
        Defaults.CONFIG_FILE,
        "--config", "-c",
        help="配置文件路径",
    ),
) -> None:
    """
    列出 RAGFlow 中的 Chat 列表
    """
    try:
        cfg = Config.from_yaml(config)
        
        from src.domain.ragflow_client import RAGFlowClient
        
        async def _list():
            client = RAGFlowClient(
                base_url=cfg.ragflow.base_url,
                api_key=cfg.ragflow.api_key,
                chat_id="",
            )
            try:
                chats = await client.list_chats()
                
                if not chats:
                    console.print("[yellow]未找到 Chat[/yellow]")
                    return
                
                console.print("\n[bold cyan]📋 Chat 列表:[/bold cyan]")
                for chat in chats:
                    console.print(f"  • {chat.get('id', 'N/A')} - {chat.get('name', 'N/A')}")
            finally:
                await client.close()
        
        asyncio.run(_list())
        
    except AutoRagasError as e:
        console.print(f"[red]❌ 错误: {e}[/red]")
        raise typer.Exit(code=1)


@app.command()
def list_datasets(
    config: str = typer.Option(
        Defaults.CONFIG_FILE,
        "--config", "-c",
        help="配置文件路径",
    ),
) -> None:
    """
    列出 RAGFlow 中的知识库列表
    """
    try:
        cfg = Config.from_yaml(config)
        
        from src.domain.ragflow_client import RAGFlowClient
        
        async def _list():
            client = RAGFlowClient(
                base_url=cfg.ragflow.base_url,
                api_key=cfg.ragflow.api_key,
                chat_id="",
            )
            try:
                datasets = await client.list_datasets()
                
                if not datasets:
                    console.print("[yellow]未找到知识库[/yellow]")
                    return
                
                console.print("\n[bold cyan]📚 知识库列表:[/bold cyan]")
                for ds in datasets:
                    console.print(f"  • {ds.get('id', 'N/A')} - {ds.get('name', 'N/A')}")
            finally:
                await client.close()
        
        asyncio.run(_list())
        
    except AutoRagasError as e:
        console.print(f"[red]❌ 错误: {e}[/red]")
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
