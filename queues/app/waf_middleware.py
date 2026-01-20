"""
Middleware for WAF integration - adds security headers and handles client IP forwarding
"""
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response


class WAFMiddleware(BaseHTTPMiddleware):
    """
    Middleware for Web Application Firewall (WAF) integration
    
    - Adds security headers
    - Ensures correct client IP forwarding
    - Adds WAF-friendly headers for Cloudflare integration
    """
    
    async def dispatch(self, request: Request, call_next):
        # Process request
        response = await call_next(request)
        
        # Add security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        # WAF-specific headers (for Cloudflare)
        # These help WAF identify legitimate traffic patterns
        response.headers["X-Request-ID"] = request.headers.get("X-Request-ID", "")
        response.headers["X-Forwarded-Proto"] = request.headers.get("X-Forwarded-Proto", "http")
        
        # Client IP information (for logging/analytics)
        client_ip = self._get_client_ip(request)
        response.headers["X-Client-IP"] = client_ip
        
        # Add server identification
        response.headers["X-Served-By"] = "queue-saas"
        
        return response
    
    def _get_client_ip(self, request: Request) -> str:
        """
        Get client IP address, handling proxy headers for WAF integration
        Priority: CF-Connecting-IP (Cloudflare) > X-Forwarded-For > X-Real-IP > direct
        """
        # Cloudflare specific header (highest priority when behind Cloudflare)
        cf_ip = request.headers.get("CF-Connecting-IP")
        if cf_ip:
            return cf_ip.strip()
        
        # X-Forwarded-For (standard proxy header)
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            # X-Forwarded-For can contain multiple IPs, take the first (original client)
            return forwarded_for.split(",")[0].strip()
        
        # X-Real-IP (nginx, some proxies)
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip.strip()
        
        # Fallback to direct connection
        if request.client:
            return request.client.host
        
        return "unknown"

