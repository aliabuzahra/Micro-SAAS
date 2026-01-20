"""
Tests for Stripe webhook endpoints
"""
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.main import app
from app.models import Tenant, Subscription, SubscriptionPlan, SubscriptionStatus
from datetime import datetime, timedelta


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


@pytest.fixture
def tenant_with_subscription(db_session):
    """Create tenant with subscription"""
    tenant = Tenant(
        name="Test Tenant",
        api_key="test-api-key-123"
    )
    db_session.add(tenant)
    db_session.commit()
    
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
    
    return tenant


class TestStripeWebhooks:
    """Test Stripe webhook endpoints"""
    
    def test_webhook_without_secret(self, client):
        """Test webhook without secret configured"""
        with patch('app.config.settings.stripe_webhook_secret', None):
            response = client.post(
                "/webhooks/stripe",
                json={"type": "test.event"},
                headers={"stripe-signature": "test-signature"}
            )
            assert response.status_code == 500
    
    def test_webhook_invalid_signature(self, client):
        """Test webhook with invalid signature"""
        with patch('app.config.settings.stripe_webhook_secret', 'whsec_test'):
            with patch('app.stripe_service.stripe.Webhook.construct_event') as mock_construct:
                mock_construct.side_effect = Exception("Invalid signature")
                
                response = client.post(
                    "/webhooks/stripe",
                    json={"type": "test.event"},
                    headers={"stripe-signature": "invalid-signature"}
                )
                assert response.status_code == 400
    
    def test_webhook_checkout_completed(self, client, db_session, tenant_with_subscription):
        """Test checkout.session.completed webhook"""
        event_data = {
            "type": "checkout.session.completed",
            "data": {
                "object": {
                    "metadata": {
                        "tenant_id": str(tenant_with_subscription.id)
                    },
                    "subscription": "sub_new123"
                }
            }
        }
        
        with patch('app.config.settings.stripe_webhook_secret', 'whsec_test'):
            with patch('app.stripe_service.stripe.Webhook.construct_event') as mock_construct:
                mock_construct.return_value = event_data
                
                response = client.post(
                    "/webhooks/stripe",
                    json=event_data,
                    headers={"stripe-signature": "test-signature"}
                )
                
                assert response.status_code == 200
                assert response.json()["status"] == "success"
    
    def test_webhook_subscription_created(self, client, db_session):
        """Test customer.subscription.created webhook"""
        # Create tenant first
        tenant = Tenant(name="New Tenant", api_key="new-key")
        db_session.add(tenant)
        db_session.commit()
        
        event_data = {
            "type": "customer.subscription.created",
            "data": {
                "object": {
                    "id": "sub_new123",
                    "metadata": {
                        "tenant_id": str(tenant.id),
                        "plan_type": "professional"
                    },
                    "current_period_start": 1609459200,
                    "current_period_end": 1612137600,
                    "cancel_at_period_end": False,
                    "status": "active"
                }
            }
        }
        
        with patch('app.config.settings.stripe_webhook_secret', 'whsec_test'):
            with patch('app.stripe_service.stripe.Webhook.construct_event') as mock_construct:
                mock_construct.return_value = event_data
                
                response = client.post(
                    "/webhooks/stripe",
                    json=event_data,
                    headers={"stripe-signature": "test-signature"}
                )
                
                assert response.status_code == 200
                
                # Verify subscription was created
                subscription = db_session.query(Subscription).filter(
                    Subscription.tenant_id == tenant.id
                ).first()
                assert subscription is not None
                assert subscription.stripe_subscription_id == "sub_new123"
    
    def test_webhook_invoice_paid(self, client, db_session, tenant_with_subscription):
        """Test invoice.paid webhook"""
        event_data = {
            "type": "invoice.paid",
            "data": {
                "object": {
                    "id": "in_test123",
                    "subscription": "sub_test123",
                    "amount_paid": 9900,  # $99.00 in cents
                    "currency": "usd",
                    "payment_intent": "pi_test123",
                    "period_start": 1609459200,
                    "period_end": 1612137600,
                    "status_transitions": {
                        "paid_at": 1609459200
                    }
                }
            }
        }
        
        with patch('app.config.settings.stripe_webhook_secret', 'whsec_test'):
            with patch('app.stripe_service.stripe.Webhook.construct_event') as mock_construct:
                mock_construct.return_value = event_data
                
                response = client.post(
                    "/webhooks/stripe",
                    json=event_data,
                    headers={"stripe-signature": "test-signature"}
                )
                
                assert response.status_code == 200
                
                # Verify invoice was created
                from app.models import Invoice, InvoiceStatus
                invoice = db_session.query(Invoice).filter(
                    Invoice.stripe_invoice_id == "in_test123"
                ).first()
                assert invoice is not None
                assert invoice.status == InvoiceStatus.PAID
                assert float(invoice.amount) == 99.00
