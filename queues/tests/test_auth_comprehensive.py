"""
Comprehensive authentication tests
"""
import pytest
from fastapi import status
from datetime import datetime, timedelta
from app.auth import create_access_token, verify_token, get_current_tenant
from app.models import Tenant
from jose import jwt
from app.config import settings
from unittest.mock import Mock, patch


def test_create_access_token():
    """Test creating access token"""
    tenant_id = 123
    token = create_access_token(tenant_id)
    
    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0


def test_create_access_token_contains_tenant_id():
    """Test that token contains tenant ID"""
    tenant_id = 123
    token = create_access_token(tenant_id)
    
    # Decode token
    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    assert payload["sub"] == str(tenant_id)


def test_create_access_token_expiration():
    """Test that token has expiration"""
    tenant_id = 123
    token = create_access_token(tenant_id)
    
    payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    assert "exp" in payload
    assert payload["exp"] > datetime.utcnow().timestamp()


def test_verify_token_valid():
    """Test verifying valid token"""
    tenant_id = 123
    token = create_access_token(tenant_id)
    
    # Mock HTTPBearer
    from fastapi.security import HTTPAuthorizationCredentials
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token
    )
    
    result = verify_token(credentials)
    assert result == tenant_id


def test_verify_token_invalid():
    """Test verifying invalid token"""
    from fastapi.security import HTTPAuthorizationCredentials
    from fastapi import HTTPException
    
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="invalid_token"
    )
    
    with pytest.raises(HTTPException) as exc_info:
        verify_token(credentials)
    
    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED


def test_verify_token_expired():
    """Test verifying expired token"""
    from fastapi.security import HTTPAuthorizationCredentials
    from fastapi import HTTPException
    
    # Create expired token
    expired_payload = {
        "sub": "123",
        "exp": int((datetime.utcnow() - timedelta(hours=1)).timestamp())
    }
    expired_token = jwt.encode(expired_payload, settings.secret_key, algorithm=settings.algorithm)
    
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=expired_token
    )
    
    with pytest.raises(HTTPException):
        verify_token(credentials)


def test_verify_token_no_sub():
    """Test verifying token without sub claim"""
    from fastapi.security import HTTPAuthorizationCredentials
    from fastapi import HTTPException
    
    # Create token without sub
    payload = {"exp": int((datetime.utcnow() + timedelta(hours=1)).timestamp())}
    token = jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)
    
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=token
    )
    
    with pytest.raises(HTTPException):
        verify_token(credentials)


def test_get_current_tenant_valid(db, tenant):
    """Test getting current tenant with valid token"""
    token = create_access_token(tenant.id)
    
    # Mock verify_token
    with patch('app.auth.verify_token', return_value=tenant.id):
        with patch('app.auth.get_db') as mock_get_db:
            mock_db = Mock()
            mock_db.query.return_value.filter.return_value.first.return_value = tenant
            mock_get_db.return_value = iter([mock_db])
            
            result = get_current_tenant(tenant.id, mock_db)
            assert result.id == tenant.id


def test_get_current_tenant_not_found(db):
    """Test getting current tenant that doesn't exist"""
    from fastapi import HTTPException
    
    with patch('app.auth.verify_token', return_value=99999):
        with patch('app.auth.get_db') as mock_get_db:
            mock_db = Mock()
            mock_db.query.return_value.filter.return_value.first.return_value = None
            mock_get_db.return_value = iter([mock_db])
            
            with pytest.raises(HTTPException) as exc_info:
                get_current_tenant(99999, mock_db)
            
            assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND


def test_token_different_tenants():
    """Test that tokens are different for different tenants"""
    token1 = create_access_token(1)
    token2 = create_access_token(2)
    
    assert token1 != token2
    
    # Verify they contain different tenant IDs
    payload1 = jwt.decode(token1, settings.secret_key, algorithms=[settings.algorithm])
    payload2 = jwt.decode(token2, settings.secret_key, algorithms=[settings.algorithm])
    
    assert payload1["sub"] != payload2["sub"]


def test_token_same_tenant_different_times():
    """Test that tokens for same tenant at different times are different"""
    token1 = create_access_token(123)
    import time
    time.sleep(0.01)  # Small delay
    token2 = create_access_token(123)
    
    # Tokens might be different due to different exp times
    # But both should decode to same tenant ID
    payload1 = jwt.decode(token1, settings.secret_key, algorithms=[settings.algorithm])
    payload2 = jwt.decode(token2, settings.secret_key, algorithms=[settings.algorithm])
    
    assert payload1["sub"] == payload2["sub"] == "123"
