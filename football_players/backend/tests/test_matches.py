"""
Test cases for match management endpoints
Tests: create, list, get, join, complete matches
"""
import pytest
from httpx import AsyncClient
from datetime import datetime, timedelta


class TestMatchCreation:
    """Test match creation"""
    
    @pytest.mark.asyncio
    async def test_create_match_success(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        test_match_data: dict
    ):
        """
        ✅ Create match successfully
        Arrange: Authenticated user, valid match data
        Act: POST /matches
        Assert: 201, match created with creator as player
        """
        response = await async_client.post(
            "/api/v1/matches",
            json=test_match_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["city"] == test_match_data["city"]
        assert data["required_players"] == test_match_data["required_players"]
        assert data["status"] == "OPEN"
        assert data["current_players"] == 1  # Creator is automatically added
        assert len(data["players"]) == 1
        assert data["creator_id"] is not None
    
    @pytest.mark.asyncio
    async def test_create_match_invalid_required_players_fails(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        test_match_data: dict
    ):
        """
        ❌ Create match with invalid required_players
        Arrange: Match data with invalid player count
        Act: POST /matches with required_players = 1 (less than minimum)
        Assert: 422, validation error
        """
        # Test with 1 (should fail validation - minimum is 2)
        invalid_data = {**test_match_data, "required_players": 1}
        
        response = await async_client.post(
            "/api/v1/matches",
            json=invalid_data,
            headers=auth_headers
        )
        
        # Pydantic Field(gt=1) should catch this
        assert response.status_code == 422, f"Expected validation error, got {response.status_code}"
    
    @pytest.mark.asyncio
    async def test_create_match_unauthenticated_fails(
        self,
        async_client: AsyncClient,
        test_match_data: dict
    ):
        """
        ❌ Create match without authentication
        Arrange: No auth headers
        Act: POST /matches
        Assert: 403, unauthorized
        """
        response = await async_client.post(
            "/api/v1/matches",
            json=test_match_data
        )
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_create_match_with_venue_success(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        test_match_data: dict,
        created_venue: dict
    ):
        """
        ✅ Create match with venue assignment
        Arrange: Authenticated user, venue exists
        Act: POST /matches with venue_id
        Assert: 201, match created with venue
        """
        match_data = {**test_match_data, "venue_id": created_venue["id"]}
        
        response = await async_client.post(
            "/api/v1/matches",
            json=match_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["venue_id"] == created_venue["id"]
        assert data["venue_name"] == created_venue["name"]


class TestMatchListing:
    """Test match listing"""
    
    @pytest.mark.asyncio
    async def test_list_matches_success(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        created_match: dict
    ):
        """
        ✅ List matches successfully
        Arrange: Match exists
        Act: GET /matches
        Assert: 200, list of matches returned
        """
        response = await async_client.get(
            "/api/v1/matches",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
    
    @pytest.mark.asyncio
    async def test_list_matches_with_city_filter(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        created_match: dict
    ):
        """
        ✅ List matches filtered by city
        Arrange: Match in specific city
        Act: GET /matches?city=Test City
        Assert: 200, filtered matches
        """
        response = await async_client.get(
            "/api/v1/matches",
            params={"city": "Test City"},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert all(match["city"] == "Test City" for match in data)
    
    @pytest.mark.asyncio
    async def test_get_match_by_id_success(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        created_match: dict
    ):
        """
        ✅ Get match by ID
        Arrange: Match exists
        Act: GET /matches/{id}
        Assert: 200, match details returned
        """
        response = await async_client.get(
            f"/api/v1/matches/{created_match['id']}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == created_match["id"]
        assert "players" in data
        assert "status" in data


class TestMatchJoining:
    """Test joining matches"""
    
    @pytest.mark.asyncio
    async def test_player_joins_match_success(
        self,
        async_client: AsyncClient,
        created_match: dict,
        auth_headers_user_2: dict
    ):
        """
        ✅ Player joins match successfully
        Arrange: Match exists, authenticated user 2
        Act: POST /matches/{id}/join
        Assert: 200, player added to match
        """
        response = await async_client.post(
            f"/api/v1/matches/{created_match['id']}/join",
            headers=auth_headers_user_2
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["current_players"] == 2
        assert len(data["players"]) == 2
    
    @pytest.mark.asyncio
    async def test_player_joins_same_match_twice_fails(
        self,
        async_client: AsyncClient,
        created_match: dict,
        auth_headers_user_2: dict
    ):
        """
        ❌ Player joins same match twice
        Arrange: User already joined match
        Act: POST /matches/{id}/join again
        Assert: 400, error message
        """
        # First join
        response1 = await async_client.post(
            f"/api/v1/matches/{created_match['id']}/join",
            headers=auth_headers_user_2
        )
        assert response1.status_code == 200
        
        # Attempt second join
        response2 = await async_client.post(
            f"/api/v1/matches/{created_match['id']}/join",
            headers=auth_headers_user_2
        )
        
        assert response2.status_code == 400
        assert "already joined" in response2.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_player_joins_full_match_fails(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        auth_headers_user_2: dict,
        auth_headers_user_3: dict,
        test_match_data: dict
    ):
        """
        ❌ Player joins match when status = FULL
        Arrange: Match with required_players = 2, 2 players already joined
        Act: Third player tries to join
        Assert: 400, match is full or not open
        """
        # Create match with 2 required players
        match_data = {**test_match_data, "required_players": 2}
        create_response = await async_client.post(
            "/api/v1/matches",
            json=match_data,
            headers=auth_headers
        )
        match = create_response.json()
        
        # User 2 joins (match becomes full)
        join_response = await async_client.post(
            f"/api/v1/matches/{match['id']}/join",
            headers=auth_headers_user_2
        )
        # Verify match is now FULL
        assert join_response.json()["status"] == "FULL"
        
        # User 3 tries to join full match
        response = await async_client.post(
            f"/api/v1/matches/{match['id']}/join",
            headers=auth_headers_user_3
        )
        
        assert response.status_code == 400
        # Match status changed to FULL, so it's not open for joining
        detail = response.json()["detail"].lower()
        assert "full" in detail or "not open" in detail
    
    @pytest.mark.asyncio
    async def test_match_auto_closes_when_full(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        auth_headers_user_2: dict,
        test_match_data: dict
    ):
        """
        ✅ Match auto-closes when required players reached
        Arrange: Match with required_players = 2
        Act: Second player joins
        Assert: Match status changes to FULL
        """
        # Create match with 2 required players
        match_data = {**test_match_data, "required_players": 2}
        create_response = await async_client.post(
            "/api/v1/matches",
            json=match_data,
            headers=auth_headers
        )
        match = create_response.json()
        assert match["status"] == "OPEN"
        
        # User 2 joins (should make match full)
        join_response = await async_client.post(
            f"/api/v1/matches/{match['id']}/join",
            headers=auth_headers_user_2
        )
        
        assert join_response.status_code == 200
        updated_match = join_response.json()
        assert updated_match["status"] == "FULL"
        assert updated_match["current_players"] == 2


class TestMatchCompletion:
    """Test match completion"""
    
    @pytest.mark.asyncio
    async def test_creator_marks_match_completed_success(
        self,
        async_client: AsyncClient,
        created_match: dict,
        auth_headers: dict
    ):
        """
        ✅ Creator marks match as COMPLETED
        Arrange: Match created by user
        Act: POST /matches/{id}/complete
        Assert: 200, status = COMPLETED
        """
        response = await async_client.post(
            f"/api/v1/matches/{created_match['id']}/complete",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "COMPLETED"
    
    @pytest.mark.asyncio
    async def test_non_creator_cannot_complete_match(
        self,
        async_client: AsyncClient,
        created_match: dict,
        auth_headers_user_2: dict
    ):
        """
        ❌ Non-creator cannot mark match as COMPLETED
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
    async def test_complete_already_completed_match_fails(
        self,
        async_client: AsyncClient,
        created_match: dict,
        auth_headers: dict
    ):
        """
        ❌ Cannot complete already completed match
        Arrange: Match already completed
        Act: POST /matches/{id}/complete again
        Assert: 400, error message
        """
        # Complete once
        await async_client.post(
            f"/api/v1/matches/{created_match['id']}/complete",
            headers=auth_headers
        )
        
        # Try to complete again
        response = await async_client.post(
            f"/api/v1/matches/{created_match['id']}/complete",
            headers=auth_headers
        )
        
        assert response.status_code == 400
        assert "already completed" in response.json()["detail"].lower()

