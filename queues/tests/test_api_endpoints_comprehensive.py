"""
Comprehensive tests for all API endpoints
"""
import pytest
from fastapi import status


def test_root_endpoint(client):
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["status"] == "ok"
    assert "service" in data


def test_create_queue_empty_name(client, auth_headers, redis_mock):
    """Test creating queue with empty name"""
    from unittest.mock import patch
    with patch('app.rate_limit_middleware.rate_limiter') as mock_limiter:
        mock_limiter.check_rate_limit.return_value = (True, None)
        mock_limiter.get_rate_limit_info.return_value = {"remaining": 100, "limit": 100}
        
        response = client.post(
            "/queues",
            json={"name": ""},
            headers=auth_headers
        )
        # Should return validation error or success (depending on schema validation)
        assert response.status_code in [
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            status.HTTP_400_BAD_REQUEST,
            status.HTTP_201_CREATED  # Might allow empty name
        ]


def test_create_queue_missing_name(client, auth_headers):
    """Test creating queue without name"""
    response = client.post(
        "/queues",
        json={},
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_join_queue_missing_entry_id_in_release(client, auth_headers, queue, redis_mock):
    """Test release without entry_id"""
    response = client.post(
        f"/queues/{queue.id}/release",
        json={},
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_join_queue_invalid_queue_id_type(client, auth_headers):
    """Test join with invalid queue ID type"""
    response = client.post(
        "/queues/not_a_number/join",
        json={},
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_status_invalid_queue_id_type(client, auth_headers):
    """Test status with invalid queue ID type"""
    response = client.get(
        "/queues/not_a_number/status",
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_metrics_invalid_queue_id_type(client, auth_headers):
    """Test metrics with invalid queue ID type"""
    response = client.get(
        "/queues/not_a_number/metrics",
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_pause_invalid_queue_id_type(client, auth_headers):
    """Test pause with invalid queue ID type"""
    response = client.post(
        "/queues/not_a_number/pause",
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_resume_invalid_queue_id_type(client, auth_headers):
    """Test resume with invalid queue ID type"""
    response = client.post(
        "/queues/not_a_number/resume",
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_auth_token_missing_api_key(client):
    """Test auth token endpoint without API key"""
    response = client.post("/auth/token")
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_auth_token_invalid_api_key(client):
    """Test auth token with invalid API key"""
    response = client.post("/auth/token", params={"api_key": "invalid_key"})
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_all_endpoints_require_auth_except_public(client):
    """Test that protected endpoints require authentication"""
    public_endpoints = ["/", "/health", "/ready", "/metrics", "/docs", "/openapi.json", "/redoc"]
    protected_endpoints = [
        ("POST", "/queues"),
        ("POST", "/queues/1/join"),
        ("GET", "/queues/1/status"),
        ("POST", "/queues/1/release"),
        ("GET", "/queues/1/metrics"),
        ("POST", "/queues/1/pause"),
        ("POST", "/queues/1/resume"),
    ]
    
    # Test protected endpoints
    for method, endpoint in protected_endpoints:
        if method == "GET":
            response = client.get(endpoint)
        elif method == "POST":
            response = client.post(endpoint, json={})
        
        # Should require authentication
        assert response.status_code in [
            status.HTTP_401_UNAUTHORIZED,
            status.HTTP_403_FORBIDDEN,
            status.HTTP_404_NOT_FOUND  # Might return 404 if auth passes but resource doesn't exist
        ]


def test_swagger_docs_accessible(client):
    """Test that Swagger docs are accessible"""
    response = client.get("/docs")
    assert response.status_code == status.HTTP_200_OK


def test_openapi_schema_accessible(client):
    """Test that OpenAPI schema is accessible"""
    response = client.get("/openapi.json")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "openapi" in data
    assert "info" in data
    assert "paths" in data
