"""
Error handling and edge cases tests
"""
import pytest
from fastapi import status
from app.models import QueueEntry, QueueState


def test_invalid_queue_id_format(client, auth_headers):
    """Test handling of invalid queue ID format"""
    # Try with non-numeric ID
    response = client.get(
        "/queues/invalid/status",
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_missing_required_fields(client, auth_headers):
    """Test handling of missing required fields"""
    # Create queue without name
    response = client.post(
        "/queues",
        json={},
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_invalid_json(client, auth_headers):
    """Test handling of invalid JSON"""
    response = client.post(
        "/queues",
        data="invalid json",
        headers={**auth_headers, "Content-Type": "application/json"}
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_release_expired_entry(client, auth_headers, db, redis_mock):
    """Test releasing an expired entry"""
    from unittest.mock import patch
    with patch('app.rate_limit_middleware.rate_limiter') as mock_limiter:
        mock_limiter.check_rate_limit.return_value = (True, None)
        mock_limiter.get_rate_limit_info.return_value = {"remaining": 100, "limit": 100}
        
        # Create queue
        queue_response = client.post(
            "/queues",
            json={"name": "expired_test"},
            headers=auth_headers
        )
        queue_id = queue_response.json()["id"]
        
        # Create and expire entry manually
        entry = QueueEntry(
            queue_id=queue_id,
            state=QueueState.EXPIRED
        )
        db.add(entry)
        db.commit()
        db.refresh(entry)
        
        # Try to release expired entry
        response = client.post(
            f"/queues/{queue_id}/release",
            json={"entry_id": entry.id},
            headers=auth_headers
        )
        # Should return 400 (bad request) or 404 (not found) depending on implementation
        assert response.status_code in [status.HTTP_400_BAD_REQUEST, status.HTTP_404_NOT_FOUND]


def test_release_entry_wrong_queue(client, auth_headers, redis_mock):
    """Test releasing entry from wrong queue"""
    # Create two queues
    queue1_response = client.post(
        "/queues",
        json={"name": "queue1"},
        headers=auth_headers
    )
    queue1_id = queue1_response.json()["id"]
    
    queue2_response = client.post(
        "/queues",
        json={"name": "queue2"},
        headers=auth_headers
    )
    queue2_id = queue2_response.json()["id"]
    
    # Join queue1
    join_response = client.post(
        f"/queues/{queue1_id}/join",
        json={},
        headers=auth_headers
    )
    entry_id = join_response.json()["entry_id"]
    
    # Try to release from queue2
    response = client.post(
        f"/queues/{queue2_id}/release",
        json={"entry_id": entry_id},
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_empty_queue_status(client, auth_headers, redis_mock):
    """Test getting status of empty queue"""
    # Create queue
    queue_response = client.post(
        "/queues",
        json={"name": "empty_queue"},
        headers=auth_headers
    )
    queue_id = queue_response.json()["id"]
    
    # Get status
    response = client.get(
        f"/queues/{queue_id}/status",
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["total_entries"] == 0
    assert data["waiting_count"] == 0
    assert data["active_count"] == 0
    assert data["next_entry_id"] is None


def test_empty_queue_metrics(client, auth_headers, redis_mock):
    """Test getting metrics of empty queue"""
    # Create queue
    queue_response = client.post(
        "/queues",
        json={"name": "empty_metrics"},
        headers=auth_headers
    )
    queue_id = queue_response.json()["id"]
    
    # Get metrics
    response = client.get(
        f"/queues/{queue_id}/metrics",
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["total_entries"] == 0
    assert data["released_count"] == 0
    assert data["expired_count"] == 0


def test_very_long_queue_name(client, auth_headers):
    """Test handling of very long queue name"""
    long_name = "a" * 1000  # Very long name
    
    response = client.post(
        "/queues",
        json={"name": long_name},
        headers=auth_headers
    )
    # Should either succeed or return validation error, not crash
    assert response.status_code in [
        status.HTTP_201_CREATED,
        status.HTTP_422_UNPROCESSABLE_ENTITY
    ]


def test_negative_ttl(client, auth_headers):
    """Test handling of negative TTL"""
    response = client.post(
        "/queues",
        json={"name": "negative_ttl", "ttl_seconds": -100},
        headers=auth_headers
    )
    # Should either accept (and handle) or reject
    assert response.status_code in [
        status.HTTP_201_CREATED,
        status.HTTP_422_UNPROCESSABLE_ENTITY
    ]


def test_very_large_ttl(client, auth_headers):
    """Test handling of very large TTL"""
    response = client.post(
        "/queues",
        json={"name": "large_ttl", "ttl_seconds": 999999999},
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_201_CREATED


def test_special_characters_in_entry_data(client, auth_headers, redis_mock):
    """Test handling of special characters in entry_data"""
    queue_response = client.post(
        "/queues",
        json={"name": "special_chars"},
        headers=auth_headers
    )
    queue_id = queue_response.json()["id"]
    
    special_data = '{"key": "value", "unicode": "测试", "emoji": "🚀"}'
    
    response = client.post(
        f"/queues/{queue_id}/join",
        json={"entry_data": special_data},
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_200_OK


def test_concurrent_release_same_entry(client, auth_headers, redis_mock):
    """Test concurrent release of same entry"""
    # Create queue and join
    queue_response = client.post(
        "/queues",
        json={"name": "concurrent_release"},
        headers=auth_headers
    )
    queue_id = queue_response.json()["id"]
    
    join_response = client.post(
        f"/queues/{queue_id}/join",
        json={},
        headers=auth_headers
    )
    entry_id = join_response.json()["entry_id"]
    
    # Release first time
    release1 = client.post(
        f"/queues/{queue_id}/release",
        json={"entry_id": entry_id},
        headers=auth_headers
    )
    assert release1.status_code == status.HTTP_200_OK
    
    # Release second time (should handle gracefully)
    release2 = client.post(
        f"/queues/{queue_id}/release",
        json={"entry_id": entry_id},
        headers=auth_headers
    )
    assert release2.status_code == status.HTTP_200_OK
    assert "already released" in release2.json()["message"]
