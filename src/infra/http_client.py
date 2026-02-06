"""
HTTP 客户端模块

封装 httpx 异步 HTTP 请求
"""
from typing import Any

import httpx
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

from src.core.exceptions import RAGFlowAPIError


class HTTPClient:
    """HTTP 客户端"""
    
    def __init__(
        self,
        base_url: str,
        headers: dict[str, str] | None = None,
        timeout: int = 60,
        max_retries: int = 3,
    ):
        """
        初始化 HTTP 客户端
        
        Args:
            base_url: 基础 URL
            headers: 请求头
            timeout: 超时时间（秒）
            max_retries: 最大重试次数
        """
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers=headers or {},
            timeout=httpx.Timeout(timeout),
        )
    
    async def get(self, path: str, params: dict[str, Any] | None = None) -> dict:
        """GET 请求"""
        return await self._request("GET", path, params=params)
    
    async def post(
        self, 
        path: str, 
        json: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
    ) -> dict:
        """POST 请求"""
        return await self._request("POST", path, json=json, params=params)
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((httpx.TimeoutException, httpx.NetworkError)),
        reraise=True,
    )
    async def _request(
        self,
        method: str,
        path: str,
        json: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
    ) -> dict:
        """发送 HTTP 请求"""
        try:
            response = await self.client.request(
                method=method,
                url=path,
                json=json,
                params=params,
            )
            
            if response.status_code >= 400:
                raise RAGFlowAPIError(
                    f"API 请求失败: {method} {path}",
                    status_code=response.status_code,
                    response_body=response.text,
                )
            
            return response.json()
            
        except RAGFlowAPIError:
            raise
        except httpx.TimeoutException:
            raise RAGFlowAPIError(f"请求超时: {method} {path}")
        except httpx.NetworkError as e:
            raise RAGFlowAPIError(f"网络错误: {method} {path}", response_body=str(e))
        except Exception as e:
            raise RAGFlowAPIError(f"请求异常: {type(e).__name__}", response_body=str(e))
    
    async def close(self) -> None:
        """关闭客户端"""
        await self.client.aclose()
