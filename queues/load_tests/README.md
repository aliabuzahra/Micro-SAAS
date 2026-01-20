# Load Testing Guide

This directory contains Locust-based load tests for the Queue Management SaaS.

## Prerequisites

```bash
pip install locust
```

## Test Scenarios

### 1. General Queue Operations (Mixed Workload)
- **Users**: 100 (configurable)
- **Operations**: Join, Status Check, Release, Metrics
- **Purpose**: Simulate realistic mixed workload

### 2. Mass Queue Joins (10k Concurrent)
- **Users**: 10,000
- **Spawn Rate**: 100 users/second
- **Duration**: 2 minutes
- **Purpose**: Test system under 10k concurrent joins
- **Acceptance Criteria**: No FIFO violations, latency < 500ms (P95)

### 3. Concurrent Status Checks
- **Users**: 5,000
- **Spawn Rate**: 50 users/second
- **Duration**: 3 minutes
- **Purpose**: Test read-heavy workload

### 4. Release Burst
- **Users**: 1,000
- **Spawn Rate**: 20 users/second
- **Duration**: 2 minutes
- **Purpose**: Test release operation under load

### 5. Spike Scenario
- **Users**: 5,000
- **Spawn Rate**: 200 users/second
- **Duration**: 5 minutes
- **Purpose**: Simulate realistic traffic spike pattern

## Running Tests

### Quick Start

```bash
# Set your API key
export API_KEY=your_api_key_here

# Run all tests
cd load_tests
chmod +x run_load_tests.sh
./run_load_tests.sh
```

### Manual Execution

#### 1. General Operations Test

```bash
locust -f locustfile.py QueueUser \
    --host=http://localhost:8000 \
    --users=100 \
    --spawn-rate=10 \
    --run-time=5m \
    --headless \
    --html=reports/general.html \
    --api-key=YOUR_API_KEY
```

#### 2. Mass Join Test (10k concurrent)

```bash
# First, create a queue and get its ID
QUEUE_ID=1  # Replace with actual queue ID

locust -f locustfile.py MassJoinUser \
    --host=http://localhost:8000 \
    --users=10000 \
    --spawn-rate=100 \
    --run-time=2m \
    --headless \
    --html=reports/mass_joins.html \
    --api-key=YOUR_API_KEY \
    --queue-id=$QUEUE_ID
```

#### 3. Interactive Mode (Web UI)

```bash
locust -f locustfile.py QueueUser \
    --host=http://localhost:8000 \
    --api-key=YOUR_API_KEY
```

Then open http://localhost:8089 in your browser.

### Environment Variables

- `API_KEY`: Required - Your tenant API key
- `BASE_URL`: Optional - Default: http://localhost:8000
- `USERS`: Optional - Default: 100
- `SPAWN_RATE`: Optional - Default: 10 users/second
- `DURATION`: Optional - Default: 5m

## Test Results

Reports are generated in HTML format in the `reports/` directory:

- `general_operations.html` - Mixed workload results
- `mass_joins.html` - 10k concurrent joins results
- `concurrent_status.html` - Status check results
- `release_burst.html` - Release burst results
- `spike_scenario.html` - Spike scenario results

## Acceptance Criteria Verification

### 1. System Survives 10k Concurrent Joins
- Run mass join test with 10k users
- Check for errors in report
- Verify no FIFO violations

### 2. No FIFO Violations
- Monitor queue order during tests
- Verify entries are processed in order
- Check logs for any out-of-order processing

### 3. Latency < 500ms (P95)
- Check P95 latency in Locust reports
- Verify `http_request_duration_seconds` metric in Prometheus
- Target: P95 < 500ms for all operations

### 4. Metrics Visible in Prometheus
- Access `/metrics` endpoint during tests
- Verify metrics are being collected:
  - `queue_length`
  - `join_rate_total`
  - `release_rate_total`
  - `http_request_duration_seconds`

## Monitoring During Tests

### Prometheus Metrics

```bash
# Watch metrics in real-time
watch -n 1 'curl -s http://localhost:8000/metrics | grep -E "(queue_length|join_rate|release_rate|http_request_duration)"'
```

### Key Metrics to Monitor

- `queue_length{queue_id="X"}` - Current queue length
- `rate(join_rate_total[1m])` - Join rate per minute
- `rate(release_rate_total[1m])` - Release rate per minute
- `histogram_quantile(0.95, http_request_duration_seconds_bucket)` - P95 latency

## Troubleshooting

### High Error Rate
- Check database connection pool size
- Verify Redis connection limits
- Monitor system resources (CPU, memory)

### FIFO Violations
- Check Redis connection stability
- Verify no race conditions in queue service
- Monitor Redis latency

### High Latency
- Check database query performance
- Verify Redis performance
- Consider connection pooling adjustments

## Performance Tuning

### Database
- Increase connection pool size
- Add database indexes
- Monitor slow queries

### Redis
- Use Redis Cluster for high availability
- Monitor memory usage
- Configure appropriate eviction policy

### Application
- Increase worker processes
- Use async operations where possible
- Monitor garbage collection

