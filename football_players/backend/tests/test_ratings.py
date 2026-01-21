"""
Test cases for rating system
Tests: business rules, rating creation, avg_rating updates
"""
import pytest
from httpx import AsyncClient


class TestRatingBusinessRules:
    """Test rating business rules"""
    
    @pytest.mark.asyncio
    async def test_cannot_rate_before_match_completed(
        self,
        async_client: AsyncClient,
        created_match: dict,
        auth_headers: dict,
        auth_headers_user_2: dict
    ):
        """
        ❌ Cannot rate before match is COMPLETED
        Arrange: Match in OPEN status, user2 joined
        Act: POST /ratings
        Assert: 400, match not completed
        """
        # User 2 joins match
        await async_client.post(
            f"/api/v1/matches/{created_match['id']}/join",
            headers=auth_headers_user_2
        )
        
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
        
        # Try to rate (match not completed)
        rating_data = {
            "match_id": created_match["id"],
            "to_user_id": user2_id,
            "stars": 5
        }
        
        response = await async_client.post(
            "/api/v1/ratings",
            json=rating_data,
            headers=auth_headers
        )
        
        assert response.status_code == 400
        assert "completed" in response.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_cannot_rate_user_who_did_not_play(
        self,
        async_client: AsyncClient,
        completed_match: dict
    ):
        """
        ❌ Cannot rate a user who did not play the match
        Arrange: Completed match, user3 not in match
        Act: User1 tries to rate user3
        Assert: 400, user didn't join match
        """
        # Get a user who didn't join (we'll need to create one)
        # For this test, we'll use user1 trying to rate a non-existent user
        # Actually, let's create a 4th user who didn't join
        
        # Create new user who didn't join
        register_response = await async_client.post(
            "/api/v1/auth/register",
            json={
                "name": "Non Player",
                "email": "nonplayer@example.com",
                "password": "password123",
                "city": "City",
                "otp": "123456"
            }
        )
        non_player_token = register_response.json()["access_token"]
        
        # Get non-player user ID
        non_player_response = await async_client.get(
            "/api/v1/users/me",
            headers={"Authorization": f"Bearer {non_player_token}"}
        )
        non_player_id = non_player_response.json()["id"]
        
        # User1 tries to rate non-player
        rating_data = {
            "match_id": completed_match["match"]["id"],
            "to_user_id": non_player_id,
            "stars": 5
        }
        
        headers = {"Authorization": f"Bearer {completed_match['user1_token']}"}
        response = await async_client.post(
            "/api/v1/ratings",
            json=rating_data,
            headers=headers
        )
        
        assert response.status_code == 400
        assert "joined" in response.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_cannot_rate_same_player_twice(
        self,
        async_client: AsyncClient,
        completed_match: dict
    ):
        """
        ❌ Cannot rate the same player twice in same match
        Arrange: Completed match, user1 rates user2
        Act: User1 tries to rate user2 again
        Assert: 400, already rated
        """
        # Get user IDs from completed match
        match = completed_match["match"]
        user1_token = completed_match["user1_token"]
        
        # Get user2 ID from match players
        user2_id = None
        for player in match["players"]:
            if player["user_id"] != completed_match["user1_id"]:
                user2_id = player["user_id"]
                break
        
        assert user2_id is not None
        
        # First rating
        rating_data = {
            "match_id": match["id"],
            "to_user_id": user2_id,
            "stars": 5
        }
        
        headers = {"Authorization": f"Bearer {user1_token}"}
        response1 = await async_client.post(
            "/api/v1/ratings",
            json=rating_data,
            headers=headers
        )
        assert response1.status_code == 201
        
        # Try to rate again
        response2 = await async_client.post(
            "/api/v1/ratings",
            json=rating_data,
            headers=headers
        )
        
        assert response2.status_code == 400
        assert "already rated" in response2.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_cannot_rate_self(
        self,
        async_client: AsyncClient,
        completed_match: dict
    ):
        """
        ❌ Cannot rate yourself
        Arrange: Completed match
        Act: User tries to rate themselves
        Assert: 400, cannot rate yourself
        """
        match = completed_match["match"]
        user1_id = completed_match["user1_id"]
        user1_token = completed_match["user1_token"]
        
        rating_data = {
            "match_id": match["id"],
            "to_user_id": user1_id,
            "stars": 5
        }
        
        headers = {"Authorization": f"Bearer {user1_token}"}
        response = await async_client.post(
            "/api/v1/ratings",
            json=rating_data,
            headers=headers
        )
        
        assert response.status_code == 400
        assert "yourself" in response.json()["detail"].lower()


class TestRatingCreation:
    """Test rating creation"""
    
    @pytest.mark.asyncio
    async def test_can_rate_another_player_after_completion(
        self,
        async_client: AsyncClient,
        completed_match: dict
    ):
        """
        ✅ Can rate another player after completion
        Arrange: Completed match with multiple players
        Act: POST /ratings
        Assert: 201, rating created
        """
        match = completed_match["match"]
        user1_token = completed_match["user1_token"]
        
        # Get user2 ID
        user2_id = None
        for player in match["players"]:
            if player["user_id"] != completed_match["user1_id"]:
                user2_id = player["user_id"]
                break
        
        rating_data = {
            "match_id": match["id"],
            "to_user_id": user2_id,
            "stars": 5
        }
        
        headers = {"Authorization": f"Bearer {user1_token}"}
        response = await async_client.post(
            "/api/v1/ratings",
            json=rating_data,
            headers=headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["stars"] == 5
        assert data["match_id"] == match["id"]
        assert data["to_user_id"] == user2_id
    
    @pytest.mark.asyncio
    async def test_rating_updates_avg_rating_correctly(
        self,
        async_client: AsyncClient,
        completed_match: dict
    ):
        """
        ✅ Rating updates avg_rating correctly
        Arrange: User with no ratings
        Act: Create multiple ratings for user
        Assert: avg_rating calculated correctly
        """
        match = completed_match["match"]
        user1_token = completed_match["user1_token"]
        user2_token = completed_match["user2_token"]
        
        # Get user IDs
        user1_response = await async_client.get(
            "/api/v1/users/me",
            headers={"Authorization": f"Bearer {user1_token}"}
        )
        user1_id = user1_response.json()["id"]
        
        user2_response = await async_client.get(
            "/api/v1/users/me",
            headers={"Authorization": f"Bearer {user2_token}"}
        )
        user2_id = user2_response.json()["id"]
        
        # User1 rates user2 with 5 stars
        rating1 = {
            "match_id": match["id"],
            "to_user_id": user2_id,
            "stars": 5
        }
        await async_client.post(
            "/api/v1/ratings",
            json=rating1,
            headers={"Authorization": f"Bearer {user1_token}"}
        )
        
        # Check user2's avg_rating
        user2_updated = await async_client.get(
            f"/api/v1/users/{user2_id}",
            headers={"Authorization": f"Bearer {user1_token}"}
        )
        assert user2_updated.json()["avg_rating"] == 5.0
        
        # User3 also rates user2 with 4 stars (if user3 exists)
        if "user3_token" in completed_match:
            user3_token = completed_match["user3_token"]
            user3_response = await async_client.get(
                "/api/v1/users/me",
                headers={"Authorization": f"Bearer {user3_token}"}
            )
            user3_id = user3_response.json()["id"]
            
            # Check if user3 is in match
            user3_in_match = any(
                p["user_id"] == user3_id for p in match["players"]
            )
            
            if user3_in_match:
                rating2 = {
                    "match_id": match["id"],
                    "to_user_id": user2_id,
                    "stars": 4
                }
                await async_client.post(
                    "/api/v1/ratings",
                    json=rating2,
                    headers={"Authorization": f"Bearer {user3_token}"}
                )
                
                # Check avg_rating is (5+4)/2 = 4.5
                user2_final = await async_client.get(
                    f"/api/v1/users/{user2_id}",
                    headers={"Authorization": f"Bearer {user1_token}"}
                )
                assert user2_final.json()["avg_rating"] == 4.5


class TestRatingValidation:
    """Test rating validation"""
    
    @pytest.mark.asyncio
    async def test_stars_outside_range_rejected(
        self,
        async_client: AsyncClient,
        completed_match: dict
    ):
        """
        ❌ Stars outside range 1–5 rejected
        Arrange: Completed match
        Act: POST /ratings with stars = 0, 6, or negative
        Assert: 400 or 422, validation error
        """
        match = completed_match["match"]
        user1_token = completed_match["user1_token"]
        
        # Get user2 ID
        user2_id = None
        for player in match["players"]:
            if player["user_id"] != completed_match["user1_id"]:
                user2_id = player["user_id"]
                break
        
        headers = {"Authorization": f"Bearer {user1_token}"}
        
        # Test stars = 0
        rating_data_0 = {
            "match_id": match["id"],
            "to_user_id": user2_id,
            "stars": 0
        }
        response_0 = await async_client.post(
            "/api/v1/ratings",
            json=rating_data_0,
            headers=headers
        )
        assert response_0.status_code in [400, 422]
        
        # Test stars = 6
        rating_data_6 = {
            "match_id": match["id"],
            "to_user_id": user2_id,
            "stars": 6
        }
        response_6 = await async_client.post(
            "/api/v1/ratings",
            json=rating_data_6,
            headers=headers
        )
        assert response_6.status_code in [400, 422]
    
    @pytest.mark.asyncio
    async def test_get_user_ratings_success(
        self,
        async_client: AsyncClient,
        completed_match: dict
    ):
        """
        ✅ Get user ratings successfully
        Arrange: User with ratings
        Act: GET /ratings/users/{id}
        Assert: 200, list of ratings returned
        """
        match = completed_match["match"]
        user1_token = completed_match["user1_token"]
        user2_token = completed_match["user2_token"]
        
        # Get user IDs
        user2_response = await async_client.get(
            "/api/v1/users/me",
            headers={"Authorization": f"Bearer {user2_token}"}
        )
        user2_id = user2_response.json()["id"]
        
        # Create a rating
        rating_data = {
            "match_id": match["id"],
            "to_user_id": user2_id,
            "stars": 5
        }
        await async_client.post(
            "/api/v1/ratings",
            json=rating_data,
            headers={"Authorization": f"Bearer {user1_token}"}
        )
        
        # Get user2's ratings
        response = await async_client.get(
            f"/api/v1/ratings/users/{user2_id}",
            headers={"Authorization": f"Bearer {user1_token}"}
        )
        
        assert response.status_code == 200
        ratings = response.json()
        assert isinstance(ratings, list)
        assert len(ratings) > 0
        assert ratings[0]["to_user_id"] == user2_id
        assert ratings[0]["stars"] == 5

