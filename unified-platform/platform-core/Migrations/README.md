# Database Migrations

## Creating Migrations

```bash
cd platform-core
dotnet ef migrations add InitialCreate --context PlatformDbContext
```

## Applying Migrations

```bash
dotnet ef database update --context PlatformDbContext
```

## Migration Strategy

### Initial Migration
1. Create shared platform tables (tenants, platform_users, subscriptions, etc.)
2. Create application-specific tables (fp_*, q_*)
3. Add indexes and constraints

### Future Migrations
- Add new application tables
- Modify existing tables
- Add new platform features

---

## Database Schema

### Shared Platform Tables
- `tenants` - Tenant management
- `platform_users` - Shared users
- `subscriptions` - Subscription management
- `usage_tracking` - Usage monitoring
- `invoices` - Billing
- `api_keys` - API key management

### Application Tables (Namespaced)
- `fp_matches` - Football Players matches
- `fp_ratings` - Football Players ratings
- `fp_venues` - Football Players venues
- `q_queues` - Queues application queues
- `q_queue_items` - Queues application items

---

**Note:** Run migrations after creating the DbContext and before running the application.
