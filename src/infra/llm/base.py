"""
LLM 客户端协议定义

定义 LLM 客户端的标准接口
"""
from typing import Protocol


class BaseLLMClient(Protocol):
    """
    LLM 客户端协议
    
    所有 LLM 客户端实现都必须遵循此协议
    """
    
    async def complete(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        """
        调用 LLM 生成文本
        
        Args:
            prompt: 用户提示
            system_prompt: 系统提示
            temperature: 温度参数，控制输出随机性
            max_tokens: 最大输出 token 数
        
        Returns:
            生成的文本内容
        """
        ...
    
    async def close(self) -> None:
        """关闭客户端，释放资源"""
        ...
