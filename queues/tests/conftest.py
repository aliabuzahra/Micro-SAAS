import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import redis
from app.database import Base, get_db
from app.main import app
from app.models import Tenant, Queue, QueueEntry
from app.auth import create_access_token
from app.redis_client import get_redis
import secrets


# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Create a fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """Create a test client"""
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture(scope="function", autouse=True)
def redis_mock(monkeypatch):
    """Mock Redis for testing"""
    try:
        import fakeredis
        fake_redis = fakeredis.FakeStrictRedis(decode_responses=True)
        
        def get_redis_mock():
            return fake_redis
        
        monkeypatch.setattr("app.redis_client.get_redis", get_redis_mock)
        monkeypatch.setattr("app.queue_service.get_redis", get_redis_mock)
        monkeypatch.setattr("app.rate_limit.get_redis", get_redis_mock)
        return fake_redis
    except ImportError:
        # If fakeredis is not available, use a mock
        from unittest.mock import MagicMock
        fake_redis = MagicMock()
        fake_redis.llen.return_value = 0
        fake_redis.scard.return_value = 0
        fake_redis.lindex.return_value = None
        fake_redis.rpush.return_value = 1
        fake_redis.lpop.return_value = None
        fake_redis.srem.return_value = 0
        fake_redis.lrem.return_value = 0
        fake_redis.sadd.return_value = 1
        fake_redis.set.return_value = True
        fake_redis.delete.return_value = 0
        fake_redis.expire.return_value = True
        fake_redis.zcard.return_value = 0
        fake_redis.zremrangebyscore.return_value = 0
        fake_redis.zadd.return_value = 0
        fake_redis.zrange.return_value = []
        fake_redis.ping.return_value = True
        
        def get_redis_mock():
            return fake_redis
        
        monkeypatch.setattr("app.redis_client.get_redis", get_redis_mock)
        monkeypatch.setattr("app.queue_service.get_redis", get_redis_mock)
        monkeypatch.setattr("app.rate_limit.get_redis", get_redis_mock)
        return fake_redis


@pytest.fixture
def tenant(db):
    """Create a test tenant"""
    api_key = secrets.token_urlsafe(32)
    tenant = Tenant(name="test_tenant", api_key=api_key)
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    return tenant


@pytest.fixture
def tenant2(db):
    """Create a second test tenant"""
    api_key = secrets.token_urlsafe(32)
    tenant = Tenant(name="test_tenant2", api_key=api_key)
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    return tenant


@pytest.fixture
def auth_headers(tenant):
    """Get auth headers for a tenant"""
    token = create_access_token(tenant.id)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def auth_headers2(tenant2):
    """Get auth headers for second tenant"""
    token = create_access_token(tenant2.id)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def queue(db, tenant):
    """Create a test queue"""
    queue = Queue(tenant_id=tenant.id, name="test_queue", ttl_seconds=None, is_paused=False)
    db.add(queue)
    db.commit()
    db.refresh(queue)
    return queue


@pytest.fixture
def queue_with_ttl(db, tenant):
    """Create a test queue with TTL"""
    queue = Queue(tenant_id=tenant.id, name="test_queue_ttl", ttl_seconds=3600, is_paused=False)
    db.add(queue)
    db.commit()
    db.refresh(queue)
    return queue



@pytest.fixture(scope="function")
def db_session(db):
    """Alias used by the Stripe tests"""
    return db
