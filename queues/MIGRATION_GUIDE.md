# دليل تطبيق Migrations - Migration Guide

**تاريخ الإعداد:** 2026-01-18  
**الحالة:** ✅ جاهز للتطبيق

---

## 📋 ملخص

هذا الدليل يوضح كيفية تطبيق migrations على قاعدة البيانات لإضافة الجداول الجديدة:
- `subscriptions` - إدارة الاشتراكات
- `usage_tracking` - تتبع الاستخدام
- `invoices` - الفواتير

---

## ✅ التحقق من Migrations

### 1. التحقق من وجود Migrations

```bash
# التحقق من حالة migrations
make migrate-check

# أو مباشرة
python scripts/check_migrations.py
```

### 2. عرض Migrations المتاحة

```bash
alembic history
```

يجب أن ترى:
- `001_initial` - Migration الأساسية
- `002_subscriptions` - Migration الجديدة

---

## 🚀 تطبيق Migrations

### الطريقة 1: استخدام Makefile (موصى به)

```bash
make migrate
```

### الطريقة 2: استخدام Script مباشرة

```bash
python scripts/apply_migrations.py
```

### الطريقة 3: استخدام Alembic مباشرة

```bash
alembic upgrade head
```

---

## 📝 خطوات التطبيق

### 1. التحقق من Environment Variables

تأكد من إعداد `DATABASE_URL` في `.env`:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/queue_saas
```

### 2. التحقق من الاتصال بقاعدة البيانات

```bash
# اختبار الاتصال
python -c "from app.database import engine; engine.connect(); print('✅ Database connection successful')"
```

### 3. تطبيق Migrations

```bash
make migrate
```

### 4. التحقق من النجاح

```bash
# التحقق من حالة migrations
make migrate-check

# أو
alembic current
```

---

## 🔍 ما سيتم إنشاؤه

### 1. Enums جديدة:
- `subscriptionplan` - (free, starter, professional, enterprise)
- `subscriptionstatus` - (active, cancelled, expired, past_due)
- `invoicestatus` - (pending, paid, failed, refunded)
- `usagemetrictype` - (join, release, status, queue_created)

### 2. جداول جديدة:

#### `subscriptions`
- إدارة الاشتراكات لكل tenant
- نوع الباقة وحالة الاشتراك
- فترات الفوترة
- معلومات Stripe

#### `usage_tracking`
- تتبع الاستخدام لكل tenant
- نوع المقياس والعدد
- فترة التتبع

#### `invoices`
- الفواتير لكل tenant
- المبلغ والحالة
- معلومات Stripe

---

## ⚠️ ملاحظات مهمة

### 1. Backup قاعدة البيانات

**قبل تطبيق migrations، يُنصح بعمل backup:**

```bash
# PostgreSQL backup
pg_dump -U postgres queue_saas > backup_$(date +%Y%m%d_%H%M%S).sql
```

### 2. Migration لا يمكن التراجع عنها بسهولة

- Migration `002_subscriptions` تضيف جداول جديدة
- يمكن التراجع بـ `alembic downgrade -1` لكن احذر من فقدان البيانات

### 3. البيانات الموجودة

- Migrations الجديدة **لا تؤثر** على البيانات الموجودة
- الجداول القديمة (`tenants`, `queues`, `queue_entries`) تبقى كما هي
- الجداول الجديدة تُضاف فقط

---

## 🐛 استكشاف الأخطاء

### 1. خطأ: "Target database is not up to date"

**الحل:**
```bash
# تطبيق migrations المفقودة
alembic upgrade head
```

### 2. خطأ: "Can't locate revision identified by '001_initial'"

**الحل:**
```bash
# التحقق من وجود migrations
ls alembic/versions/

# إذا كانت موجودة، جرب:
alembic stamp head
alembic upgrade head
```

### 3. خطأ: "relation already exists"

**الحل:**
- الجداول موجودة بالفعل
- يمكنك التحقق من الحالة:
```bash
alembic current
```

### 4. خطأ: "connection refused"

**الحل:**
- تحقق من `DATABASE_URL`
- تأكد من أن PostgreSQL يعمل
- تحقق من الصلاحيات

---

## ✅ التحقق من النجاح

### 1. التحقق من الجداول

```sql
-- الاتصال بقاعدة البيانات
psql -U postgres -d queue_saas

-- التحقق من الجداول
\dt

-- يجب أن ترى:
-- subscriptions
-- usage_tracking
-- invoices
```

### 2. التحقق من Enums

```sql
-- التحقق من Enums
\dT+

-- يجب أن ترى:
-- subscriptionplan
-- subscriptionstatus
-- invoicestatus
-- usagemetrictype
```

### 3. التحقق من البيانات

```python
# اختبار Python
from app.database import SessionLocal
from app.models import Subscription, UsageTracking, Invoice

db = SessionLocal()
subscriptions = db.query(Subscription).count()
print(f"Subscriptions table: {subscriptions} rows")
```

---

## 📊 بعد التطبيق

### 1. اختبار النظام

```bash
# تشغيل الاختبارات
make test

# أو
pytest tests/test_usage_tracking.py
```

### 2. اختبار API

```bash
# تشغيل التطبيق
make run

# اختبار endpoint
curl http://localhost:8000/subscription
```

---

## 🔄 Rollback (إذا لزم الأمر)

### التراجع عن Migration الأخيرة

```bash
alembic downgrade -1
```

**تحذير:** هذا سيحذف الجداول الجديدة!

---

## 📝 Checklist

- [ ] Backup قاعدة البيانات
- [ ] التحقق من `DATABASE_URL`
- [ ] التحقق من الاتصال بقاعدة البيانات
- [ ] تطبيق migrations: `make migrate`
- [ ] التحقق من النجاح: `make migrate-check`
- [ ] اختبار النظام
- [ ] التحقق من الجداول في قاعدة البيانات

---

## 🎯 الخلاصة

### الخطوات السريعة:

```bash
# 1. التحقق من الحالة
make migrate-check

# 2. تطبيق migrations
make migrate

# 3. التحقق من النجاح
make migrate-check

# 4. اختبار النظام
make test
```

---

**تم إعداد الدليل بواسطة:** فريق التطوير  
**التاريخ:** 2026-01-18  
**الحالة:** ✅ جاهز للتطبيق
