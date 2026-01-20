# Unified Platform Quick Start Guide

**Last Updated:** 2024-01-21

---

## Prerequisites

- .NET 9.0 SDK
- PostgreSQL 12+ (or Docker)
- PostgreSQL connection string configured in `appsettings.json`

---

## Setup Steps

### 1. Configure Database Connection

Edit `platform-core/appsettings.json`:

```json
{
  "ConnectionStrings": {
    "DefaultConnection": "Host=localhost;Database=unified_platform;Username=postgres;Password=your_password"
  }
}
```

### 2. Create Database

```bash
# Using psql
psql -U postgres
CREATE DATABASE unified_platform;
\q
```

### 3. Apply Database Migration

**Option A: Using EF Core Migrations (Recommended)**
```bash
cd unified-platform/platform-core
dotnet ef database update
```

**Option B: Using SQL Script**
```bash
psql -U postgres -d unified_platform -f platform-core/Migrations/0001_InitialCreate.sql
```

### 4. Run Application

```bash
cd unified-platform/platform-core
dotnet run
```

The application will start on:
- HTTP: `http://localhost:5000`
- HTTPS: `https://localhost:5001`
- Swagger UI: `https://localhost:5001/swagger`

---

## Quick Test

### 1. Create Tenant

```bash
curl -X POST http://localhost:5000/api/v1/platform/tenants \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Tenant"}'
```

Response:
```json
{
  "id": 1,
  "name": "Test Tenant",
  "apiKey": "fp_...",
  "createdAt": "2024-01-21T..."
}
```

### 2. Register User

```bash
curl -X POST http://localhost:5000/api/v1/platform/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123",
    "name": "Test User",
    "tenantId": 1
  }'
```

Response:
```json
{
  "accessToken": "eyJ...",
  "tokenType": "bearer",
  "tenantId": 1,
  "userId": 1
}
```

### 3. Login

```bash
curl -X POST http://localhost:5000/api/v1/platform/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123",
    "tenantId": 1
  }'
```

### 4. Create Match (Football Players)

```bash
TOKEN="your-token-here"
curl -X POST http://localhost:5000/api/v1/applications/football-players/matches \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "city": "New York",
    "location": {"lat": 40.7128, "lng": -74.0060},
    "dateTime": "2024-02-01T18:00:00Z",
    "requiredPlayers": 10
  }'
```

### 5. Create Queue

```bash
TOKEN="your-token-here"
curl -X POST http://localhost:5000/api/v1/applications/queues/queues \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-queue",
    "ttlSeconds": 3600
  }'
```

### 6. Check Usage

```bash
TOKEN="your-token-here"
curl -X GET http://localhost:5000/api/v1/platform/usage \
  -H "Authorization: Bearer $TOKEN"
```

---

## API Endpoints

### Platform Core
- `POST /api/v1/platform/tenants` - Create tenant
- `GET /api/v1/platform/tenants/{id}` - Get tenant
- `POST /api/v1/platform/auth/register` - Register user
- `POST /api/v1/platform/auth/login` - Login
- `GET /api/v1/platform/subscriptions` - Get subscription
- `GET /api/v1/platform/usage` - Get usage

### Football Players
- `POST /api/v1/applications/football-players/matches` - Create match
- `GET /api/v1/applications/football-players/matches` - List matches

### Queues
- `POST /api/v1/applications/queues/queues` - Create queue
- `GET /api/v1/applications/queues/queues` - List queues

---

## Troubleshooting

### Database Connection Issues
- Verify PostgreSQL is running
- Check connection string in `appsettings.json`
- Ensure database exists

### Migration Issues
- Ensure database exists before running migrations
- Check PostgreSQL user has CREATE privileges

### Build Issues
- Run `dotnet restore` to restore packages
- Check .NET 9.0 SDK is installed

---

**Status:** Ready for testing
