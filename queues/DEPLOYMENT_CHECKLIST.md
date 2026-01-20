# قائمة التحقق من الرفع (Deployment Checklist)

## قبل الرفع

### 1. Environment Variables
- [ ] `SECRET_KEY` تم تغييره من القيمة الافتراضية
- [ ] `DATABASE_URL` صحيح ويشير لقاعدة البيانات الصحيحة
- [ ] `REDIS_URL` صحيح ويشير لـ Redis الصحيح
- [ ] `DEBUG=False` في الإنتاج
- [ ] جميع المتغيرات موجودة في `.env` أو Kubernetes secrets

### 2. Database
- [ ] قاعدة البيانات تم إنشاؤها
- [ ] Migrations جاهزة (`alembic/versions/001_initial_migration.py`)
- [ ] تم اختبار الاتصال بقاعدة البيانات
- [ ] Backup strategy محددة

### 3. Redis
- [ ] Redis يعمل ومتاح
- [ ] تم اختبار الاتصال بـ Redis
- [ ] Memory limits محددة
- [ ] Persistence configured (AOF/RDB)

### 4. Docker
- [ ] Dockerfile موجود وصحيح
- [ ] `.dockerignore` موجود
- [ ] الصورة تبنى بنجاح: `docker build -t queue-saas .`
- [ ] الصورة تعمل محلياً: `docker run --env-file .env queue-saas`

### 5. Kubernetes (إذا كان مستخدماً)
- [ ] `k8s/deployment.yaml` محدث بالصورة الصحيحة
- [ ] Secrets تم إنشاؤها
- [ ] Health checks configured
- [ ] Resource limits محددة
- [ ] HPA configured (اختياري)

## أثناء الرفع

### 1. بناء الصورة
```bash
docker build -t queue-saas:latest .
docker tag queue-saas:latest your-registry/queue-saas:latest
docker push your-registry/queue-saas:latest
```

### 2. تشغيل Migrations
```bash
# محلياً أو في pod
alembic upgrade head
```

### 3. رفع Kubernetes
```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service-monitor.yaml
```

### 4. التحقق
```bash
kubectl get pods -l app=queue-saas
kubectl logs <pod-name>
```

## بعد الرفع

### 1. Health Checks
- [ ] `/health` يعيد `{"status": "healthy"}`
- [ ] `/ready` يعيد `{"status": "ready"}`
- [ ] Pods في حالة `Running`

### 2. API Tests
- [ ] يمكن الحصول على token: `POST /auth/token`
- [ ] يمكن إنشاء queue: `POST /queues`
- [ ] يمكن join queue: `POST /queues/{id}/join`
- [ ] يمكن check status: `GET /queues/{id}/status`

### 3. Monitoring
- [ ] Metrics مرئية في `/metrics`
- [ ] Prometheus يجمع البيانات (إذا كان مستخدماً)
- [ ] لا توجد أخطاء في logs
- [ ] Rate limiting يعمل

### 4. Security
- [ ] Security headers موجودة
- [ ] Rate limiting مفعّل
- [ ] HTTPS configured (إذا كان مستخدماً)
- [ ] WAF configured (إذا كان مستخدماً)

## Production Readiness

### Performance
- [ ] Connection pooling configured
- [ ] Workers عدد مناسب (4+)
- [ ] Resource limits محددة
- [ ] Load testing تم (اختياري)

### Reliability
- [ ] Health checks configured
- [ ] Readiness probes configured
- [ ] Liveness probes configured
- [ ] Restart policy configured
- [ ] Backup strategy

### Security
- [ ] `SECRET_KEY` قوي وآمن
- [ ] Rate limiting مفعّل
- [ ] Security headers موجودة
- [ ] Database credentials آمنة
- [ ] Redis credentials آمنة (إذا كان مستخدماً)

### Monitoring
- [ ] Prometheus metrics
- [ ] Logging configured
- [ ] Alerts configured (اختياري)
- [ ] Dashboard configured (اختياري)

## Rollback Plan

- [ ] معرفة كيفية rollback deployment
- [ ] معرفة كيفية rollback migrations
- [ ] Backup strategy للبيانات
- [ ] Documented rollback procedures

## Documentation

- [ ] README.md محدث
- [ ] DEPLOYMENT.md موجود
- [ ] API documentation (Swagger) يعمل
- [ ] Environment variables documented

## Notes

- تاريخ الرفع: ___________
- البيئة: ___________
- النسخة: ___________
- المسؤول: ___________

---

**ملاحظة**: هذه القائمة يجب مراجعتها قبل كل رفع للإنتاج.
