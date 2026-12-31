from typing import List
from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response

from app.config import settings
from app.database import get_db, engine, Base
from app.models import Tenant
from app.schemas import (
    QueueCreate, QueueResponse, QueueJoinRequest, QueueJoinResponse,
    QueueStatusResponse, QueueReleaseRequest, QueueReleaseResponse,
    QueueMetricsResponse, Token, SubscriptionResponse, UsageSummaryResponse,
    InvoiceResponse, CheckoutSessionRequest, CheckoutSessionResponse,
    PortalSessionResponse, SubscriptionUpdateRequest, SubscriptionCancelRequest
)
from app.auth import get_current_tenant, create_access_token
from app.queue_service import QueueService
from app.usage_service import UsageService
from app.stripe_service import StripeService
from app.middleware import MetricsMiddleware
from app.rate_limit_middleware import RateLimitMiddleware
from app.auth_middleware import AuthExtractionMiddleware
from app.waf_middleware import WAFMiddleware
from app.logging_config import setup_logging, get_logger

# Setup logging
setup_logging()
logger = get_logger(__name__)

# Create tables - only in development/debug mode
# In production, use Alembic migrations instead
import os
if os.getenv("DEBUG", "False").lower() == "true" or settings.debug:
    Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name, debug=settings.debug)

# Middleware order matters:
# 1. WAF (security headers, IP forwarding)
# 2. Auth extraction (extract tenant_id for rate limiting)
# 3. Rate limiting (enforce limits based on tenant/IP)
# 4. Metrics (track all requests)
app.add_middleware(WAFMiddleware)
app.add_middleware(AuthExtractionMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(MetricsMiddleware)


@app.on_event("startup")
async def startup_event():
    """Initialize application"""
    logger.info("Application starting up...")
    logger.info(f"Environment: {'Development' if settings.debug else 'Production'}")
    logger.info(f"Database: {settings.database_url.split('@')[-1] if '@' in settings.database_url else 'configured'}")
    logger.info(f"Redis: {settings.redis_url}")
    
    # Start background tasks
    from app.background_tasks import start_background_tasks
    start_background_tasks()
    
    logger.info("Application started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Application shutting down...")
    
    # Stop background tasks
    from app.background_tasks import stop_background_tasks
    stop_background_tasks()
    
    from app.redis_client import close_redis
    close_redis()
    logger.info("Application shut down successfully")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "ok", "service": "Queue SaaS"}


@app.get("/health")
async def health_check():
    """Health check endpoint for Kubernetes liveness probe"""
    return {"status": "healthy"}


@app.get("/ready")
async def readiness_check():
    """Readiness check endpoint for Kubernetes readiness probe"""
    from app.redis_client import get_redis
    from app.database import engine
    
    # Check Redis connection
    try:
        redis_client = get_redis()
        redis_client.ping()
    except Exception:
        return JSONResponse({"status": "not_ready", "reason": "redis_unavailable"}, status_code=503)
    
    # Check database connection
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        return JSONResponse({"status": "not_ready", "reason": "database_unavailable"}, status_code=503)
    
    return {"status": "ready"}


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.post("/auth/token", response_model=Token)
async def create_token(api_key: str, db: Session = Depends(get_db)):
    """Create JWT token for tenant using API key"""
    tenant = db.query(Tenant).filter(Tenant.api_key == api_key).first()
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    
    access_token = create_access_token(tenant.id)
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/queues", response_model=QueueResponse, status_code=status.HTTP_201_CREATED)
async def create_queue(
    queue_data: QueueCreate,
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Create a new queue"""
    service = QueueService(db)
    try:
        queue = service.create_queue(
            tenant_id=tenant.id,
            name=queue_data.name,
            ttl_seconds=queue_data.ttl_seconds
        )
        return queue
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.post("/queues/{queue_id}/join", response_model=QueueJoinResponse)
async def join_queue(
    queue_id: int,
    request: QueueJoinRequest,
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Join a queue (FIFO ordering)"""
    service = QueueService(db)
    try:
        result = service.join_queue(queue_id, tenant.id, request)
        return QueueJoinResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND if str(e) == "Queue not found" else status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get("/queues/{queue_id}/status", response_model=QueueStatusResponse)
async def get_queue_status(
    queue_id: int,
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Get current status of the queue"""
    service = QueueService(db)
    try:
        status_data = service.get_queue_status(queue_id, tenant.id)
        return QueueStatusResponse(**status_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@app.post("/queues/{queue_id}/release", response_model=QueueReleaseResponse)
async def release_queue(
    queue_id: int,
    request: QueueReleaseRequest,
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Release an entry from the queue"""
    service = QueueService(db)
    try:
        result = service.release_queue(queue_id, tenant.id, request.entry_id)
        return QueueReleaseResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get("/queues/{queue_id}/metrics", response_model=QueueMetricsResponse)
async def get_queue_metrics(
    queue_id: int,
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Get metrics for a queue"""
    service = QueueService(db)
    try:
        metrics_data = service.get_queue_metrics(queue_id, tenant.id)
        return QueueMetricsResponse(**metrics_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@app.post("/queues/{queue_id}/pause")
async def pause_queue(
    queue_id: int,
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Pause a queue"""
    service = QueueService(db)
    try:
        queue = service.pause_queue(queue_id, tenant.id)
        return {"success": True, "message": "Queue paused", "queue": queue}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@app.post("/queues/{queue_id}/resume")
async def resume_queue(
    queue_id: int,
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Resume a paused queue"""
    service = QueueService(db)
    try:
        queue = service.resume_queue(queue_id, tenant.id)
        return {"success": True, "message": "Queue resumed", "queue": queue}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


# Subscription and Usage Endpoints
@app.get("/subscription", response_model=SubscriptionResponse)
async def get_subscription(
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Get current subscription for the tenant"""
    usage_service = UsageService(db)
    subscription = usage_service.get_or_create_subscription(tenant.id)
    return subscription


@app.get("/usage", response_model=UsageSummaryResponse)
async def get_usage_summary(
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Get usage summary for the tenant"""
    usage_service = UsageService(db)
    summary = usage_service.get_usage_summary(tenant.id)
    return summary


@app.get("/invoices", response_model=List[InvoiceResponse])
async def get_invoices(
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db),
    limit: int = 10,
    offset: int = 0
):
    """Get invoices for the tenant"""
    from app.models import Invoice
    invoices = db.query(Invoice).filter(
        Invoice.tenant_id == tenant.id
    ).order_by(Invoice.created_at.desc()).offset(offset).limit(limit).all()
    return invoices


# Stripe Endpoints
@app.post("/subscription/checkout", response_model=CheckoutSessionResponse)
async def create_checkout_session(
    request: CheckoutSessionRequest,
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Create Stripe Checkout session for subscription"""
    stripe_service = StripeService(db)
    try:
        result = stripe_service.create_checkout_session(
            tenant=tenant,
            plan_type=request.plan_type,
            billing_period=request.billing_period
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.post("/subscription/portal", response_model=PortalSessionResponse)
async def create_portal_session(
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Create Stripe Customer Portal session"""
    stripe_service = StripeService(db)
    try:
        result = stripe_service.create_portal_session(tenant)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.post("/subscription/upgrade", response_model=SubscriptionResponse)
async def upgrade_subscription(
    request: SubscriptionUpdateRequest,
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Upgrade or downgrade subscription plan"""
    stripe_service = StripeService(db)
    try:
        subscription = stripe_service.update_subscription_plan(
            tenant=tenant,
            new_plan=request.plan_type,
            prorate=request.prorate
        )
        return subscription
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.post("/subscription/cancel", response_model=SubscriptionResponse)
async def cancel_subscription(
    request: SubscriptionCancelRequest,
    tenant: Tenant = Depends(get_current_tenant),
    db: Session = Depends(get_db)
):
    """Cancel subscription"""
    stripe_service = StripeService(db)
    try:
        subscription = stripe_service.cancel_subscription(
            tenant=tenant,
            cancel_at_period_end=request.cancel_at_period_end
        )
        return subscription
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.post("/webhooks/stripe")
async def stripe_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    """Handle Stripe webhook events"""
    from app.config import settings
    import stripe
    import json
    
    if not settings.stripe_webhook_secret:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Stripe webhook secret not configured"
        )
    
    payload = await request.body()
    sig_header = request.headers.get('stripe-signature')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.stripe_webhook_secret
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid payload: {str(e)}"
        )
    except stripe.error.SignatureVerificationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid signature: {str(e)}"
        )
    
    # Handle the event
    stripe_service = StripeService(db)
    try:
        stripe_service.handle_webhook_event(event)
        return {"status": "success"}
    except Exception as e:
        # Log error but return 200 to prevent Stripe from retrying
        import logging
        logging.error(f"Error handling webhook: {str(e)}")
        return {"status": "error", "message": str(e)}


# Exception Handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    logger.warning(
        f"HTTP {exc.status_code} error: {exc.detail}",
        extra={
            "path": request.url.path,
            "method": request.method,
            "status_code": exc.status_code
        }
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code,
            "path": request.url.path
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors"""
    logger.warning(
        f"Validation error: {exc.errors()}",
        extra={
            "path": request.url.path,
            "method": request.method
        }
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation error",
            "details": exc.errors(),
            "path": request.url.path
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error(
        f"Unhandled exception: {str(exc)}",
        exc_info=True,
        extra={
            "path": request.url.path,
            "method": request.method
        }
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred" if not settings.debug else str(exc),
            "path": request.url.path
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

