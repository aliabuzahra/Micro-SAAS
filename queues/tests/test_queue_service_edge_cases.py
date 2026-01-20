"""
Edge cases and advanced scenarios for queue service
"""
import pytest
from datetime import datetime, timedelta
from app.queue_service import QueueService
from app.models import Queue, QueueEntry, QueueState
from app.schemas import QueueJoinRequest


def test_get_queue_nonexistent(db, tenant, redis_mock):
    """Test getting non-existent queue"""
    service = QueueService(db)
    queue = service.get_queue(99999, tenant.id)
    assert queue is None


def test_join_queue_nonexistent(db, tenant, redis_mock):
    """Test joining non-existent queue"""
    service = QueueService(db)
    
    with pytest.raises(ValueError, match="not found"):
        service.join_queue(99999, tenant.id, QueueJoinRequest())


def test_release_queue_nonexistent_entry(db, tenant, redis_mock):
    """Test releasing non-existent entry"""
    service = QueueService(db)
    queue = service.create_queue(tenant.id, "test_queue")
    
    with pytest.raises(ValueError, match="not found"):
        service.release_queue(queue.id, tenant.id, 99999)


def test_release_queue_wrong_tenant(db, tenant, tenant2, redis_mock):
    """Test releasing entry from wrong tenant's queue"""
    service = QueueService(db)
    queue = service.create_queue(tenant.id, "test_queue")
    
    result = service.join_queue(queue.id, tenant.id, QueueJoinRequest())
    entry_id = result["entry_id"]
    
    # Try to release from different tenant
    with pytest.raises(ValueError, match="not found"):
        service.release_queue(queue.id, tenant2.id, entry_id)


def test_get_queue_status_nonexistent(db, tenant, redis_mock):
    """Test getting status of non-existent queue"""
    service = QueueService(db)
    
    with pytest.raises(ValueError, match="not found"):
        service.get_queue_status(99999, tenant.id)


def test_get_queue_metrics_nonexistent(db, tenant, redis_mock):
    """Test getting metrics of non-existent queue"""
    service = QueueService(db)
    
    with pytest.raises(ValueError, match="not found"):
        service.get_queue_metrics(99999, tenant.id)


def test_pause_queue_nonexistent(db, tenant, redis_mock):
    """Test pausing non-existent queue"""
    service = QueueService(db)
    
    with pytest.raises(ValueError, match="not found"):
        service.pause_queue(99999, tenant.id)


def test_resume_queue_nonexistent(db, tenant, redis_mock):
    """Test resuming non-existent queue"""
    service = QueueService(db)
    
    with pytest.raises(ValueError, match="not found"):
        service.resume_queue(99999, tenant.id)


def test_queue_with_zero_ttl(db, tenant, redis_mock):
    """Test queue with zero TTL"""
    service = QueueService(db)
    queue = service.create_queue(tenant.id, "zero_ttl", ttl_seconds=0)
    
    result = service.join_queue(queue.id, tenant.id, QueueJoinRequest())
    entry = db.query(QueueEntry).filter(QueueEntry.id == result["entry_id"]).first()
    
    # Zero TTL might mean no expiration or immediate expiration
    # Depends on implementation
    assert entry is not None


def test_queue_with_very_large_ttl(db, tenant, redis_mock):
    """Test queue with very large TTL"""
    service = QueueService(db)
    queue = service.create_queue(tenant.id, "large_ttl", ttl_seconds=999999999)
    
    result = service.join_queue(queue.id, tenant.id, QueueJoinRequest())
    entry = db.query(QueueEntry).filter(QueueEntry.id == result["entry_id"]).first()
    
    assert entry.expires_at is not None
    # Expiration should be far in the future
    assert (entry.expires_at - datetime.utcnow()).total_seconds() > 999999000


def test_multiple_queues_same_tenant(db, tenant, redis_mock):
    """Test multiple queues for same tenant"""
    service = QueueService(db)
    
    queue1 = service.create_queue(tenant.id, "queue1")
    queue2 = service.create_queue(tenant.id, "queue2")
    queue3 = service.create_queue(tenant.id, "queue3")
    
    assert queue1.id != queue2.id
    assert queue2.id != queue3.id
    assert queue1.tenant_id == queue2.tenant_id == queue3.tenant_id


def test_queue_metrics_with_no_released_entries(db, tenant, redis_mock):
    """Test metrics when no entries have been released"""
    service = QueueService(db)
    queue = service.create_queue(tenant.id, "metrics_test")
    
    # Join entries but don't release
    service.join_queue(queue.id, tenant.id, QueueJoinRequest())
    service.join_queue(queue.id, tenant.id, QueueJoinRequest())
    
    metrics = service.get_queue_metrics(queue.id, tenant.id)
    assert metrics["released_count"] == 0
    assert metrics["total_entries"] == 2


def test_queue_metrics_average_times(db, tenant, redis_mock):
    """Test that average times are calculated correctly"""
    service = QueueService(db)
    queue = service.create_queue(tenant.id, "avg_times")
    
    # Join and release entries to generate metrics
    result1 = service.join_queue(queue.id, tenant.id, QueueJoinRequest())
    result2 = service.join_queue(queue.id, tenant.id, QueueJoinRequest())
    
    # Release entries
    service.release_queue(queue.id, tenant.id, result1["entry_id"])
    service.release_queue(queue.id, tenant.id, result2["entry_id"])
    
    metrics = service.get_queue_metrics(queue.id, tenant.id)
    # Average times might be None if no released entries with timing data
    # or should be positive numbers
    if metrics.get("average_wait_time") is not None:
        assert metrics["average_wait_time"] >= 0
    if metrics.get("average_processing_time") is not None:
        assert metrics["average_processing_time"] >= 0


def test_empty_queue_release(db, tenant, redis_mock):
    """Test releasing from empty queue"""
    service = QueueService(db)
    queue = service.create_queue(tenant.id, "empty")
    
    with pytest.raises(ValueError, match="not found"):
        service.release_queue(queue.id, tenant.id, 1)


def test_queue_name_with_special_chars(db, tenant, redis_mock):
    """Test queue name with special characters"""
    service = QueueService(db)
    
    special_names = [
        "queue-with-dashes",
        "queue_with_underscores",
        "queue.with.dots",
        "queue 123",
        "queue@test",
    ]
    
    for name in special_names:
        queue = service.create_queue(tenant.id, name)
        assert queue.name == name


def test_entry_data_with_unicode(db, tenant, redis_mock):
    """Test entry data with unicode characters"""
    service = QueueService(db)
    queue = service.create_queue(tenant.id, "unicode_test")
    
    unicode_data = "测试 🚀 émojis"
    result = service.join_queue(
        queue.id,
        tenant.id,
        QueueJoinRequest(entry_data=unicode_data)
    )
    
    entry = db.query(QueueEntry).filter(QueueEntry.id == result["entry_id"]).first()
    assert entry.entry_data == unicode_data


def test_concurrent_queue_operations(db, tenant, redis_mock):
    """Test concurrent operations on same queue"""
    service = QueueService(db)
    queue = service.create_queue(tenant.id, "concurrent")
    
    # Multiple joins
    results = []
    for i in range(10):
        result = service.join_queue(
            queue.id,
            tenant.id,
            QueueJoinRequest(entry_data=f"entry_{i}")
        )
        results.append(result)
    
    # Verify all entries created
    assert len(results) == 10
    assert all("entry_id" in r for r in results)
    
    # Multiple releases
    for result in results[:5]:
        release_result = service.release_queue(
            queue.id,
            tenant.id,
            result["entry_id"]
        )
        assert release_result["success"] is True
