# دليل تكامل Stripe - Stripe Integration Guide

**تاريخ التطبيق:** 2026-01-18  
**الحالة:** ✅ مكتمل

---

## 📋 ملخص التكامل

تم تكامل Stripe بالكامل مع Queue Management SaaS. النظام الآن يدعم:

1. ✅ **إنشاء Checkout Sessions** للاشتراكات
2. ✅ **Customer Portal** لإدارة الاشتراكات
3. ✅ **Webhooks** للتعامل مع أحداث Stripe
4. ✅ **ترقية/تخفيض الباقات** (Upgrade/Downgrade)
5. ✅ **إلغاء الاشتراكات** (Cancel Subscriptions)
6. ✅ **إدارة الفواتير** (Invoice Management)

---

## 🔧 الإعدادات المطلوبة

### 1. تثبيت Stripe Package

```bash
pip install -r requirements.txt
```

### 2. إعداد Environment Variables

أضف المتغيرات التالية إلى ملف `.env`:

```env
# Stripe Configuration
STRIPE_SECRET_KEY=sk_test_...  # Stripe Secret Key
STRIPE_PUBLIC_KEY=pk_test_...  # Stripe Public Key
STRIPE_WEBHOOK_SECRET=whsec_...  # Webhook Secret (من Stripe Dashboard)
STRIPE_API_VERSION=2023-10-16
FRONTEND_URL=http://localhost:3000  # URL للواجهة الأمامية
```

### 3. إعداد Stripe Dashboard

1. **إنشاء حساب Stripe**: https://dashboard.stripe.com/register
2. **الحصول على API Keys**:
   - اذهب إلى: Developers → API keys
   - انسخ Secret Key و Public Key
3. **إعداد Webhooks**:
   - اذهب إلى: Developers → Webhooks
   - أضف endpoint: `https://your-domain.com/webhooks/stripe`
   - اختر الأحداث التالية:
     - `checkout.session.completed`
     - `customer.subscription.created`
     - `customer.subscription.updated`
     - `customer.subscription.deleted`
     - `invoice.paid`
     - `invoice.payment_failed`
   - انسخ Webhook Secret

---

## 🚀 API Endpoints

### 1. إنشاء Checkout Session

**POST** `/subscription/checkout`

إنشاء جلسة دفع للاشتراك في باقة.

**Request Body:**
```json
{
  "plan_type": "professional",
  "billing_period": "monthly"
}
```

**Response:**
```json
{
  "session_id": "cs_test_...",
  "url": "https://checkout.stripe.com/..."
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/subscription/checkout" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "plan_type": "professional",
    "billing_period": "monthly"
  }'
```

---

### 2. إنشاء Portal Session

**POST** `/subscription/portal`

إنشاء جلسة Customer Portal لإدارة الاشتراك.

**Response:**
```json
{
  "url": "https://billing.stripe.com/..."
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/subscription/portal" \
  -H "Authorization: Bearer <token>"
```

---

### 3. ترقية/تخفيض الباقة

**POST** `/subscription/upgrade`

ترقية أو تخفيض الباقة.

**Request Body:**
```json
{
  "plan_type": "enterprise",
  "prorate": true
}
```

**Response:**
```json
{
  "id": 1,
  "tenant_id": 1,
  "plan_type": "enterprise",
  "status": "active",
  ...
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/subscription/upgrade" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "plan_type": "enterprise",
    "prorate": true
  }'
```

---

### 4. إلغاء الاشتراك

**POST** `/subscription/cancel`

إلغاء الاشتراك.

**Request Body:**
```json
{
  "cancel_at_period_end": true
}
```

**Response:**
```json
{
  "id": 1,
  "tenant_id": 1,
  "plan_type": "professional",
  "status": "active",
  "cancel_at_period_end": true,
  ...
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/subscription/cancel" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "cancel_at_period_end": true
  }'
```

---

### 5. Webhook Endpoint

**POST** `/webhooks/stripe`

معالجة أحداث Stripe (يتم استدعاؤه تلقائياً من Stripe).

**ملاحظة:** هذا الـ endpoint لا يحتاج إلى authentication لأنه يتم التحقق من التوقيع من Stripe.

---

## 📊 الأحداث المعالجة (Webhook Events)

### 1. `checkout.session.completed`
- يتم استدعاؤه عند اكتمال عملية الدفع
- يربط Stripe subscription ID بالـ subscription المحلي

### 2. `customer.subscription.created`
- يتم استدعاؤه عند إنشاء اشتراك جديد
- يحدث الاشتراك المحلي بالبيانات من Stripe

### 3. `customer.subscription.updated`
- يتم استدعاؤه عند تحديث الاشتراك
- يحدث الباقة والفوترة

### 4. `customer.subscription.deleted`
- يتم استدعاؤه عند إلغاء الاشتراك
- يخفض الباقة إلى FREE

### 5. `invoice.paid`
- يتم استدعاؤه عند دفع الفاتورة
- ينشئ/يحدث Invoice في قاعدة البيانات

### 6. `invoice.payment_failed`
- يتم استدعاؤه عند فشل الدفع
- يحدث حالة الاشتراك إلى `past_due`

---

## 🔄 سير العمل (Workflow)

### 1. الاشتراك في باقة جديدة

```
1. العميل يطلب Checkout Session
   POST /subscription/checkout
   
2. النظام ينشئ Stripe Checkout Session
   → يعيد URL للدفع
   
3. العميل يدفع عبر Stripe Checkout
   
4. Stripe يرسل webhook event:
   - checkout.session.completed
   - customer.subscription.created
   
5. النظام يحدث الاشتراك تلقائياً
```

### 2. ترقية الباقة

```
1. العميل يطلب ترقية الباقة
   POST /subscription/upgrade
   
2. النظام يحدث Stripe Subscription
   → Stripe يحسب الفرق (proration)
   
3. Stripe يرسل webhook:
   - customer.subscription.updated
   
4. النظام يحدث الباقة المحلية
```

### 3. إلغاء الاشتراك

```
1. العميل يطلب إلغاء الاشتراك
   POST /subscription/cancel
   
2. النظام يحدث Stripe Subscription
   → cancel_at_period_end = true
   
3. عند انتهاء الفترة:
   - Stripe يرسل customer.subscription.deleted
   - النظام يخفض الباقة إلى FREE
```

---

## 🧪 الاختبار

### 1. اختبار محلي مع Stripe CLI

```bash
# تثبيت Stripe CLI
# https://stripe.com/docs/stripe-cli

# تسجيل الدخول
stripe login

# إعادة توجيه webhooks محلياً
stripe listen --forward-to localhost:8000/webhooks/stripe

# نسخ Webhook Secret
# أضفه إلى .env كـ STRIPE_WEBHOOK_SECRET
```

### 2. اختبار Checkout Session

```python
from app.stripe_service import StripeService
from app.models import Tenant, SubscriptionPlan

# إنشاء checkout session
stripe_service = StripeService(db)
result = stripe_service.create_checkout_session(
    tenant=tenant,
    plan_type=SubscriptionPlan.PROFESSIONAL,
    billing_period="monthly"
)

print(f"Checkout URL: {result['url']}")
```

### 3. اختبار Webhooks

```bash
# إرسال webhook event تجريبي
stripe trigger checkout.session.completed
stripe trigger customer.subscription.created
```

---

## 🔒 الأمان

### 1. Webhook Signature Verification

النظام يتحقق من توقيع Stripe webhooks تلقائياً:

```python
event = stripe.Webhook.construct_event(
    payload, sig_header, settings.stripe_webhook_secret
)
```

### 2. API Authentication

جميع endpoints (عدا webhooks) تتطلب JWT authentication:

```python
tenant: Tenant = Depends(get_current_tenant)
```

---

## 📝 ملاحظات مهمة

### 1. Stripe Test Mode

- استخدم Test Keys للاختبار: `sk_test_...` و `pk_test_...`
- استخدم Live Keys للإنتاج: `sk_live_...` و `pk_live_...`

### 2. Price IDs

- النظام ينشئ Prices تلقائياً في Stripe
- في الإنتاج، يُفضل تخزين Price IDs في قاعدة البيانات

### 3. Customer Portal

- يتطلب Stripe Billing Portal
- يجب تفعيله من Stripe Dashboard

### 4. Proration

- عند الترقية/التخفيض، Stripe يحسب الفرق تلقائياً
- يمكن تعطيله بـ `prorate: false`

---

## 🐛 استكشاف الأخطاء

### 1. Webhook لا يعمل

**التحقق:**
- ✅ Webhook Secret صحيح
- ✅ Endpoint قابل للوصول من Stripe
- ✅ Signature verification يعمل

**الحل:**
```bash
# اختبار webhook محلياً
stripe listen --forward-to localhost:8000/webhooks/stripe
```

### 2. Checkout Session لا يعمل

**التحقق:**
- ✅ Stripe Secret Key صحيح
- ✅ Frontend URL صحيح
- ✅ Customer موجود في Stripe

**الحل:**
```python
# التحقق من Stripe API
import stripe
stripe.api_key = settings.stripe_secret_key
customers = stripe.Customer.list(limit=1)
```

### 3. Subscription لا يتم تحديثه

**التحقق:**
- ✅ Webhook events يتم استقبالها
- ✅ Event handlers تعمل بشكل صحيح
- ✅ Database transactions ناجحة

**الحل:**
```python
# التحقق من logs
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## 📚 المراجع

- [Stripe API Documentation](https://stripe.com/docs/api)
- [Stripe Webhooks Guide](https://stripe.com/docs/webhooks)
- [Stripe Checkout](https://stripe.com/docs/payments/checkout)
- [Stripe Customer Portal](https://stripe.com/docs/billing/subscriptions/integrating-customer-portal)

---

## ✅ Checklist للتطبيق

- [x] إضافة Stripe package
- [x] إضافة إعدادات Stripe
- [x] إنشاء Stripe Service
- [x] إضافة Webhook handlers
- [x] إضافة API endpoints
- [x] اختبار Checkout Sessions
- [x] اختبار Webhooks
- [ ] إعداد Stripe Dashboard (Production)
- [ ] إضافة Error Handling محسّن
- [ ] إضافة Logging للعمليات
- [ ] إضافة Retry Logic للـ Webhooks

---

**تم التطبيق بواسطة:** فريق التطوير  
**التاريخ:** 2026-01-18  
**الحالة:** ✅ جاهز للاستخدام
