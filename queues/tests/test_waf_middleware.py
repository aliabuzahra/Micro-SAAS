import pytest
from fastapi import Request
from unittest.mock import Mock, AsyncMock
from app.waf_middleware import WAFMiddleware


@pytest.mark.asyncio
async def test_waf_middleware_adds_security_headers():
    """Test that WAF middleware adds security headers"""
    middleware = WAFMiddleware(app=Mock())
    request = Mock(spec=Request)
    request.headers = {}
    request.client = Mock()
    request.client.host = "192.0.2.1"
    
    response = Mock()
    response.headers = {}
    call_next = AsyncMock(return_value=response)
    
    result = await middleware.dispatch(request, call_next)
    
    assert "X-Content-Type-Options" in result.headers
    assert result.headers["X-Content-Type-Options"] == "nosniff"
    assert "X-Frame-Options" in result.headers
    assert result.headers["X-Frame-Options"] == "DENY"
    assert "X-XSS-Protection" in result.headers
    assert "Strict-Transport-Security" in result.headers
    assert "Referrer-Policy" in result.headers
    assert "X-Served-By" in result.headers
    assert result.headers["X-Served-By"] == "queue-saas"


@pytest.mark.asyncio
async def test_waf_middleware_client_ip_cloudflare():
    """Test client IP extraction with Cloudflare header"""
    middleware = WAFMiddleware(app=Mock())
    request = Mock(spec=Request)
    request.headers = {"CF-Connecting-IP": "203.0.113.1"}
    request.client = None
    
    response = Mock()
    response.headers = {}
    call_next = AsyncMock(return_value=response)
    
    await middleware.dispatch(request, call_next)
    
    assert "X-Client-IP" in response.headers
    assert response.headers["X-Client-IP"] == "203.0.113.1"


@pytest.mark.asyncio
async def test_waf_middleware_client_ip_forwarded_for():
    """Test client IP extraction with X-Forwarded-For"""
    middleware = WAFMiddleware(app=Mock())
    request = Mock(spec=Request)
    request.headers = {"X-Forwarded-For": "203.0.113.1, 198.51.100.1"}
    request.client = None
    
    response = Mock()
    response.headers = {}
    call_next = AsyncMock(return_value=response)
    
    await middleware.dispatch(request, call_next)
    
    assert "X-Client-IP" in response.headers
    assert response.headers["X-Client-IP"] == "203.0.113.1"  # First IP


@pytest.mark.asyncio
async def test_waf_middleware_client_ip_real_ip():
    """Test client IP extraction with X-Real-IP"""
    middleware = WAFMiddleware(app=Mock())
    request = Mock(spec=Request)
    request.headers = {"X-Real-IP": "203.0.113.1"}
    request.client = None
    
    response = Mock()
    response.headers = {}
    call_next = AsyncMock(return_value=response)
    
    await middleware.dispatch(request, call_next)
    
    assert "X-Client-IP" in response.headers
    assert response.headers["X-Client-IP"] == "203.0.113.1"


@pytest.mark.asyncio
async def test_waf_middleware_client_ip_direct():
    """Test client IP extraction from direct connection"""
    middleware = WAFMiddleware(app=Mock())
    request = Mock(spec=Request)
    request.headers = {}
    request.client = Mock()
    request.client.host = "192.0.2.1"
    
    response = Mock()
    response.headers = {}
    call_next = AsyncMock(return_value=response)
    
    await middleware.dispatch(request, call_next)
    
    assert "X-Client-IP" in response.headers
    assert response.headers["X-Client-IP"] == "192.0.2.1"


@pytest.mark.asyncio
async def test_waf_middleware_priority_cloudflare_over_forwarded():
    """Test that CF-Connecting-IP has priority over X-Forwarded-For"""
    middleware = WAFMiddleware(app=Mock())
    request = Mock(spec=Request)
    request.headers = {
        "CF-Connecting-IP": "203.0.113.1",
        "X-Forwarded-For": "198.51.100.1"
    }
    request.client = None
    
    response = Mock()
    response.headers = {}
    call_next = AsyncMock(return_value=response)
    
    await middleware.dispatch(request, call_next)
    
    assert response.headers["X-Client-IP"] == "203.0.113.1"  # Cloudflare takes priority


@pytest.mark.asyncio
async def test_waf_middleware_forwarded_proto():
    """Test X-Forwarded-Proto header forwarding"""
    middleware = WAFMiddleware(app=Mock())
    request = Mock(spec=Request)
    request.headers = {"X-Forwarded-Proto": "https"}
    request.client = Mock()
    request.client.host = "192.0.2.1"
    
    response = Mock()
    response.headers = {}
    call_next = AsyncMock(return_value=response)
    
    await middleware.dispatch(request, call_next)
    
    assert "X-Forwarded-Proto" in response.headers
    assert response.headers["X-Forwarded-Proto"] == "https"
