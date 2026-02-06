"""
LLM 客户端工厂

根据配置创建对应的 LLM 客户端实例
"""
from src.core.config import LLMConfig
from src.core.constants import LLMProviders
from src.infra.llm.base import BaseLLMClient
from src.infra.llm.openai_client import OpenAIClient
from src.infra.llm.gemini_client import GeminiClient


class LLMClientFactory:
    """
    LLM 客户端工厂
    
    根据配置中的 provider 字段创建对应的 LLM 客户端
    """
    
    # Provider 到客户端类的映射
    _PROVIDERS: dict[str, type] = {
        LLMProviders.OPENAI: OpenAIClient,
        LLMProviders.GEMINI: GeminiClient,
    }
    
    @classmethod
    def create(cls, config: LLMConfig) -> BaseLLMClient:
        """
        根据配置创建 LLM 客户端
        
        Args:
            config: LLM 配置对象
        
        Returns:
            LLM 客户端实例
        
        Raises:
            ValueError: 不支持的 provider 时抛出
        """
        provider = config.provider.lower()
        
        if provider not in cls._PROVIDERS:
            supported = ", ".join(cls._PROVIDERS.keys())
            raise ValueError(
                f"不支持的 LLM provider: {provider}，支持的 provider: {supported}"
            )
        
        client_class = cls._PROVIDERS[provider]
        
        # 根据 provider 类型传递不同参数
        if provider == LLMProviders.OPENAI:
            return client_class(
                api_key=config.api_key,
                base_url=config.base_url,
                model=config.model,
            )
        elif provider == LLMProviders.GEMINI:
            return client_class(
                api_key=config.api_key,
                model=config.model,
            )
        
        # 默认情况（不应到达）
        return client_class(api_key=config.api_key, model=config.model)
    
    @classmethod
    def supported_providers(cls) -> list[str]:
        """获取支持的 provider 列表"""
        return list(cls._PROVIDERS.keys())
