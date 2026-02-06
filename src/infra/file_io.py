"""
文件 I/O 工具模块
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from src.core.exceptions import ReportError


def ensure_dir(path: str | Path) -> Path:
    """确保目录存在"""
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_json(data: dict[str, Any], path: str | Path) -> None:
    """
    写入 JSON 文件
    
    Args:
        data: 数据字典
        path: 文件路径
    """
    try:
        path = Path(path)
        ensure_dir(path.parent)
        
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    except Exception as e:
        raise ReportError(f"写入 JSON 文件失败: {path}", str(e))


def write_csv(data: list[dict[str, Any]], path: str | Path) -> None:
    """
    写入 CSV 文件
    
    Args:
        data: 数据列表
        path: 文件路径
    """
    import csv
    
    if not data:
        raise ReportError("CSV 数据为空")
    
    try:
        path = Path(path)
        ensure_dir(path.parent)
        
        # 获取所有列名
        fieldnames = list(data[0].keys())
        
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
    except ReportError:
        raise
    except Exception as e:
        raise ReportError(f"写入 CSV 文件失败: {path}", str(e))


def generate_report_filename(prefix: str = "eval", ext: str = "json") -> str:
    """
    生成报告文件名
    
    Args:
        prefix: 文件名前缀
        ext: 文件扩展名
    
    Returns:
        文件名
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{timestamp}.{ext}"
