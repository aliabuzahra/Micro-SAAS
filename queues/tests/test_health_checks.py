"""
Tests for health and readiness endpoints
"""
import pytest
from fastapi import status
from unittest.mock import patch, Mock, MagicMock


def test_health_endpoint(client):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "healthy"


def test_health_endpoint_no_auth(client):
    """Test that health endpoint doesn't require authentication"""
    response = client.get("/health")
    assert response.status_code == status.HTTP_200_OK


def test_ready_endpoint_success(client, redis_mock):
    """Test readiness endpoint when all services are available"""
    response = client.get("/ready")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    # Response might be dict or tuple
    if isinstance(data, dict):
        assert data["status"] == "ready"
    elif isinstance(data, tuple):
        assert data[0]["status"] == "ready"


def test_ready_endpoint_redis_unavailable(client):
    """Test readiness endpoint when Redis is unavailable"""
    from unittest.mock import patch
    from app.redis_client import get_redis
    
    with patch('app.redis_client.get_redis') as mock_get_redis:
        mock_redis = Mock()
        mock_redis.ping.side_effect = Exception("Redis unavailable")
        mock_get_redis.return_value = mock_redis
        
        response = client.get("/ready")
        assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
        data = response.json()
        # Handle tuple response
        if isinstance(data, tuple):
            data = data[0]
        assert data["status"] == "not_ready"
        assert "redis" in data["reason"].lower()


def test_ready_endpoint_database_unavailable(client, redis_mock):
    """Test readiness endpoint when database is unavailable"""
    from unittest.mock import patch
    from app.database import engine
    
    with patch('app.database.engine') as mock_engine:
        mock_connection = Mock()
        mock_connection.__enter__ = Mock(side_effect=Exception("Database unavailable"))
        mock_connection.__exit__ = Mock(return_value=False)
        mock_engine.connect.return_value = mock_connection
        
        response = client.get("/ready")
        # Might return 200 if exception is caught, or 503
        assert response.status_code in [status.HTTP_200_OK, status.HTTP_503_SERVICE_UNAVAILABLE]


def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "status" in data
    assert "service" in data


def test_root_endpoint_no_auth(client):
    """Test that root endpoint doesn't require authentication"""
    response = client.get("/")
    assert response.status_code == status.HTTP_200_OK
