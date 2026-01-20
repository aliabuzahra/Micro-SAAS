from datetime import datetime, timedelta
from typing import Optional, List, Dict
from sqlalchemy.orm import Session
from sqlalchemy import and_
import redis
from app.models import Queue, QueueEntry, QueueState, UsageMetricType
from app.redis_client import get_redis
from app.schemas import QueueJoinRequest
from app.usage_service import UsageService
from app.metrics import (
    queue_operations, queue_entry_operations, queue_wait_time,
    queue_processing_time, queue_size, queue_length, join_rate, release_rate
)


class QueueService:
    """Service for managing queue operations"""
    
    def __init__(self, db: Session):
        self.db = db
        self.redis = get_redis()
        self.usage_service = UsageService(db)
    
    def _get_redis_queue_key(self, queue_id: int) -> str:
        """Get Redis key for queue waiting list"""
        return f"queue:{queue_id}:waiting"
    
    def _get_redis_active_key(self, queue_id: int) -> str:
        """Get Redis key for active entries"""
        return f"queue:{queue_id}:active"
    
    def _get_redis_position_key(self, queue_id: int, entry_id: int) -> str:
        """Get Redis key for entry position"""
        return f"queue:{queue_id}:entry:{entry_id}:position"
    
    def create_queue(self, tenant_id: int, name: str, ttl_seconds: Optional[int] = None) -> Queue:
        """Create a new queue"""
        # Check queue limit
        is_allowed, error_msg = self.usage_service.check_limit(tenant_id, UsageMetricType.QUEUE_CREATED)
        if not is_allowed:
            raise ValueError(error_msg)
        
        queue = Queue(
            tenant_id=tenant_id,
            name=name,
            ttl_seconds=ttl_seconds,
            is_paused=False
        )
        self.db.add(queue)
        self.db.commit()
        self.db.refresh(queue)
        
        # Track usage
        self.usage_service.track_usage(tenant_id, UsageMetricType.QUEUE_CREATED, 1)
        
        queue_operations.labels(operation='create', queue_id=str(queue.id)).inc()
        return queue
    
    def get_queue(self, queue_id: int, tenant_id: int) -> Optional[Queue]:
        """Get queue by ID, ensuring tenant ownership"""
        return self.db.query(Queue).filter(
            and_(Queue.id == queue_id, Queue.tenant_id == tenant_id)
        ).first()
    
    def join_queue(self, queue_id: int, tenant_id: int, request: QueueJoinRequest) -> Dict:
        """Join a queue (FIFO ordering)"""
        # Check join limit
        is_allowed, error_msg = self.usage_service.check_limit(tenant_id, UsageMetricType.JOIN)
        if not is_allowed:
            raise ValueError(error_msg)
        
        queue = self.get_queue(queue_id, tenant_id)
        if not queue:
            raise ValueError("Queue not found")
        
        if queue.is_paused:
            raise ValueError("Queue is paused")
        
        # Create queue entry
        expires_at = None
        if queue.ttl_seconds:
            expires_at = datetime.utcnow() + timedelta(seconds=queue.ttl_seconds)
        
        entry = QueueEntry(
            queue_id=queue_id,
            entry_data=request.entry_data,
            state=QueueState.WAITING,
            expires_at=expires_at
        )
        self.db.add(entry)
        self.db.commit()
        self.db.refresh(entry)
        
        # Add to Redis waiting list (FIFO)
        redis_key = self._get_redis_queue_key(queue_id)
        active_key = self._get_redis_active_key(queue_id)
        
        # Check if queue is empty (no active entries)
        active_count = self.redis.scard(active_key)
        
        if active_count == 0:
            # First entry - activate immediately
            entry.state = QueueState.ACTIVE
            entry.joined_at = datetime.utcnow()
            self.db.commit()
            self.redis.sadd(active_key, entry.id)
            position = 0  # Active entries don't have a position in waiting list
        else:
            # Add to waiting list
            position = self.redis.rpush(redis_key, entry.id)
            # Store position
            position_key = self._get_redis_position_key(queue_id, entry.id)
            self.redis.set(position_key, position)
            
            # Set expiration if TTL is set
            if queue.ttl_seconds:
                self.redis.expire(redis_key, queue.ttl_seconds)
                self.redis.expire(position_key, queue.ttl_seconds)
        
        # Update metrics
        queue_operations.labels(operation='join', queue_id=str(queue_id)).inc()
        join_rate.labels(queue_id=str(queue_id)).inc()
        if entry.state == QueueState.ACTIVE:
            queue_entry_operations.labels(operation='join', state='ACTIVE').inc()
            queue_size.labels(queue_id=str(queue_id), state='active').inc()
        else:
            queue_entry_operations.labels(operation='join', state='WAITING').inc()
            queue_size.labels(queue_id=str(queue_id), state='waiting').set(position)
        
        # Update queue_length (waiting + active)
        waiting_count = self.redis.llen(redis_key) if entry.state != QueueState.ACTIVE else self.redis.llen(redis_key)
        active_count = self.redis.scard(active_key)
        queue_length.labels(queue_id=str(queue_id)).set(waiting_count + active_count)
        
        # Track usage
        self.usage_service.track_usage(tenant_id, UsageMetricType.JOIN, 1)
        
        return {
            "entry_id": entry.id,
            "position": position if position > 0 else 0,
            "estimated_wait_time": None  # Could calculate based on active entries
        }
    
    def release_queue(self, queue_id: int, tenant_id: int, entry_id: int) -> Dict:
        """Release an entry from the queue (move to next waiting entry)"""
        # Check release limit
        is_allowed, error_msg = self.usage_service.check_limit(tenant_id, UsageMetricType.RELEASE)
        if not is_allowed:
            raise ValueError(error_msg)
        
        queue = self.get_queue(queue_id, tenant_id)
        if not queue:
            raise ValueError("Queue not found")
        
        entry = self.db.query(QueueEntry).filter(
            and_(
                QueueEntry.id == entry_id,
                QueueEntry.queue_id == queue_id
            )
        ).first()
        
        if not entry:
            raise ValueError("Entry not found")
        
        if entry.state == QueueState.RELEASED:
            return {"success": True, "message": "Entry already released"}
        
        if entry.state == QueueState.EXPIRED:
            raise ValueError("Entry has expired")
        
        # Calculate metrics before state change
        wait_time = None
        processing_time = None
        if entry.joined_at:
            wait_time = (datetime.utcnow() - entry.joined_at).total_seconds()
        if entry.created_at:
            processing_time = (datetime.utcnow() - entry.created_at).total_seconds()
        
        # Update entry state
        entry.state = QueueState.RELEASED
        entry.released_at = datetime.utcnow()
        self.db.commit()
        
        # Remove from Redis active list if present
        active_key = self._get_redis_active_key(queue_id)
        self.redis.srem(active_key, entry_id)
        
        # Remove from waiting list if present
        waiting_key = self._get_redis_queue_key(queue_id)
        self.redis.lrem(waiting_key, 0, entry_id)
        
        # Remove position key
        position_key = self._get_redis_position_key(queue_id, entry_id)
        self.redis.delete(position_key)
        
        # Update metrics
        queue_operations.labels(operation='release', queue_id=str(queue_id)).inc()
        release_rate.labels(queue_id=str(queue_id)).inc()
        queue_entry_operations.labels(operation='release', state='RELEASED').inc()
        queue_size.labels(queue_id=str(queue_id), state='active').dec()
        if wait_time is not None:
            queue_wait_time.labels(queue_id=str(queue_id)).observe(wait_time)
        if processing_time is not None:
            queue_processing_time.labels(queue_id=str(queue_id)).observe(processing_time)
        
        # Update queue_length after release
        waiting_count = self.redis.llen(waiting_key)
        active_count = self.redis.scard(active_key)
        queue_length.labels(queue_id=str(queue_id)).set(waiting_count + active_count)
        
        # Activate next waiting entry (FIFO)
        next_entry_id = self.redis.lpop(waiting_key)
        if next_entry_id:
            next_entry = self.db.query(QueueEntry).filter(QueueEntry.id == int(next_entry_id)).first()
            if next_entry and next_entry.state == QueueState.WAITING:
                next_entry.state = QueueState.ACTIVE
                next_entry.joined_at = datetime.utcnow()
                self.db.commit()
                
                # Add to active set
                self.redis.sadd(active_key, next_entry.id)
                queue_entry_operations.labels(operation='activate', state='ACTIVE').inc()
                queue_size.labels(queue_id=str(queue_id), state='active').inc()
                queue_size.labels(queue_id=str(queue_id), state='waiting').dec()
                
                # Update queue_length after activation
                waiting_count = self.redis.llen(waiting_key)
                active_count = self.redis.scard(active_key)
                queue_length.labels(queue_id=str(queue_id)).set(waiting_count + active_count)
        
        # Track usage
        self.usage_service.track_usage(tenant_id, UsageMetricType.RELEASE, 1)
        
        return {"success": True, "message": "Entry released and next entry activated"}
    
    def get_queue_status(self, queue_id: int, tenant_id: int) -> Dict:
        """Get current status of the queue"""
        # Check status limit
        is_allowed, error_msg = self.usage_service.check_limit(tenant_id, UsageMetricType.STATUS)
        if not is_allowed:
            raise ValueError(error_msg)
        
        queue = self.get_queue(queue_id, tenant_id)
        if not queue:
            raise ValueError("Queue not found")
        
        # Track usage
        self.usage_service.track_usage(tenant_id, UsageMetricType.STATUS, 1)
        
        # Get counts from Redis for real-time data
        waiting_key = self._get_redis_queue_key(queue_id)
        active_key = self._get_redis_active_key(queue_id)
        
        waiting_count = self.redis.llen(waiting_key)
        active_count = self.redis.scard(active_key)
        
        # Get next entry ID
        next_entry_id = None
        if waiting_count > 0:
            next_entry_id = self.redis.lindex(waiting_key, 0)
            if next_entry_id:
                next_entry_id = int(next_entry_id)
        
        # Get total from database
        total_entries = self.db.query(QueueEntry).filter(QueueEntry.queue_id == queue_id).count()
        
        # Update metrics
        queue_size.labels(queue_id=str(queue_id), state='waiting').set(waiting_count)
        queue_size.labels(queue_id=str(queue_id), state='active').set(active_count)
        queue_length.labels(queue_id=str(queue_id)).set(waiting_count + active_count)
        
        return {
            "queue_id": queue.id,
            "name": queue.name,
            "total_entries": total_entries,
            "waiting_count": waiting_count,
            "active_count": active_count,
            "is_paused": queue.is_paused,
            "next_entry_id": next_entry_id
        }
    
    def get_queue_metrics(self, queue_id: int, tenant_id: int) -> Dict:
        """Get metrics for a queue"""
        queue = self.get_queue(queue_id, tenant_id)
        if not queue:
            raise ValueError("Queue not found")
        
        # Get real-time counts from Redis
        waiting_key = self._get_redis_queue_key(queue_id)
        active_key = self._get_redis_active_key(queue_id)
        
        waiting_count = self.redis.llen(waiting_key)
        active_count = self.redis.scard(active_key)
        
        # Get counts from database
        entries = self.db.query(QueueEntry).filter(QueueEntry.queue_id == queue_id).all()
        
        total_entries = len(entries)
        released_count = sum(1 for e in entries if e.state == QueueState.RELEASED)
        expired_count = sum(1 for e in entries if e.state == QueueState.EXPIRED)
        
        # Calculate average wait time (for released entries)
        released_entries = [e for e in entries if e.state == QueueState.RELEASED and e.joined_at]
        avg_wait_time = None
        if released_entries:
            wait_times = [
                (e.released_at - e.joined_at).total_seconds()
                for e in released_entries
                if e.released_at and e.joined_at
            ]
            if wait_times:
                avg_wait_time = sum(wait_times) / len(wait_times)
        
        # Calculate average processing time
        avg_processing_time = None
        if released_entries:
            processing_times = [
                (e.released_at - e.created_at).total_seconds()
                for e in released_entries
                if e.released_at
            ]
            if processing_times:
                avg_processing_time = sum(processing_times) / len(processing_times)
        
        return {
            "queue_id": queue.id,
            "total_entries": total_entries,
            "waiting_count": waiting_count,
            "active_count": active_count,
            "released_count": released_count,
            "expired_count": expired_count,
            "average_wait_time": avg_wait_time,
            "average_processing_time": avg_processing_time
        }
    
    def pause_queue(self, queue_id: int, tenant_id: int) -> Queue:
        """Pause a queue"""
        queue = self.get_queue(queue_id, tenant_id)
        if not queue:
            raise ValueError("Queue not found")
        
        queue.is_paused = True
        self.db.commit()
        self.db.refresh(queue)
        return queue
    
    def resume_queue(self, queue_id: int, tenant_id: int) -> Queue:
        """Resume a paused queue"""
        queue = self.get_queue(queue_id, tenant_id)
        if not queue:
            raise ValueError("Queue not found")
        
        queue.is_paused = False
        self.db.commit()
        self.db.refresh(queue)
        return queue
    
    def process_expired_entries(self):
        """Background task to process expired entries"""
        now = datetime.utcnow()
        expired_entries = self.db.query(QueueEntry).filter(
            and_(
                QueueEntry.state.in_([QueueState.WAITING, QueueState.ACTIVE]),
                QueueEntry.expires_at < now
            )
        ).all()
        
        for entry in expired_entries:
            entry.state = QueueState.EXPIRED
            # Remove from Redis
            waiting_key = self._get_redis_queue_key(entry.queue_id)
            active_key = self._get_redis_active_key(entry.queue_id)
            position_key = self._get_redis_position_key(entry.queue_id, entry.id)
            
            self.redis.lrem(waiting_key, 0, entry.id)
            self.redis.srem(active_key, entry.id)
            self.redis.delete(position_key)
            
            # Update metrics
            queue_entry_operations.labels(operation='expire', state='EXPIRED').inc()
        
        self.db.commit()

