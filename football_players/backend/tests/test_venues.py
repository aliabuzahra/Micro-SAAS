"""
Test cases for venue endpoints
Tests: create venue, assign to match, fetch stats, no booking/payment logic
"""
import pytest
from httpx import AsyncClient


class TestVenueCreation:
    """Test venue creation"""
    
    @pytest.mark.asyncio
    async def test_create_venue_success(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        test_venue_data: dict
    ):
        """
        ✅ Create venue successfully
        Arrange: Valid venue data
        Act: POST /venues
        Assert: 201, venue created
        """
        response = await async_client.post(
            "/api/v1/venues",
            json=test_venue_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == test_venue_data["name"]
        assert data["city"] == test_venue_data["city"]
        assert data["location"]["lat"] == test_venue_data["location"]["lat"]
        assert data["location"]["lng"] == test_venue_data["location"]["lng"]
        assert data["is_active"] is True
    
    @pytest.mark.asyncio
    async def test_get_venue_by_id_success(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        created_venue: dict
    ):
        """
        ✅ Get venue by ID
        Arrange: Venue exists
        Act: GET /venues/{id}
        Assert: 200, venue data returned
        """
        response = await async_client.get(
            f"/api/v1/venues/{created_venue['id']}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == created_venue["id"]
        assert data["name"] == created_venue["name"]


class TestVenueAssignment:
    """Test venue assignment to matches"""
    
    @pytest.mark.asyncio
    async def test_assign_venue_to_match_success(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        created_venue: dict,
        test_match_data: dict
    ):
        """
        ✅ Assign venue to match
        Arrange: Venue and match data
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
    
    @pytest.mark.asyncio
    async def test_assign_nonexistent_venue_fails(
        self,
        async_client: AsyncClient,
        auth_headers: dict,
        test_match_data: dict
    ):
        """
        ❌ Assign nonexistent venue fails
        Arrange: Invalid venue_id
        Act: POST /matches with invalid venue_id
        Assert: 404, venue not found
        """
        match_data = {**test_match_data, "venue_id": 99999}
        
        response = await async_client.post(
            "/api/v1/matches",
            json=match_data,
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "venue" in response.json()["detail"].lower()


class TestVenueStats:
    """Test venue statistics"""
    
    @pytest.mark.asyncio
    async def test_fetch_venue_stats_success(
        self,
        async_client: AsyncClient,
        created_venue: dict,
        auth_headers: dict,
        test_match_data: dict
    ):
        """
        ✅ Fetch venue stats
        Arrange: Venue with matches
        Act: GET /venues/{id}/stats
        Assert: 200, stats returned with matches, players, peak times
        """
        # Create matches at this venue
        match_data = {**test_match_data, "venue_id": created_venue["id"]}
        
        # Create 2 matches
        match1 = await async_client.post(
            "/api/v1/matches",
            json=match_data,
            headers=auth_headers
        )
        assert match1.status_code == 201
        
        match2 = await async_client.post(
            "/api/v1/matches",
            json=match_data,
            headers=auth_headers
        )
        assert match2.status_code == 201
        
        # Get venue stats
        response = await async_client.get(
            f"/api/v1/venues/{created_venue['id']}/stats",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        stats = response.json()
        assert stats["venue_id"] == created_venue["id"]
        assert stats["total_matches"] >= 2
        assert stats["total_players"] >= 1
        assert "peak_times" in stats
        assert isinstance(stats["peak_times"], list)
    
    @pytest.mark.asyncio
    async def test_venue_stats_for_nonexistent_venue_fails(
        self,
        async_client: AsyncClient,
        auth_headers: dict
    ):
        """
        ❌ Get stats for nonexistent venue fails
        Arrange: Invalid venue_id
        Act: GET /venues/{id}/stats
        Assert: 404, venue not found
        """
        response = await async_client.get(
            "/api/v1/venues/99999/stats",
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "venue" in response.json()["detail"].lower()


class TestVenueNoBookingPayment:
    """Test that venues have no booking or payment logic"""
    
    @pytest.mark.asyncio
    async def test_venue_has_no_booking_endpoints(
        self,
        async_client: AsyncClient,
        created_venue: dict
    ):
        """
        ❌ Ensure venue has no booking logic
        Arrange: Venue exists
        Act: Try to access booking endpoints (should not exist)
        Assert: 404, endpoint not found
        """
        # These endpoints should not exist
        booking_endpoints = [
            f"/api/v1/venues/{created_venue['id']}/book",
            f"/api/v1/venues/{created_venue['id']}/bookings",
            f"/api/v1/venues/{created_venue['id']}/availability"
        ]
        
        for endpoint in booking_endpoints:
            response = await async_client.post(endpoint, json={})
            assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_venue_has_no_payment_endpoints(
        self,
        async_client: AsyncClient,
        created_venue: dict
    ):
        """
        ❌ Ensure venue has no payment logic
        Arrange: Venue exists
        Act: Try to access payment endpoints (should not exist)
        Assert: 404, endpoint not found
        """
        # These endpoints should not exist
        payment_endpoints = [
            f"/api/v1/venues/{created_venue['id']}/pay",
            f"/api/v1/venues/{created_venue['id']}/payment",
            f"/api/v1/venues/{created_venue['id']}/checkout"
        ]
        
        for endpoint in payment_endpoints:
            response = await async_client.post(endpoint, json={})
            assert response.status_code == 404

