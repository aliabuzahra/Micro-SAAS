"""
Tests for Stripe service
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.stripe_service import StripeService
from app.models import Tenant, Subscription, SubscriptionPlan, SubscriptionStatus
from app.config import settings


@pytest.fixture
def mock_stripe():
    """Mock Stripe API"""
    with patch('app.stripe_service.stripe') as mock:
        yield mock


@pytest.fixture
def stripe_service(db_session):
    """Create StripeService instance"""
    return StripeService(db_session)


@pytest.fixture
def tenant(db_session):
    """Create a test tenant"""
    tenant = Tenant(
        name="Test Tenant",
        api_key="test-api-key-123"
    )
    db_session.add(tenant)
    db_session.commit()
    db_session.refresh(tenant)
    return tenant


class TestStripeService:
    """Test StripeService"""
    
    def test_get_or_create_customer_new(self, stripe_service, tenant, mock_stripe):
        """Test creating a new Stripe customer"""
        # Mock Stripe customer creation
        mock_customer = MagicMock()
        mock_customer.id = "cus_test123"
        mock_stripe.Customer.create.return_value = mock_customer
        
        # Mock subscription
        with patch.object(stripe_service.usage_service, 'get_or_create_subscription') as mock_sub:
            mock_subscription = Mock()
            mock_subscription.stripe_customer_id = None
            mock_subscription.tenant_id = tenant.id
            mock_sub.return_value = mock_subscription
            
            customer_id = stripe_service.get_or_create_customer(tenant)
            
            assert customer_id == "cus_test123"
            mock_stripe.Customer.create.assert_called_once()
    
    def test_get_or_create_customer_existing(self, stripe_service, tenant, mock_stripe):
        """Test getting existing Stripe customer"""
        # Mock existing customer
        mock_customer = MagicMock()
        mock_customer.id = "cus_existing123"
        mock_stripe.Customer.retrieve.return_value = mock_customer
        
        # Mock subscription with existing customer ID
        with patch.object(stripe_service.usage_service, 'get_or_create_subscription') as mock_sub:
            mock_subscription = Mock()
            mock_subscription.stripe_customer_id = "cus_existing123"
            mock_sub.return_value = mock_subscription
            
            customer_id = stripe_service.get_or_create_customer(tenant)
            
            assert customer_id == "cus_existing123"
            mock_stripe.Customer.retrieve.assert_called_once_with("cus_existing123")
            mock_stripe.Customer.create.assert_not_called()
    
    def test_create_checkout_session_no_stripe_key(self, stripe_service, tenant):
        """Test creating checkout session without Stripe key"""
        # Temporarily remove Stripe key
        original_key = settings.stripe_secret_key
        settings.stripe_secret_key = None
        
        try:
            with pytest.raises(ValueError, match="Stripe is not configured"):
                stripe_service.create_checkout_session(
                    tenant=tenant,
                    plan_type=SubscriptionPlan.PROFESSIONAL,
                    billing_period="monthly"
                )
        finally:
            settings.stripe_secret_key = original_key
    
    @patch('app.stripe_service.init_stripe')
    def test_create_checkout_session(self, mock_init, stripe_service, tenant, mock_stripe):
        """Test creating checkout session"""
        # Mock Stripe objects
        mock_customer = MagicMock()
        mock_customer.id = "cus_test123"
        mock_stripe.Customer.create.return_value = mock_customer
        
        mock_price = MagicMock()
        mock_price.id = "price_test123"
        mock_stripe.Price.list.return_value.data = []
        
        mock_product = MagicMock()
        mock_product.id = "prod_test123"
        mock_stripe.Product.list.return_value.data = []
        mock_stripe.Product.create.return_value = mock_product
        mock_stripe.Price.create.return_value = mock_price
        
        mock_session = MagicMock()
        mock_session.id = "cs_test123"
        mock_session.url = "https://checkout.stripe.com/test"
        mock_stripe.checkout.Session.create.return_value = mock_session
        
        # Mock subscription
        with patch.object(stripe_service.usage_service, 'get_or_create_subscription') as mock_sub:
            mock_subscription = Mock()
            mock_subscription.stripe_customer_id = None
            mock_subscription.tenant_id = tenant.id
            mock_sub.return_value = mock_subscription
            
            result = stripe_service.create_checkout_session(
                tenant=tenant,
                plan_type=SubscriptionPlan.PROFESSIONAL,
                billing_period="monthly"
            )
            
            assert result["session_id"] == "cs_test123"
            assert result["url"] == "https://checkout.stripe.com/test"
    
    def test_update_subscription_plan_no_stripe_key(self, stripe_service, tenant):
        """Test updating subscription without Stripe key"""
        original_key = settings.stripe_secret_key
        settings.stripe_secret_key = None
        
        try:
            with pytest.raises(ValueError, match="Stripe is not configured"):
                stripe_service.update_subscription_plan(
                    tenant=tenant,
                    new_plan=SubscriptionPlan.ENTERPRISE
                )
        finally:
            settings.stripe_secret_key = original_key
    
    def test_cancel_subscription_no_stripe_key(self, stripe_service, tenant):
        """Test canceling subscription without Stripe key"""
        original_key = settings.stripe_secret_key
        settings.stripe_secret_key = None
        
        try:
            with pytest.raises(ValueError, match="Stripe is not configured"):
                stripe_service.cancel_subscription(tenant=tenant)
        finally:
            settings.stripe_secret_key = original_key
    
    def test_handle_webhook_checkout_completed(self, stripe_service, db_session, tenant):
        """Test handling checkout.completed webhook"""
        event = {
            'type': 'checkout.session.completed',
            'data': {
                'object': {
                    'metadata': {
                        'tenant_id': str(tenant.id)
                    },
                    'subscription': 'sub_test123'
                }
            }
        }
        
        # Create subscription
        subscription = Subscription(
            tenant_id=tenant.id,
            plan_type=SubscriptionPlan.FREE,
            status=SubscriptionStatus.ACTIVE,
            current_period_start=datetime.utcnow(),
            current_period_end=datetime.utcnow() + timedelta(days=30)
        )
        db_session.add(subscription)
        db_session.commit()
        
        stripe_service.handle_webhook_event(event)
        
        db_session.refresh(subscription)
        assert subscription.stripe_subscription_id == "sub_test123"
    
    def test_handle_webhook_subscription_created(self, stripe_service, db_session, tenant):
        """Test handling subscription.created webhook"""
        event = {
            'type': 'customer.subscription.created',
            'data': {
                'object': {
                    'id': 'sub_test123',
                    'metadata': {
                        'tenant_id': str(tenant.id),
                        'plan_type': 'professional'
                    },
                    'current_period_start': 1609459200,  # 2021-01-01
                    'current_period_end': 1612137600,    # 2021-02-01
                    'cancel_at_period_end': False,
                    'status': 'active'
                }
            }
        }
        
        stripe_service.handle_webhook_event(event)
        
        subscription = db_session.query(Subscription).filter(
            Subscription.tenant_id == tenant.id
        ).first()
        
        assert subscription is not None
        assert subscription.stripe_subscription_id == "sub_test123"
        assert subscription.plan_type == SubscriptionPlan.PROFESSIONAL
        assert subscription.status == SubscriptionStatus.ACTIVE
    
    def test_handle_webhook_subscription_deleted(self, stripe_service, db_session, tenant):
        """Test handling subscription.deleted webhook"""
        # Create subscription
        subscription = Subscription(
            tenant_id=tenant.id,
            plan_type=SubscriptionPlan.PROFESSIONAL,
            status=SubscriptionStatus.ACTIVE,
            stripe_subscription_id="sub_test123",
            current_period_start=datetime.utcnow(),
            current_period_end=datetime.utcnow() + timedelta(days=30)
        )
        db_session.add(subscription)
        db_session.commit()
        
        event = {
            'type': 'customer.subscription.deleted',
            'data': {
                'object': {
                    'id': 'sub_test123'
                }
            }
        }
        
        stripe_service.handle_webhook_event(event)
        
        db_session.refresh(subscription)
        assert subscription.status == SubscriptionStatus.CANCELLED
        assert subscription.plan_type == SubscriptionPlan.FREE
        assert subscription.stripe_subscription_id is None
