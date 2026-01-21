"""
Additional test cases to improve coverage
Tests: edge cases, error paths, permission checks
"""
import pytest
from httpx import AsyncClient
from datetime import datetime, timedelta


class TestMatchEdgeCases:
    """Test edge cases for match management"""
    
    @pytest.mark.asyncio
    async def test_get_match_with_venue_name(
        self,
        async_client: AsyncClient,
        created_match: dict,
        created_venue: dict,
        auth_headers: dict
    ):
        """
        ✅ Test match response includes venue name when venue exists
        Arrange: Match with venue
        Act: GET /matches/{id}
        Assert: Venue name in response
        """
        # Create match with venue
        from app.schemas.match import MatchCreate
        match_data = {
            "city": "Test City",
            "location": {"lat": 51.5074, "lng": -0.1278},
            "date_time": (datetime.utcnow() + timedelta(days=1)).isoformat(),
            "required_players": 10,
            "venue_id": created_venue["id"]
        }
        
        create_response = await async_client.post(
            "/api/v1/matches",
            json=match_data,
            headers=auth_headers
        )
        match_with_venue = create_response.json()
        
        # Get match
        response = await async_client.get(
            f"/api/v1/matches/{match_with_venue['id']}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["venue_id"] == created_venue["id"]
        assert data["venue_name"] == created_venue["name"]
    
    @pytest.mark.asyncio
    async def test_match_list_with_empty_city_filter(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        created_match: dict
    ):
        """
        ✅ Test listing matches with empty city filter
        Arrange: Matches exist
        Act: GET /matches?city=
        Assert: All matches returned
        """
        response = await async_client.get(
            "/api/v1/matches",
            params={"city": ""},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestRatingEdgeCases:
    """Test edge cases for rating system"""
    
    @pytest.mark.asyncio
    async def test_rating_with_invalid_match_id(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """
        ❌ Test rating with non-existent match
        Arrange: Invalid match_id
        Act: POST /ratings
        Assert: 404, match not found
        """
        rating_data = {
            "match_id": 99999,
            "to_user_id": 1,
            "stars": 5
        }
        
        response = await async_client.post(
            "/api/v1/ratings",
            json=rating_data,
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "match" in response.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_rating_with_invalid_to_user_id(
        self,
        async_client: AsyncClient,
        completed_match: dict
    ):
        """
        ❌ Test rating with non-existent user
        Arrange: Completed match, invalid user_id
        Act: POST /ratings
        Assert: 400, user validation error
        """
        match = completed_match["match"]
        user1_token = completed_match["user1_token"]
        
        rating_data = {
            "match_id": match["id"],
            "to_user_id": 99999,
            "stars": 5
        }
        
        headers = {"Authorization": f"Bearer {user1_token}"}
        response = await async_client.post(
            "/api/v1/ratings",
            json=rating_data,
            headers=headers
        )
        
        assert response.status_code == 400


class TestVenueEdgeCases:
    """Test edge cases for venue management"""
    
    @pytest.mark.asyncio
    async def test_venue_stats_with_no_matches(
        self,
        async_client: AsyncClient,
        created_venue: dict,
        auth_headers: dict
    ):
        """
        ✅ Test venue stats with zero matches
        Arrange: Venue with no matches
        Act: GET /venues/{id}/stats
        Assert: Stats with zero values
        """
        response = await async_client.get(
            f"/api/v1/venues/{created_venue['id']}/stats",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        stats = response.json()
        assert stats["total_matches"] == 0
        assert stats["total_players"] == 0
        assert stats["peak_times"] == []


class TestSecurityEdgeCases:
    """Test security and permission edge cases"""
    
    @pytest.mark.asyncio
    async def test_access_with_malformed_token(
        self,
        async_client: AsyncClient
    ):
        """
        ❌ Test access with malformed JWT token
        Arrange: Invalid token format
        Act: GET /users/me
        Assert: 401, unauthorized
        """
        headers = {"Authorization": "Bearer invalid.token.format"}
        response = await async_client.get("/api/v1/users/me", headers=headers)
        
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_access_without_bearer_prefix(
        self,
        async_client: AsyncClient
    ):
        """
        ❌ Test access without Bearer prefix
        Arrange: Token without Bearer
        Act: GET /users/me
        Assert: 403 or 401
        """
        headers = {"Authorization": "test-token-123"}
        response = await async_client.get("/api/v1/users/me", headers=headers)
        
        assert response.status_code in [401, 403]


class TestUserEdgeCases:
    """Test edge cases for user endpoints"""
    
    @pytest.mark.asyncio
    async def test_get_user_profile_success(
        self,
        async_client: AsyncClient,
        registered_user: dict,
        auth_headers: dict
    ):
        """
        ✅ Test getting user profile by ID
        Arrange: Registered user
        Act: GET /users/{id}
        Assert: 200, user data returned
        """
        # Get user ID
        me_response = await async_client.get("/api/v1/users/me", headers=auth_headers)
        user_id = me_response.json()["id"]
        
        # Get user profile
        response = await async_client.get(
            f"/api/v1/users/{user_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == user_id
        assert "email" in data
        assert "name" in data

