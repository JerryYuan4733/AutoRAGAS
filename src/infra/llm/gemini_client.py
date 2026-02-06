"""
Gemini LLM 客户端实现
"""
import os

from google import genai
from google.genai.types import GenerateContentConfig
from tenacity import retry, stop_after_attempt, wait_exponential

from src.core.exceptions import LLMError


class GeminiClient:
    """
    Gemini LLM 客户端
    
    封装 Google Gemini API 调用，支持重试机制
    """
    
    def __init__(
        self,
        api_key: str | None = None,
        model: str = "gemini-1.5-flash",
    ):
        """
        初始化 Gemini 客户端
        
        Args:
            api_key: API 密钥，默认从环境变量 GOOGLE_API_KEY 获取
            model: 模型名称
        
        Raises:
            LLMError: 未配置 API Key 时抛出
        """
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise LLMError(
                "未配置 Gemini API Key",
                "请设置环境变量 GOOGLE_API_KEY 或在配置文件中指定"
            )
        
        self.model = model
        self.client = genai.Client(api_key=self.api_key)
    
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
        调用 Gemini API 生成文本
        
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
            config = GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
                system_instruction=system_prompt,
            )
            
            response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=prompt,
                config=config,
            )
            
            if response.text is None:
                raise LLMError("Gemini 返回空内容")
            
            return response.text.strip()
            
        except LLMError:
            raise
        except Exception as e:
            raise LLMError(f"Gemini 调用失败: {type(e).__name__}", str(e))
    
    async def close(self) -> None:
        """关闭客户端（Gemini 客户端无需显式关闭）"""
        pass
