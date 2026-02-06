"""
Excel/CSV 解析器模块

解析知识库源文档（Excel 或 CSV），提取 FAQ 条目
"""
import csv
from pathlib import Path

from openpyxl import load_workbook

from src.core.exceptions import ExcelParseError
from src.schemas.question import FAQItem


class ExcelParser:
    """Excel/CSV 解析器"""
    
    def __init__(self, file_path: str | Path):
        """
        初始化解析器
        
        Args:
            file_path: Excel 或 CSV 文件路径
        """
        self.file_path = Path(file_path)
        if not self.file_path.exists():
            raise ExcelParseError("文件不存在", str(self.file_path))
    
    def parse(self) -> list[FAQItem]:
        """
        解析文件，提取 FAQ 条目
        
        Returns:
            FAQItem 列表
        
        Raises:
            ExcelParseError: 解析失败时抛出
        """
        suffix = self.file_path.suffix.lower()
        
        if suffix == ".csv":
            return self._parse_csv()
        elif suffix in [".xlsx", ".xls"]:
            return self._parse_excel()
        else:
            raise ExcelParseError(f"不支持的文件格式: {suffix}", "支持 .xlsx, .xls, .csv")
    
    def _parse_csv(self) -> list[FAQItem]:
        """解析 CSV 文件"""
        try:
            faqs = []
            with open(self.file_path, "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                
                for row_idx, row in enumerate(reader, start=1):
                    # 尝试不同的列名
                    question = None
                    answer = None
                    
                    for key in ["问题", "question", "q", "标题", "Question"]:
                        if key in row and row[key]:
                            question = str(row[key]).strip()
                            break
                    
                    for key in ["答案", "answer", "a", "回答", "内容", "Answer", "ground_truth"]:
                        if key in row and row[key]:
                            answer = str(row[key]).strip()
                            break
                    
                    if question and answer:
                        faqs.append(FAQItem(
                            id=f"faq_{row_idx:03d}",
                            question=question,
                            answer=answer,
                        ))
            
            if not faqs:
                raise ExcelParseError("CSV 文件无有效数据", 
                    f"需要 '问题' 和 '答案' 列，文件: {self.file_path}")
            
            return faqs
            
        except ExcelParseError:
            raise
        except Exception as e:
            raise ExcelParseError(f"CSV 解析失败: {type(e).__name__}", str(e))
    
    def _parse_excel(self) -> list[FAQItem]:
        """解析 Excel 文件"""
        try:
            wb = load_workbook(self.file_path, read_only=True, data_only=True)
            ws = wb.active
            
            if ws is None:
                raise ExcelParseError("Excel 文件无有效工作表")
            
            # 获取表头
            headers = self._get_headers(ws)
            print(f"[DEBUG] Excel headers: {headers}")
            print(f"[DEBUG] Max rows: {ws.max_row}")
            
            # 解析数据行
            faqs = []
            for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=1):
                faq = self._parse_row(row, headers, row_idx)
                if faq:
                    faqs.append(faq)
                    print(f"[DEBUG] Found FAQ {row_idx}: {faq.question[:30]}...")
            
            wb.close()
            
            if not faqs:
                raise ExcelParseError("Excel 文件无有效数据", 
                    f"需要 '问题' 和 '答案' 列，当前列: {list(headers.keys())}，文件: {self.file_path}")
            
            return faqs
            
        except ExcelParseError:
            raise
        except Exception as e:
            raise ExcelParseError(f"Excel 解析失败: {type(e).__name__}", str(e))
    
    def _get_headers(self, ws) -> dict[str, int]:
        """获取表头列索引映射"""
        headers = {}
        first_row = next(ws.iter_rows(min_row=1, max_row=1, values_only=True))
        
        for idx, cell in enumerate(first_row):
            if cell:
                # 统一转为小写，方便匹配
                header_name = str(cell).strip().lower()
                headers[header_name] = idx
        
        return headers
    
    def _parse_row(
        self, 
        row: tuple, 
        headers: dict[str, int], 
        row_idx: int
    ) -> FAQItem | None:
        """解析单行数据"""
        # 尝试不同的列名匹配
        question_cols = ["问题", "question", "q", "标题", "title"]
        answer_cols = ["答案", "answer", "a", "回答", "内容", "content", "ground_truth"]
        category_cols = ["分类", "category", "类别", "type"]
        
        question = self._get_cell_value(row, headers, question_cols)
        answer = self._get_cell_value(row, headers, answer_cols)
        category = self._get_cell_value(row, headers, category_cols)
        
        # 问题和答案都必须存在
        if not question or not answer:
            return None
        
        return FAQItem(
            id=f"faq_{row_idx:03d}",
            question=question,
            answer=answer,
            category=category,
        )
    
    def _get_cell_value(
        self, 
        row: tuple, 
        headers: dict[str, int], 
        possible_names: list[str]
    ) -> str | None:
        """尝试从多个可能的列名获取值"""
        for name in possible_names:
            if name in headers:
                idx = headers[name]
                if idx < len(row) and row[idx]:
                    return str(row[idx]).strip()
        return None
