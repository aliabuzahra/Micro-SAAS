"""
Test cases for main application endpoints
Tests: root endpoint, health check
"""
import pytest
from httpx import AsyncClient


class TestMainEndpoints:
    """Test main application endpoints"""
    
    @pytest.mark.asyncio
    async def test_root_endpoint(self, async_client: AsyncClient):
        """
        ✅ Test root endpoint
        Arrange: None
        Act: GET /
        Assert: 200, message returned
        """
        response = await async_client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
    
    @pytest.mark.asyncio
    async def test_health_endpoint(self, async_client: AsyncClient):
        """
        ✅ Test health check endpoint
        Arrange: None
        Act: GET /health
        Assert: 200, status healthy
        """
        response = await async_client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

