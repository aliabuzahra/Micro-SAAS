"""
Subscription plan configuration and limits
"""
from typing import Dict, Optional
from app.models import SubscriptionPlan


class PlanLimits:
    """Limits for each subscription plan"""
    
    def __init__(
        self,
        max_queues: Optional[int],
        max_joins_per_month: int,
        max_status_per_month: int,
        max_releases_per_month: int,
        rate_limit_per_minute: int,
        support_level: str = "none",
        metrics_retention_days: int = 7,
        max_webhooks: int = 0,
        sla_uptime: Optional[float] = None
    ):
        self.max_queues = max_queues  # None means unlimited
        self.max_joins_per_month = max_joins_per_month
        self.max_status_per_month = max_status_per_month
        self.max_releases_per_month = max_releases_per_month
        self.rate_limit_per_minute = rate_limit_per_minute
        self.support_level = support_level
        self.metrics_retention_days = metrics_retention_days
        self.max_webhooks = max_webhooks
        self.sla_uptime = sla_uptime


# Plan configurations
PLAN_LIMITS: Dict[SubscriptionPlan, PlanLimits] = {
    SubscriptionPlan.FREE: PlanLimits(
        max_queues=5,
        max_joins_per_month=1000,
        max_status_per_month=10000,
        max_releases_per_month=500,
        rate_limit_per_minute=50,
        support_level="none",
        metrics_retention_days=7,
        max_webhooks=0,
        sla_uptime=None
    ),
    SubscriptionPlan.STARTER: PlanLimits(
        max_queues=20,
        max_joins_per_month=10000,
        max_status_per_month=100000,
        max_releases_per_month=5000,
        rate_limit_per_minute=200,
        support_level="email",
        metrics_retention_days=30,
        max_webhooks=5,
        sla_uptime=None
    ),
    SubscriptionPlan.PROFESSIONAL: PlanLimits(
        max_queues=100,
        max_joins_per_month=100000,
        max_status_per_month=1000000,
        max_releases_per_month=50000,
        rate_limit_per_minute=1000,
        support_level="priority",
        metrics_retention_days=90,
        max_webhooks=50,
        sla_uptime=99.5
    ),
    SubscriptionPlan.ENTERPRISE: PlanLimits(
        max_queues=None,  # Unlimited
        max_joins_per_month=-1,  # -1 means unlimited
        max_status_per_month=-1,
        max_releases_per_month=-1,
        rate_limit_per_minute=10000,
        support_level="24/7",
        metrics_retention_days=365,
        max_webhooks=-1,  # Unlimited
        sla_uptime=99.9
    )
}


# Pricing configuration
PLAN_PRICING: Dict[SubscriptionPlan, Dict[str, float]] = {
    SubscriptionPlan.FREE: {
        "monthly": 0.0,
        "annual": 0.0
    },
    SubscriptionPlan.STARTER: {
        "monthly": 29.0,
        "annual": 278.4  # 20% discount
    },
    SubscriptionPlan.PROFESSIONAL: {
        "monthly": 99.0,
        "annual": 950.4  # 20% discount
    },
    SubscriptionPlan.ENTERPRISE: {
        "monthly": 499.0,
        "annual": 4790.4  # 20% discount
    }
}


# Usage-based pricing (for overage)
USAGE_PRICING = {
    "join": 0.001,  # $0.001 per join
    "release": 0.0005,  # $0.0005 per release
    "status": 0.0001,  # $0.0001 per status check
    "queue_created": 0.01  # $0.01 per queue creation
}


def get_plan_limits(plan: SubscriptionPlan) -> PlanLimits:
    """Get limits for a subscription plan"""
    return PLAN_LIMITS.get(plan, PLAN_LIMITS[SubscriptionPlan.FREE])


def get_plan_price(plan: SubscriptionPlan, billing_period: str = "monthly") -> float:
    """Get price for a subscription plan"""
    return PLAN_PRICING.get(plan, {}).get(billing_period, 0.0)


def get_usage_price(metric_type: str) -> float:
    """Get price for a usage metric"""
    return USAGE_PRICING.get(metric_type, 0.0)


def is_unlimited(limit: int) -> bool:
    """Check if a limit is unlimited (-1 means unlimited)"""
    return limit == -1
