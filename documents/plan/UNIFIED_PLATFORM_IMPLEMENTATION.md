# Unified Platform Implementation Plan

**Last Updated:** 2024-01-21  
**Status:** STARTING

---

## Implementation Strategy

### Phase 1: Platform Core Foundation (Weeks 1-4)

#### Week 1-2: Shared Database Schema
- [ ] Design unified database schema
- [ ] Create shared tenant model
- [ ] Create shared user model
- [ ] Create shared subscription model
- [ ] Create shared usage tracking model
- [ ] Create shared billing/invoice model
- [ ] Design application-specific table namespacing

#### Week 3-4: Platform Core Services
- [ ] Tenant Management Service
- [ ] Authentication Service (JWT + API Keys)
- [ ] Subscription Service
- [ ] Usage Tracking Service
- [ ] Billing Service
- [ ] API Gateway/Routing

### Phase 2: Application Integration (Weeks 5-10)

#### Week 5-7: Football Players Integration
- [ ] Migrate to use shared tenant service
- [ ] Migrate to use shared auth service
- [ ] Update database schema (namespaced tables: `fp_*`)
- [ ] Update services to use shared infrastructure
- [ ] Test integration

#### Week 8-10: Queues Integration
- [ ] Migrate to use shared tenant service
- [ ] Migrate to use shared auth service
- [ ] Update database schema (namespaced tables: `q_*`)
- [ ] Update services to use shared infrastructure
- [ ] Test integration

### Phase 3: Unified Frontend (Weeks 11-14)

#### Week 11-12: Platform Dashboard
- [ ] Create unified admin dashboard
- [ ] Tenant management UI
- [ ] Subscription management UI
- [ ] Usage monitoring UI
- [ ] Application navigation

#### Week 13-14: Application UIs Integration
- [ ] Football Players UI (integrated)
- [ ] Queues UI (integrated)
- [ ] Single sign-on
- [ ] Navigation between apps

### Phase 4: Deployment (Weeks 15-16)

#### Week 15: Infrastructure
- [ ] Docker containerization
- [ ] Docker Compose for local dev
- [ ] Kubernetes manifests
- [ ] CI/CD pipeline

#### Week 16: Production Deployment
- [ ] Production deployment
- [ ] Monitoring setup
- [ ] Logging setup
- [ ] Backup strategy

---

## Database Schema Design

### Shared Platform Tables

```sql
-- Tenants (shared across all apps)
CREATE TABLE tenants (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,
    api_key VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP
);

-- Platform Users (can access multiple apps)
CREATE TABLE platform_users (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER REFERENCES tenants(id),
    email VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(tenant_id, email)
);

-- Subscriptions (shared billing)
CREATE TABLE subscriptions (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER REFERENCES tenants(id),
    plan_type VARCHAR(50) NOT NULL,
    status VARCHAR(50) NOT NULL,
    current_period_start TIMESTAMP,
    current_period_end TIMESTAMP,
    stripe_subscription_id VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Usage Tracking (cross-application)
CREATE TABLE usage_tracking (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER REFERENCES tenants(id),
    application_name VARCHAR(100) NOT NULL, -- 'football_players', 'queues'
    metric_type VARCHAR(100) NOT NULL,
    count INTEGER DEFAULT 0,
    period_start TIMESTAMP,
    period_end TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Invoices (shared billing)
CREATE TABLE invoices (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER REFERENCES tenants(id),
    amount DECIMAL(10,2) NOT NULL,
    status VARCHAR(50) NOT NULL,
    due_date TIMESTAMP,
    paid_at TIMESTAMP,
    stripe_invoice_id VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW()
);

-- API Keys (shared authentication)
CREATE TABLE api_keys (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER REFERENCES tenants(id),
    key_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    last_used_at TIMESTAMP
);
```

### Application-Specific Tables (Namespaced)

```sql
-- Football Players Tables
CREATE TABLE fp_matches (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER REFERENCES tenants(id),
    creator_id INTEGER REFERENCES platform_users(id),
    venue_id INTEGER,
    city VARCHAR(255),
    location JSONB,
    date_time TIMESTAMP,
    required_players INTEGER,
    status VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE fp_ratings (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER REFERENCES tenants(id),
    match_id INTEGER REFERENCES fp_matches(id),
    from_user_id INTEGER REFERENCES platform_users(id),
    to_user_id INTEGER REFERENCES platform_users(id),
    stars INTEGER CHECK (stars >= 1 AND stars <= 5),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE fp_venues (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER REFERENCES tenants(id),
    name VARCHAR(255),
    city VARCHAR(255),
    location JSONB,
    is_active BOOLEAN DEFAULT TRUE
);

-- Queues Tables
CREATE TABLE q_queues (
    id SERIAL PRIMARY KEY,
    tenant_id INTEGER REFERENCES tenants(id),
    name VARCHAR(255) NOT NULL,
    ttl_seconds INTEGER,
    is_paused BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE q_queue_items (
    id SERIAL PRIMARY KEY,
    queue_id INTEGER REFERENCES q_queues(id),
    tenant_id INTEGER REFERENCES tenants(id),
    data JSONB,
    state VARCHAR(50),
    ttl_expires_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);
```

---

## Project Structure

```
unified-platform/
├── platform-core/              # Shared platform services
│   ├── Services/
│   │   ├── TenantService.cs
│   │   ├── AuthService.cs
│   │   ├── SubscriptionService.cs
│   │   ├── UsageTrackingService.cs
│   │   └── BillingService.cs
│   ├── Models/                 # Shared models
│   │   ├── Tenant.cs
│   │   ├── PlatformUser.cs
│   │   ├── Subscription.cs
│   │   └── UsageTracking.cs
│   ├── Data/                   # Shared DbContext
│   │   └── PlatformDbContext.cs
│   └── Controllers/            # Platform API
│       ├── TenantsController.cs
│       ├── AuthController.cs
│       └── SubscriptionsController.cs
│
├── applications/
│   ├── football-players/      # Football Players app
│   │   ├── Services/
│   │   │   ├── MatchService.cs
│   │   │   ├── RatingService.cs
│   │   │   └── VenueService.cs
│   │   ├── Models/            # App-specific models
│   │   │   ├── Match.cs
│   │   │   ├── Rating.cs
│   │   │   └── Venue.cs
│   │   └── Controllers/
│   │       ├── MatchesController.cs
│   │       ├── RatingsController.cs
│   │       └── VenuesController.cs
│   │
│   └── queues/                 # Queues app
│       ├── Services/
│       │   └── QueueService.cs
│       ├── Models/
│       │   ├── Queue.cs
│       │   └── QueueItem.cs
│       └── Controllers/
│           └── QueuesController.cs
│
├── shared/
│   ├── Infrastructure/         # Shared infrastructure
│   │   ├── Middleware/
│   │   │   ├── TenantContextMiddleware.cs
│   │   │   └── RateLimitingMiddleware.cs
│   │   └── Extensions/
│   └── Utilities/             # Shared utilities
│
├── frontend/
│   ├── platform-dashboard/    # Admin dashboard
│   ├── football-players/       # App UI
│   └── queues/                # App UI
│
└── deployment/
    ├── docker/
    │   ├── Dockerfile
    │   └── docker-compose.yml
    ├── kubernetes/
    └── scripts/
```

---

## Technology Decision

### Option A: .NET Core 9.0 (Recommended)
- **Pros:**
  - Aligns with standards
  - Strong typing
  - Good performance
  - Unified stack

- **Cons:**
  - Need to migrate queues from Python

### Option B: Python/FastAPI (Pragmatic)
- **Pros:**
  - Queues already in Python
  - Faster to implement
  - Less migration needed

- **Cons:**
  - Doesn't align with .NET Core standards
  - Mixed technology stack

### Recommendation: **Hybrid Approach**
- **Platform Core:** .NET Core 9.0 (new, aligns with standards)
- **Applications:** Can be .NET Core 9.0 or Python/FastAPI (communicate via API)
- **Future:** Gradually migrate all to .NET Core 9.0

---

## Next Steps

1. **Create Platform Core Structure** - Start with .NET Core 9.0
2. **Design Shared Database** - Unified schema
3. **Implement Core Services** - Tenant, Auth, Subscription, Usage
4. **Create API Gateway** - Route to applications
5. **Integrate Applications** - One at a time

---

**Status:** Ready to start implementation
