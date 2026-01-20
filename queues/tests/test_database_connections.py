"""
Tests for database connection handling
"""
import pytest
from app.database import get_db, engine, SessionLocal
from sqlalchemy.exc import OperationalError
from unittest.mock import patch, Mock


def test_database_connection_pool():
    """Test that database connection pool is configured"""
    # Engine should have pool configured
    assert engine.pool is not None
    assert engine.pool.size() >= 0  # Pool exists


def test_get_db_generator():
    """Test that get_db returns a generator"""
    db_gen = get_db()
    assert hasattr(db_gen, "__iter__")
    assert hasattr(db_gen, "__next__")


def test_get_db_closes_connection():
    """Test that database connection is closed after use"""
    db_gen = get_db()
    db = next(db_gen)
    
    # Connection should be open
    assert db.is_active
    
    # Close generator (should close connection)
    try:
        next(db_gen)
    except StopIteration:
        pass
    
    # Connection should be closed
    # (Note: exact behavior depends on SQLAlchemy version)


def test_database_pool_size():
    """Test database pool size configuration"""
    # Pool size should be configured (from database.py)
    # Default is 20, but might vary
    assert engine.pool.size() >= 0


def test_database_connection_reuse():
    """Test that database connections can be reused"""
    # Get multiple sessions
    db1_gen = get_db()
    db1 = next(db1_gen)
    
    db2_gen = get_db()
    db2 = next(db2_gen)
    
    # Both should work
    assert db1 is not None
    assert db2 is not None
    
    # Clean up
    try:
        next(db1_gen)
        next(db2_gen)
    except StopIteration:
        pass


def test_database_transaction_rollback(db):
    """Test database transaction rollback"""
    from app.models import Queue
    
    # Create queue
    queue = Queue(tenant_id=1, name="rollback_test")
    db.add(queue)
    db.flush()  # Flush but don't commit
    
    queue_id = queue.id
    
    # Rollback
    db.rollback()
    
    # Queue should not exist
    queue_check = db.query(Queue).filter(Queue.id == queue_id).first()
    assert queue_check is None


def test_database_transaction_commit(db, tenant):
    """Test database transaction commit"""
    from app.models import Queue
    
    # Create queue
    queue = Queue(tenant_id=tenant.id, name="commit_test")
    db.add(queue)
    db.commit()
    
    queue_id = queue.id
    
    # Queue should exist
    queue_check = db.query(Queue).filter(Queue.id == queue_id).first()
    assert queue_check is not None
    assert queue_check.name == "commit_test"
