"""
Middleware to extract tenant information from JWT tokens for rate limiting
"""
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from jose import JWTError, jwt
from app.config import settings
from typing import Optional


class AuthExtractionMiddleware(BaseHTTPMiddleware):
    """Middleware to extract tenant_id from JWT tokens and set in request.state"""
    
    async def dispatch(self, request: Request, call_next):
        # Try to extract tenant_id from JWT token if present
        tenant_id = None
        
        # Check Authorization header
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            try:
                payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
                tenant_id_str = payload.get("sub")
                if tenant_id_str:
                    tenant_id = int(tenant_id_str)
            except (JWTError, ValueError, KeyError):
                # Invalid token, ignore
                pass
        
        # Set tenant_id in request state for rate limiting
        request.state.tenant_id = tenant_id
        
        response = await call_next(request)
        return response

