"""
RAGFlow 客户端模块

调用 RAGFlow Chat API 进行对话
"""
from typing import Any

from src.core.constants import RAGFlowEndpoints
from src.core.exceptions import RAGFlowAPIError
from src.infra.http_client import HTTPClient
from src.schemas.evaluation import Chunk, RAGResponse


class RAGFlowClient:
    """RAGFlow 客户端"""
    
    def __init__(
        self,
        base_url: str,
        api_key: str,
        chat_id: str,
        timeout: int = 60,
    ):
        """
        初始化 RAGFlow 客户端
        
        Args:
            base_url: RAGFlow 服务地址
            api_key: API 密钥
            chat_id: Chat ID
            timeout: 超时时间（秒）
        """
        self.base_url = base_url
        self.api_key = api_key
        self.chat_id = chat_id
        
        self.http_client = HTTPClient(
            base_url=base_url,
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=timeout,
        )
        
        self._session_id: str | None = None
    
    async def chat(
        self,
        question: str,
        params: dict[str, Any] | None = None,
        use_session: bool = True,
        skip_greeting: bool = False,
    ) -> RAGResponse:
        """
        发送问题并获取回答
        
        Args:
            question: 问题内容
            params: 额外的 Chat 参数
            use_session: 是否使用会话
            skip_greeting: 是否跳过欢迎语（新会话时先发一次获取欢迎语再发真正问题）
        
        Returns:
            RAGResponse 对象
        
        Raises:
            RAGFlowAPIError: API 调用失败
        """
        path = RAGFlowEndpoints.CHAT_COMPLETIONS.format(chat_id=self.chat_id)
        
        # 如果需要跳过欢迎语且没有会话ID，先发送一次获取欢迎语
        if skip_greeting and not self._session_id:
            await self._warmup_session(path, params)
        
        body: dict[str, Any] = {
            "question": question,
            "stream": False,
        }
        
        # 添加会话 ID
        if use_session and self._session_id:
            body["session_id"] = self._session_id
        
        # 合并额外参数
        if params:
            body.update(params)
        
        response = await self.http_client.post(path, json=body)
        
        return self._parse_response(question, response)
    
    async def _warmup_session(
        self, 
        path: str, 
        params: dict[str, Any] | None = None
    ) -> None:
        """
        预热会话，获取欢迎语并建立会话
        
        RAGFlow Chat 新会话会先返回默认欢迎语，
        真正的知识库回答需要在第二次请求才能获取
        """
        body: dict[str, Any] = {
            "question": "你好",  # 发送简单问候触发欢迎语
            "stream": False,
        }
        
        if params:
            body.update(params)
        
        response = await self.http_client.post(path, json=body)
        
        # 只保存会话 ID，忽略欢迎语内容
        data = response.get("data", {})
        session_id = data.get("session_id")
        if session_id:
            self._session_id = session_id
    
    def _parse_response(self, question: str, response: dict) -> RAGResponse:
        """解析 API 响应"""
        # 检查响应状态
        code = response.get("code", 0)
        if code != 0:
            message = response.get("message", "未知错误")
            raise RAGFlowAPIError(f"RAGFlow API 错误: {message}")
        
        data = response.get("data", {})
        
        # 解析回答
        answer = data.get("answer", "")
        
        # 解析检索的 chunks
        chunks = []
        reference = data.get("reference", {})
        chunk_list = reference.get("chunks", [])
        
        for chunk_data in chunk_list:
            chunk = Chunk(
                id=str(chunk_data.get("id", "")),
                content=chunk_data.get("content", ""),
                similarity=float(chunk_data.get("similarity", 0)),
                document_name=chunk_data.get("document_name", ""),
                document_id=str(chunk_data.get("document_id", "")),
            )
            chunks.append(chunk)
        
        # 保存会话 ID
        session_id = data.get("session_id")
        if session_id:
            self._session_id = session_id
        
        return RAGResponse(
            question=question,
            answer=answer,
            chunks=chunks,
            session_id=self._session_id,
        )
    
    async def list_datasets(self) -> list[dict]:
        """获取知识库列表"""
        response = await self.http_client.get(RAGFlowEndpoints.DATASETS)
        return response.get("data", [])
    
    async def list_chats(self) -> list[dict]:
        """获取 Chat 列表"""
        response = await self.http_client.get(RAGFlowEndpoints.CHATS)
        return response.get("data", [])
    
    def reset_session(self) -> None:
        """重置会话"""
        self._session_id = None
    
    async def close(self) -> None:
        """关闭客户端"""
        await self.http_client.close()
