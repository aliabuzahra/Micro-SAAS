# Technology Migration Plan: Python/FastAPI → .NET Core 9.0

**Last Updated:** 2024-01-21  
**Status:** STARTING

---

## Migration Overview

### Current Stack
- **Backend:** Python 3.9+, FastAPI, SQLAlchemy, Alembic
- **Frontend:** Next.js, React, TypeScript
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy

### Target Stack
- **Backend:** .NET Core 9.0, ASP.NET Core, C#
- **Frontend:** React (TypeScript) - No Next.js
- **Database:** PostgreSQL (same)
- **ORM:** Entity Framework Core

---

## Migration Strategy

### Phase 1: .NET Core 9.0 Backend Setup
1. Create .NET Core 9.0 project structure
2. Set up Entity Framework Core
3. Configure PostgreSQL connection
4. Set up dependency injection
5. Configure authentication (JWT)

### Phase 2: Model Migration
1. Migrate User model
2. Migrate Match model
3. Migrate Rating model
4. Migrate Venue model
5. Migrate Tenant model
6. Create EF Core DbContext
7. Create initial migration

### Phase 3: Service Layer Migration
1. Migrate UserService
2. Migrate MatchService
3. Migrate RatingService
4. Migrate VenueService
5. Update dependency injection

### Phase 4: API Layer Migration
1. Create Controllers
2. Migrate authentication endpoints
3. Migrate match endpoints
4. Migrate rating endpoints
5. Migrate venue endpoints
6. Migrate user endpoints
7. Configure middleware

### Phase 5: Frontend Migration
1. Create React app (Vite/CRA)
2. Migrate components from Next.js
3. Set up React Router
4. Update API client
5. Migrate state management

---

## Project Structure

### .NET Core 9.0 Structure
```
FootballPlayers.Api/
├── Controllers/
│   ├── AuthController.cs
│   ├── MatchesController.cs
│   ├── RatingsController.cs
│   ├── VenuesController.cs
│   └── UsersController.cs
├── Services/
│   ├── IUserService.cs
│   ├── UserService.cs
│   ├── IMatchService.cs
│   ├── MatchService.cs
│   ├── IRatingService.cs
│   ├── RatingService.cs
│   ├── IVenueService.cs
│   └── VenueService.cs
├── Models/
│   ├── User.cs
│   ├── Match.cs
│   ├── Rating.cs
│   ├── Venue.cs
│   └── Tenant.cs
├── DTOs/
│   ├── Auth/
│   ├── Match/
│   ├── Rating/
│   ├── Venue/
│   └── User/
├── Data/
│   ├── ApplicationDbContext.cs
│   └── Migrations/
├── Core/
│   ├── Security/
│   ├── Config/
│   └── Middleware/
└── Program.cs
```

---

## Migration Steps

### Step 1: Create .NET Core 9.0 Project
```bash
dotnet new webapi -n FootballPlayers.Api
cd FootballPlayers.Api
dotnet add package Microsoft.EntityFrameworkCore
dotnet add package Npgsql.EntityFrameworkCore.PostgreSQL
dotnet add package Microsoft.AspNetCore.Authentication.JwtBearer
dotnet add package BCrypt.Net-Next
```

### Step 2: Configure Database
- Set up DbContext
- Configure PostgreSQL connection
- Set up migrations

### Step 3: Migrate Models
- Convert SQLAlchemy models to EF Core entities
- Add tenant_id to all models
- Set up relationships

### Step 4: Migrate Services
- Convert Python services to C# services
- Implement interfaces
- Update dependency injection

### Step 5: Migrate Controllers
- Convert FastAPI endpoints to ASP.NET Core controllers
- Add authentication/authorization
- Add tenant context

---

## Key Differences

### Python/FastAPI → C#/.NET Core 9.0

| Aspect | Python/FastAPI | .NET Core 9.0 |
|--------|---------------|---------------|
| **Dependency Injection** | FastAPI Depends() | Built-in DI Container |
| **ORM** | SQLAlchemy | Entity Framework Core |
| **Models** | SQLAlchemy Base | EF Core DbContext |
| **Validation** | Pydantic | Data Annotations / FluentValidation |
| **Authentication** | Custom JWT | ASP.NET Core Identity / JWT |
| **Error Handling** | HTTPException | ProblemDetails |
| **Async** | async/await | async/await (same concept) |

---

## Timeline Estimate

| Phase | Duration | Status |
|-------|----------|--------|
| Phase 1: Setup | 1 week | STARTING |
| Phase 2: Models | 1 week | PENDING |
| Phase 3: Services | 2 weeks | PENDING |
| Phase 4: API | 2 weeks | PENDING |
| Phase 5: Frontend | 2-3 weeks | PENDING |
| **Total** | **8-9 weeks** | |

---

## Next Steps

1. Create .NET Core 9.0 project structure
2. Set up Entity Framework Core
3. Begin model migration
4. Set up authentication
5. Migrate services one by one

---

**Status:** Starting Phase 1 - Project Setup
