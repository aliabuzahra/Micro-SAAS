# Development Standards for Micro SaaS Applications

This directory contains comprehensive development standards and guidelines specifically tailored for Micro SaaS applications.

## 📚 Standards Overview

### 1. [Best Practices](./best-practices.md)
General best practices for Micro SaaS development including:
- Code quality principles
- Backend (.NET Core 9.0 / ASP.NET Core) practices
- Frontend (React/TypeScript) practices
- Git workflow
- Deployment practices
- **Micro SaaS specific practices:**
  - Multi-tenancy patterns
  - Tenant isolation
  - Subscription management
  - Usage tracking
  - Rate limiting
  - API key management
  - Payment integration (Stripe)
  - Billing and invoicing

### 2. [Architecture Guidelines](./architecture-guidelines.md)
Comprehensive architecture patterns for Micro SaaS:
- System architecture overview
- Backend architecture (.NET Core 9.0 layered architecture)
- Frontend architecture (React)
- Database architecture
- API design patterns
- Service layer patterns
- **Micro SaaS architecture:**
  - Multi-tenancy patterns
  - Tenant data models
  - Subscription management architecture
  - Usage tracking architecture
  - Rate limiting architecture
  - API key authentication
  - Payment integration patterns
  - Tenant isolation middleware

### 3. [Coding Standards](./coding-standards.md)
Detailed coding standards for C# and TypeScript:
- General principles
- C# coding standards (.NET Core 9.0, async/await, LINQ)
- TypeScript/JavaScript standards
- Code comments and documentation
- Version control guidelines
- **Micro SaaS specific standards:**
  - Tenant isolation patterns
  - Subscription and usage patterns
  - API key management
  - Payment integration
  - Code review checklist with Micro SaaS checks

### 4. [Style Guide](./style-guide.md)
Code formatting and style conventions:
- C# style guide (formatting, naming, conventions)
- TypeScript/JavaScript style guide
- React component patterns
- CSS/styling guidelines
- **Micro SaaS style patterns:**
  - Tenant context in functions
  - Subscription and usage checks
  - API key generation patterns

## 🎯 Key Micro SaaS Principles

### Tenant Isolation (CRITICAL)
- **Always filter queries by `tenant_id`**
- Never trust client-provided `tenant_id`
- Extract tenant from authenticated context only
- Test tenant isolation in all tests

### Subscription Management
- Create default FREE subscription on tenant creation
- Track subscription status and billing periods
- Enforce plan limits before operations
- Support subscription upgrades/downgrades

### Usage Tracking
- Track all billable operations
- Check limits before allowing operations
- Provide clear error messages when limits exceeded
- Support unlimited plans for enterprise tier

### Security
- Generate secure API keys using `secrets.token_urlsafe(32)`
- Never expose API keys in logs or error messages
- Validate API keys on every request
- Support API key rotation

### Payment Integration
- Use Stripe webhooks for subscription events
- Verify webhook signatures
- Handle idempotency for webhook events
- Process payment failures gracefully

## 📖 How to Use These Standards

1. **For New Developers**: Start with [Best Practices](./best-practices.md) to understand the general approach
2. **For Architecture Decisions**: Refer to [Architecture Guidelines](./architecture-guidelines.md)
3. **For Code Implementation**: Follow [Coding Standards](./coding-standards.md)
4. **For Code Formatting**: Use [Style Guide](./style-guide.md)

## 🔍 Quick Reference

### Critical Rules for Micro SaaS

1. ✅ **Always filter by tenant_id** in database queries
2. ✅ **Never trust client-provided tenant_id** - use authenticated context
3. ✅ **Check subscription limits** before resource creation
4. ✅ **Track usage** for all billable operations
5. ✅ **Generate secure API keys** using secrets module
6. ✅ **Test tenant isolation** in all tests

### Code Review Checklist

When reviewing Micro SaaS code, ensure:
- [ ] All queries filter by tenant_id
- [ ] Tenant context extracted from authentication, not request body
- [ ] Subscription limits checked before operations
- [ ] Usage tracking implemented for billable operations
- [ ] API keys handled securely
- [ ] Tenant isolation tests included

## 🚀 Project Structure

These standards are designed for Micro SaaS applications with:
- **Backend**: .NET Core 9.0 (ASP.NET Core / C#)
- **Frontend**: React (TypeScript)
- **Database**: SQL Server / PostgreSQL
- **ORM**: Entity Framework Core
- **Cache**: Redis
- **Payment**: Stripe
- **Architecture**: Multi-tenant SaaS

## 📝 Updates

These standards should be updated as the project evolves. When making changes:
1. Update the relevant standard file
2. Update this README if structure changes
3. Notify the team of significant changes
4. Ensure all examples remain current

---

**Last Updated**: 2024
**Version**: 1.0
