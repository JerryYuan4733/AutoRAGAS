"""
Excel 解析器单元测试
"""
import pytest
from pathlib import Path

from src.infra.excel_parser import ExcelParser
from src.core.exceptions import ExcelParseError


class TestExcelParser:
    """Excel 解析器测试类"""
    
    def test_parser_file_not_found(self):
        """测试文件不存在"""
        with pytest.raises(ExcelParseError) as exc_info:
            ExcelParser("nonexistent.xlsx")
        
        assert "不存在" in str(exc_info.value)
    
    def test_parser_parse_valid_file(self):
        """测试解析有效文件"""
        excel_path = "resource/kb01/faqs记录.xlsx"
        
        if not Path(excel_path).exists():
            pytest.skip("Excel 文件不存在")
        
        parser = ExcelParser(excel_path)
        faqs = parser.parse()
        
        # 检查返回类型
        assert isinstance(faqs, list)
    
    def test_parser_faq_item_fields(self):
        """测试 FAQ 条目字段"""
        excel_path = "resource/kb01/faqs记录.xlsx"
        
        if not Path(excel_path).exists():
            pytest.skip("Excel 文件不存在")
        
        parser = ExcelParser(excel_path)
        faqs = parser.parse()
        
        if len(faqs) > 0:
            faq = faqs[0]
            assert hasattr(faq, 'id')
            assert hasattr(faq, 'question')
            assert hasattr(faq, 'answer')


class TestExcelParserEdgeCases:
    """Excel 解析器边界情况测试"""
    
    def test_parser_get_cell_value(self):
        """测试单元格值获取"""
        # 此测试需要 mock 数据
        pass
