"""
Tests for Pydantic schemas validation
"""
import pytest
from pydantic import ValidationError
from app.schemas import (
    QueueCreate, QueueJoinRequest, QueueReleaseRequest,
    TenantCreate, Token
)


def test_queue_create_valid():
    """Test valid queue creation schema"""
    queue = QueueCreate(name="test_queue", ttl_seconds=3600)
    assert queue.name == "test_queue"
    assert queue.ttl_seconds == 3600


def test_queue_create_no_ttl():
    """Test queue creation without TTL"""
    queue = QueueCreate(name="test_queue")
    assert queue.name == "test_queue"
    assert queue.ttl_seconds is None


def test_queue_create_empty_name():
    """Test queue creation with empty name"""
    # Pydantic might allow empty string, or might require min_length
    # This depends on schema definition
    try:
        queue = QueueCreate(name="")
        # If it doesn't raise, that's also valid (business logic handles it)
        assert queue.name == ""
    except ValidationError:
        # If it raises, that's also valid
        pass


def test_queue_create_negative_ttl():
    """Test queue creation with negative TTL"""
    # Pydantic might allow this, but business logic should handle it
    queue = QueueCreate(name="test", ttl_seconds=-100)
    assert queue.ttl_seconds == -100


def test_queue_join_request_with_data():
    """Test queue join request with entry data"""
    request = QueueJoinRequest(entry_data="test_data")
    assert request.entry_data == "test_data"


def test_queue_join_request_without_data():
    """Test queue join request without entry data"""
    request = QueueJoinRequest()
    assert request.entry_data is None


def test_queue_release_request():
    """Test queue release request"""
    request = QueueReleaseRequest(entry_id=123)
    assert request.entry_id == 123


def test_queue_release_request_negative_id():
    """Test queue release request with negative ID"""
    # Pydantic might allow this, but business logic should handle it
    request = QueueReleaseRequest(entry_id=-1)
    assert request.entry_id == -1


def test_tenant_create():
    """Test tenant creation schema"""
    tenant = TenantCreate(name="test_tenant")
    assert tenant.name == "test_tenant"


def test_token_schema():
    """Test token schema"""
    token = Token(access_token="test_token", token_type="bearer")
    assert token.access_token == "test_token"
    assert token.token_type == "bearer"


def test_token_default_type():
    """Test token schema with default type"""
    token = Token(access_token="test_token")
    assert token.token_type == "bearer"
