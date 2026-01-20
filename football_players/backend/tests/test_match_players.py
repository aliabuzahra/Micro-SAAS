"""
Test cases for player participation rules
Tests: authentication requirements, creator auto-join, match_players table updates
"""
import pytest
from httpx import AsyncClient


class TestPlayerParticipationRules:
    """Test player participation business rules"""
    
    @pytest.mark.asyncio
    async def test_user_must_be_authenticated_to_create_match(
        self,
        async_client: AsyncClient,
        test_match_data: dict
    ):
        """
        ✅ Ensure user must be authenticated to create match
        Arrange: No authentication
        Act: POST /matches
        Assert: 403, unauthorized
        """
        response = await async_client.post(
            "/api/v1/matches",
            json=test_match_data
        )
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_user_must_be_authenticated_to_join_match(
        self,
        async_client: AsyncClient,
        created_match: dict
    ):
        """
        ✅ Ensure user must be authenticated to join match
        Arrange: Match exists, no authentication
        Act: POST /matches/{id}/join
        Assert: 403, unauthorized
        """
        response = await async_client.post(
            f"/api/v1/matches/{created_match['id']}/join"
        )
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_creator_automatically_added_as_player(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        test_match_data: dict
    ):
        """
        ✅ Ensure creator is automatically added as match player
        Arrange: User creates match
        Act: POST /matches
        Assert: Creator appears in players list, current_players = 1
        """
        # Get user info first
        user_response = await async_client.get(
            "/api/v1/users/me",
            headers=auth_headers
        )
        user_id = user_response.json()["id"]
        
        # Create match
        match_response = await async_client.post(
            "/api/v1/matches",
            json=test_match_data,
            headers=auth_headers
        )
        match = match_response.json()
        
        # Assert creator is in players
        assert match["current_players"] == 1
        assert len(match["players"]) == 1
        assert match["players"][0]["user_id"] == user_id
        assert match["creator_id"] == user_id
    
    @pytest.mark.asyncio
    async def test_match_players_table_updated_correctly(
        self,
        async_client: AsyncClient,
        created_match: dict,
        auth_headers: dict,
        auth_headers_user_2: dict
    ):
        """
        ✅ Ensure match_players table is updated correctly
        Arrange: Match with creator, user2 joins
        Act: Join match, check players list
        Assert: Both players appear in match players
        """
        # Get user IDs
        user1_response = await async_client.get(
            "/api/v1/users/me",
            headers=auth_headers
        )
        user1_id = user1_response.json()["id"]
        
        user2_response = await async_client.get(
            "/api/v1/users/me",
            headers=auth_headers_user_2
        )
        user2_id = user2_response.json()["id"]
        
        # User 2 joins
        join_response = await async_client.post(
            f"/api/v1/matches/{created_match['id']}/join",
            headers=auth_headers_user_2
        )
        match = join_response.json()
        
        # Assert both players are in the list
        player_ids = [p["user_id"] for p in match["players"]]
        assert user1_id in player_ids
        assert user2_id in player_ids
        assert len(match["players"]) == 2
        assert match["current_players"] == 2
    
    @pytest.mark.asyncio
    async def test_creator_cannot_join_own_match_again(
        self,
        async_client: AsyncClient,
        created_match: dict,
        auth_headers: dict
    ):
        """
        ✅ Creator cannot join their own match again (already in)
        Arrange: Match created by user
        Act: Creator tries to join
        Assert: 400, already joined
        """
        response = await async_client.post(
            f"/api/v1/matches/{created_match['id']}/join",
            headers=auth_headers
        )
        
        assert response.status_code == 400
        assert "already joined" in response.json()["detail"].lower()

