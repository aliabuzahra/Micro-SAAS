# Football Players API - .NET Core 9.0

This is the .NET Core 9.0 version of the Football Players API, migrated from Python/FastAPI.

## Technology Stack

- **.NET Core 9.0**
- **ASP.NET Core Web API**
- **Entity Framework Core 9.0**
- **PostgreSQL** (Npgsql)
- **JWT Authentication**
- **BCrypt** for password hashing

## Project Structure

```
FootballPlayers.Api/
├── Controllers/      # API Controllers
├── Services/         # Business logic services
├── Models/           # Entity models
├── DTOs/             # Data Transfer Objects
├── Data/             # DbContext and migrations
└── Core/             # Core utilities (Security, Config)
```

## Setup

### Prerequisites

- .NET 9.0 SDK
- PostgreSQL database

### Installation

1. Restore packages:
```bash
dotnet restore
```

2. Update connection string in `appsettings.json`:
```json
{
  "ConnectionStrings": {
    "DefaultConnection": "Host=localhost;Database=football_players;Username=postgres;Password=postgres"
  }
}
```

3. Create database migration:
```bash
dotnet ef migrations add InitialCreate
```

4. Apply migration:
```bash
dotnet ef database update
```

5. Run the application:
```bash
dotnet run
```

## API Endpoints

- Swagger UI: `https://localhost:5001/swagger` (Development)

## Migration Status

- ✅ Project structure created
- ✅ Models migrated (User, Match, Rating, Venue, Tenant)
- ✅ DbContext created
- ⏳ Services migration (in progress)
- ⏳ Controllers migration (pending)
- ⏳ Authentication setup (pending)

## Next Steps

1. Create initial migration
2. Migrate services
3. Migrate controllers
4. Set up authentication
5. Test API endpoints
