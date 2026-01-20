"""
Rate limiting middleware for FastAPI
"""
import time
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from typing import Optional
from sqlalchemy.orm import Session
from app.rate_limit import rate_limiter
from app.rate_limit_config import get_rate_limit_for_endpoint
from app.metrics import rate_limit_blocks
from app.database import get_db
from app.usage_service import UsageService
from app.subscription_config import get_plan_limits


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware to enforce rate limits on all requests"""
    
    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting for health/readiness/metrics endpoints
        endpoint = request.url.path
        
        # Get base rate limit configuration
        base_limit, window_seconds = get_rate_limit_for_endpoint(endpoint)
        
        # No limit configured
        if base_limit == 0:
            return await call_next(request)
        
        # Try to extract tenant_id from request (if authenticated)
        tenant_id = None
        plan_limit = None
        try:
            # Check if request has tenant context (from auth dependency)
            # This is set by auth middleware if token is valid
            if hasattr(request.state, "tenant_id"):
                tenant_id = request.state.tenant_id
                
                # Get plan-based rate limit
                # We need to get DB session - use a simple approach
                # In production, you might want to cache this
                try:
                    from app.database import SessionLocal
                    db = SessionLocal()
                    try:
                        usage_service = UsageService(db)
                        subscription = usage_service.get_or_create_subscription(tenant_id)
                        limits = get_plan_limits(subscription.plan_type)
                        plan_limit = limits.rate_limit_per_minute
                        # Convert per-minute to per-window if needed
                        # For now, we'll use per-minute limit directly
                    finally:
                        db.close()
                except Exception:
                    pass  # Fall back to base limit
        except Exception:
            pass
        
        # Use plan limit if available, otherwise use base limit
        limit = plan_limit if plan_limit is not None else base_limit
        
        # Check rate limit
        is_allowed, retry_after = rate_limiter.check_rate_limit(
            request=request,
            endpoint=endpoint,
            limit=limit,
            window_seconds=window_seconds,
            tenant_id=tenant_id
        )
        
        if not is_allowed:
            # Increment blocked requests metric
            rate_limit_blocks.labels(
                endpoint=endpoint,
                identifier=rate_limiter._get_client_identifier(request, tenant_id)
            ).inc()
            
            # Return 429 Too Many Requests
            response = JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error": "Rate limit exceeded",
                    "message": f"Too many requests. Limit: {limit} requests per {window_seconds} seconds",
                    "retry_after": retry_after
                }
            )
            
            # Add Retry-After header (in seconds)
            response.headers["Retry-After"] = str(retry_after)
            
            # Add rate limit headers for client information
            response.headers["X-RateLimit-Limit"] = str(limit)
            response.headers["X-RateLimit-Window"] = str(window_seconds)
            response.headers["X-RateLimit-Retry-After"] = str(retry_after)
            
            return response
        
        # Add rate limit info headers to successful responses
        response = await call_next(request)
        
        # Get current count for headers (without incrementing)
        limit_info = rate_limiter.get_rate_limit_info(
            request, endpoint, limit, window_seconds, tenant_id
        )
        
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Window"] = str(window_seconds)
        response.headers["X-RateLimit-Remaining"] = str(limit_info["remaining"])
        
        return response

