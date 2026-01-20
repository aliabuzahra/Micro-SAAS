"""
Service for tracking and managing usage limits
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, func as sql_func
from app.models import (
    Tenant, Subscription, UsageTracking, UsageMetricType,
    SubscriptionPlan, SubscriptionStatus
)
from app.subscription_config import get_plan_limits, is_unlimited


class UsageService:
    """Service for tracking usage and checking limits"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_or_create_subscription(self, tenant_id: int) -> Subscription:
        """Get subscription for tenant, create FREE if doesn't exist"""
        subscription = self.db.query(Subscription).filter(
            Subscription.tenant_id == tenant_id
        ).first()
        
        if not subscription:
            # Create default FREE subscription
            now = datetime.utcnow()
            subscription = Subscription(
                tenant_id=tenant_id,
                plan_type=SubscriptionPlan.FREE,
                status=SubscriptionStatus.ACTIVE,
                current_period_start=now,
                current_period_end=now + timedelta(days=30)
            )
            self.db.add(subscription)
            self.db.commit()
            self.db.refresh(subscription)
        
        return subscription
    
    def get_current_usage(self, tenant_id: int, metric_type: UsageMetricType) -> int:
        """Get current usage for a metric type in the current billing period"""
        subscription = self.get_or_create_subscription(tenant_id)
        
        # Get current period usage
        usage = self.db.query(UsageTracking).filter(
            and_(
                UsageTracking.tenant_id == tenant_id,
                UsageTracking.metric_type == metric_type,
                UsageTracking.period_start >= subscription.current_period_start,
                UsageTracking.period_end <= subscription.current_period_end
            )
        ).first()
        
        return usage.count if usage else 0
    
    def get_total_usage_for_period(
        self,
        tenant_id: int,
        metric_type: UsageMetricType,
        period_start: datetime,
        period_end: datetime
    ) -> int:
        """Get total usage for a specific period"""
        usage = self.db.query(
            sql_func.sum(UsageTracking.count)
        ).filter(
            and_(
                UsageTracking.tenant_id == tenant_id,
                UsageTracking.metric_type == metric_type,
                UsageTracking.period_start >= period_start,
                UsageTracking.period_end <= period_end
            )
        ).scalar()
        
        return int(usage) if usage else 0
    
    def track_usage(
        self,
        tenant_id: int,
        metric_type: UsageMetricType,
        count: int = 1
    ) -> UsageTracking:
        """Track usage for a tenant"""
        subscription = self.get_or_create_subscription(tenant_id)
        
        # Get or create usage tracking for current period
        now = datetime.utcnow()
        usage = self.db.query(UsageTracking).filter(
            and_(
                UsageTracking.tenant_id == tenant_id,
                UsageTracking.metric_type == metric_type,
                UsageTracking.period_start >= subscription.current_period_start,
                UsageTracking.period_end <= subscription.current_period_end
            )
        ).first()
        
        if not usage:
            usage = UsageTracking(
                tenant_id=tenant_id,
                metric_type=metric_type,
                count=0,
                period_start=subscription.current_period_start,
                period_end=subscription.current_period_end
            )
            self.db.add(usage)
        
        usage.count += count
        usage.updated_at = now
        self.db.commit()
        self.db.refresh(usage)
        
        return usage
    
    def check_limit(
        self,
        tenant_id: int,
        metric_type: UsageMetricType
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if tenant has exceeded limit for a metric type
        Returns: (is_allowed, error_message)
        """
        subscription = self.get_or_create_subscription(tenant_id)
        
        # Check if subscription is active
        if subscription.status != SubscriptionStatus.ACTIVE:
            return False, "Subscription is not active. Please renew your subscription."
        
        # Get plan limits
        limits = get_plan_limits(subscription.plan_type)
        
        # Get current usage
        current_usage = self.get_current_usage(tenant_id, metric_type)
        
        # Check limits based on metric type
        if metric_type == UsageMetricType.JOIN:
            max_limit = limits.max_joins_per_month
            if not is_unlimited(max_limit) and current_usage >= max_limit:
                return False, f"Join limit exceeded ({current_usage}/{max_limit}). Please upgrade your plan."
        
        elif metric_type == UsageMetricType.STATUS:
            max_limit = limits.max_status_per_month
            if not is_unlimited(max_limit) and current_usage >= max_limit:
                return False, f"Status check limit exceeded ({current_usage}/{max_limit}). Please upgrade your plan."
        
        elif metric_type == UsageMetricType.RELEASE:
            max_limit = limits.max_releases_per_month
            if not is_unlimited(max_limit) and current_usage >= max_limit:
                return False, f"Release limit exceeded ({current_usage}/{max_limit}). Please upgrade your plan."
        
        elif metric_type == UsageMetricType.QUEUE_CREATED:
            max_limit = limits.max_queues
            if max_limit is not None and current_usage >= max_limit:
                return False, f"Queue limit exceeded ({current_usage}/{max_limit}). Please upgrade your plan."
        
        return True, None
    
    def get_usage_summary(self, tenant_id: int) -> Dict:
        """Get usage summary for a tenant"""
        subscription = self.get_or_create_subscription(tenant_id)
        limits = get_plan_limits(subscription.plan_type)
        
        return {
            "plan": subscription.plan_type.value,
            "status": subscription.status.value,
            "period_start": subscription.current_period_start.isoformat(),
            "period_end": subscription.current_period_end.isoformat(),
            "usage": {
                "joins": {
                    "current": self.get_current_usage(tenant_id, UsageMetricType.JOIN),
                    "limit": limits.max_joins_per_month if not is_unlimited(limits.max_joins_per_month) else None
                },
                "status": {
                    "current": self.get_current_usage(tenant_id, UsageMetricType.STATUS),
                    "limit": limits.max_status_per_month if not is_unlimited(limits.max_status_per_month) else None
                },
                "releases": {
                    "current": self.get_current_usage(tenant_id, UsageMetricType.RELEASE),
                    "limit": limits.max_releases_per_month if not is_unlimited(limits.max_releases_per_month) else None
                },
                "queues": {
                    "current": self.get_current_usage(tenant_id, UsageMetricType.QUEUE_CREATED),
                    "limit": limits.max_queues
                }
            },
            "limits": {
                "rate_limit_per_minute": limits.rate_limit_per_minute,
                "support_level": limits.support_level,
                "metrics_retention_days": limits.metrics_retention_days,
                "max_webhooks": limits.max_webhooks if not is_unlimited(limits.max_webhooks) else None,
                "sla_uptime": limits.sla_uptime
            }
        }
    
    def reset_usage_for_new_period(self, tenant_id: int):
        """Reset usage tracking for a new billing period"""
        subscription = self.get_or_create_subscription(tenant_id)
        
        # Delete old usage records
        self.db.query(UsageTracking).filter(
            and_(
                UsageTracking.tenant_id == tenant_id,
                UsageTracking.period_end < subscription.current_period_start
            )
        ).delete()
        
        self.db.commit()
    
    def update_subscription_plan(
        self,
        tenant_id: int,
        new_plan: SubscriptionPlan,
        reset_usage: bool = False
    ) -> Subscription:
        """Update subscription plan (called after Stripe update)"""
        subscription = self.get_or_create_subscription(tenant_id)
        
        old_plan = subscription.plan_type
        subscription.plan_type = new_plan
        
        # If upgrading and reset_usage is True, reset current period usage
        if reset_usage and new_plan != old_plan:
            # Reset usage for current period
            self.db.query(UsageTracking).filter(
                and_(
                    UsageTracking.tenant_id == tenant_id,
                    UsageTracking.period_start >= subscription.current_period_start,
                    UsageTracking.period_end <= subscription.current_period_end
                )
            ).update({"count": 0})
        
        self.db.commit()
        self.db.refresh(subscription)
        
        return subscription
