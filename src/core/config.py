"""
配置管理模块

使用 Pydantic 进行配置验证和 YAML 加载
"""
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field, field_validator

from src.core.constants import Defaults, OutputFormats
from src.core.exceptions import ConfigError


class ChatParams(BaseModel):
    """RAGFlow Chat 参数配置"""
    # LLM 参数
    temperature: float | None = None
    top_p: float | None = None
    presence_penalty: float | None = None
    frequency_penalty: float | None = None
    # 检索参数
    similarity_threshold: float | None = None
    vector_similarity_weight: float | None = None
    top_k: int | None = None
    use_kg: bool | None = None
    toc_enhance: bool | None = None
    rerank_id: str | None = None
    keyword: bool | None = None
    
    def to_api_params(self) -> dict[str, Any]:
        """转换为 API 请求参数，过滤 None 值"""
        return {k: v for k, v in self.model_dump().items() if v is not None}


class RAGFlowConfig(BaseModel):
    """RAGFlow 配置"""
    base_url: str
    api_key: str
    chat_id: str = ""
    chat_params: ChatParams = Field(default_factory=ChatParams)
    
    @field_validator("base_url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        """验证并规范化 URL"""
        v = v.rstrip("/")
        if not v.startswith(("http://", "https://")):
            raise ValueError("base_url 必须以 http:// 或 https:// 开头")
        return v


class SourceConfig(BaseModel):
    """数据源配置"""
    excel_path: str
    question_variants: int = Field(default=1, ge=1, le=3)
    max_questions: int | None = None
    
    @field_validator("excel_path")
    @classmethod
    def validate_path(cls, v: str) -> str:
        """验证文件路径"""
        if not v:
            raise ValueError("excel_path 不能为空")
        return v


class LLMConfig(BaseModel):
    """LLM 配置"""
    provider: str = "openai"
    model: str = "gpt-4.1"
    embedding_model: str = "text-embedding-ada-002"  # Embedding 模型
    api_key: str | None = None
    base_url: str | None = None


class OutputConfig(BaseModel):
    """输出配置"""
    dir: str = Defaults.OUTPUT_DIR
    formats: list[str] = Field(default_factory=lambda: [OutputFormats.CONSOLE, OutputFormats.JSON])
    
    @field_validator("formats")
    @classmethod
    def validate_formats(cls, v: list[str]) -> list[str]:
        """验证输出格式"""
        valid_formats = set(OutputFormats.ALL)
        for fmt in v:
            if fmt not in valid_formats:
                raise ValueError(f"无效的输出格式: {fmt}，可选: {OutputFormats.ALL}")
        return v


class ExecutionConfig(BaseModel):
    """执行配置"""
    max_retries: int = Field(default=Defaults.MAX_RETRIES, ge=0, le=10)
    retry_delay: float = Field(default=Defaults.RETRY_DELAY, ge=0)
    timeout: int = Field(default=Defaults.TIMEOUT, ge=10, le=300)
    max_concurrency: int = Field(default=5, ge=1, le=20, description="并发评估数量")


class Config(BaseModel):
    """主配置类"""
    ragflow: RAGFlowConfig
    source: SourceConfig
    llm: LLMConfig = Field(default_factory=LLMConfig)
    output: OutputConfig = Field(default_factory=OutputConfig)
    execution: ExecutionConfig = Field(default_factory=ExecutionConfig)
    
    @classmethod
    def from_yaml(cls, path: str | Path) -> "Config":
        """从 YAML 文件加载配置"""
        path = Path(path)
        if not path.exists():
            raise ConfigError(f"配置文件不存在", str(path))
        
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise ConfigError("YAML 解析错误", str(e))
        
        if not data:
            raise ConfigError("配置文件为空", str(path))
        
        try:
            return cls.model_validate(data)
        except Exception as e:
            raise ConfigError("配置验证失败", str(e))
    
    def validate_for_evaluation(self) -> None:
        """验证评估所需的必填配置"""
        if not self.ragflow.chat_id:
            raise ConfigError("chat_id 未配置", "请在配置文件或命令行参数中指定 chat_id")
        
        excel_path = Path(self.source.excel_path)
        if not excel_path.exists():
            raise ConfigError("Excel 源文件不存在", str(excel_path))
