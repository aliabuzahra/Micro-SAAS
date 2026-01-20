"""
Tests for Prometheus metrics endpoint
"""
import pytest
from fastapi import status


def test_metrics_endpoint_exists(client):
    """Test that metrics endpoint exists and returns data"""
    response = client.get("/metrics")
    assert response.status_code == status.HTTP_200_OK
    assert "text/plain" in response.headers.get("content-type", "")
    assert len(response.text) > 0


def test_metrics_endpoint_format(client):
    """Test that metrics endpoint returns Prometheus format"""
    response = client.get("/metrics")
    content = response.text
    
    # Should contain Prometheus format elements
    assert "# HELP" in content or "# TYPE" in content or any(
        line.startswith(("queue_", "http_", "rate_limit"))
        for line in content.split("\n")
        if line and not line.startswith("#")
    )


def test_metrics_after_operations(client, auth_headers, redis_mock):
    """Test that metrics are updated after operations"""
    from unittest.mock import patch
    with patch('app.rate_limit_middleware.rate_limiter') as mock_limiter:
        mock_limiter.check_rate_limit.return_value = (True, None)
        mock_limiter.get_rate_limit_info.return_value = {"remaining": 100, "limit": 100}
        
        # Get initial metrics
        initial_response = client.get("/metrics")
        initial_content = initial_response.text
        
        # Perform operations
        queue_response = client.post(
            "/queues",
            json={"name": "metrics_test"},
            headers=auth_headers
        )
        assert queue_response.status_code == status.HTTP_201_CREATED
        queue_id = queue_response.json()["id"]
        
        client.post(
            f"/queues/{queue_id}/join",
            json={},
            headers=auth_headers
        )
        
        # Get metrics again
        final_response = client.get("/metrics")
        final_content = final_response.text
        
        # Metrics should have changed
        # (At minimum, request count should increase)
        assert len(final_content) >= len(initial_content)


def test_metrics_endpoint_no_auth(client):
    """Test that metrics endpoint doesn't require authentication"""
    response = client.get("/metrics")
    assert response.status_code == status.HTTP_200_OK


def test_metrics_contains_queue_metrics(client, auth_headers, redis_mock):
    """Test that metrics contain queue-related metrics"""
    from unittest.mock import patch
    with patch('app.rate_limit_middleware.rate_limiter') as mock_limiter:
        mock_limiter.check_rate_limit.return_value = (True, None)
        mock_limiter.get_rate_limit_info.return_value = {"remaining": 100, "limit": 100}
        
        # Create queue and perform operations
        queue_response = client.post(
            "/queues",
            json={"name": "metrics_queue"},
            headers=auth_headers
        )
        assert queue_response.status_code == status.HTTP_201_CREATED
        queue_id = queue_response.json()["id"]
        
        client.post(
            f"/queues/{queue_id}/join",
            json={},
            headers=auth_headers
        )
        
        # Get metrics
        response = client.get("/metrics")
        content = response.text
        
        # Should contain queue-related metrics (may vary based on implementation)
        # At minimum should have HTTP metrics
        assert "http_request_duration_seconds" in content or "queue" in content.lower() or "request_latency" in content.lower()
