"""
Stripe service for managing subscriptions and payments
"""
import stripe
import stripe.error
from datetime import datetime, timedelta
from typing import Optional, Dict, List
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.config import settings
from app.models import (
    Tenant, Subscription, Invoice, SubscriptionPlan, SubscriptionStatus,
    InvoiceStatus
)
from app.subscription_config import get_plan_price, get_plan_limits
from app.usage_service import UsageService
from app.logging_config import get_logger

logger = get_logger(__name__)

# Initialize Stripe (will be initialized when secret key is set)
def init_stripe():
    """Initialize Stripe with API key"""
    if settings.stripe_secret_key:
        stripe.api_key = settings.stripe_secret_key
        stripe.api_version = settings.stripe_api_version


class StripeService:
    """Service for managing Stripe subscriptions and payments"""
    
    def __init__(self, db: Session):
        self.db = db
        self.usage_service = UsageService(db)
    
    def get_or_create_customer(self, tenant: Tenant) -> str:
        """Get or create Stripe customer for tenant"""
        init_stripe()  # Ensure Stripe is initialized
        subscription = self.usage_service.get_or_create_subscription(tenant.id)
        
        # If customer already exists, return it
        if subscription.stripe_customer_id:
            try:
                customer = stripe.Customer.retrieve(subscription.stripe_customer_id)
                return customer.id
            except stripe.error.StripeError:
                # Customer doesn't exist in Stripe, create new one
                pass
        
        # Create new customer
        try:
            customer = stripe.Customer.create(
                email=tenant.name,  # You might want to add email field to Tenant
                metadata={
                    "tenant_id": tenant.id,
                    "tenant_name": tenant.name
                }
            )
            
            # Update subscription with customer ID
            subscription.stripe_customer_id = customer.id
            self.db.commit()
            
            logger.info(f"Created Stripe customer {customer.id} for tenant {tenant.id}")
            return customer.id
        except stripe.error.StripeError as e:
            logger.error(
                f"Failed to create Stripe customer for tenant {tenant.id}: {str(e)}",
                exc_info=True
            )
            raise ValueError(f"Failed to create Stripe customer: {str(e)}")
        except Exception as e:
            logger.error(
                f"Unexpected error creating Stripe customer for tenant {tenant.id}: {str(e)}",
                exc_info=True
            )
            raise ValueError(f"Unexpected error: {str(e)}")
    
    def create_checkout_session(
        self,
        tenant: Tenant,
        plan_type: SubscriptionPlan,
        billing_period: str = "monthly"
    ) -> Dict:
        """Create Stripe Checkout session for subscription"""
        init_stripe()  # Ensure Stripe is initialized
        if not settings.stripe_secret_key:
            raise ValueError("Stripe is not configured. Please set STRIPE_SECRET_KEY.")
        
        customer_id = self.get_or_create_customer(tenant)
        price = get_plan_price(plan_type, billing_period)
        
        # Get or create Stripe Price
        price_id = self._get_or_create_price(plan_type, billing_period, price)
        
        # Create checkout session
        try:
            session = stripe.checkout.Session.create(
                customer=customer_id,
                payment_method_types=['card'],
                line_items=[{
                    'price': price_id,
                    'quantity': 1,
                }],
                mode='subscription',
                success_url=f"{settings.frontend_url}/subscription/success?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=f"{settings.frontend_url}/subscription/cancel",
                metadata={
                    "tenant_id": tenant.id,
                    "plan_type": plan_type.value,
                    "billing_period": billing_period
                },
                subscription_data={
                    "metadata": {
                        "tenant_id": tenant.id,
                        "plan_type": plan_type.value
                    }
                }
            )
            
            logger.info(
                f"Created checkout session {session.id} for tenant {tenant.id}, "
                f"plan: {plan_type.value}"
            )
            return {
                "session_id": session.id,
                "url": session.url
            }
        except stripe.error.InvalidRequestError as e:
            logger.error(
                f"Invalid request creating checkout session for tenant {tenant.id}: {str(e)}",
                exc_info=True
            )
            raise ValueError(f"Invalid request: {str(e)}")
        except stripe.error.AuthenticationError as e:
            logger.error(
                f"Authentication error creating checkout session: {str(e)}",
                exc_info=True
            )
            raise ValueError("Stripe authentication failed. Please check your API keys.")
        except stripe.error.APIConnectionError as e:
            logger.error(
                f"API connection error creating checkout session: {str(e)}",
                exc_info=True
            )
            raise ValueError("Failed to connect to Stripe. Please try again later.")
        except stripe.error.StripeError as e:
            logger.error(
                f"Stripe error creating checkout session for tenant {tenant.id}: {str(e)}",
                exc_info=True
            )
            raise ValueError(f"Stripe error: {str(e)}")
        except Exception as e:
            logger.error(
                f"Unexpected error creating checkout session for tenant {tenant.id}: {str(e)}",
                exc_info=True
            )
            raise ValueError(f"Unexpected error: {str(e)}")
    
    def create_portal_session(self, tenant: Tenant) -> Dict:
        """Create Stripe Customer Portal session"""
        init_stripe()  # Ensure Stripe is initialized
        if not settings.stripe_secret_key:
            raise ValueError("Stripe is not configured. Please set STRIPE_SECRET_KEY.")
        
        subscription = self.usage_service.get_or_create_subscription(tenant.id)
        
        if not subscription.stripe_customer_id:
            raise ValueError("No Stripe customer found. Please subscribe first.")
        
        try:
            session = stripe.billing_portal.Session.create(
                customer=subscription.stripe_customer_id,
                return_url=f"{settings.frontend_url}/subscription",
            )
            
            logger.info(f"Created portal session for tenant {tenant.id}")
            return {
                "url": session.url
            }
        except stripe.error.InvalidRequestError as e:
            logger.error(
                f"Invalid request creating portal session for tenant {tenant.id}: {str(e)}",
                exc_info=True
            )
            raise ValueError(f"Invalid request: {str(e)}")
        except stripe.error.StripeError as e:
            logger.error(
                f"Stripe error creating portal session for tenant {tenant.id}: {str(e)}",
                exc_info=True
            )
            raise ValueError(f"Failed to create portal session: {str(e)}")
        except Exception as e:
            logger.error(
                f"Unexpected error creating portal session for tenant {tenant.id}: {str(e)}",
                exc_info=True
            )
            raise ValueError(f"Unexpected error: {str(e)}")
    
    def update_subscription_plan(
        self,
        tenant: Tenant,
        new_plan: SubscriptionPlan,
        prorate: bool = True
    ) -> Subscription:
        """Update subscription to a new plan"""
        init_stripe()  # Ensure Stripe is initialized
        if not settings.stripe_secret_key:
            raise ValueError("Stripe is not configured. Please set STRIPE_SECRET_KEY.")
        
        subscription = self.usage_service.get_or_create_subscription(tenant.id)
        
        if not subscription.stripe_subscription_id:
            raise ValueError("No active Stripe subscription found. Please subscribe first.")
        
        try:
            # Get current subscription from Stripe
            stripe_subscription = stripe.Subscription.retrieve(
                subscription.stripe_subscription_id
            )
            
            # Get new price ID
            price_id = self._get_or_create_price(new_plan, "monthly", get_plan_price(new_plan, "monthly"))
            
            # Update subscription
            updated_subscription = stripe.Subscription.modify(
                subscription.stripe_subscription_id,
                items=[{
                    'id': stripe_subscription['items']['data'][0].id,
                    'price': price_id,
                }],
                proration_behavior='always_invoice' if prorate else 'none',
                metadata={
                    "tenant_id": tenant.id,
                    "plan_type": new_plan.value
                }
            )
            
            # Update local subscription
            subscription.plan_type = new_plan
            subscription.current_period_start = datetime.fromtimestamp(
                updated_subscription.current_period_start
            )
            subscription.current_period_end = datetime.fromtimestamp(
                updated_subscription.current_period_end
            )
            self.db.commit()
            self.db.refresh(subscription)
            
            logger.info(
                f"Updated subscription for tenant {tenant.id} to plan {new_plan.value}"
            )
            return subscription
        except stripe.error.InvalidRequestError as e:
            logger.error(
                f"Invalid request updating subscription for tenant {tenant.id}: {str(e)}",
                exc_info=True
            )
            raise ValueError(f"Invalid request: {str(e)}")
        except stripe.error.StripeError as e:
            logger.error(
                f"Stripe error updating subscription for tenant {tenant.id}: {str(e)}",
                exc_info=True
            )
            raise ValueError(f"Failed to update subscription: {str(e)}")
        except Exception as e:
            logger.error(
                f"Unexpected error updating subscription for tenant {tenant.id}: {str(e)}",
                exc_info=True
            )
            raise ValueError(f"Unexpected error: {str(e)}")
    
    def cancel_subscription(
        self,
        tenant: Tenant,
        cancel_at_period_end: bool = True
    ) -> Subscription:
        """Cancel subscription"""
        init_stripe()  # Ensure Stripe is initialized
        if not settings.stripe_secret_key:
            raise ValueError("Stripe is not configured. Please set STRIPE_SECRET_KEY.")
        
        subscription = self.usage_service.get_or_create_subscription(tenant.id)
        
        if not subscription.stripe_subscription_id:
            raise ValueError("No active Stripe subscription found.")
        
        try:
            if cancel_at_period_end:
                # Cancel at period end
                stripe.Subscription.modify(
                    subscription.stripe_subscription_id,
                    cancel_at_period_end=True
                )
                subscription.cancel_at_period_end = True
            else:
                # Cancel immediately
                stripe.Subscription.delete(subscription.stripe_subscription_id)
                subscription.status = SubscriptionStatus.CANCELLED
                subscription.cancelled_at = datetime.utcnow()
                subscription.stripe_subscription_id = None
            
            self.db.commit()
            self.db.refresh(subscription)
            
            logger.info(
                f"Cancelled subscription for tenant {tenant.id} "
                f"(cancel_at_period_end={cancel_at_period_end})"
            )
            return subscription
        except stripe.error.InvalidRequestError as e:
            logger.error(
                f"Invalid request cancelling subscription for tenant {tenant.id}: {str(e)}",
                exc_info=True
            )
            raise ValueError(f"Invalid request: {str(e)}")
        except stripe.error.StripeError as e:
            logger.error(
                f"Stripe error cancelling subscription for tenant {tenant.id}: {str(e)}",
                exc_info=True
            )
            raise ValueError(f"Failed to cancel subscription: {str(e)}")
        except Exception as e:
            logger.error(
                f"Unexpected error cancelling subscription for tenant {tenant.id}: {str(e)}",
                exc_info=True
            )
            raise ValueError(f"Unexpected error: {str(e)}")
    
    def handle_webhook_event(self, event: Dict) -> None:
        """Handle Stripe webhook events"""
        event_type = event.get('type')
        data = event.get('data', {}).get('object', {})
        
        logger.info(f"Handling Stripe webhook event: {event_type}")
        
        try:
            if event_type == 'checkout.session.completed':
                self._handle_checkout_completed(data)
            elif event_type == 'customer.subscription.created':
                self._handle_subscription_created(data)
            elif event_type == 'customer.subscription.updated':
                self._handle_subscription_updated(data)
            elif event_type == 'customer.subscription.deleted':
                self._handle_subscription_deleted(data)
            elif event_type == 'invoice.paid':
                self._handle_invoice_paid(data)
            elif event_type == 'invoice.payment_failed':
                self._handle_invoice_payment_failed(data)
            else:
                logger.warning(f"Unhandled webhook event type: {event_type}")
        except Exception as e:
            logger.error(
                f"Error handling webhook event {event_type}: {str(e)}",
                exc_info=True
            )
            raise  # Re-raise to be handled by the endpoint
    
    def _handle_checkout_completed(self, data: Dict) -> None:
        """Handle checkout.session.completed event"""
        tenant_id = int(data.get('metadata', {}).get('tenant_id', 0))
        if not tenant_id:
            return
        
        subscription = self.usage_service.get_or_create_subscription(tenant_id)
        subscription_id = data.get('subscription')
        
        if subscription_id:
            subscription.stripe_subscription_id = subscription_id
            self.db.commit()
    
    def _handle_subscription_created(self, data: Dict) -> None:
        """Handle customer.subscription.created event"""
        tenant_id = int(data.get('metadata', {}).get('tenant_id', 0))
        if not tenant_id:
            return
        
        subscription = self.usage_service.get_or_create_subscription(tenant_id)
        plan_type = data.get('metadata', {}).get('plan_type', 'free')
        
        subscription.stripe_subscription_id = data.get('id')
        subscription.plan_type = SubscriptionPlan(plan_type)
        subscription.status = SubscriptionStatus.ACTIVE
        subscription.current_period_start = datetime.fromtimestamp(data.get('current_period_start', 0))
        subscription.current_period_end = datetime.fromtimestamp(data.get('current_period_end', 0))
        subscription.cancel_at_period_end = data.get('cancel_at_period_end', False)
        
        self.db.commit()
    
    def _handle_subscription_updated(self, data: Dict) -> None:
        """Handle customer.subscription.updated event"""
        subscription_id = data.get('id')
        subscription = self.db.query(Subscription).filter(
            Subscription.stripe_subscription_id == subscription_id
        ).first()
        
        if not subscription:
            return
        
        # Update plan type from metadata
        plan_type = data.get('metadata', {}).get('plan_type')
        if plan_type:
            subscription.plan_type = SubscriptionPlan(plan_type)
        
        subscription.current_period_start = datetime.fromtimestamp(data.get('current_period_start', 0))
        subscription.current_period_end = datetime.fromtimestamp(data.get('current_period_end', 0))
        subscription.cancel_at_period_end = data.get('cancel_at_period_end', False)
        
        # Update status
        status = data.get('status', 'active')
        if status == 'active':
            subscription.status = SubscriptionStatus.ACTIVE
        elif status == 'canceled':
            subscription.status = SubscriptionStatus.CANCELLED
            subscription.cancelled_at = datetime.utcnow()
        elif status == 'past_due':
            subscription.status = SubscriptionStatus.PAST_DUE
        
        self.db.commit()
    
    def _handle_subscription_deleted(self, data: Dict) -> None:
        """Handle customer.subscription.deleted event"""
        subscription_id = data.get('id')
        subscription = self.db.query(Subscription).filter(
            Subscription.stripe_subscription_id == subscription_id
        ).first()
        
        if not subscription:
            return
        
        subscription.status = SubscriptionStatus.CANCELLED
        subscription.cancelled_at = datetime.utcnow()
        subscription.stripe_subscription_id = None
        # Downgrade to FREE
        subscription.plan_type = SubscriptionPlan.FREE
        
        self.db.commit()
    
    def _handle_invoice_paid(self, data: Dict) -> None:
        """Handle invoice.paid event"""
        subscription_id = data.get('subscription')
        if not subscription_id:
            return
        
        subscription = self.db.query(Subscription).filter(
            Subscription.stripe_subscription_id == subscription_id
        ).first()
        
        if not subscription:
            return
        
        # Create or update invoice
        invoice = self.db.query(Invoice).filter(
            Invoice.stripe_invoice_id == data.get('id')
        ).first()
        
        if not invoice:
            invoice = Invoice(
                tenant_id=subscription.tenant_id,
                amount=float(data.get('amount_paid', 0)) / 100,  # Convert from cents
                currency=data.get('currency', 'usd').upper(),
                status=InvoiceStatus.PAID,
                stripe_invoice_id=data.get('id'),
                stripe_payment_intent_id=data.get('payment_intent'),
                period_start=datetime.fromtimestamp(data.get('period_start', 0)),
                period_end=datetime.fromtimestamp(data.get('period_end', 0)),
                paid_at=datetime.fromtimestamp(data.get('status_transitions', {}).get('paid_at', 0))
            )
            self.db.add(invoice)
        else:
            invoice.status = InvoiceStatus.PAID
            invoice.paid_at = datetime.utcnow()
        
        self.db.commit()
    
    def _handle_invoice_payment_failed(self, data: Dict) -> None:
        """Handle invoice.payment_failed event"""
        subscription_id = data.get('subscription')
        if not subscription_id:
            return
        
        subscription = self.db.query(Subscription).filter(
            Subscription.stripe_subscription_id == subscription_id
        ).first()
        
        if not subscription:
            return
        
        subscription.status = SubscriptionStatus.PAST_DUE
        
        # Create or update invoice
        invoice = self.db.query(Invoice).filter(
            Invoice.stripe_invoice_id == data.get('id')
        ).first()
        
        if not invoice:
            invoice = Invoice(
                tenant_id=subscription.tenant_id,
                amount=float(data.get('amount_due', 0)) / 100,
                currency=data.get('currency', 'usd').upper(),
                status=InvoiceStatus.FAILED,
                stripe_invoice_id=data.get('id'),
                period_start=datetime.fromtimestamp(data.get('period_start', 0)),
                period_end=datetime.fromtimestamp(data.get('period_end', 0))
            )
            self.db.add(invoice)
        else:
            invoice.status = InvoiceStatus.FAILED
        
        self.db.commit()
    
    def _get_or_create_price(
        self,
        plan_type: SubscriptionPlan,
        billing_period: str,
        amount: float
    ) -> str:
        """Get or create Stripe Price for a plan"""
        # In production, you should store price IDs in database
        # For now, we'll search for existing prices
        
        try:
            # Search for existing price
            prices = stripe.Price.list(
                lookup_keys=[f"{plan_type.value}_{billing_period}"],
                limit=1
            )
            
            if prices.data:
                return prices.data[0].id
            
            # Create new price
            # First, get or create product
            product = self._get_or_create_product(plan_type)
            
            price = stripe.Price.create(
                product=product.id,
                unit_amount=int(amount * 100),  # Convert to cents
                currency='usd',
                recurring={
                    'interval': 'month' if billing_period == 'monthly' else 'year',
                },
                lookup_key=f"{plan_type.value}_{billing_period}",
                metadata={
                    "plan_type": plan_type.value,
                    "billing_period": billing_period
                }
            )
            
            return price.id
        except stripe.error.StripeError as e:
            raise ValueError(f"Failed to get or create price: {str(e)}")
    
    def _get_or_create_product(self, plan_type: SubscriptionPlan) -> Dict:
        """Get or create Stripe Product"""
        product_name = f"Queue SaaS - {plan_type.value.title()}"
        
        try:
            # Search for existing product
            products = stripe.Product.list(
                name=product_name,
                limit=1
            )
            
            if products.data:
                return products.data[0]
            
            # Create new product
            product = stripe.Product.create(
                name=product_name,
                description=f"Queue Management SaaS - {plan_type.value.title()} Plan",
                metadata={
                    "plan_type": plan_type.value
                }
            )
            
            return product
        except stripe.error.StripeError as e:
            raise ValueError(f"Failed to get or create product: {str(e)}")
