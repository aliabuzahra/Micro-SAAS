import redis
from app.config import settings
from typing import Optional
import json

redis_client: Optional[redis.ConnectionPool] = None
_redis_instance: Optional[redis.Redis] = None


def get_redis() -> redis.Redis:
    """Get Redis client instance with connection pooling for autoscaling"""
    global redis_client, _redis_instance
    if redis_client is None:
        # Create connection pool for better scaling
        redis_client = redis.ConnectionPool.from_url(
            settings.redis_url,
            decode_responses=True,
            max_connections=50,  # Max connections per process
            retry_on_timeout=True,
            socket_keepalive=True,
            socket_keepalive_options={}
        )
    
    if _redis_instance is None:
        _redis_instance = redis.Redis(connection_pool=redis_client)
    
    return _redis_instance


def close_redis():
    """Close Redis connection"""
    global redis_client
    if redis_client:
        redis_client.close()
        redis_client = None

