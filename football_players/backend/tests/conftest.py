"""
Pytest configuration and fixtures for testing FastAPI application
"""
import pytest
import asyncio
from typing import AsyncGenerator, Generator
from httpx import AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.config import settings
from app.main import app
from app.models.user import User
from app.models.venue import Venue
from app.models.match import Match, MatchPlayer, MatchStatus
from app.models.rating import Rating
from app.core.security import get_password_hash
from datetime import datetime, timedelta
import json

# Use SQLite in-memory database for testing
TEST_DATABASE_URL = "sqlite:///:memory:"

# Create test engine with StaticPool for SQLite
test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    """
    Create a fresh database session for each test.
    Creates tables, yields session, then drops tables.
    """
    # Create tables
    Base.metadata.create_all(bind=test_engine)
    
    # Create session
    session = TestingSessionLocal()
    
    try:
        yield session
    finally:
        session.close()
        # Drop all tables after test
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def override_get_db(db_session: Session):
    """
    Override the get_db dependency to use test database.
    """
    def _get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = _get_db
    yield
    app.dependency_overrides.clear()


@pytest.fixture
async def async_client(override_get_db) -> AsyncGenerator[AsyncClient, None]:
    """
    Create an async HTTP client for testing FastAPI endpoints.
    """
    from httpx import ASGITransport
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture
def test_user_data():
    """Test user data for registration/login"""
    return {
        "name": "Test User",
        "email": "test@example.com",
        "password": "testpassword123",
        "city": "Test City",
        "otp": "123456"
    }


@pytest.fixture
def test_user_2_data():
    """Second test user data"""
    return {
        "name": "Test User 2",
        "email": "test2@example.com",
        "password": "testpassword123",
        "city": "Test City 2",
        "otp": "123456"
    }


@pytest.fixture
def test_user_3_data():
    """Third test user data"""
    return {
        "name": "Test User 3",
        "email": "test3@example.com",
        "password": "testpassword123",
        "city": "Test City 3",
        "otp": "123456"
    }


@pytest.fixture
async def registered_user(async_client: AsyncClient, test_user_data: dict) -> dict:
    """
    Register a user and return user data with token.
    """
    response = await async_client.post("/api/v1/auth/register", json=test_user_data)
    assert response.status_code == 200
    token_data = response.json()
    
    return {
        **test_user_data,
        "token": token_data["access_token"],
        "id": None  # Will be set when we fetch user profile
    }


@pytest.fixture
async def registered_user_2(async_client: AsyncClient, test_user_2_data: dict) -> dict:
    """Register second user"""
    response = await async_client.post("/api/v1/auth/register", json=test_user_2_data)
    assert response.status_code == 200
    token_data = response.json()
    
    return {
        **test_user_2_data,
        "token": token_data["access_token"]
    }


@pytest.fixture
async def registered_user_3(async_client: AsyncClient, test_user_3_data: dict) -> dict:
    """Register third user"""
    response = await async_client.post("/api/v1/auth/register", json=test_user_3_data)
    assert response.status_code == 200
    token_data = response.json()
    
    return {
        **test_user_3_data,
        "token": token_data["access_token"]
    }


@pytest.fixture
async def auth_headers(registered_user: dict) -> dict:
    """Get authorization headers for authenticated requests"""
    return {"Authorization": f"Bearer {registered_user['token']}"}


@pytest.fixture
async def auth_headers_user_2(registered_user_2: dict) -> dict:
    """Get authorization headers for second user"""
    return {"Authorization": f"Bearer {registered_user_2['token']}"}


@pytest.fixture
async def auth_headers_user_3(registered_user_3: dict) -> dict:
    """Get authorization headers for third user"""
    return {"Authorization": f"Bearer {registered_user_3['token']}"}


@pytest.fixture
def test_venue_data():
    """Test venue data"""
    return {
        "name": "Test Stadium",
        "city": "Test City",
        "location": {"lat": 51.5074, "lng": -0.1278}
    }


@pytest.fixture
async def created_venue(
    async_client: AsyncClient,
    auth_headers: dict,
    test_venue_data: dict
) -> dict:
    """Create a venue and return venue data"""
    response = await async_client.post(
        "/api/v1/venues",
        json=test_venue_data,
        headers=auth_headers
    )
    assert response.status_code == 201
    return response.json()


@pytest.fixture
def test_match_data():
    """Test match data"""
    return {
        "city": "Test City",
        "location": {"lat": 51.5074, "lng": -0.1278},
        "date_time": (datetime.utcnow() + timedelta(days=1)).isoformat(),
        "required_players": 10
    }


@pytest.fixture
async def created_match(
    async_client: AsyncClient,
    auth_headers: dict,
    test_match_data: dict
) -> dict:
    """Create a match and return match data"""
    response = await async_client.post(
        "/api/v1/matches",
        json=test_match_data,
        headers=auth_headers
    )
    assert response.status_code == 201
    return response.json()


@pytest.fixture
async def completed_match(
    async_client: AsyncClient,
    auth_headers: dict,
    registered_user: dict,
    registered_user_2: dict,
    registered_user_3: dict,
    test_match_data: dict
) -> dict:
    """
    Create a match, add players, and mark as completed.
    Returns match data and user info.
    """
    # Create match
    match_response = await async_client.post(
        "/api/v1/matches",
        json={**test_match_data, "required_players": 3},
        headers=auth_headers
    )
    assert match_response.status_code == 201
    match = match_response.json()
    
    # Get user IDs
    user1_response = await async_client.get(
        "/api/v1/users/me",
        headers=auth_headers
    )
    user1_id = user1_response.json()["id"]
    
    # User 2 joins
    headers_2 = {"Authorization": f"Bearer {registered_user_2['token']}"}
    await async_client.post(
        f"/api/v1/matches/{match['id']}/join",
        headers=headers_2
    )
    
    # Get user2 ID
    user2_response = await async_client.get(
        "/api/v1/users/me",
        headers=headers_2
    )
    user2_id = user2_response.json()["id"]
    
    # User 3 joins
    headers_3 = {"Authorization": f"Bearer {registered_user_3['token']}"}
    await async_client.post(
        f"/api/v1/matches/{match['id']}/join",
        headers=headers_3
    )
    
    # Get user3 ID
    user3_response = await async_client.get(
        "/api/v1/users/me",
        headers=headers_3
    )
    user3_id = user3_response.json()["id"]
    
    # Mark as completed
    complete_response = await async_client.post(
        f"/api/v1/matches/{match['id']}/complete",
        headers=auth_headers
    )
    assert complete_response.status_code == 200
    
    # Get updated match
    updated_match = complete_response.json()
    
    return {
        "match": updated_match,
        "user1_id": user1_id,
        "user2_id": user2_id,
        "user3_id": user3_id,
        "user1_token": registered_user["token"],
        "user2_token": registered_user_2["token"],
        "user3_token": registered_user_3["token"]
    }


# Event loop fixture for async tests
@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

