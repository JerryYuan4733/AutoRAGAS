"""
RAGFlow 客户端单元测试
"""
import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from src.domain.ragflow_client import RAGFlowClient
from src.schemas.evaluation import RAGResponse, Chunk
from src.core.exceptions import RAGFlowAPIError


class TestRAGFlowClient:
    """RAGFlow 客户端测试类"""
    
    @pytest.fixture
    def client(self):
        """创建测试客户端"""
        return RAGFlowClient(
            base_url="http://test.example.com",
            api_key="test-api-key",
            chat_id="test-chat-id",
        )
    
    @pytest.mark.asyncio
    async def test_client_initialization(self, client):
        """测试客户端初始化"""
        assert client.base_url == "http://test.example.com"
        assert client.api_key == "test-api-key"
        assert client.chat_id == "test-chat-id"
        await client.close()
    
    @pytest.mark.asyncio
    async def test_parse_response_success(self, client):
        """测试响应解析 - 成功"""
        mock_response = {
            "code": 0,
            "data": {
                "answer": "这是测试回答",
                "reference": {
                    "chunks": [
                        {
                            "id": "chunk_1",
                            "content": "测试内容1",
                            "similarity": 0.85,
                            "document_name": "doc1.pdf",
                        },
                        {
                            "id": "chunk_2",
                            "content": "测试内容2",
                            "similarity": 0.75,
                            "document_name": "doc2.pdf",
                        }
                    ]
                },
                "session_id": "session_123",
            }
        }
        
        result = client._parse_response("测试问题", mock_response)
        
        assert isinstance(result, RAGResponse)
        assert result.answer == "这是测试回答"
        assert len(result.chunks) == 2
        assert result.chunks[0].similarity == 0.85
        await client.close()
    
    @pytest.mark.asyncio
    async def test_parse_response_error(self, client):
        """测试响应解析 - API 错误"""
        mock_response = {
            "code": 500,
            "message": "Internal Server Error",
        }
        
        with pytest.raises(RAGFlowAPIError):
            client._parse_response("测试问题", mock_response)
        
        await client.close()
    
    @pytest.mark.asyncio
    async def test_reset_session(self, client):
        """测试重置会话"""
        client._session_id = "old_session"
        client.reset_session()
        assert client._session_id is None
        await client.close()
    
    @pytest.mark.asyncio
    async def test_contexts_property(self, client):
        """测试 contexts 属性"""
        response = RAGResponse(
            question="测试问题",
            answer="测试回答",
            chunks=[
                Chunk(id="1", content="内容1", similarity=0.9, document_name="doc1"),
                Chunk(id="2", content="内容2", similarity=0.8, document_name="doc2"),
            ]
        )
        
        contexts = response.contexts
        assert contexts == ["内容1", "内容2"]
        await client.close()


class TestRAGFlowClientIntegration:
    """RAGFlow 客户端集成测试（需要真实 API）"""
    
    @pytest.mark.asyncio
    @pytest.mark.skip(reason="需要真实 RAGFlow 服务")
    async def test_real_chat(self):
        """测试真实 Chat 调用"""
        client = RAGFlowClient(
            base_url="http://172.30.2.29:80",
            api_key="ragflow-xxx",
            chat_id="e50f05bffc3511f098770242ac150004",
        )
        
        try:
            response = await client.chat("公司的试用期是多长时间？")
            assert response.answer
            assert len(response.chunks) > 0
        finally:
            await client.close()
