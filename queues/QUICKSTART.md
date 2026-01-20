# Quick Start Guide

## Prerequisites

- Python 3.9+
- Docker and Docker Compose (optional, for PostgreSQL and Redis)
- PostgreSQL 12+ (if not using Docker)
- Redis 6+ (if not using Docker)

## Setup Steps

### 1. Clone and Install

```bash
# Install dependencies
pip install -r requirements.txt
```

### 2. Start Services (Docker)

```bash
# Start PostgreSQL and Redis
make docker-up
# or
docker-compose up -d
```

### 3. Configure Environment

```bash
# Copy environment template
cp env.template .env

# Edit .env with your settings (or use defaults for local dev)
```

### 4. Initialize Database

```bash
# Create database (if not using Docker)
createdb queue_saas

# Tables are created automatically on first run
# Or use Alembic for migrations:
# alembic upgrade head
```

### 5. Create a Tenant

```bash
# Create your first tenant
python scripts/create_tenant.py my_tenant

# Save the API key that's displayed!
```

### 6. Get Access Token

```bash
# Get JWT token using API key
curl -X POST "http://localhost:8000/auth/token?api_key=YOUR_API_KEY"

# Save the access_token from the response
```

### 7. Start the Application

```bash
# Run the server
make run
# or
uvicorn app.main:app --reload
```

### 8. Test the API

```bash
# Create a queue
curl -X POST "http://localhost:8000/queues" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "my_queue"}'

# Join the queue
curl -X POST "http://localhost:8000/queues/1/join" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"entry_data": "test"}'

# Check queue status
curl -X GET "http://localhost:8000/queues/1/status" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Release an entry
curl -X POST "http://localhost:8000/queues/1/release" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"entry_id": 1}'

# Get metrics
curl -X GET "http://localhost:8000/queues/1/metrics" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## API Documentation

Once the server is running:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Prometheus Metrics: http://localhost:8000/metrics

## Running Tests

```bash
# Run all tests
make test

# Run with coverage
make test-cov

# Coverage report: htmlcov/index.html
```

## Troubleshooting

### Database Connection Error
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env
- Verify database exists: `createdb queue_saas`

### Redis Connection Error
- Ensure Redis is running: `redis-cli ping`
- Check REDIS_URL in .env

### Import Errors
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

