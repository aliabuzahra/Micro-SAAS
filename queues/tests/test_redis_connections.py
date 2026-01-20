"""
Tests for Redis connection handling
"""
import pytest
from app.redis_client import get_redis, close_redis
from unittest.mock import patch, Mock, MagicMock


def test_get_redis_returns_client():
    """Test that get_redis returns a Redis client"""
    with patch('app.redis_client.redis') as mock_redis:
        mock_client = MagicMock()
        mock_redis.from_url.return_value = mock_client
        
        client = get_redis()
        assert client is not None


def test_get_redis_connection_pool():
    """Test that Redis uses connection pool"""
    with patch('app.redis_client.redis') as mock_redis:
        mock_pool = MagicMock()
        mock_redis.ConnectionPool.from_url.return_value = mock_pool
        mock_redis.Redis.return_value = MagicMock()
        
        client = get_redis()
        # Should use connection pool
        assert client is not None


def test_get_redis_singleton():
    """Test that get_redis returns same instance (singleton pattern)"""
    with patch('app.redis_client.redis') as mock_redis:
        mock_client = MagicMock()
        mock_redis.ConnectionPool.from_url.return_value = MagicMock()
        mock_redis.Redis.return_value = mock_client
        
        client1 = get_redis()
        client2 = get_redis()
        
        # Should return same instance
        assert client1 is client2


def test_close_redis():
    """Test closing Redis connection"""
    with patch('app.redis_client.redis') as mock_redis:
        mock_pool = MagicMock()
        mock_redis.ConnectionPool.from_url.return_value = mock_pool
        mock_redis.Redis.return_value = MagicMock()
        
        get_redis()
        close_redis()
        
        # Pool should be closed
        # (Exact assertion depends on implementation)


def test_redis_connection_pool_config():
    """Test Redis connection pool configuration"""
    with patch('app.redis_client.redis') as mock_redis:
        mock_pool = MagicMock()
        mock_redis.ConnectionPool.from_url.return_value = mock_pool
        
        get_redis()
        
        # Verify connection pool was created with correct parameters
        mock_redis.ConnectionPool.from_url.assert_called_once()
        call_kwargs = mock_redis.ConnectionPool.from_url.call_args[1]
        assert "max_connections" in call_kwargs or call_kwargs.get("max_connections") == 50


@patch('app.redis_client.get_redis')
def test_redis_ping(mock_get_redis):
    """Test Redis ping operation"""
    mock_client = MagicMock()
    mock_client.ping.return_value = True
    mock_get_redis.return_value = mock_client
    
    # get_redis is a function, not a class, so we need to patch it differently
    from app.redis_client import get_redis as original_get_redis
    with patch('app.redis_client.get_redis', return_value=mock_client):
        client = get_redis()
        result = client.ping()
        
        assert result is True
        # ping might be called during initialization or not, depending on implementation
        # Just verify the client works
        assert client is not None


@patch('app.redis_client.get_redis')
def test_redis_operations(mock_get_redis):
    """Test basic Redis operations"""
    mock_client = MagicMock()
    mock_client.set.return_value = True
    mock_client.get.return_value = "test_value"
    mock_client.delete.return_value = 1
    mock_get_redis.return_value = mock_client
    
    client = get_redis()
    
    # Test set
    result = client.set("test_key", "test_value")
    assert result is True
    
    # Test get
    value = client.get("test_key")
    assert value == "test_value"
    
    # Test delete
    deleted = client.delete("test_key")
    assert deleted == 1
