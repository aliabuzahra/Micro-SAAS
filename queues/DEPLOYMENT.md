# دليل الرفع (Deployment Guide)

دليل شامل لرفع Queue Management SaaS إلى الإنتاج.

## المتطلبات الأساسية

- Docker و Docker Compose
- Kubernetes cluster (للرفع على K8s)
- PostgreSQL 12+
- Redis 6+
- Python 3.9+ (للتنمية المحلية)

## خطوات الرفع

### 1. إعداد Environment Variables

أنشئ ملف `.env` من `env.template`:

```bash
cp env.template .env
```

عدّل القيم المهمة:

```env
# Database - يجب تغييرها
DATABASE_URL=postgresql://user:password@postgres-host:5432/queue_saas

# Redis - يجب تغييرها
REDIS_URL=redis://redis-host:6379/0

# JWT - مهم جداً! يجب تغييرها
SECRET_KEY=your-very-secure-secret-key-here-min-32-chars

# Application
APP_NAME=Queue SaaS
DEBUG=False
WORKERS=4
```

**⚠️ مهم**: `SECRET_KEY` يجب أن يكون:
- عشوائي وقوي (32+ حرف)
- مختلف لكل بيئة
- محفوظ بشكل آمن

### 2. إعداد قاعدة البيانات

#### باستخدام Docker Compose (للتنمية):

```bash
docker-compose up -d postgres redis
```

#### إعداد Migrations:

```bash
# تأكد أن قاعدة البيانات تعمل
# ثم قم بتشغيل migrations
alembic upgrade head
```

### 3. بناء Docker Image

```bash
# بناء الصورة
docker build -t queue-saas:latest .

# اختبار الصورة محلياً
docker run -p 8000:8000 --env-file .env queue-saas:latest
```

### 4. رفع الصورة إلى Registry

```bash
# تسجيل الدخول إلى Docker Registry
docker login your-registry.com

# Tag الصورة
docker tag queue-saas:latest your-registry.com/queue-saas:latest

# رفع الصورة
docker push your-registry.com/queue-saas:latest
```

### 5. الرفع على Kubernetes

#### أ. إنشاء Secrets

```bash
kubectl create secret generic queue-saas-secrets \
  --from-literal=database-url='postgresql://user:pass@postgres:5432/queue_saas' \
  --from-literal=redis-url='redis://redis:6379/0' \
  --from-literal=secret-key='your-secret-key-here'
```

#### ب. تحديث deployment.yaml

عدّل `k8s/deployment.yaml`:

```yaml
image: your-registry.com/queue-saas:latest
```

#### ج. تطبيق Kubernetes Configs

```bash
# تطبيق Deployment
kubectl apply -f k8s/deployment.yaml

# تطبيق Service
kubectl apply -f k8s/service-monitor.yaml

# تطبيق HPA (اختياري)
kubectl apply -f k8s/hpa.yaml

# التحقق من الحالة
kubectl get pods -l app=queue-saas
kubectl get svc queue-saas
```

#### د. تشغيل Migrations

```bash
# تشغيل migrations في pod
kubectl exec -it <pod-name> -- alembic upgrade head
```

أو استخدم Job:

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: queue-saas-migrations
spec:
  template:
    spec:
      containers:
      - name: alembic
        image: your-registry.com/queue-saas:latest
        command: ["alembic", "upgrade", "head"]
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: queue-saas-secrets
              key: database-url
      restartPolicy: Never
```

### 6. إنشاء Tenant أولي

```bash
# داخل pod أو محلياً
kubectl exec -it <pod-name> -- python scripts/create_tenant.py my_tenant

# أو محلياً
python scripts/create_tenant.py my_tenant
```

احفظ `API_KEY` الذي سيظهر.

## التحقق من الرفع

### 1. Health Checks

```bash
# Health check
curl http://your-domain/health

# Readiness check
curl http://your-domain/ready

# يجب أن يعيد: {"status": "healthy"} أو {"status": "ready"}
```

### 2. API Test

```bash
# الحصول على token
curl -X POST "http://your-domain/auth/token?api_key=YOUR_API_KEY"

# إنشاء queue
curl -X POST "http://your-domain/queues" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "test_queue"}'
```

### 3. Metrics

```bash
# التحقق من Prometheus metrics
curl http://your-domain/metrics | grep queue
```

## إعدادات الإنتاج المهمة

### 1. Database Connection Pooling

تم ضبطه في `app/database.py`:
- `pool_size=20`: 20 اتصال أساسي
- `max_overflow=40`: 40 اتصال إضافي عند الحاجة

### 2. Redis Connection Pooling

تم ضبطه في `app/redis_client.py`:
- `max_connections=50`: 50 اتصال لكل pod

### 3. Workers

في Dockerfile: `--workers 4`

يمكن تعديله عبر environment variable:
```env
WORKERS=4
```

### 4. Rate Limiting

تم ضبطه في `app/rate_limit_config.py` - يمكن تعديله حسب الحاجة.

### 5. Security

- ✅ Rate limiting مفعّل
- ✅ Security headers
- ✅ WAF integration ready
- ⚠️ تأكد من تغيير `SECRET_KEY`

## Monitoring

### Prometheus

```bash
# ServiceMonitor موجود في k8s/service-monitor.yaml
# تأكد من تثبيت Prometheus Operator
kubectl apply -f k8s/service-monitor.yaml
```

### Key Metrics

- `queue_length{queue_id="X"}` - طول الطابور
- `rate_limit_blocks_total` - الطلبات المحظورة
- `http_request_duration_seconds` - زمن الاستجابة

## Troubleshooting

### Pods لا تبدأ

```bash
# تحقق من Logs
kubectl logs <pod-name>

# تحقق من Events
kubectl describe pod <pod-name>
```

### Database Connection Failed

- تحقق من `DATABASE_URL` في secrets
- تحقق من network policies
- تحقق من PostgreSQL accessibility

### Redis Connection Failed

- تحقق من `REDIS_URL` في secrets
- تحقق من Redis accessibility
- تحقق من Redis memory limits

### Migrations Failed

```bash
# تحقق من الاتصال
kubectl exec -it <pod-name> -- python -c "from app.database import engine; engine.connect()"

# تشغيل migrations يدوياً
kubectl exec -it <pod-name> -- alembic upgrade head
```

## Rollback

### Rollback Deployment

```bash
# عرض التاريخ
kubectl rollout history deployment/queue-saas

# Rollback للنسخة السابقة
kubectl rollout undo deployment/queue-saas

# Rollback لنسخة محددة
kubectl rollout undo deployment/queue-saas --to-revision=2
```

### Rollback Migrations

```bash
# Rollback migration واحد
kubectl exec -it <pod-name> -- alembic downgrade -1

# Rollback لنسخة محددة
kubectl exec -it <pod-name> -- alembic downgrade <revision>
```

## Best Practices

1. **استخدم Secrets**: لا تضع credentials في code
2. **Environment-specific configs**: `.env` مختلف لكل بيئة
3. **Health Checks**: تأكد من عمل `/health` و `/ready`
4. **Monitoring**: راقب Metrics باستمرار
5. **Backups**: نسخ احتياطي لقاعدة البيانات
6. **Staging First**: اختبر على staging قبل production
7. **Gradual Rollout**: استخدم rolling updates

## Production Checklist

- [ ] `SECRET_KEY` تم تغييره
- [ ] `DATABASE_URL` صحيح وآمن
- [ ] `REDIS_URL` صحيح
- [ ] Migrations تم تشغيلها
- [ ] Health checks تعمل
- [ ] Metrics مرئية في Prometheus
- [ ] Rate limiting مفعّل
- [ ] Security headers موجودة
- [ ] Logging configured
- [ ] Backups configured
- [ ] Monitoring alerts configured

## الدعم

للمساعدة، راجع:
- [README.md](README.md) - نظرة عامة
- [SECURITY.md](SECURITY.md) - الأمان
- [AUTOSCALING.md](AUTOSCALING.md) - التوسع التلقائي
