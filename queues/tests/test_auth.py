import pytest
from fastapi import status
from app.models import Tenant


def test_create_token_success(client, tenant):
    """Test successful token creation"""
    response = client.post("/auth/token", params={"api_key": tenant.api_key})
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_create_token_invalid_api_key(client):
    """Test token creation with invalid API key"""
    response = client.post("/auth/token", params={"api_key": "invalid_key"})
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_protected_endpoint_without_token(client):
    """Test accessing protected endpoint without token"""
    response = client.post("/queues", json={"name": "test"})
    assert response.status_code == status.HTTP_403_FORBIDDEN


def test_protected_endpoint_with_invalid_token(client):
    """Test accessing protected endpoint with invalid token"""
    headers = {"Authorization": "Bearer invalid_token"}
    response = client.post("/queues", json={"name": "test"}, headers=headers)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_protected_endpoint_with_valid_token(client, auth_headers):
    """Test accessing protected endpoint with valid token"""
    response = client.post("/queues", json={"name": "test"}, headers=auth_headers)
    assert response.status_code == status.HTTP_201_CREATED

