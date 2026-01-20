import pytest
from app.models import Tenant, Queue, QueueEntry, QueueState


def test_tenant_creation(db):
    """Test tenant model creation"""
    tenant = Tenant(name="test_tenant", api_key="test_key")
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    
    assert tenant.id is not None
    assert tenant.name == "test_tenant"
    assert tenant.api_key == "test_key"


def test_queue_creation(db, tenant):
    """Test queue model creation"""
    queue = Queue(tenant_id=tenant.id, name="test_queue", ttl_seconds=3600)
    db.add(queue)
    db.commit()
    db.refresh(queue)
    
    assert queue.id is not None
    assert queue.name == "test_queue"
    assert queue.tenant_id == tenant.id
    assert queue.ttl_seconds == 3600
    assert queue.is_paused is False


def test_queue_entry_creation(db, tenant):
    """Test queue entry model creation"""
    queue = Queue(tenant_id=tenant.id, name="test_queue")
    db.add(queue)
    db.commit()
    db.refresh(queue)
    
    entry = QueueEntry(
        queue_id=queue.id,
        entry_data="test_data",
        state=QueueState.WAITING
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    
    assert entry.id is not None
    assert entry.queue_id == queue.id
    assert entry.entry_data == "test_data"
    assert entry.state == QueueState.WAITING


def test_queue_state_enum():
    """Test queue state enum values"""
    assert QueueState.WAITING == "WAITING"
    assert QueueState.ACTIVE == "ACTIVE"
    assert QueueState.RELEASED == "RELEASED"
    assert QueueState.EXPIRED == "EXPIRED"


def test_tenant_queue_relationship(db):
    """Test tenant-queue relationship"""
    tenant = Tenant(name="test_tenant", api_key="test_key")
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    
    queue1 = Queue(tenant_id=tenant.id, name="queue1")
    queue2 = Queue(tenant_id=tenant.id, name="queue2")
    db.add_all([queue1, queue2])
    db.commit()
    
    db.refresh(tenant)
    assert len(tenant.queues) == 2


def test_queue_entry_relationship(db, tenant):
    """Test queue-entry relationship"""
    queue = Queue(tenant_id=tenant.id, name="test_queue")
    db.add(queue)
    db.commit()
    db.refresh(queue)
    
    entry1 = QueueEntry(queue_id=queue.id, state=QueueState.WAITING)
    entry2 = QueueEntry(queue_id=queue.id, state=QueueState.WAITING)
    db.add_all([entry1, entry2])
    db.commit()
    
    db.refresh(queue)
    assert len(queue.entries) == 2

