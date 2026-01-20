# Unified Platform Testing Guide

**Last Updated:** 2024-01-21

---

## Testing Strategy

### 1. Platform Core Testing

#### Test Tenant Management
```bash
# Create tenant
POST /api/v1/platform/tenants
{
  "name": "Test Tenant"
}

# Get tenant
GET /api/v1/platform/tenants/{tenantId}

# Rotate API key
POST /api/v1/platform/tenants/{tenantId}/api-keys/rotate
```

#### Test Authentication
```bash
# Register user
POST /api/v1/platform/auth/register
{
  "email": "user@example.com",
  "password": "password123",
  "name": "Test User",
  "tenantId": 1
}

# Login
POST /api/v1/platform/auth/login
{
  "email": "user@example.com",
  "password": "password123",
  "tenantId": 1
}
```

#### Test Subscriptions
```bash
# Get subscription
GET /api/v1/platform/subscriptions
Authorization: Bearer {token}

# Update subscription
PUT /api/v1/platform/subscriptions
Authorization: Bearer {token}
{
  "planType": "Basic"
}
```

#### Test Usage Tracking
```bash
# Get usage
GET /api/v1/platform/usage
Authorization: Bearer {token}

# Get usage summary
GET /api/v1/platform/usage/summary?application=football_players
Authorization: Bearer {token}
```

---

### 2. Application Testing

#### Test Football Players
```bash
# Create match
POST /api/v1/applications/football-players/matches
Authorization: Bearer {token}
{
  "city": "New York",
  "location": { "lat": 40.7128, "lng": -74.0060 },
  "dateTime": "2024-02-01T18:00:00Z",
  "requiredPlayers": 10,
  "venueId": null
}

# List matches
GET /api/v1/applications/football-players/matches?city=New York
Authorization: Bearer {token}
```

#### Test Queues
```bash
# Create queue
POST /api/v1/applications/queues/queues
Authorization: Bearer {token}
{
  "name": "my-queue",
  "ttlSeconds": 3600
}

# List queues
GET /api/v1/applications/queues/queues
Authorization: Bearer {token}
```

---

### 3. Integration Testing

#### Test Tenant Isolation
1. Create two tenants
2. Create resources in tenant 1
3. Try to access tenant 1 resources with tenant 2 token
4. Verify access denied

#### Test Subscription Limits
1. Create tenant with FREE plan
2. Try to create resources beyond limit
3. Verify limit enforcement
4. Upgrade to BASIC plan
5. Verify new limits apply

#### Test Usage Tracking
1. Perform operations
2. Check usage tracking
3. Verify usage counts increment
4. Check usage summaries

---

## Test Scenarios

### Scenario 1: Complete User Flow
1. Create tenant
2. Register user
3. Login and get token
4. Create match (football_players)
5. Create queue (queues)
6. Check usage
7. Check subscription

### Scenario 2: Limit Enforcement
1. Create tenant (FREE plan)
2. Create 10 matches (should succeed)
3. Try to create 11th match (should fail)
4. Upgrade to BASIC plan
5. Create more matches (should succeed)

### Scenario 3: Cross-Application Usage
1. Create tenant
2. Use football_players (create matches)
3. Use queues (create queues)
4. Check usage for both applications
5. Verify separate tracking

---

## Test Commands

### Using curl

```bash
# Create tenant
curl -X POST http://localhost:5000/api/v1/platform/tenants \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Tenant"}'

# Register user
curl -X POST http://localhost:5000/api/v1/platform/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123",
    "name": "Test User",
    "tenantId": 1
  }'

# Login
curl -X POST http://localhost:5000/api/v1/platform/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123",
    "tenantId": 1
  }'

# Use token for authenticated requests
TOKEN="your-token-here"
curl -X GET http://localhost:5000/api/v1/platform/subscriptions \
  -H "Authorization: Bearer $TOKEN"
```

---

## Database Testing

### Verify Tables Created
```sql
-- Check platform tables
SELECT table_name FROM information_schema.tables 
WHERE table_schema = 'public' 
AND table_name IN ('Tenants', 'PlatformUsers', 'Subscriptions', 'UsageTracking');

-- Check application tables
SELECT table_name FROM information_schema.tables 
WHERE table_schema = 'public' 
AND table_name LIKE 'fp_%' OR table_name LIKE 'q_%';
```

### Verify Tenant Isolation
```sql
-- Create test data for tenant 1
INSERT INTO "Tenants" ("Name", "ApiKey", "CreatedAt") 
VALUES ('Tenant 1', 'key1', NOW());

-- Create test data for tenant 2
INSERT INTO "Tenants" ("Name", "ApiKey", "CreatedAt") 
VALUES ('Tenant 2', 'key2', NOW());

-- Verify isolation
SELECT * FROM fp_matches WHERE "TenantId" = 1;
SELECT * FROM fp_matches WHERE "TenantId" = 2;
```

---

## Performance Testing

### Load Test Scenarios
1. **Concurrent Tenant Creation** - Create 100 tenants simultaneously
2. **Concurrent User Registration** - Register 1000 users
3. **Concurrent Resource Creation** - Create resources across applications
4. **Usage Tracking Load** - Track usage for high-volume operations

---

## Security Testing

### Test Cases
1. **JWT Token Validation** - Invalid tokens rejected
2. **Tenant Isolation** - Cannot access other tenant's data
3. **API Key Validation** - Invalid API keys rejected
4. **Subscription Limits** - Limits enforced correctly
5. **SQL Injection** - Parameterized queries used
6. **XSS Prevention** - Input sanitization

---

## Test Checklist

### Platform Core
- [ ] Tenant creation works
- [ ] API key generation works
- [ ] User registration works
- [ ] User login works
- [ ] JWT token generation works
- [ ] Subscription creation works
- [ ] Subscription limits enforced
- [ ] Usage tracking works

### Applications
- [ ] Football Players match creation works
- [ ] Queues queue creation works
- [ ] Tenant isolation enforced
- [ ] Subscription limits checked
- [ ] Usage tracked correctly

### Integration
- [ ] Cross-application usage tracked
- [ ] Shared authentication works
- [ ] Shared subscription works
- [ ] Tenant context extracted correctly

---

**Status:** Testing guide ready - use for manual and automated testing
