from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from decimal import Decimal
from app.models import QueueState, SubscriptionPlan, SubscriptionStatus, InvoiceStatus, UsageMetricType


class TenantCreate(BaseModel):
    name: str


class TenantResponse(BaseModel):
    id: int
    name: str
    api_key: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class QueueCreate(BaseModel):
    name: str
    ttl_seconds: Optional[int] = Field(None, description="Time to live in seconds. None means no expiration")


class QueueResponse(BaseModel):
    id: int
    tenant_id: int
    name: str
    ttl_seconds: Optional[int]
    is_paused: bool
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class QueueJoinRequest(BaseModel):
    entry_data: Optional[str] = Field(None, description="Optional metadata for the queue entry")


class QueueJoinResponse(BaseModel):
    entry_id: int
    position: int
    estimated_wait_time: Optional[int] = Field(None, description="Estimated wait time in seconds")


class QueueStatusResponse(BaseModel):
    queue_id: int
    name: str
    total_entries: int
    waiting_count: int
    active_count: int
    is_paused: bool
    next_entry_id: Optional[int]


class QueueReleaseRequest(BaseModel):
    entry_id: int


class QueueReleaseResponse(BaseModel):
    success: bool
    message: str


class QueueMetricsResponse(BaseModel):
    queue_id: int
    total_entries: int
    waiting_count: int
    active_count: int
    released_count: int
    expired_count: int
    average_wait_time: Optional[float]
    average_processing_time: Optional[float]


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# Subscription Schemas
class SubscriptionResponse(BaseModel):
    id: int
    tenant_id: int
    plan_type: SubscriptionPlan
    status: SubscriptionStatus
    current_period_start: datetime
    current_period_end: datetime
    stripe_subscription_id: Optional[str] = None
    stripe_customer_id: Optional[str] = None
    cancel_at_period_end: bool
    cancelled_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class SubscriptionUpdate(BaseModel):
    plan_type: Optional[SubscriptionPlan] = None
    cancel_at_period_end: Optional[bool] = None


class UsageSummaryResponse(BaseModel):
    plan: str
    status: str
    period_start: str
    period_end: str
    usage: Dict[str, Dict[str, Optional[int]]]
    limits: Dict[str, Optional[float]]


class UsageTrackingResponse(BaseModel):
    id: int
    tenant_id: int
    metric_type: UsageMetricType
    count: int
    period_start: datetime
    period_end: datetime
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class InvoiceResponse(BaseModel):
    id: int
    tenant_id: int
    amount: Decimal
    currency: str
    status: InvoiceStatus
    stripe_invoice_id: Optional[str] = None
    stripe_payment_intent_id: Optional[str] = None
    period_start: datetime
    period_end: datetime
    paid_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# Stripe Schemas
class CheckoutSessionRequest(BaseModel):
    plan_type: SubscriptionPlan
    billing_period: str = Field(default="monthly", pattern="^(monthly|annual)$")


class CheckoutSessionResponse(BaseModel):
    session_id: str
    url: str


class PortalSessionResponse(BaseModel):
    url: str


class SubscriptionUpdateRequest(BaseModel):
    plan_type: SubscriptionPlan
    prorate: bool = Field(default=True, description="Whether to prorate the subscription change")


class SubscriptionCancelRequest(BaseModel):
    cancel_at_period_end: bool = Field(
        default=True,
        description="If true, cancel at period end. If false, cancel immediately."
    )

