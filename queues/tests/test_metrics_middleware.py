import pytest
import time
from unittest.mock import Mock, AsyncMock, patch
from app.middleware import MetricsMiddleware
from app.metrics import request_latency


@pytest.mark.asyncio
async def test_metrics_middleware_tracks_latency():
    """Test that metrics middleware tracks request latency"""
    middleware = MetricsMiddleware(app=Mock())
    request = Mock()
    request.method = "GET"
    request.url.path = "/test"
    
    response = Mock()
    response.status_code = 200
    call_next = AsyncMock(return_value=response)
    
    with patch('app.middleware.request_latency') as mock_metric:
        result = await middleware.dispatch(request, call_next)
        
        assert result == response
        mock_metric.labels.assert_called_once_with(
            method="GET",
            endpoint="/test",
            status="200"
        )
        mock_metric.labels.return_value.observe.assert_called_once()


@pytest.mark.asyncio
async def test_metrics_middleware_tracks_different_methods():
    """Test metrics middleware tracks different HTTP methods"""
    middleware = MetricsMiddleware(app=Mock())
    
    methods = ["GET", "POST", "PUT", "DELETE", "PATCH"]
    
    for method in methods:
        request = Mock()
        request.method = method
        request.url.path = "/test"
        
        response = Mock()
        response.status_code = 200
        call_next = AsyncMock(return_value=response)
        
        with patch('app.middleware.request_latency') as mock_metric:
            await middleware.dispatch(request, call_next)
            
            mock_metric.labels.assert_called_with(
                method=method,
                endpoint="/test",
                status="200"
            )


@pytest.mark.asyncio
async def test_metrics_middleware_tracks_different_status_codes():
    """Test metrics middleware tracks different status codes"""
    middleware = MetricsMiddleware(app=Mock())
    
    status_codes = [200, 201, 400, 404, 429, 500]
    
    for status_code in status_codes:
        request = Mock()
        request.method = "GET"
        request.url.path = "/test"
        
        response = Mock()
        response.status_code = status_code
        call_next = AsyncMock(return_value=response)
        
        with patch('app.middleware.request_latency') as mock_metric:
            await middleware.dispatch(request, call_next)
            
            mock_metric.labels.assert_called_with(
                method="GET",
                endpoint="/test",
                status=str(status_code)
            )


@pytest.mark.asyncio
async def test_metrics_middleware_measures_actual_latency():
    """Test that metrics middleware measures actual request duration"""
    middleware = MetricsMiddleware(app=Mock())
    request = Mock()
    request.method = "GET"
    request.url.path = "/test"
    
    response = Mock()
    response.status_code = 200
    
    async def slow_call_next(request):
        await asyncio.sleep(0.1)  # Simulate 100ms delay
        return response
    
    import asyncio
    with patch('app.middleware.request_latency') as mock_metric:
        start = time.time()
        await middleware.dispatch(request, slow_call_next)
        duration = time.time() - start
        
        # Verify that observe was called with a duration >= 0.1
        call_args = mock_metric.labels.return_value.observe.call_args[0][0]
        assert call_args >= 0.09  # Allow small margin for test execution
