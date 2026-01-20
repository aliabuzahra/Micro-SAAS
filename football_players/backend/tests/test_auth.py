"""
Test cases for authentication endpoints
Tests: register, login, JWT validation
"""
import pytest
from httpx import AsyncClient


class TestAuthRegister:
    """Test user registration"""
    
    @pytest.mark.asyncio
    async def test_register_new_user_success(
        self,
        async_client: AsyncClient,
        test_user_data: dict
    ):
        """
        ✅ Register new user successfully
        Arrange: Valid user data
        Act: POST /auth/register
        Assert: 200, token returned
        """
        response = await async_client.post(
            "/api/v1/auth/register",
            json=test_user_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert len(data["access_token"]) > 0
    
    @pytest.mark.asyncio
    async def test_register_duplicate_email_fails(
        self,
        async_client: AsyncClient,
        test_user_data: dict
    ):
        """
        ❌ Prevent duplicate email registration
        Arrange: Register user once
        Act: Try to register same email again
        Assert: 400, error message
        """
        # First registration
        response1 = await async_client.post(
            "/api/v1/auth/register",
            json=test_user_data
        )
        assert response1.status_code == 200
        
        # Attempt duplicate registration
        response2 = await async_client.post(
            "/api/v1/auth/register",
            json=test_user_data
        )
        
        assert response2.status_code == 400
        assert "already registered" in response2.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_register_invalid_otp_fails(
        self,
        async_client: AsyncClient,
        test_user_data: dict
    ):
        """
        ❌ Registration with invalid OTP fails
        Arrange: User data with invalid OTP
        Act: POST /auth/register with invalid OTP
        Assert: 400, error message
        """
        invalid_data = {**test_user_data, "otp": "invalid"}
        response = await async_client.post(
            "/api/v1/auth/register",
            json=invalid_data
        )
        
        assert response.status_code == 400
        assert "otp" in response.json()["detail"].lower()


class TestAuthLogin:
    """Test user login"""
    
    @pytest.mark.asyncio
    async def test_login_valid_credentials_success(
        self,
        async_client: AsyncClient,
        registered_user: dict
    ):
        """
        ✅ Login with valid credentials
        Arrange: Registered user
        Act: POST /auth/login with correct credentials
        Assert: 200, token returned
        """
        login_data = {
            "email": registered_user["email"],
            "password": registered_user["password"],
            "otp": "123456"
        }
        
        response = await async_client.post(
            "/api/v1/auth/login",
            json=login_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    @pytest.mark.asyncio
    async def test_login_invalid_password_fails(
        self,
        async_client: AsyncClient,
        registered_user: dict
    ):
        """
        ❌ Login with invalid password
        Arrange: Registered user
        Act: POST /auth/login with wrong password
        Assert: 401, error message
        """
        login_data = {
            "email": registered_user["email"],
            "password": "wrongpassword",
            "otp": "123456"
        }
        
        response = await async_client.post(
            "/api/v1/auth/login",
            json=login_data
        )
        
        assert response.status_code == 401
        assert "incorrect" in response.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_login_nonexistent_user_fails(
        self,
        async_client: AsyncClient
    ):
        """
        ❌ Login with nonexistent email
        Arrange: No user registered
        Act: POST /auth/login with unregistered email
        Assert: 401, error message
        """
        login_data = {
            "email": "nonexistent@example.com",
            "password": "password123",
            "otp": "123456"
        }
        
        response = await async_client.post(
            "/api/v1/auth/login",
            json=login_data
        )
        
        assert response.status_code == 401
        assert "incorrect" in response.json()["detail"].lower()


class TestJWTValidation:
    """Test JWT token validation"""
    
    @pytest.mark.asyncio
    async def test_access_protected_endpoint_without_jwt_fails(
        self,
        async_client: AsyncClient
    ):
        """
        ❌ Access protected endpoint without JWT
        Arrange: No authentication
        Act: GET /users/me without Authorization header
        Assert: 403, error message
        """
        response = await async_client.get("/api/v1/users/me")
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_access_protected_endpoint_with_invalid_jwt_fails(
        self,
        async_client: AsyncClient
    ):
        """
        ❌ Access protected endpoint with invalid JWT
        Arrange: Invalid token
        Act: GET /users/me with invalid token
        Assert: 401, error message
        """
        headers = {"Authorization": "Bearer invalid_token_here"}
        response = await async_client.get(
            "/api/v1/users/me",
            headers=headers
        )
        
        assert response.status_code == 401
        assert "credentials" in response.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_access_protected_endpoint_with_valid_jwt_success(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """
        ✅ Access protected endpoint with valid JWT
        Arrange: Valid token
        Act: GET /users/me with valid token
        Assert: 200, user data returned
        """
        response = await async_client.get(
            "/api/v1/users/me",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "email" in data
        assert "name" in data

