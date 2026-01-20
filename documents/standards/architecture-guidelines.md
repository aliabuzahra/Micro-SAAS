# Architecture Guidelines

## System Architecture Overview

### Microservices Structure
- Each microservice is an independent, deployable unit
- Services communicate via REST APIs
- Each service has its own database (database per service pattern)
- Services are loosely coupled and can be developed/deployed independently

### Service Boundaries
- **football_players**: Match organization and player rating service
- **queues**: Queue management SaaS with multi-tenant support
- Each service maintains its own domain models and business logic

## Backend Architecture (.NET Core 9.0 / ASP.NET Core)

### Application Structure
```
ProjectName/
├── Program.cs                    # Application entry point
├── appsettings.json              # Configuration
├── Controllers/                  # API Controllers
│   └── v1/
│       └── [Resource]Controller.cs
├── Services/                     # Business logic layer
│   ├── I[Resource]Service.cs
│   └── [Resource]Service.cs
├── Models/                       # Entity Framework models
│   └── [Resource].cs
├── DTOs/                         # Data Transfer Objects
│   ├── Requests/
│   └── Responses/
├── Data/                         # Data access layer
│   ├── ApplicationDbContext.cs
│   └── Repositories/
├── Middleware/                   # Custom middleware
├── Filters/                     # Action filters
├── Extensions/                  # Extension methods
└── Infrastructure/              # Infrastructure services
    ├── Authentication/
    └── Authorization/
```

### Layered Architecture

#### 1. API Layer (Controllers)
- **Responsibility**: HTTP request/response handling, input validation
- **Pattern**: Thin controllers that delegate to service layer
- **Rules**:
  - No business logic in controllers
  - Use dependency injection for services
  - Return appropriate HTTP status codes (ActionResult<T>)
  - Use DTOs for request/response models
  - Handle exceptions and convert to HTTP responses
  - Use [ApiController] attribute for API controllers

#### 2. Service Layer
- **Responsibility**: Business logic, orchestration, transaction management
- **Pattern**: Service classes with interfaces (dependency injection)
- **Rules**:
  - All business logic lives here
  - Services implement interfaces
  - Services can call other services
  - Use async/await for all operations
  - Handle business exceptions
  - Register services in Program.cs

#### 3. Data Access Layer
- **Responsibility**: Data persistence, database operations
- **Pattern**: Entity Framework Core with DbContext
- **Rules**:
  - Models represent database tables
  - No business logic in models
  - Use navigation properties for relationships
  - Define indexes using Fluent API
  - Use repositories pattern if needed
  - Use async methods for all database operations

#### 4. DTO Layer
- **Responsibility**: Data validation, serialization
- **Pattern**: Separate DTOs for requests and responses
- **Rules**:
  - Separate DTOs for request/response
  - Use Data Annotations or FluentValidation
  - Use AutoMapper for entity-to-DTO mapping
  - Document DTOs with XML comments

### API Versioning
- Use URL path versioning: `/api/v1/`, `/api/v2/`
- Use [ApiVersion] attribute on controllers
- Configure versioning in Program.cs
- Maintain backward compatibility within major versions
- Deprecate old versions with clear migration path

### Middleware Order
1. **Exception Handling Middleware** (catch and format errors)
2. **Security Middleware** (CORS, security headers, HTTPS redirection)
3. **Authentication Middleware** (JWT, Identity)
4. **Authorization Middleware** (policy-based authorization)
5. **Rate Limiting Middleware** (enforce limits)
6. **Metrics Middleware** (track requests)
7. **Routing Middleware** (map endpoints)

### Dependency Injection
- Use built-in .NET Core dependency injection container
- Register services in Program.cs (or Startup.cs for older versions)
- Use service lifetimes appropriately:
  - **Singleton**: Shared across all requests
  - **Scoped**: One per request (DbContext, services)
  - **Transient**: New instance every time
- Create interfaces for all services
- Use constructor injection

### Error Handling
- Use custom exception classes for business errors
- Global exception handler middleware for consistent error responses
- Use ProblemDetails for error responses
- Log errors with sufficient context (ILogger)
- Never expose internal errors in production
- Use try-catch blocks appropriately

## Frontend Architecture (React)

### Project Structure
```
src/
├── components/         # Reusable components
│   ├── ui/            # Base UI components
│   ├── features/       # Feature-specific components
│   └── layout/         # Layout components
├── pages/              # Page components (if using React Router)
├── hooks/              # Custom React hooks
├── contexts/          # React contexts
├── services/          # API services
│   └── api/           # API client functions
├── store/             # State management (Redux/Zustand)
│   ├── slices/        # Redux slices or Zustand stores
│   └── actions/       # Action creators
├── utils/             # Utility functions
├── types/             # TypeScript type definitions
├── constants/         # Constants
└── App.tsx            # Root component
```

### Component Organization
- **UI Components**: Reusable, presentational components
- **Feature Components**: Domain-specific, business logic components
- **Layout Components**: Page structure and navigation
- **Container Components**: Data fetching and state management
- **Page Components**: Top-level route components

### State Management
- Use React Context for global state (auth, theme)
- Use local state (useState) for component-specific state
- Consider state management library for complex state:
  - **Redux Toolkit**: For large applications
  - **Zustand**: For simpler state management
  - **Jotai**: For atomic state management
- Avoid prop drilling beyond 2-3 levels

### Data Fetching
- Use React Query or SWR for server state management
- Implement proper loading and error states
- Cache API responses automatically
- Implement optimistic updates where appropriate
- Use custom hooks for data fetching logic

### API Client Pattern
- Centralized API client with base configuration
- Type-safe API functions using TypeScript
- Error handling and retry logic
- Request/response interceptors
- Automatic token injection
- Global error handling (401 redirects)

### Authentication Architecture
- React Context for global auth state
- Token storage in httpOnly cookies (preferred) or localStorage
- Automatic token injection via axios interceptors
- Protected routes with route guards (React Router)
- Token refresh mechanism
- Clear auth state on logout

### Form Handling Architecture
- Controlled components for form state
- Client-side validation before submission
- Server-side validation error handling
- Loading states during submission
- Error message display
- Form libraries for complex forms (react-hook-form)

### Error Handling Architecture
- Error boundaries for component errors
- Global error handler for API errors
- User-friendly error messages
- Error logging to tracking service
- Retry mechanisms for transient errors
- Fallback UI for error states

### Routing Architecture
- Use React Router for client-side routing
- Implement route guards for protected routes
- Use nested routes for complex layouts
- Implement route-based code splitting
- Handle 404 pages gracefully

## Database Architecture

### Design Principles
- **Normalization**: Follow 3NF for relational data
- **Indexes**: Create indexes for frequently queried columns
- **Foreign Keys**: Use foreign keys for referential integrity
- **Migrations**: All schema changes via Alembic migrations

### Multi-Tenancy
- **Tenant Isolation**: Use `tenant_id` in all queries
- **Row-Level Security**: Filter by tenant at query level
- **Data Segregation**: Ensure no cross-tenant data access

### Caching Strategy
- **Redis**: Use for session data, rate limiting, real-time state
- **PostgreSQL**: Use for persistent data
- **Cache Invalidation**: Implement proper cache invalidation strategies
- **TTL**: Set appropriate time-to-live for cached data

### Transaction Management
- Use database transactions for operations that must be atomic
- Keep transactions short to avoid locking
- Handle transaction rollbacks properly
- Use connection pooling

## API Design

### RESTful Conventions
- Use HTTP methods correctly: GET, POST, PUT, PATCH, DELETE
- Use resource-based URLs: `/api/v1/users`, `/api/v1/users/{id}`
- Use plural nouns for collections
- Use query parameters for filtering, pagination, sorting

### Request/Response Format
- Use JSON for request/response bodies
- Consistent error response format:
  ```json
  {
    "error": "Error message",
    "status_code": 400,
    "details": {}
  }
  ```
- Include pagination metadata for list endpoints
- Use appropriate HTTP status codes

### Authentication & Authorization
- Use JWT tokens for authentication
- Include token in `Authorization: Bearer <token>` header
- Validate tokens on every protected endpoint
- Implement role-based access control (RBAC) when needed

### Rate Limiting
- Implement per-tenant rate limiting
- Use Redis for rate limit counters
- Return appropriate headers: `X-RateLimit-Limit`, `X-RateLimit-Remaining`
- Return 429 status code when limit exceeded

## Service Layer Patterns

### Service Class Structure
```python
class ServiceName:
    def __init__(self, db: Session):
        self.db = db
    
    def method_name(self, ...):
        # Business logic here
        # Use self.db for database operations
        pass
```

### Transaction Management
- Services should manage their own transactions
- Use `db.commit()` and `db.rollback()` appropriately
- Handle exceptions and rollback on errors

### Service Communication
- Services can call other services within the same application
- For cross-service communication, use HTTP APIs
- Avoid circular dependencies between services

## Deployment Architecture

### Containerization
- Use Docker for containerization
- Multi-stage builds for optimized images
- Use `.dockerignore` to exclude unnecessary files
- Keep images small and secure

### Kubernetes (Optional)
- Use Kubernetes for orchestration
- Define deployments, services, and ingress
- Use ConfigMaps and Secrets for configuration
- Implement health checks (liveness, readiness)

### Environment Configuration
- Use environment variables for configuration
- Never commit secrets to version control
- Use `.env.example` as template
- Validate required environment variables on startup

### Health Checks
- Implement `/health` endpoint for liveness
- Implement `/ready` endpoint for readiness
- Check dependencies (database, Redis) in readiness probe
- Return appropriate status codes

### Monitoring & Observability
- Use Prometheus for metrics
- Implement structured logging
- Track key metrics: request rate, latency, error rate
- Set up alerts for critical issues

## Scalability Considerations

### Horizontal Scaling
- Design stateless services (no server-side sessions)
- Use external session storage (Redis)
- Load balance across multiple instances
- Use database connection pooling

### Performance Optimization
- Use database indexes strategically
- Implement caching where appropriate
- Use async/await for I/O operations
- Optimize database queries (avoid N+1)

### Background Tasks
- Use background task queues for long-running operations
- Implement retry logic for failed tasks
- Monitor task queue health
- Set appropriate timeouts

## Micro SaaS Architecture

### Multi-Tenancy Pattern
- **Tenant Model**: Every tenant has unique `id` and `api_key`
- **Data Isolation**: All tenant-scoped models include `tenant_id` foreign key
- **Query Filtering**: Always filter by `tenant_id` in database queries
- **Authentication**: Use API key or JWT token to identify tenant
- **Tenant Context**: Extract tenant from token/API key in middleware

### Tenant Data Model
```python
class Tenant(Base):
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)
    api_key = Column(String, unique=True, index=True)
    created_at = Column(DateTime)
    
    # Relationships
    subscription = relationship("Subscription", uselist=False)
    resources = relationship("Resource", back_populates="tenant")

class Resource(Base):
    id = Column(Integer, primary_key=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False, index=True)
    # ... other fields
    
    tenant = relationship("Tenant", back_populates="resources")
```

### Subscription Management Architecture
- **Subscription Model**: Tracks plan type, status, billing period
- **Plan Configuration**: Centralized plan limits and pricing
- **Usage Service**: Tracks usage and enforces limits
- **Stripe Integration**: Handles payment processing and webhooks

### Subscription Service Pattern
```python
class SubscriptionService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_subscription(self, tenant_id: int) -> Subscription:
        # Always filter by tenant_id
        return self.db.query(Subscription).filter(
            Subscription.tenant_id == tenant_id
        ).first()
    
    def check_limit(self, tenant_id: int, metric_type: str) -> Tuple[bool, str]:
        subscription = self.get_subscription(tenant_id)
        usage = self.get_current_usage(tenant_id, metric_type)
        limit = get_plan_limit(subscription.plan_type, metric_type)
        
        if usage >= limit and not is_unlimited(limit):
            return False, f"Limit exceeded for {metric_type}"
        return True, ""
```

### Usage Tracking Architecture
- **Usage Tracking Model**: Records metrics per tenant per period
- **Metric Types**: Define enum for different usage types
- **Period Tracking**: Track usage in time periods (daily, monthly)
- **Real-time Checks**: Check limits before operations

### Rate Limiting Architecture
- **Per-Tenant Limits**: Different limits per subscription plan
- **Redis Storage**: Store rate limit counters in Redis
- **Middleware**: Apply rate limiting in middleware layer
- **Headers**: Return rate limit info in response headers

### API Key Authentication
- **Generation**: Use `secrets.token_urlsafe(32)` for secure keys
- **Storage**: Store hashed API keys in database
- **Validation**: Validate API key on every request
- **Rotation**: Support API key rotation mechanism

### Payment Integration (Stripe)
- **Webhook Handler**: Process Stripe webhook events
- **Idempotency**: Handle duplicate webhook events
- **Event Types**: Handle subscription.created, subscription.updated, invoice.paid, etc.
- **Error Handling**: Graceful handling of payment failures

### Tenant Isolation Middleware
```python
async def get_current_tenant(
    api_key: str = Header(..., alias="X-API-Key"),
    db: Session = Depends(get_db)
) -> Tenant:
    """Extract and validate tenant from API key."""
    tenant = db.query(Tenant).filter(Tenant.api_key == api_key).first()
    if not tenant:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return tenant
```

### Service Layer with Tenant Context
```python
class ResourceService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_resource(
        self,
        tenant_id: int,
        resource_data: ResourceCreate
    ) -> Resource:
        # Check subscription limits
        usage_service = UsageService(self.db)
        is_allowed, error = usage_service.check_limit(
            tenant_id, UsageMetricType.RESOURCE_CREATE
        )
        if not is_allowed:
            raise ValueError(error)
        
        # Create resource with tenant_id
        resource = Resource(tenant_id=tenant_id, **resource_data.dict())
        self.db.add(resource)
        
        # Track usage
        usage_service.track_usage(tenant_id, UsageMetricType.RESOURCE_CREATE)
        
        self.db.commit()
        return resource
```

## Security Architecture

### Authentication
- Use secure JWT tokens with expiration
- Implement token refresh mechanism
- Hash passwords using bcrypt
- Use secure random generation for tokens/keys
- Support API key authentication for Micro SaaS tenants

### Authorization
- Implement role-based access control
- Validate permissions at service layer
- Use middleware for common authorization checks
- Principle of least privilege

### Data Protection
- Encrypt sensitive data at rest
- Use HTTPS for all communications
- Validate and sanitize all inputs
- Implement SQL injection prevention (use ORM)

### API Security
- Implement rate limiting
- Use CORS appropriately
- Validate all input data
- Implement request size limits
- Use security headers (HSTS, CSP, etc.)

