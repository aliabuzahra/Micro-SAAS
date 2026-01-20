"""
Background tasks for the application
"""
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from app.database import SessionLocal
from app.queue_service import QueueService
from app.usage_service import UsageService
from app.models import Subscription, SubscriptionStatus
from app.logging_config import get_logger

logger = get_logger(__name__)

scheduler = BackgroundScheduler()


def process_expired_entries():
    """Process expired queue entries"""
    db: Session = SessionLocal()
    try:
        logger.info("Starting expired entries processing...")
        service = QueueService(db)
        service.process_expired_entries()
        logger.info("Expired entries processing completed")
    except Exception as e:
        logger.error(f"Error processing expired entries: {str(e)}", exc_info=True)
    finally:
        db.close()


def reset_usage_for_new_period():
    """Reset usage tracking for tenants with new billing periods"""
    db: Session = SessionLocal()
    try:
        logger.info("Starting usage reset for new periods...")
        usage_service = UsageService(db)
        
        # Get all active subscriptions
        subscriptions = db.query(Subscription).filter(
            Subscription.status == SubscriptionStatus.ACTIVE
        ).all()
        
        now = datetime.utcnow()
        reset_count = 0
        
        for subscription in subscriptions:
            # Check if period has ended
            if subscription.current_period_end <= now:
                # Reset usage for this tenant
                usage_service.reset_usage_for_new_period(subscription.tenant_id)
                
                # Update period dates (this should be done by Stripe webhook, but just in case)
                # We'll extend the period by 30 days as a fallback
                subscription.current_period_start = now
                subscription.current_period_end = now + timedelta(days=30)
                db.commit()
                reset_count += 1
                
                logger.info(
                    f"Reset usage for tenant {subscription.tenant_id}, "
                    f"new period: {subscription.current_period_start} to {subscription.current_period_end}"
                )
        
        logger.info(f"Usage reset completed for {reset_count} tenants")
    except Exception as e:
        logger.error(f"Error resetting usage: {str(e)}", exc_info=True)
        db.rollback()
    finally:
        db.close()


def start_background_tasks():
    """Start all background tasks"""
    if scheduler.running:
        logger.warning("Scheduler is already running")
        return
    
    # Process expired entries every 5 minutes
    scheduler.add_job(
        process_expired_entries,
        trigger=IntervalTrigger(minutes=5),
        id='process_expired_entries',
        name='Process Expired Queue Entries',
        replace_existing=True
    )
    
    # Reset usage at the start of each day (midnight UTC)
    scheduler.add_job(
        reset_usage_for_new_period,
        trigger=CronTrigger(hour=0, minute=0),  # Midnight UTC
        id='reset_usage_period',
        name='Reset Usage for New Period',
        replace_existing=True
    )
    
    scheduler.start()
    logger.info("Background tasks scheduler started")
    logger.info("  - Expired entries processing: every 5 minutes")
    logger.info("  - Usage reset: daily at midnight UTC")


def stop_background_tasks():
    """Stop all background tasks"""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Background tasks scheduler stopped")
    else:
        logger.warning("Scheduler is not running")
