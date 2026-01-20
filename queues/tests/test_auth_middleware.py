import pytest
from unittest.mock import Mock, AsyncMock, patch
from app.auth_middleware import AuthExtractionMiddleware
from app.config import settings
from jose import jwt


@pytest.mark.asyncio
async def test_auth_middleware_extracts_tenant_id():
    """Test that auth middleware extracts tenant_id from valid JWT"""
    middleware = AuthExtractionMiddleware(app=Mock())
    
    # Create a valid token
    tenant_id = 123
    token = jwt.encode(
        {"sub": str(tenant_id), "exp": 9999999999},
        settings.secret_key,
        algorithm=settings.algorithm
    )
    
    request = Mock()
    request.headers = {"Authorization": f"Bearer {token}"}
    
    response = Mock()
    call_next = AsyncMock(return_value=response)
    
    result = await middleware.dispatch(request, call_next)
    
    assert hasattr(request.state, "tenant_id")
    assert request.state.tenant_id == tenant_id
    assert result == response


@pytest.mark.asyncio
async def test_auth_middleware_no_token():
    """Test auth middleware with no token"""
    middleware = AuthExtractionMiddleware(app=Mock())
    
    request = Mock()
    request.headers = {}
    
    response = Mock()
    call_next = AsyncMock(return_value=response)
    
    result = await middleware.dispatch(request, call_next)
    
    assert hasattr(request.state, "tenant_id")
    assert request.state.tenant_id is None
    assert result == response


@pytest.mark.asyncio
async def test_auth_middleware_invalid_token():
    """Test auth middleware with invalid token"""
    middleware = AuthExtractionMiddleware(app=Mock())
    
    request = Mock()
    request.headers = {"Authorization": "Bearer invalid_token"}
    
    response = Mock()
    call_next = AsyncMock(return_value=response)
    
    result = await middleware.dispatch(request, call_next)
    
    # Should not raise exception, just set tenant_id to None
    assert hasattr(request.state, "tenant_id")
    assert request.state.tenant_id is None
    assert result == response


@pytest.mark.asyncio
async def test_auth_middleware_wrong_bearer_format():
    """Test auth middleware with wrong bearer format"""
    middleware = AuthExtractionMiddleware(app=Mock())
    
    request = Mock()
    request.headers = {"Authorization": "InvalidFormat token"}
    
    response = Mock()
    call_next = AsyncMock(return_value=response)
    
    result = await middleware.dispatch(request, call_next)
    
    assert hasattr(request.state, "tenant_id")
    assert request.state.tenant_id is None
    assert result == response


@pytest.mark.asyncio
async def test_auth_middleware_expired_token():
    """Test auth middleware with expired token"""
    middleware = AuthExtractionMiddleware(app=Mock())
    
    # Create expired token
    import time
    expired_token = jwt.encode(
        {"sub": "123", "exp": int(time.time()) - 1000},
        settings.secret_key,
        algorithm=settings.algorithm
    )
    
    request = Mock()
    request.headers = {"Authorization": f"Bearer {expired_token}"}
    
    response = Mock()
    call_next = AsyncMock(return_value=response)
    
    result = await middleware.dispatch(request, call_next)
    
    # Should handle expired token gracefully
    assert hasattr(request.state, "tenant_id")
    assert result == response
