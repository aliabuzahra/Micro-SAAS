# Unified Micro SaaS Platform Architecture

**Last Updated:** 2024-01-21  
**Status:** DESIGN PHASE

---

## Overview

Consolidate all Micro SaaS applications (football_players, queues, and future apps) into a single unified platform with shared resources and infrastructure.

---

## Current State

### Separate Applications
- **football_players** - Python/FastAPI backend, Next.js frontend
- **queues** - Python/FastAPI backend, API-only
- Each has its own:
  - Database
  - Authentication
  - Tenant management
  - Subscription management
  - Usage tracking

### Problems
- ❌ Duplicate infrastructure
- ❌ Separate deployments
- ❌ No shared tenant management
- ❌ Duplicate subscription/billing logic
- ❌ Inefficient resource usage
- ❌ Complex deployment process

---

## Target Architecture: Unified Platform

### Core Platform Services (Shared)

#### 1. **Platform Core** (Shared Backend)
- **Technology:** .NET Core 9.0 (or Python/FastAPI)
- **Purpose:** Central platform services
- **Services:**
  - Tenant Management Service
  - Authentication Service (JWT, API Keys)
  - Subscription Management Service
  - Usage Tracking Service
  - Billing/Invoice Service
  - Payment Integration (Stripe)
  - Rate Limiting Service
  - API Gateway

#### 2. **Application Services** (Microservices)
- **Football Players Service** - Match management, ratings
- **Queues Service** - Queue operations
- **Future Services** - Additional applications

#### 3. **Shared Database**
- **PostgreSQL** - Single database with schema per tenant or shared tables
- **Tables:**
  - `tenants` - All tenants
  - `users` - Platform users (can access multiple apps)
  - `subscriptions` - Tenant subscriptions
  - `usage_tracking` - Cross-application usage
  - `invoices` - Billing
  - `api_keys` - Tenant API keys
  - Application-specific tables (namespaced)

#### 4. **Shared Infrastructure**
- **Redis** - Caching, rate limiting, sessions
- **Message Queue** - RabbitMQ/Kafka for async operations
- **File Storage** - S3/MinIO for shared assets
- **Monitoring** - Prometheus, Grafana
- **Logging** - Centralized logging (ELK stack)

---

## Architecture Design

### Option A: Monolithic Platform (Recommended for Start)

```
┌─────────────────────────────────────────────────┐
│         Unified Platform API Gateway            │
│  (Authentication, Rate Limiting, Routing)       │
└─────────────────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┐
        │             │             │
┌───────▼──────┐ ┌───▼──────┐ ┌───▼──────┐
│   Platform   │ │ Football  │ │  Queues  │
│     Core     │ │  Players  │ │  Service │
│   Services   │ │  Service   │ │          │
└───────┬──────┘ └───┬───────┘ └───┬──────┘
        │             │             │
        └─────────────┼─────────────┘
                      │
        ┌─────────────▼─────────────┐
        │   Shared PostgreSQL DB    │
        │   + Redis Cache           │
        └───────────────────────────┘
```

### Option B: Microservices Architecture (Future)

```
┌─────────────────────────────────────────────────┐
│              API Gateway (Kong/Nginx)           │
└─────────────────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┐
        │             │             │
┌───────▼──────┐ ┌───▼──────┐ ┌───▼──────┐
│   Platform   │ │ Football  │ │  Queues  │
│     Core     │ │  Players  │ │  Service │
│   Service    │ │  Service  │ │          │
└───────┬──────┘ └───┬───────┘ └───┬──────┘
        │             │             │
        └─────────────┼─────────────┘
                      │
        ┌─────────────▼─────────────┐
        │   Shared Infrastructure   │
        │   - PostgreSQL            │
        │   - Redis                 │
        │   - Message Queue         │
        └───────────────────────────┘
```

---

## Shared Resources Design

### 1. Shared Database Schema

```sql
-- Platform Core Tables
tenants
  - id, name, api_key, created_at, updated_at

users (platform-wide)
  - id, tenant_id, email, password_hash, name, created_at

subscriptions
  - id, tenant_id, plan_type, status, current_period_start, current_period_end

usage_tracking
  - id, tenant_id, application_name, metric_type, count, period_start, period_end

invoices
  - id, tenant_id, amount, status, due_date, paid_at

api_keys
  - id, tenant_id, key_hash, name, created_at, last_used_at

-- Application-Specific Tables (Namespaced)
fp_matches (football_players)
fp_ratings
fp_venues

q_queues (queues)
q_queue_items
```

### 2. Shared Services

#### Tenant Management Service
- Create/update tenants
- Tenant isolation enforcement
- API key management
- Tenant configuration

#### Authentication Service
- User registration/login
- JWT token generation
- API key validation
- OTP management
- Password reset

#### Subscription Service
- Plan management
- Subscription creation/updates
- Plan limit enforcement
- Billing period management

#### Usage Tracking Service
- Track usage across all applications
- Enforce limits per plan
- Generate usage reports
- Alert on limit approaching

#### Billing Service
- Invoice generation
- Payment processing (Stripe)
- Subscription renewals
- Payment failure handling

---

## Implementation Plan

### Phase 1: Platform Core Setup (Weeks 1-4)

#### Week 1-2: Shared Database & Models
- [ ] Create unified database schema
- [ ] Design shared tenant model
- [ ] Design shared user model
- [ ] Design shared subscription model
- [ ] Design shared usage tracking model
- [ ] Create migration scripts

#### Week 3-4: Platform Core Services
- [ ] Tenant Management Service
- [ ] Authentication Service
- [ ] Subscription Service
- [ ] Usage Tracking Service
- [ ] API Gateway/Routing

### Phase 2: Application Integration (Weeks 5-8)

#### Week 5-6: Football Players Integration
- [ ] Migrate to use shared tenant service
- [ ] Migrate to use shared auth service
- [ ] Update database schema (namespaced tables)
- [ ] Update services to use shared infrastructure
- [ ] Test integration

#### Week 7-8: Queues Integration
- [ ] Migrate to use shared tenant service
- [ ] Migrate to use shared auth service
- [ ] Update database schema (namespaced tables)
- [ ] Update services to use shared infrastructure
- [ ] Test integration

### Phase 3: Unified Frontend (Weeks 9-12)

#### Week 9-10: Platform Dashboard
- [ ] Create unified admin dashboard
- [ ] Tenant management UI
- [ ] Subscription management UI
- [ ] Usage monitoring UI

#### Week 11-12: Application UIs
- [ ] Football Players UI (integrated)
- [ ] Queues UI (integrated)
- [ ] Single sign-on
- [ ] Navigation between apps

### Phase 4: Deployment & Infrastructure (Weeks 13-14)

#### Week 13: Infrastructure Setup
- [ ] Docker containerization
- [ ] Docker Compose for local dev
- [ ] Kubernetes manifests (if needed)
- [ ] CI/CD pipeline

#### Week 14: Deployment
- [ ] Production deployment
- [ ] Monitoring setup
- [ ] Logging setup
- [ ] Backup strategy

---

## Project Structure

```
unified-platform/
├── platform-core/              # Shared platform services
│   ├── Services/
│   │   ├── TenantService
│   │   ├── AuthService
│   │   ├── SubscriptionService
│   │   ├── UsageTrackingService
│   │   └── BillingService
│   ├── Models/                 # Shared models
│   ├── Data/                   # Shared DbContext
│   └── Controllers/            # Platform API
│
├── applications/
│   ├── football-players/      # Football Players app
│   │   ├── Services/
│   │   ├── Models/            # App-specific models
│   │   └── Controllers/
│   │
│   └── queues/                 # Queues app
│       ├── Services/
│       ├── Models/
│       └── Controllers/
│
├── shared/
│   ├── Infrastructure/         # Shared infrastructure
│   ├── Middleware/            # Shared middleware
│   └── Utilities/             # Shared utilities
│
├── frontend/
│   ├── platform-dashboard/    # Admin dashboard
│   ├── football-players/       # App UI
│   └── queues/                # App UI
│
└── deployment/
    ├── docker/
    ├── kubernetes/
    └── scripts/
```

---

## Technology Stack

### Backend
- **Platform Core:** .NET Core 9.0 (or Python/FastAPI)
- **Applications:** Can be .NET Core 9.0 or Python/FastAPI
- **API Gateway:** Kong, Nginx, or ASP.NET Core

### Database
- **Primary:** PostgreSQL (shared)
- **Cache:** Redis
- **Message Queue:** RabbitMQ or Azure Service Bus

### Frontend
- **Platform Dashboard:** React + TypeScript
- **Application UIs:** React + TypeScript
- **Shared Components:** Component library

### Infrastructure
- **Containerization:** Docker
- **Orchestration:** Docker Compose (dev), Kubernetes (prod)
- **Monitoring:** Prometheus + Grafana
- **Logging:** ELK Stack or Seq

---

## Benefits

### ✅ Advantages
- **Single Deployment** - Deploy once, all apps available
- **Shared Infrastructure** - Reduced costs
- **Unified Tenant Management** - One tenant can use multiple apps
- **Cross-App Features** - Users can access multiple apps with one account
- **Centralized Billing** - One subscription for multiple apps
- **Easier Maintenance** - Update shared services once
- **Better Resource Utilization** - Shared database, cache, etc.

### ⚠️ Considerations
- **Single Point of Failure** - Need proper redundancy
- **Scaling Complexity** - Need to scale shared resources
- **Database Size** - Single database for all apps
- **Deployment Coordination** - Need to coordinate deployments

---

## Migration Strategy

### Option 1: Big Bang (Not Recommended)
- Migrate everything at once
- High risk
- Long downtime

### Option 2: Gradual Migration (Recommended)
1. **Phase 1:** Create platform core, keep apps separate
2. **Phase 2:** Migrate one app at a time
3. **Phase 3:** Integrate frontends
4. **Phase 4:** Full consolidation

### Option 3: Strangler Fig Pattern (Best for Production)
1. Create new unified platform alongside existing
2. Gradually route traffic to new platform
3. Migrate features one by one
4. Decommission old systems

---

## Next Steps

1. **Decide on Technology Stack** - .NET Core 9.0 or Python/FastAPI for platform core
2. **Design Database Schema** - Unified schema with namespacing
3. **Create Platform Core** - Shared services first
4. **Migrate Applications** - One at a time
5. **Unified Frontend** - Single dashboard with app navigation

---

**Status:** Design Phase - Ready to start implementation
