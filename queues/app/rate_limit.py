"""
Redis-backed rate limiting implementation with tenant awareness
"""
import time
from typing import Optional, Tuple
from fastapi import Request, HTTPException, status
from starlette.responses import JSONResponse
from app.redis_client import get_redis
from app.config import settings


class RateLimiter:
    """Redis-based rate limiter with tenant awareness"""
    
    def __init__(self):
        self.redis = None
    
    def _get_redis(self):
        """Get Redis client"""
        if self.redis is None:
            self.redis = get_redis()
        return self.redis
    
    def _get_client_identifier(self, request: Request, tenant_id: Optional[int] = None) -> str:
        """
        Get client identifier for rate limiting
        Priority: tenant_id > API key > IP address
        """
        # Tenant-based (most specific)
        if tenant_id:
            return f"tenant:{tenant_id}"
        
        # API key based (from query params or headers)
        api_key = request.query_params.get("api_key")
        if api_key:
            return f"api_key:{api_key}"
        
        # IP-based (fallback)
        client_ip = self._get_client_ip(request)
        return f"ip:{client_ip}"
    
    def _get_client_ip(self, request: Request) -> str:
        """
        Get client IP address, handling proxy headers for WAF integration
        Priority: CF-Connecting-IP (Cloudflare) > X-Forwarded-For > X-Real-IP > direct connection
        """
        # Cloudflare specific header (highest priority when behind Cloudflare)
        cf_ip = request.headers.get("CF-Connecting-IP")
        if cf_ip:
            return cf_ip.strip()
        
        # Check X-Forwarded-For (used by Cloudflare, load balancers)
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            # X-Forwarded-For can contain multiple IPs, take the first (original client)
            return forwarded_for.split(",")[0].strip()
        
        # Check X-Real-IP (used by nginx, some proxies)
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip.strip()
        
        # Fallback to direct connection
        if request.client:
            return request.client.host
        
        return "unknown"
    
    def _get_rate_limit_key(self, identifier: str, endpoint: str) -> str:
        """Generate Redis key for rate limiting"""
        return f"rate_limit:{identifier}:{endpoint}"
    
    def check_rate_limit(
        self,
        request: Request,
        endpoint: str,
        limit: int,
        window_seconds: int,
        tenant_id: Optional[int] = None
    ) -> Tuple[bool, Optional[int]]:
        """
        Check if request is within rate limit
        
        Returns:
            (is_allowed, retry_after_seconds)
        """
        redis_client = self._get_redis()
        identifier = self._get_client_identifier(request, tenant_id)
        key = self._get_rate_limit_key(identifier, endpoint)
        
        try:
            # Use Redis sliding window log algorithm
            current_time = time.time()
            window_start = current_time - window_seconds
            
            # Remove old entries outside the window
            redis_client.zremrangebyscore(key, 0, window_start)
            
            # Count current requests in window
            current_count = redis_client.zcard(key)
            
            if current_count >= limit:
                # Calculate retry after (time until oldest entry expires)
                oldest_entry = redis_client.zrange(key, 0, 0, withscores=True)
                if oldest_entry:
                    oldest_time = oldest_entry[0][1]
                    retry_after = int(window_start + window_seconds - current_time) + 1
                    retry_after = max(1, retry_after)  # At least 1 second
                else:
                    retry_after = window_seconds
                
                return False, retry_after
            
            # Add current request
            redis_client.zadd(key, {str(current_time): current_time})
            redis_client.expire(key, window_seconds + 1)  # Expire slightly after window
            
            return True, None
            
        except Exception as e:
            # If Redis fails, allow request (fail open for availability)
            # Log error in production
            import logging
            logging.error(f"Rate limit check failed: {e}")
            return True, None
    
    def get_rate_limit_info(
        self,
        request: Request,
        endpoint: str,
        limit: int,
        window_seconds: int,
        tenant_id: Optional[int] = None
    ) -> dict:
        """Get current rate limit status without incrementing"""
        redis_client = self._get_redis()
        identifier = self._get_client_identifier(request, tenant_id)
        key = self._get_rate_limit_key(identifier, endpoint)
        
        try:
            current_time = time.time()
            window_start = current_time - window_seconds
            
            # Remove old entries and count current
            redis_client.zremrangebyscore(key, 0, window_start)
            count = redis_client.zcard(key)
            remaining = max(0, limit - count)
            
            return {
                "identifier": identifier,
                "current_count": count,
                "limit": limit,
                "remaining": remaining,
                "client_ip": self._get_client_ip(request)
            }
        except Exception:
            return {
                "identifier": identifier,
                "current_count": 0,
                "limit": limit,
                "remaining": limit,
                "client_ip": self._get_client_ip(request)
            }


# Global rate limiter instance
rate_limiter = RateLimiter()

