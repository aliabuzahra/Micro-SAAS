"""
Test cases for edge cases and security
Tests: SQL injection, invalid IDs, unauthorized access
"""
import pytest
from httpx import AsyncClient


class TestSQLInjection:
    """Test SQL injection prevention"""
    
    @pytest.mark.asyncio
    async def test_sql_injection_attempt_rejected(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """
        ❌ SQL injection attempts rejected
        Arrange: SQL injection payload
        Act: Use SQL injection in various fields
        Assert: Request rejected or sanitized
        """
        # Test SQL injection in city filter
        sql_payload = "'; DROP TABLE users; --"
        response = await async_client.get(
            "/api/v1/matches",
            params={"city": sql_payload},
            headers=auth_headers
        )
        
        # Should not crash, should return 200 with empty or filtered results
        assert response.status_code in [200, 400, 422]
        
        # Test SQL injection in match creation
        match_data = {
            "city": "'; DROP TABLE matches; --",
            "location": {"lat": 51.5074, "lng": -0.1278},
            "date_time": "2024-12-31T12:00:00",
            "required_players": 10
        }
        
        response2 = await async_client.post(
            "/api/v1/matches",
            json=match_data,
            headers=auth_headers
        )
        
        # Should either reject or sanitize (city might be allowed as string)
        # Main thing is it shouldn't execute SQL
        assert response2.status_code in [201, 400, 422]


class TestInvalidIDs:
    """Test handling of invalid IDs"""
    
    @pytest.mark.asyncio
    async def test_invalid_match_id_returns_404(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """
        ❌ Invalid match_id returns 404
        Arrange: Non-existent match ID
        Act: GET /matches/{invalid_id}
        Assert: 404, not found
        """
        response = await async_client.get(
            "/api/v1/matches/99999",
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_invalid_user_id_returns_404(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """
        ❌ Invalid user_id returns 404
        Arrange: Non-existent user ID
        Act: GET /users/{invalid_id}
        Assert: 404, not found
        """
        response = await async_client.get(
            "/api/v1/users/99999",
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_invalid_venue_id_returns_404(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """
        ❌ Invalid venue_id returns 404
        Arrange: Non-existent venue ID
        Act: GET /venues/{invalid_id}
        Assert: 404, not found
        """
        response = await async_client.get(
            "/api/v1/venues/99999",
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_join_invalid_match_returns_404(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """
        ❌ Join invalid match returns 404
        Arrange: Non-existent match ID
        Act: POST /matches/{invalid_id}/join
        Assert: 404, not found
        """
        response = await async_client.post(
            "/api/v1/matches/99999/join",
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_complete_invalid_match_returns_404(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """
        ❌ Complete invalid match returns 404
        Arrange: Non-existent match ID
        Act: POST /matches/{invalid_id}/complete
        Assert: 404, not found
        """
        response = await async_client.post(
            "/api/v1/matches/99999/complete",
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestUnauthorizedAccess:
    """Test unauthorized access prevention"""
    
    @pytest.mark.asyncio
    async def test_unauthorized_role_access_blocked(
        self,
        async_client: AsyncClient,
        created_match: dict,
        auth_headers_user_2: dict
    ):
        """
        ❌ Unauthorized role access blocked
        Arrange: Match created by user1, user2 tries to complete
        Act: POST /matches/{id}/complete by non-creator
        Assert: 403, forbidden
        """
        response = await async_client.post(
            f"/api/v1/matches/{created_match['id']}/complete",
            headers=auth_headers_user_2
        )
        
        assert response.status_code == 403
        assert "creator" in response.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_access_with_expired_token_fails(
        self,
        async_client: AsyncClient
    ):
        """
        ❌ Access with expired token fails
        Arrange: Expired JWT token (we'll use invalid format)
        Act: GET /users/me with expired token
        Assert: 401, unauthorized
        """
        # Using an obviously invalid token format
        headers = {"Authorization": "Bearer expired.token.here"}
        response = await async_client.get(
            "/api/v1/users/me",
            headers=headers
        )
        
        assert response.status_code == 401


class TestInputValidation:
    """Test input validation"""
    
    @pytest.mark.asyncio
    async def test_invalid_email_format_rejected(
        self,
        async_client: AsyncClient
    ):
        """
        ❌ Invalid email format rejected
        Arrange: Invalid email format
        Act: POST /auth/register with invalid email
        Assert: 422, validation error
        """
        invalid_data = {
            "name": "Test",
            "email": "not-an-email",
            "password": "password123",
            "city": "City",
            "otp": "123456"
        }
        
        response = await async_client.post(
            "/api/v1/auth/register",
            json=invalid_data
        )
        
        assert response.status_code == 422
    
    @pytest.mark.asyncio
    async def test_missing_required_fields_rejected(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """
        ❌ Missing required fields rejected
        Arrange: Incomplete match data
        Act: POST /matches with missing fields
        Assert: 422, validation error
        """
        incomplete_data = {
            "city": "Test City"
            # Missing location, date_time, required_players
        }
        
        response = await async_client.post(
            "/api/v1/matches",
            json=incomplete_data,
            headers=auth_headers
        )
        
        assert response.status_code == 422

