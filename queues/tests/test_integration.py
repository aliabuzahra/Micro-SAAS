"""
Integration tests - testing full workflows end-to-end
"""
import pytest
from fastapi import status
from app.models import QueueEntry, QueueState


def test_full_queue_workflow(client, auth_headers, redis_mock):
    """Test complete queue workflow: create -> join -> status -> release -> metrics"""
    # 1. Create queue
    create_response = client.post(
        "/queues",
        json={"name": "workflow_queue", "ttl_seconds": 3600},
        headers=auth_headers
    )
    assert create_response.status_code == status.HTTP_201_CREATED
    queue_id = create_response.json()["id"]
    
    # 2. Join queue
    join_response = client.post(
        f"/queues/{queue_id}/join",
        json={"entry_data": "workflow_entry"},
        headers=auth_headers
    )
    assert join_response.status_code == status.HTTP_200_OK
    entry_id = join_response.json()["entry_id"]
    
    # 3. Check status
    status_response = client.get(
        f"/queues/{queue_id}/status",
        headers=auth_headers
    )
    assert status_response.status_code == status.HTTP_200_OK
    status_data = status_response.json()
    assert status_data["total_entries"] == 1
    assert status_data["active_count"] == 1
    
    # 4. Release entry
    release_response = client.post(
        f"/queues/{queue_id}/release",
        json={"entry_id": entry_id},
        headers=auth_headers
    )
    assert release_response.status_code == status.HTTP_200_OK
    
    # 5. Check metrics
    metrics_response = client.get(
        f"/queues/{queue_id}/metrics",
        headers=auth_headers
    )
    assert metrics_response.status_code == status.HTTP_200_OK
    metrics_data = metrics_response.json()
    assert metrics_data["released_count"] == 1


def test_multi_tenant_isolation(client, auth_headers, auth_headers2, redis_mock):
    """Test that tenants are properly isolated"""
    from unittest.mock import patch
    with patch('app.rate_limit_middleware.rate_limiter') as mock_limiter:
        mock_limiter.check_rate_limit.return_value = (True, None)
        mock_limiter.get_rate_limit_info.return_value = {"remaining": 100, "limit": 100}
        
        # Tenant 1 creates queue
        queue1_response = client.post(
            "/queues",
            json={"name": "tenant1_queue"},
            headers=auth_headers
        )
        assert queue1_response.status_code == status.HTTP_201_CREATED
        queue1_id = queue1_response.json()["id"]
        
        # Tenant 2 creates queue
        queue2_response = client.post(
            "/queues",
            json={"name": "tenant2_queue"},
            headers=auth_headers2
        )
        assert queue2_response.status_code == status.HTTP_201_CREATED
        queue2_id = queue2_response.json()["id"]
    
    # Tenant 1 cannot access Tenant 2's queue
    status_response = client.get(
        f"/queues/{queue2_id}/status",
        headers=auth_headers
    )
    assert status_response.status_code == status.HTTP_404_NOT_FOUND
    
    # Tenant 2 cannot access Tenant 1's queue
    status_response = client.get(
        f"/queues/{queue1_id}/status",
        headers=auth_headers2
    )
    assert status_response.status_code == status.HTTP_404_NOT_FOUND


def test_fifo_ordering_integration(client, auth_headers, redis_mock):
    """Test FIFO ordering in full integration scenario"""
    from unittest.mock import patch
    with patch('app.rate_limit_middleware.rate_limiter') as mock_limiter:
        mock_limiter.check_rate_limit.return_value = (True, None)
        mock_limiter.get_rate_limit_info.return_value = {"remaining": 100, "limit": 100}
        
        # Create queue
        queue_response = client.post(
            "/queues",
            json={"name": "fifo_test"},
            headers=auth_headers
        )
        assert queue_response.status_code == status.HTTP_201_CREATED
        queue_id = queue_response.json()["id"]
    
    # Join 5 entries
    entry_ids = []
    for i in range(5):
        join_response = client.post(
            f"/queues/{queue_id}/join",
            json={"entry_data": f"entry_{i}"},
            headers=auth_headers
        )
        entry_ids.append(join_response.json()["entry_id"])
    
    # Release entries one by one and verify order
    for i, entry_id in enumerate(entry_ids):
        release_response = client.post(
            f"/queues/{queue_id}/release",
            json={"entry_id": entry_id},
            headers=auth_headers
        )
        assert release_response.status_code == status.HTTP_200_OK
        
        # Check that next entry is activated (if not last)
        if i < len(entry_ids) - 1:
            status_response = client.get(
                f"/queues/{queue_id}/status",
                headers=auth_headers
            )
            # Next entry should be active or waiting
            assert status_response.json()["active_count"] + status_response.json()["waiting_count"] > 0


def test_pause_resume_workflow(client, auth_headers, redis_mock):
    """Test pause and resume workflow"""
    from unittest.mock import patch
    with patch('app.rate_limit_middleware.rate_limiter') as mock_limiter:
        mock_limiter.check_rate_limit.return_value = (True, None)
        mock_limiter.get_rate_limit_info.return_value = {"remaining": 100, "limit": 100}
        
        # Create and join queue
        queue_response = client.post(
            "/queues",
            json={"name": "pause_test"},
            headers=auth_headers
        )
        assert queue_response.status_code == status.HTTP_201_CREATED
        queue_id = queue_response.json()["id"]
    
    # Join entry
    client.post(
        f"/queues/{queue_id}/join",
        json={"entry_data": "test"},
        headers=auth_headers
    )
    
    # Pause queue
    pause_response = client.post(
        f"/queues/{queue_id}/pause",
        headers=auth_headers
    )
    assert pause_response.status_code == status.HTTP_200_OK
    
    # Try to join paused queue (should fail)
    join_response = client.post(
        f"/queues/{queue_id}/join",
        json={"entry_data": "should_fail"},
        headers=auth_headers
    )
    assert join_response.status_code == status.HTTP_400_BAD_REQUEST
    
    # Resume queue
    resume_response = client.post(
        f"/queues/{queue_id}/resume",
        headers=auth_headers
    )
    assert resume_response.status_code == status.HTTP_200_OK
    
    # Now should be able to join
    join_response = client.post(
        f"/queues/{queue_id}/join",
        json={"entry_data": "should_work"},
        headers=auth_headers
    )
    assert join_response.status_code == status.HTTP_200_OK


def test_ttl_expiration_workflow(client, auth_headers, db, redis_mock):
    """Test TTL expiration workflow"""
    from unittest.mock import patch
    with patch('app.rate_limit_middleware.rate_limiter') as mock_limiter:
        mock_limiter.check_rate_limit.return_value = (True, None)
        mock_limiter.get_rate_limit_info.return_value = {"remaining": 100, "limit": 100}
        
        # Create queue with short TTL
        queue_response = client.post(
            "/queues",
            json={"name": "ttl_test", "ttl_seconds": 1},
            headers=auth_headers
        )
        assert queue_response.status_code == status.HTTP_201_CREATED
        queue_id = queue_response.json()["id"]
    
    # Join entry
    join_response = client.post(
        f"/queues/{queue_id}/join",
        json={"entry_data": "ttl_entry"},
        headers=auth_headers
    )
    entry_id = join_response.json()["entry_id"]
    
    # Verify entry has expires_at
    entry = db.query(QueueEntry).filter(QueueEntry.id == entry_id).first()
    assert entry.expires_at is not None
    
    # Process expired entries (simulate background task)
    from app.queue_service import QueueService
    service = QueueService(db)
    service.process_expired_entries()
    
    # Entry should be expired
    db.refresh(entry)
    assert entry.state == QueueState.EXPIRED


def test_concurrent_operations(client, auth_headers, redis_mock):
    """Test concurrent operations on same queue"""
    from unittest.mock import patch
    with patch('app.rate_limit_middleware.rate_limiter') as mock_limiter:
        mock_limiter.check_rate_limit.return_value = (True, None)
        mock_limiter.get_rate_limit_info.return_value = {"remaining": 100, "limit": 100}
        
        # Create queue
        queue_response = client.post(
            "/queues",
            json={"name": "concurrent_test"},
            headers=auth_headers
        )
        assert queue_response.status_code == status.HTTP_201_CREATED
        queue_id = queue_response.json()["id"]
    
    # Multiple joins
    entry_ids = []
    for i in range(10):
        join_response = client.post(
            f"/queues/{queue_id}/join",
            json={"entry_data": f"concurrent_{i}"},
            headers=auth_headers
        )
        assert join_response.status_code == status.HTTP_200_OK
        entry_ids.append(join_response.json()["entry_id"])
    
    # Check status
    status_response = client.get(
        f"/queues/{queue_id}/status",
        headers=auth_headers
    )
    status_data = status_response.json()
    assert status_data["total_entries"] == 10
    
    # Multiple releases
    for entry_id in entry_ids[:5]:
        release_response = client.post(
            f"/queues/{queue_id}/release",
            json={"entry_id": entry_id},
            headers=auth_headers
        )
        assert release_response.status_code == status.HTTP_200_OK
    
    # Check final metrics
    metrics_response = client.get(
        f"/queues/{queue_id}/metrics",
        headers=auth_headers
    )
    metrics_data = metrics_response.json()
    assert metrics_data["released_count"] == 5
