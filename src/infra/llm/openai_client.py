"""
OpenAI LLM 客户端实现
"""
import os
from typing import Any

from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from src.core.exceptions import LLMError


class OpenAIClient:
    """
    OpenAI LLM 客户端
    
    封装 OpenAI API 调用，支持重试机制
    """
    
    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str = "gpt-4.1",
    ):
        """
        初始化 OpenAI 客户端
        
        Args:
            api_key: API 密钥，默认从环境变量 OPENAI_API_KEY 获取
            base_url: API 基础 URL，用于代理
            model: 模型名称
        
        Raises:
            LLMError: 未配置 API Key 时抛出
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise LLMError(
                "未配置 OpenAI API Key",
                "请设置环境变量 OPENAI_API_KEY 或在配置文件中指定"
            )
        
        self.model = model
        self.base_url = base_url
        self.client = AsyncOpenAI(
            api_key=self.api_key,
            base_url=base_url,
        )
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        reraise=True,
    )
    async def complete(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        """
        调用 OpenAI API 生成文本
        
        Args:
            prompt: 用户提示
            system_prompt: 系统提示
            temperature: 温度参数
            max_tokens: 最大 token 数
        
        Returns:
            生成的文本
        
        Raises:
            LLMError: 调用失败时抛出
        """
        try:
            messages: list[dict[str, Any]] = []
            
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            messages.append({"role": "user", "content": prompt})
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            
            content = response.choices[0].message.content
            if content is None:
                raise LLMError("LLM 返回空内容")
            
            return content.strip()
            
        except LLMError:
            raise
        except Exception as e:
            raise LLMError(f"OpenAI 调用失败: {type(e).__name__}", str(e))
    
    async def close(self) -> None:
        """关闭客户端"""
        await self.client.close()
