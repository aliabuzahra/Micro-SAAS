# Queue Management SaaS

A production-ready Queue Management SaaS built with FastAPI, PostgreSQL, and Redis. This service provides a multi-tenant queue management system with FIFO ordering, TTL expiration, pause/resume capabilities, and comprehensive metrics.

## Features

- **Multi-tenant Architecture**: JWT-based tenant authentication and isolation
- **FIFO Queue Management**: Strict first-in-first-out ordering
- **TTL Support**: Configurable time-to-live for queue entries
- **Pause/Resume**: Control queue processing dynamically
- **State Management**: WAITING, ACTIVE, RELEASED, EXPIRED states
- **Real-time Metrics**: Prometheus metrics integration
- **Redis + PostgreSQL**: Redis for real-time state, PostgreSQL for persistence
- **Comprehensive Testing**: Full test suite with ≥80% coverage

## Tech Stack

- **Backend**: FastAPI
- **Database**: PostgreSQL
- **Cache**: Redis
- **ORM**: SQLAlchemy
- **Auth**: JWT (tenant-based)
- **Metrics**: Prometheus
- **Tests**: pytest + pytest-cov

## الرفع (Deployment)

النظام جاهز للرفع! راجع:
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - دليل الرفع الكامل
- **[DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md)** - قائمة التحقق

### الملفات المطلوبة للرفع:
- ✅ `Dockerfile` - لبناء الصورة
- ✅ `alembic/` - Database migrations
- ✅ `k8s/` - Kubernetes configurations
- ✅ Environment variables configuration

## Quick Start

### Prerequisites

- Python 3.9+
- PostgreSQL 12+
- Redis 6+

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd queues
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Set up the database:
```bash
# Create PostgreSQL database
createdb queue_saas

# Run migrations (if using Alembic)
alembic upgrade head
```

6. Start Redis:
```bash
redis-server
```

7. Run the application:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Prometheus Metrics: `http://localhost:8000/metrics`

## API Endpoints

### Authentication

#### POST `/auth/token`
Create JWT token using API key.

**Parameters:**
- `api_key` (query): Tenant API key

**Response:**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer"
}
```

### Queue Management

#### POST `/queues`
Create a new queue.

**Headers:**
- `Authorization: Bearer <token>`

**Body:**
```json
{
  "name": "my_queue",
  "ttl_seconds": 3600  // Optional
}
```

#### POST `/queues/{id}/join`
Join a queue (FIFO ordering).

**Headers:**
- `Authorization: Bearer <token>`

**Body:**
```json
{
  "entry_data": "optional metadata"  // Optional
}
```

**Response:**
```json
{
  "entry_id": 1,
  "position": 1,
  "estimated_wait_time": null
}
```

#### GET `/queues/{id}/status`
Get current queue status.

**Headers:**
- `Authorization: Bearer <token>`

**Response:**
```json
{
  "queue_id": 1,
  "name": "my_queue",
  "total_entries": 10,
  "waiting_count": 5,
  "active_count": 1,
  "is_paused": false,
  "next_entry_id": 2
}
```

#### POST `/queues/{id}/release`
Release an entry from the queue (activates next entry).

**Headers:**
- `Authorization: Bearer <token>`

**Body:**
```json
{
  "entry_id": 1
}
```

#### GET `/queues/{id}/metrics`
Get queue metrics.

**Headers:**
- `Authorization: Bearer <token>`

**Response:**
```json
{
  "queue_id": 1,
  "total_entries": 100,
  "waiting_count": 10,
  "active_count": 5,
  "released_count": 80,
  "expired_count": 5,
  "average_wait_time": 45.5,
  "average_processing_time": 120.3
}
```

#### POST `/queues/{id}/pause`
Pause a queue.

#### POST `/queues/{id}/resume`
Resume a paused queue.

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Coverage report will be in htmlcov/index.html
```

The test suite includes:
- Authentication tests
- Queue CRUD operations
- FIFO ordering verification
- TTL expiration tests
- Pause/resume functionality
- Edge cases and error handling
- Multi-tenant isolation tests

## Project Structure

```
queues/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration settings
│   ├── database.py           # Database setup
│   ├── models.py             # SQLAlchemy models
│   ├── schemas.py            # Pydantic schemas
│   ├── auth.py               # JWT authentication
│   ├── queue_service.py      # Queue business logic
│   ├── redis_client.py       # Redis client
│   └── metrics.py            # Prometheus metrics
├── tests/
│   ├── __init__.py
│   ├── conftest.py           # Test fixtures
│   ├── test_auth.py          # Authentication tests
│   ├── test_queues.py        # Queue API tests
│   ├── test_queue_service.py # Service layer tests
│   └── test_models.py         # Model tests
├── alembic/                  # Database migrations
├── requirements.txt          # Python dependencies
├── pyproject.toml            # Project configuration
├── .env.example              # Environment variables template
└── README.md                 # This file
```

## Queue States

- **WAITING**: Entry is waiting in the queue
- **ACTIVE**: Entry is currently being processed
- **RELEASED**: Entry has been processed and released
- **EXPIRED**: Entry has expired (TTL exceeded)

## Architecture

### Data Flow

1. **Queue Creation**: Stored in PostgreSQL
2. **Entry Joining**: 
   - Entry created in PostgreSQL
   - Added to Redis list (FIFO)
   - Position tracked in Redis
3. **Entry Release**:
   - State updated in PostgreSQL
   - Removed from Redis
   - Next entry activated (FIFO)
4. **Status/Metrics**: 
   - Real-time counts from Redis
   - Historical data from PostgreSQL

### Multi-tenancy

- Each tenant has a unique API key
- JWT tokens are tenant-scoped
- All operations are tenant-isolated
- Queues are scoped to tenants

## Production Deployment

### Environment Variables

Ensure all environment variables are set:
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `SECRET_KEY`: Strong secret for JWT signing
- `ALGORITHM`: JWT algorithm (default: HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration time

### Database Migrations

Use Alembic for database migrations:

```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head
```

### Monitoring

Prometheus metrics are available at `/metrics` endpoint. Key metrics:

- `queue_operations_total`: Total queue operations
- `queue_entry_operations_total`: Entry operations by state
- `queue_wait_time_seconds`: Wait time histogram
- `queue_processing_time_seconds`: Processing time histogram
- `queue_size`: Current queue size by state

### Scaling Considerations

- **PostgreSQL**: Use connection pooling (configured: pool_size=20, max_overflow=40)
- **Redis**: Connection pooling enabled (max_connections=50 per pod)
- **Application**: Stateless design for horizontal scaling
- **Load Balancing**: Use a reverse proxy (nginx) for multiple instances
- **Autoscaling**: Kubernetes HPA configured (see [AUTOSCALING.md](AUTOSCALING.md))

### Load Testing

The application includes comprehensive Locust-based load tests:

- **Mass Queue Joins**: Test 10k concurrent joins
- **Concurrent Status Checks**: Read-heavy workload testing
- **Release Bursts**: High-frequency release operations
- **Spike Scenarios**: Realistic traffic pattern simulation

See [load_tests/README.md](load_tests/README.md) for details.

### Autoscaling

The application is designed for Kubernetes autoscaling:

- **Stateless Architecture**: No session state, fully horizontally scalable
- **Health Checks**: Liveness and readiness probes configured
- **Prometheus Metrics**: queue_length, join_rate, release_rate exposed
- **Kubernetes HPA**: Resource and custom metrics-based scaling

See [AUTOSCALING.md](AUTOSCALING.md) and [k8s/README.md](k8s/README.md) for details.

### Security

Enterprise-grade security features:

- **Rate Limiting**: Redis-backed rate limiting with tenant awareness
- **WAF Integration**: Cloudflare WAF setup and client IP forwarding
- **Security Headers**: XSS protection, HSTS, frame options
- **HTTP 429**: Proper rate limit responses with Retry-After
- **Metrics**: Rate limit blocks tracked in Prometheus

See [SECURITY.md](SECURITY.md) and [SECURITY_QUICKSTART.md](SECURITY_QUICKSTART.md) for details.

## License

[Your License Here]

## Support

[Your Support Information Here]

