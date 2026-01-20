# Application Integration Pattern

**Last Updated:** 2024-01-21

---

## Overview

This document describes how individual applications (football_players, queues) integrate into the unified platform.

---

## Integration Approaches

### Option 1: Direct Integration (Recommended for Start)

Applications are modules within the unified platform, sharing:
- Same database (namespaced tables)
- Same authentication (platform users)
- Same tenant context
- Same subscription/usage tracking

**Pros:**
- Simple to implement
- Shared infrastructure
- Single deployment
- Easy data sharing

**Cons:**
- All apps must use same tech stack (or communicate via API)
- Database grows large
- Single point of failure

### Option 2: Microservices Architecture (Future)

Applications run as separate services, communicating via:
- REST APIs
- Message queues
- Shared authentication tokens

**Pros:**
- Independent scaling
- Technology flexibility
- Isolation

**Cons:**
- More complex
- Network overhead
- Service discovery needed

---

## Recommended Pattern: Hybrid Approach

### Phase 1: Direct Integration (Current)
- Applications as modules in unified platform
- Shared database with namespaced tables
- Shared authentication and tenant context

### Phase 2: Service Extraction (Future)
- Extract applications to separate services if needed
- Keep shared platform core
- Communicate via API

---

## Database Schema Pattern

### Shared Platform Tables
```sql
tenants
platform_users
subscriptions
usage_tracking
invoices
api_keys
```

### Application-Specific Tables (Namespaced)
```sql
-- Football Players
fp_matches
fp_ratings
fp_venues
fp_match_players

-- Queues
q_queues
q_queue_items
```

### Naming Convention
- Prefix: `fp_` for football_players
- Prefix: `q_` for queues
- All tables include `tenant_id` for isolation

---

## Integration Steps

### Step 1: Add Application Models to PlatformDbContext

```csharp
// In PlatformDbContext.cs
public DbSet<FpMatch> FpMatches { get; set; }
public DbSet<FpRating> FpRatings { get; set; }
public DbSet<QQueue> QQueues { get; set; }
```

### Step 2: Create Application Services

```csharp
// Applications/FootballPlayers/Services/MatchService.cs
public class MatchService
{
    private readonly PlatformDbContext _context;
    private readonly IUsageTrackingService _usageService;
    private readonly ISubscriptionService _subscriptionService;

    public async Task<Match> CreateMatchAsync(MatchCreateDto dto, int tenantId, int userId)
    {
        // Check subscription limits
        var canCreate = await _subscriptionService.CheckPlanLimitAsync(
            tenantId, "matches_per_month", currentMatchesCount);
        
        if (!canCreate)
        {
            throw new InvalidOperationException("Plan limit exceeded");
        }

        // Create match
        var match = new FpMatch { TenantId = tenantId, ... };
        _context.FpMatches.Add(match);
        await _context.SaveChangesAsync();

        // Track usage
        await _usageService.TrackUsageAsync(
            tenantId, "football_players", "match_creation", 1);

        return match;
    }
}
```

### Step 3: Create Application Controllers

```csharp
// Applications/FootballPlayers/Controllers/MatchesController.cs
[ApiController]
[Route("api/v1/applications/football-players/matches")]
[Authorize]
public class MatchesController : ControllerBase
{
    private readonly MatchService _matchService;

    [HttpPost]
    public async Task<ActionResult> CreateMatch([FromBody] MatchCreateDto dto)
    {
        var tenantId = JwtService.GetTenantIdFromClaims(User);
        var userId = int.Parse(User.FindFirstValue(ClaimTypes.NameIdentifier));

        var match = await _matchService.CreateMatchAsync(dto, tenantId, userId);
        return Ok(match);
    }
}
```

### Step 4: Register Services in Program.cs

```csharp
// Application services
builder.Services.AddScoped<MatchService>();
builder.Services.AddScoped<RatingService>();
builder.Services.AddScoped<QueueService>();
```

---

## Tenant Context Flow

1. **Request comes in** with JWT token
2. **Middleware extracts** tenant_id from JWT claims
3. **Services receive** tenant_id (never from request body)
4. **All queries filter** by tenant_id
5. **Usage tracked** per tenant
6. **Limits checked** per tenant subscription

---

## Usage Tracking Pattern

```csharp
// In application service
public async Task<Resource> CreateResourceAsync(CreateDto dto, int tenantId)
{
    // 1. Check subscription limits
    var canCreate = await _subscriptionService.CheckPlanLimitAsync(
        tenantId, "resource_limit", currentCount);
    
    if (!canCreate)
    {
        throw new InvalidOperationException("Plan limit exceeded");
    }

    // 2. Create resource
    var resource = new Resource { TenantId = tenantId, ... };
    await _context.SaveChangesAsync();

    // 3. Track usage
    await _usageService.TrackUsageAsync(
        tenantId, "application_name", "resource_creation", 1);

    return resource;
}
```

---

## API Routing Pattern

### Platform Core APIs
```
/api/v1/platform/tenants
/api/v1/platform/auth
/api/v1/platform/subscriptions
/api/v1/platform/usage
```

### Application APIs
```
/api/v1/applications/football-players/matches
/api/v1/applications/football-players/ratings
/api/v1/applications/queues/queues
```

---

## Migration Strategy

### For Existing Applications

1. **Add tenant_id** to all application models
2. **Update services** to accept tenant_id parameter
3. **Update queries** to filter by tenant_id
4. **Integrate usage tracking** in operations
5. **Add subscription checks** before operations
6. **Update controllers** to extract tenant from JWT

---

## Example: Football Players Integration

### Models (Namespaced)
```csharp
public class FpMatch
{
    public int Id { get; set; }
    public int TenantId { get; set; }  // CRITICAL
    public int CreatorId { get; set; }
    // ... other fields
}
```

### Service
```csharp
public class FpMatchService
{
    public async Task<FpMatch> CreateAsync(MatchCreateDto dto, int tenantId, int userId)
    {
        // Check limits
        var canCreate = await _subscriptionService.CheckPlanLimitAsync(
            tenantId, "matches_per_month", currentCount);
        
        // Create
        var match = new FpMatch { TenantId = tenantId, ... };
        
        // Track usage
        await _usageService.TrackUsageAsync(tenantId, "football_players", "match_creation");
        
        return match;
    }
}
```

---

**Status:** Pattern defined, ready for application integration
