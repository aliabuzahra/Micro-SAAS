# دليل تطبيق نظام الربح - Monetization Implementation Guide

**تاريخ التطبيق:** 2026-01-18  
**الحالة:** ✅ مكتمل

---

## 📋 ملخص التطبيق

تم تطبيق نظام الربح الأساسي على Queue Management SaaS. النظام الآن يدعم:

1. ✅ **إدارة الاشتراكات** (Subscription Management)
2. ✅ **تتبع الاستخدام** (Usage Tracking)
3. ✅ **التحقق من الحدود** (Limit Enforcement)
4. ✅ **Rate Limiting حسب الباقة** (Plan-based Rate Limiting)
5. ✅ **APIs للاشتراكات والاستخدام**

---

## 🗄️ التغييرات في قاعدة البيانات

### جداول جديدة:

1. **`subscriptions`** - إدارة الاشتراكات
   - `plan_type`: نوع الباقة (free, starter, professional, enterprise)
   - `status`: حالة الاشتراك (active, cancelled, expired, past_due)
   - `current_period_start/end`: فترة الفوترة الحالية
   - `stripe_subscription_id`: معرف Stripe (للتكامل المستقبلي)

2. **`usage_tracking`** - تتبع الاستخدام
   - `metric_type`: نوع المقياس (join, release, status, queue_created)
   - `count`: عدد العمليات
   - `period_start/end`: فترة التتبع

3. **`invoices`** - الفواتير
   - `amount`: المبلغ
   - `status`: حالة الفاتورة (pending, paid, failed, refunded)
   - `stripe_invoice_id`: معرف Stripe

### Migration:

```bash
# تطبيق Migration
alembic upgrade head
```

---

## 🔧 الملفات الجديدة

### 1. `app/subscription_config.py`
- إعدادات الباقات والحدود
- الأسعار لكل باقة
- أسعار الاستخدام الزائد

### 2. `app/usage_service.py`
- خدمة تتبع الاستخدام
- التحقق من الحدود
- إدارة الاشتراكات

---

## 📊 الباقات المتاحة

### Free Tier
- 5 طوابير
- 1,000 عملية join/شهر
- 10,000 عملية status/شهر
- 500 عملية release/شهر
- Rate limit: 50 req/min

### Starter ($29/شهر)
- 20 طابور
- 10,000 عملية join/شهر
- 100,000 عملية status/شهر
- 5,000 عملية release/شهر
- Rate limit: 200 req/min

### Professional ($99/شهر)
- 100 طابور
- 100,000 عملية join/شهر
- 1,000,000 عملية status/شهر
- 50,000 عملية release/شهر
- Rate limit: 1,000 req/min

### Enterprise ($499/شهر)
- طوابير غير محدودة
- عمليات غير محدودة
- Rate limit: 10,000 req/min

---

## 🚀 كيفية الاستخدام

### 1. إنشاء Tenant جديد

عند إنشاء tenant جديد، يتم تلقائياً إنشاء اشتراك FREE:

```python
from app.database import SessionLocal
from app.models import Tenant
import secrets

db = SessionLocal()
tenant = Tenant(
    name="My Company",
    api_key=secrets.token_urlsafe(32)
)
db.add(tenant)
db.commit()
# سيتم إنشاء subscription FREE تلقائياً عند أول استخدام
```

### 2. التحقق من الاستخدام

```python
from app.usage_service import UsageService

usage_service = UsageService(db)
summary = usage_service.get_usage_summary(tenant_id)
print(summary)
```

### 3. تتبع الاستخدام تلقائياً

النظام يتتبع الاستخدام تلقائياً في:
- `create_queue()` - يتتبع `queue_created`
- `join_queue()` - يتتبع `join`
- `release_queue()` - يتتبع `release`
- `get_queue_status()` - يتتبع `status`

### 4. التحقق من الحدود

النظام يتحقق من الحدود تلقائياً قبل تنفيذ العمليات:

```python
# في queue_service.py
is_allowed, error_msg = self.usage_service.check_limit(tenant_id, UsageMetricType.JOIN)
if not is_allowed:
    raise ValueError(error_msg)
```

---

## 🔌 API Endpoints الجديدة

### 1. GET `/subscription`
الحصول على الاشتراك الحالي للـ tenant

**Response:**
```json
{
  "id": 1,
  "tenant_id": 1,
  "plan_type": "free",
  "status": "active",
  "current_period_start": "2026-01-18T00:00:00Z",
  "current_period_end": "2026-02-18T00:00:00Z",
  ...
}
```

### 2. GET `/usage`
الحصول على ملخص الاستخدام

**Response:**
```json
{
  "plan": "free",
  "status": "active",
  "period_start": "2026-01-18T00:00:00Z",
  "period_end": "2026-02-18T00:00:00Z",
  "usage": {
    "joins": {
      "current": 150,
      "limit": 1000
    },
    "status": {
      "current": 500,
      "limit": 10000
    },
    ...
  },
  "limits": {
    "rate_limit_per_minute": 50,
    "support_level": "none",
    ...
  }
}
```

### 3. GET `/invoices`
الحصول على الفواتير

**Query Parameters:**
- `limit`: عدد النتائج (default: 10)
- `offset`: الإزاحة (default: 0)

---

## ⚙️ Rate Limiting حسب الباقة

النظام يطبق rate limits مختلفة حسب الباقة:

- **Free**: 50 req/min
- **Starter**: 200 req/min
- **Professional**: 1,000 req/min
- **Enterprise**: 10,000 req/min

يتم تطبيق هذا تلقائياً في `RateLimitMiddleware`.

---

## 🔄 الخطوات التالية (للتكامل الكامل)

### 1. تكامل Stripe (مطلوب للدفع)
- [ ] إضافة `stripe` package
- [ ] تكوين Stripe API keys
- [ ] إضافة webhooks للاشتراكات
- [ ] إضافة endpoints للترقية/التخفيض

### 2. Dashboard للعملاء
- [ ] واجهة عرض الاستخدام
- [ ] إدارة الاشتراك
- [ ] عرض الفواتير
- [ ] إدارة طرق الدفع

### 3. إشعارات
- [ ] إشعارات عند الاقتراب من الحد
- [ ] إشعارات عند تجاوز الحد
- [ ] إشعارات انتهاء الاشتراك

### 4. تقارير
- [ ] تقارير الاستخدام
- [ ] تحليلات الإيرادات
- [ ] تقارير التحويل

---

## 🧪 الاختبار

### اختبار تتبع الاستخدام:

```python
from app.usage_service import UsageService
from app.models import UsageMetricType

usage_service = UsageService(db)

# تتبع استخدام
usage_service.track_usage(tenant_id, UsageMetricType.JOIN, 1)

# التحقق من الاستخدام
current = usage_service.get_current_usage(tenant_id, UsageMetricType.JOIN)
print(f"Current usage: {current}")
```

### اختبار الحدود:

```python
# التحقق من الحد
is_allowed, error_msg = usage_service.check_limit(tenant_id, UsageMetricType.JOIN)
if not is_allowed:
    print(f"Limit exceeded: {error_msg}")
```

---

## 📝 ملاحظات مهمة

1. **الاشتراك الافتراضي**: كل tenant جديد يحصل تلقائياً على اشتراك FREE
2. **إعادة تعيين الاستخدام**: يتم إعادة تعيين العدادات تلقائياً في بداية كل فترة فوترة
3. **الحدود غير المحدودة**: Enterprise plan لديه حدود غير محدودة (-1)
4. **Rate Limiting**: يتم تطبيقه تلقائياً حسب الباقة

---

## 🔍 مراقبة النظام

### Metrics المتاحة:
- `subscription_operations_total` - عمليات الاشتراك
- `usage_tracking_total` - تتبع الاستخدام
- `limit_exceeded_total` - عدد مرات تجاوز الحدود

---

## 📞 الدعم

للمزيد من المعلومات:
- راجع `MONETIZATION_STRATEGY.md` للاستراتيجية الكاملة
- راجع `app/subscription_config.py` لإعدادات الباقات
- راجع `app/usage_service.py` لتفاصيل التتبع

---

**تم التطبيق بواسطة:** فريق التطوير  
**التاريخ:** 2026-01-18  
**الحالة:** ✅ جاهز للاستخدام
