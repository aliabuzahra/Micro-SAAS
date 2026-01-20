import time
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from app.metrics import request_latency


class MetricsMiddleware(BaseHTTPMiddleware):
    """Middleware to track request latency for autoscaling"""
    
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        response = await call_next(request)
        
        duration = time.time() - start_time
        method = request.method
        endpoint = request.url.path
        status_code = response.status_code
        
        # Record latency
        request_latency.labels(
            method=method,
            endpoint=endpoint,
            status=str(status_code)
        ).observe(duration)
        
        return response

