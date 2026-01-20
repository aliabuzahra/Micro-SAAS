# تخطيط السعة - معادلة حساب عدد المستخدمين لكل سيرفر
## Capacity Planning - Users per Server Calculation

**تاريخ التقرير:** 2026-01-18 14:54:35  
**إعداد:** فريق DevOps والبنية التحتية

---

## 📊 ملخص تنفيذي

هذا الدليل يوضح كيفية حساب عدد المستخدمين الذين يمكن لكل سيرفر التعامل معهم بناءً على:
- الموارد المتاحة (CPU, Memory)
- نمط الاستخدام (Usage Pattern)
- معايير الأداء (Performance Targets)

---

## 🎯 المعادلة الأساسية

### المعادلة العامة

```
Users per Server = (Server Capacity / User Load) × Efficiency Factor
```

حيث:
- **Server Capacity:** قدرة السيرفر (req/s, CPU, Memory)
- **User Load:** الحمل لكل مستخدم (req/s per user)
- **Efficiency Factor:** عامل الكفاءة (عادة 0.7-0.8 للـ safety margin)

---

## 📐 المعادلات التفصيلية

### 1. بناءً على Throughput (العمليات في الثانية)

```
Users per Server = (Server Throughput / Average Requests per User per Second) × Safety Factor
```

**مثال:**
- Server Throughput: 2,000 req/s
- Average Requests per User: 0.5 req/s (user makes 1 request every 2 seconds)
- Safety Factor: 0.8 (80% utilization)

```
Users per Server = (2,000 / 0.5) × 0.8 = 4,000 × 0.8 = 3,200 users
```

---

### 2. بناءً على CPU

```
Users per Server = (Available CPU Cores × CPU per Request × CPU Efficiency) / CPU per User
```

**مثال:**
- Available CPU Cores: 4 cores
- CPU per Request: 0.001 cores (0.1% per request)
- CPU Efficiency: 0.75 (75% utilization)
- CPU per User: 0.0005 cores (0.05% per user)

```
Users per Server = (4 × 0.001 × 0.75) / 0.0005 = 0.003 / 0.0005 = 6,000 users
```

---

### 3. بناءً على Memory

```
Users per Server = (Available Memory / Memory per User) × Memory Efficiency
```

**مثال:**
- Available Memory: 4 GB (4,096 MB)
- Memory per User: 0.5 MB (average)
- Memory Efficiency: 0.8 (80% utilization, leaving 20% for OS)

```
Users per Server = (4,096 / 0.5) × 0.8 = 8,192 × 0.8 = 6,553 users
```

---

### 4. بناءً على Database Connections

```
Users per Server = (Database Pool Size / Active Connections per User) × Connection Efficiency
```

**مثال:**
- Database Pool Size: 20 connections
- Active Connections per User: 0.01 (1% of users have active connection)
- Connection Efficiency: 0.9 (90% utilization)

```
Users per Server = (20 / 0.01) × 0.9 = 2,000 × 0.9 = 1,800 users
```

---

### 5. بناءً على Redis Connections

```
Users per Server = (Redis Pool Size / Redis Connections per User) × Redis Efficiency
```

**مثال:**
- Redis Pool Size: 50 connections
- Redis Connections per User: 0.02 (2% of users have active Redis connection)
- Redis Efficiency: 0.9 (90% utilization)

```
Users per Server = (50 / 0.02) × 0.9 = 2,500 × 0.9 = 2,250 users
```

---

## 🔢 المعادلة الشاملة (Comprehensive Formula)

### حساب العدد النهائي

```
Users per Server = MIN(
    Throughput-based Users,
    CPU-based Users,
    Memory-based Users,
    Database-based Users,
    Redis-based Users
)
```

**السبب:** النظام محدود بأضعف رابط (bottleneck).

---

## 📊 جداول المرجع السريع

### جدول 1: بناءً على Server Specifications

| Server Specs | Throughput | CPU Users | Memory Users | DB Users | Redis Users | **Final Users** |
|-------------|------------|-----------|--------------|----------|-------------|-----------------|
| **2 CPU, 2 GB** | 1,000 req/s | 3,000 | 3,200 | 1,800 | 2,250 | **1,000** ⚠️ |
| **4 CPU, 4 GB** | 2,000 req/s | 6,000 | 6,553 | 1,800 | 2,250 | **1,800** ✅ |
| **8 CPU, 8 GB** | 4,000 req/s | 12,000 | 13,107 | 1,800 | 2,250 | **1,800** ✅ |
| **16 CPU, 16 GB** | 8,000 req/s | 24,000 | 26,214 | 1,800 | 2,250 | **1,800** ✅ |

**الملاحظات:**
- ⚠️ **2 CPU, 2 GB:** محدود بـ Throughput (1,000 users)
- ✅ **4+ CPU, 4+ GB:** محدود بـ Database Connections (1,800 users)

**الخلاصة:** Database connections هي الـ bottleneck الرئيسي.

---

### جدول 2: بناءً على Usage Patterns

| Usage Pattern | Req/User/sec | CPU/User | Memory/User | **Users per Server (4 CPU, 4 GB)** |
|---------------|--------------|----------|-------------|-------------------------------------|
| **Light** | 0.1 | 0.0001 | 0.1 MB | **18,000** |
| **Medium** | 0.5 | 0.0005 | 0.5 MB | **3,600** |
| **Heavy** | 2.0 | 0.002 | 2.0 MB | **900** |
| **Very Heavy** | 5.0 | 0.005 | 5.0 MB | **360** |

**الملاحظات:**
- **Light:** مستخدمون نادراً ما يستخدمون النظام
- **Medium:** مستخدمون عاديون (افتراضي)
- **Heavy:** مستخدمون نشطون جداً
- **Very Heavy:** مستخدمون محترفون أو bots

---

### جدول 3: بناءً على Performance Targets

| Target P95 Latency | Max Throughput | Users per Server | Notes |
|-------------------|-----------------|------------------|-------|
| **< 100ms** | 1,500 req/s | **1,200** | Very fast |
| **< 200ms** | 2,000 req/s | **1,600** | Fast (Recommended) |
| **< 500ms** | 2,500 req/s | **2,000** | Acceptable |
| **< 1000ms** | 3,000 req/s | **2,400** | Slow |

**الملاحظات:**
- كلما كان الـ latency target أقل، كلما قل عدد المستخدمين
- **Recommended:** < 200ms P95 latency

---

## 🧮 أمثلة عملية

### مثال 1: تطبيق متوسط الاستخدام

**المعطيات:**
- Server: 4 CPU, 4 GB RAM
- Usage Pattern: Medium (0.5 req/s per user)
- Target P95 Latency: < 200ms
- Database Pool: 20 connections
- Redis Pool: 50 connections

**الحساب:**

1. **Throughput-based:**
   ```
   Users = (2,000 / 0.5) × 0.8 = 3,200 users
   ```

2. **CPU-based:**
   ```
   Users = (4 × 0.001 × 0.75) / 0.0005 = 6,000 users
   ```

3. **Memory-based:**
   ```
   Users = (4,096 / 0.5) × 0.8 = 6,553 users
   ```

4. **Database-based:**
   ```
   Users = (20 / 0.01) × 0.9 = 1,800 users
   ```

5. **Redis-based:**
   ```
   Users = (50 / 0.02) × 0.9 = 2,250 users
   ```

**النتيجة:**
```
Users per Server = MIN(3,200, 6,000, 6,553, 1,800, 2,250) = 1,800 users
```

**Bottleneck:** Database Connections (20 connections)

**التوصية:** زيادة Database Pool Size إلى 50 للحصول على 4,500 users per server.

---

### مثال 2: تطبيق عالي الاستخدام

**المعطيات:**
- Server: 8 CPU, 8 GB RAM
- Usage Pattern: Heavy (2.0 req/s per user)
- Target P95 Latency: < 500ms
- Database Pool: 50 connections
- Redis Pool: 100 connections

**الحساب:**

1. **Throughput-based:**
   ```
   Users = (4,000 / 2.0) × 0.8 = 1,600 users
   ```

2. **CPU-based:**
   ```
   Users = (8 × 0.001 × 0.75) / 0.002 = 3,000 users
   ```

3. **Memory-based:**
   ```
   Users = (8,192 / 2.0) × 0.8 = 3,277 users
   ```

4. **Database-based:**
   ```
   Users = (50 / 0.01) × 0.9 = 4,500 users
   ```

5. **Redis-based:**
   ```
   Users = (100 / 0.02) × 0.9 = 4,500 users
   ```

**النتيجة:**
```
Users per Server = MIN(1,600, 3,000, 3,277, 4,500, 4,500) = 1,600 users
```

**Bottleneck:** Throughput (4,000 req/s)

**التوصية:** إضافة pods إضافية أو تحسين الأداء.

---

## 🔧 تحسين السعة (Capacity Optimization)

### 1. زيادة Database Pool Size

**المعادلة:**
```
New Users = Old Users × (New Pool Size / Old Pool Size)
```

**مثال:**
- Old Pool: 20 connections → 1,800 users
- New Pool: 50 connections

```
New Users = 1,800 × (50 / 20) = 1,800 × 2.5 = 4,500 users
```

---

### 2. تحسين Throughput

**المعادلة:**
```
New Users = Old Users × (New Throughput / Old Throughput)
```

**مثال:**
- Old Throughput: 2,000 req/s → 1,600 users
- New Throughput: 3,000 req/s (تحسينات في الكود)

```
New Users = 1,600 × (3,000 / 2,000) = 1,600 × 1.5 = 2,400 users
```

---

### 3. تقليل Memory per User

**المعادلة:**
```
New Users = Old Users × (Old Memory per User / New Memory per User)
```

**مثال:**
- Old Memory per User: 0.5 MB → 6,553 users
- New Memory per User: 0.3 MB (تحسينات في الكود)

```
New Users = 6,553 × (0.5 / 0.3) = 6,553 × 1.67 = 10,922 users
```

---

## 📈 معادلة التوسع (Scaling Formula)

### عدد السيرفرات المطلوبة

```
Required Servers = Total Users / Users per Server
```

**مثال:**
- Total Users: 10,000
- Users per Server: 1,800

```
Required Servers = 10,000 / 1,800 = 5.56 ≈ 6 servers
```

**مع Safety Margin (20%):**
```
Required Servers = (Total Users / Users per Server) × 1.2
Required Servers = (10,000 / 1,800) × 1.2 = 5.56 × 1.2 = 6.67 ≈ 7 servers
```

---

## 🎯 التوصيات النهائية

### للإنتاج (Production)

**Server Specifications:**
- **CPU:** 4+ cores
- **Memory:** 4+ GB
- **Database Pool:** 50+ connections
- **Redis Pool:** 100+ connections

**Expected Capacity:**
- **Light Usage:** 18,000 users/server
- **Medium Usage:** 4,500 users/server (مع DB pool 50)
- **Heavy Usage:** 1,600 users/server

**Scaling Strategy:**
- **Horizontal:** إضافة pods عند > 80% capacity
- **Vertical:** زيادة resources عند > 80% CPU/Memory
- **Database:** زيادة pool size عند > 80% connections

---

## 📝 الخلاصة

### المعادلة النهائية

```
Users per Server = MIN(
    (Server Throughput / Avg Req per User) × 0.8,
    (CPU Cores × 0.001 × 0.75) / CPU per User,
    (Available Memory / Memory per User) × 0.8,
    (DB Pool Size / 0.01) × 0.9,
    (Redis Pool Size / 0.02) × 0.9
)
```

### القيم الافتراضية الموصى بها

| Resource | Default Value | Notes |
|----------|---------------|-------|
| **Avg Req per User** | 0.5 req/s | Medium usage |
| **CPU per User** | 0.0005 cores | 0.05% per user |
| **Memory per User** | 0.5 MB | Average |
| **DB Connections per User** | 0.01 (1%) | 1% of users active |
| **Redis Connections per User** | 0.02 (2%) | 2% of users active |
| **Safety Factor** | 0.8 (80%) | 20% safety margin |

---

**تم إعداد الدليل بواسطة:** فريق DevOps والبنية التحتية  
**التاريخ:** 2026-01-18 14:54:35  
**الحالة:** ✅ **جاهز للاستخدام**
