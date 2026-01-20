# Best Practices

## General Principles

### Code Quality
- Write clean, readable, and maintainable code
- Follow DRY (Don't Repeat Yourself) principle
- Use meaningful variable and function names
- Keep functions small and focused on a single responsibility
- Avoid deep nesting (max 3-4 levels)

### Documentation
- Document all public APIs and complex logic
- Use docstrings for functions and classes
- Keep comments up-to-date with code changes
- Write clear commit messages

### Error Handling
- Always handle errors explicitly
- Use appropriate exception types
- Provide meaningful error messages
- Log errors with sufficient context
- Never expose sensitive information in error messages

## Backend (.NET Core 9.0 / ASP.NET Core)

### API Design
- Use RESTful conventions for endpoints
- Return appropriate HTTP status codes
- Use ASP.NET Core Web API controllers or minimal APIs
- Use Data Annotations or FluentValidation for request validation
- Implement proper pagination for list endpoints
- Use DTOs (Data Transfer Objects) for request/response models
- Return ActionResult<T> or IResult for type-safe responses

### Database
- Use Entity Framework Core for ORM
- Use database migrations (EF Core Migrations) for all schema changes
- Never modify database schema manually in production
- Use transactions for operations that must succeed or fail together
- Index frequently queried columns using Fluent API
- Avoid N+1 query problems using Include() or projection
- Use async/await for all database operations

### Security
- Never commit secrets or API keys
- Use appsettings.json and User Secrets for configuration
- Use IConfiguration for accessing configuration
- Validate and sanitize all user inputs
- Implement proper authentication (JWT, Identity)
- Use authorization policies and attributes
- Use HTTPS in production
- Follow OWASP security guidelines
- Use dependency injection for all services

### Testing
- Write unit tests using xUnit, NUnit, or MSTest
- Write integration tests for API endpoints
- Aim for >80% code coverage
- Use Moq or NSubstitute for mocking
- Test edge cases and error scenarios
- Keep tests independent and isolated
- Use TestServer for integration testing

## Frontend (React/TypeScript)

### Component Design
- Keep components small and reusable
- Use TypeScript for type safety
- Extract business logic into custom hooks
- Use proper state management (Context API, Redux, Zustand, or Jotai)
- Avoid prop drilling
- Use functional components with hooks
- Separate presentational and container components

### API Client
- Centralize API client configuration
- Use axios or fetch with interceptors
- Add authentication tokens automatically
- Handle 401 errors globally (redirect to login)
- Implement request/response interceptors
- Type all API responses with TypeScript interfaces
- Use React Query or SWR for data fetching and caching

### Authentication
- Use React Context for auth state
- Store tokens securely (httpOnly cookies preferred, or localStorage with XSS protection)
- Implement token refresh mechanism
- Handle authentication errors gracefully
- Protect routes with authentication checks (route guards)
- Clear auth state on logout
- Use React Router for navigation

### Form Handling
- Use controlled components for forms
- Implement client-side validation
- Show validation errors inline
- Disable submit button during submission
- Handle form submission errors
- Use form libraries (react-hook-form, formik) for complex forms
- Validate forms before submission

### Error Handling
- Implement error boundaries for component errors
- Show user-friendly error messages
- Log errors to error tracking service
- Handle API errors gracefully
- Provide retry mechanisms for failed requests
- Display error states in UI
- Use try-catch blocks for async operations

### Loading States
- Show loading indicators for async operations
- Use skeleton screens for better UX
- Implement optimistic updates where appropriate
- Handle loading states in custom hooks
- Prevent multiple simultaneous requests
- Use React Suspense for code splitting

### Performance
- Use React.memo for expensive components
- Implement code splitting and lazy loading (React.lazy)
- Optimize images and assets
- Minimize bundle size
- Use proper caching strategies
- Implement virtual scrolling for long lists (react-window, react-virtualized)
- Use useMemo and useCallback appropriately
- Avoid unnecessary re-renders

### User Experience
- Provide loading states for async operations
- Show meaningful error messages to users
- Implement proper form validation
- Ensure accessibility (a11y) compliance
- Test on multiple browsers and devices
- Implement responsive design
- Use consistent UI patterns
- Provide feedback for user actions

### Routing
- Use React Router for client-side routing
- Implement protected routes with route guards
- Use nested routes for complex layouts
- Implement route-based code splitting
- Handle 404 pages gracefully
- Use route parameters and query strings appropriately

## Git Workflow

### Branching
- Use feature branches for new development
- Keep branches up-to-date with main
- Use descriptive branch names
- Delete merged branches

### Commits
- Write clear, descriptive commit messages
- Make atomic commits (one logical change per commit)
- Reference issue numbers when applicable

## Deployment

### Pre-deployment
- Run all tests before deployment
- Review code changes
- Check for security vulnerabilities
- Update documentation

### Monitoring
- Set up error tracking and logging
- Monitor application performance
- Track key metrics and KPIs
- Set up alerts for critical issues

## Micro SaaS Specific Practices

### Multi-Tenancy
- Always filter queries by `tenant_id` to ensure data isolation
- Never expose tenant data across boundaries
- Use tenant context in all database operations
- Validate tenant access in service layer, not just API layer
- Use row-level security patterns for data segregation

### Tenant Isolation
- Implement tenant isolation at the database query level
- Use middleware to extract and validate tenant context
- Store tenant_id in all tenant-scoped models
- Never trust client-provided tenant_id, always use authenticated tenant
- Log tenant context in all operations for audit trails

### Subscription Management
- Create default FREE subscription when tenant is created
- Track subscription status (active, cancelled, expired, past_due)
- Implement subscription lifecycle management
- Handle subscription upgrades/downgrades gracefully
- Support subscription cancellation with grace period

### Usage Tracking
- Track all usage metrics (API calls, resource creation, etc.)
- Implement usage limits per subscription plan
- Check limits before allowing operations
- Provide clear error messages when limits are exceeded
- Track usage in time periods (daily, monthly)

### Rate Limiting
- Implement per-tenant rate limiting
- Use Redis for rate limit counters
- Configure different limits per subscription plan
- Return appropriate rate limit headers
- Handle rate limit exceeded gracefully with clear messages

### API Key Management
- Generate secure, random API keys (use `secrets.token_urlsafe()`)
- Store API keys hashed in database
- Never expose API keys in logs or error messages
- Implement API key rotation mechanism
- Validate API keys on every request

### Payment Integration (Stripe)
- Use Stripe webhooks for subscription events
- Verify webhook signatures before processing
- Handle idempotency for webhook events
- Store Stripe customer and subscription IDs
- Implement proper error handling for payment failures
- Support subscription upgrades/downgrades with proration

### Billing and Invoicing
- Generate invoices for all paid subscriptions
- Track invoice status (pending, paid, failed, refunded)
- Store Stripe invoice IDs for reconciliation
- Implement invoice history for tenants
- Handle failed payments and retries

### Plan Limits Enforcement
- Define plan limits in configuration (not hardcoded)
- Check limits before resource creation
- Provide clear upgrade paths when limits reached
- Support unlimited plans for enterprise tier
- Track usage against limits in real-time

### Tenant Onboarding
- Provide clear API documentation for tenants
- Generate API keys during tenant creation
- Send welcome emails with API credentials
- Provide usage dashboard for tenants
- Support self-service subscription management