"""
配置模块单元测试
"""
import pytest
from pathlib import Path

from src.core.config import Config, RAGFlowConfig, SourceConfig
from src.core.exceptions import ConfigError


class TestConfig:
    """配置模块测试类"""
    
    def test_config_from_yaml(self):
        """测试从 YAML 加载配置"""
        config = Config.from_yaml("config.yaml")
        
        assert config.ragflow.base_url is not None
        assert config.ragflow.api_key is not None
        assert config.source.excel_path is not None
    
    def test_config_defaults(self):
        """测试默认值"""
        config = Config.from_yaml("config.yaml")
        
        # 检查默认值
        assert config.execution.max_retries == 3
        assert config.execution.timeout == 60
        assert config.source.question_variants >= 1
    
    def test_config_file_not_found(self):
        """测试配置文件不存在"""
        with pytest.raises(ConfigError) as exc_info:
            Config.from_yaml("nonexistent.yaml")
        
        assert "不存在" in str(exc_info.value)
    
    def test_ragflow_config_url_validation(self):
        """测试 URL 验证"""
        # 有效 URL
        config = RAGFlowConfig(
            base_url="http://example.com",
            api_key="test-key",
        )
        assert config.base_url == "http://example.com"
        
        # URL 末尾斜杠被移除
        config = RAGFlowConfig(
            base_url="http://example.com/",
            api_key="test-key",
        )
        assert config.base_url == "http://example.com"
    
    def test_source_config_validation(self):
        """测试数据源配置验证"""
        # 有效配置
        config = SourceConfig(
            excel_path="resource/kb01/faqs记录.xlsx",
            question_variants=2,
        )
        assert config.question_variants == 2
        
        # 变体数量范围验证
        with pytest.raises(Exception):
            SourceConfig(
                excel_path="test.xlsx",
                question_variants=5,  # 超出范围
            )


class TestConfigValidation:
    """配置验证测试类"""
    
    def test_validate_for_evaluation_missing_chat_id(self):
        """测试评估验证 - 缺少 chat_id"""
        config = Config.from_yaml("config.yaml")
        config.ragflow.chat_id = ""
        
        with pytest.raises(ConfigError) as exc_info:
            config.validate_for_evaluation()
        
        assert "chat_id" in str(exc_info.value)
