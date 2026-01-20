# Load Testing Quick Start

Quick guide to run load tests and verify acceptance criteria.

## Prerequisites

```bash
pip install locust
```

## Quick Test: 10k Concurrent Joins

```bash
# 1. Set your API key
export API_KEY=your_api_key_here

# 2. Create a queue and get its ID
QUEUE_ID=$(curl -s -X POST "http://localhost:8000/queues" \
  -H "Authorization: Bearer $(curl -s -X POST "http://localhost:8000/auth/token?api_key=$API_KEY" | jq -r '.access_token')" \
  -H "Content-Type: application/json" \
  -d '{"name": "load_test"}' | jq -r '.id')

# 3. Run 10k concurrent joins test
cd load_tests
locust -f locustfile.py MassJoinUser \
    --host=http://localhost:8000 \
    --users=10000 \
    --spawn-rate=100 \
    --run-time=2m \
    --headless \
    --html=reports/mass_joins.html \
    --api-key=$API_KEY \
    --queue-id=$QUEUE_ID

# 4. Check results
open reports/mass_joins.html
```

## Verify Acceptance Criteria

### 1. System Survives 10k Concurrent Joins

```bash
# Run test and check error rate
locust -f locustfile.py MassJoinUser --users=10000 --spawn-rate=100 --run-time=2m --headless
# Error rate should be < 0.1%
```

### 2. No FIFO Violations

```bash
# Monitor queue during test
watch -n 1 'curl -s http://localhost:8000/queues/$QUEUE_ID/status -H "Authorization: Bearer $TOKEN" | jq'
# Verify entries are processed in order
```

### 3. Latency < 500ms (P95)

```bash
# Check Prometheus metrics
curl -s http://localhost:8000/metrics | grep http_request_duration_seconds

# Or check Locust report
# P95 should be < 500ms in the HTML report
```

### 4. Metrics Visible in Prometheus

```bash
# Verify metrics are exposed
curl -s http://localhost:8000/metrics | grep -E "(queue_length|join_rate|release_rate)"

# Should see:
# queue_length{queue_id="1"} 1234
# join_rate_total{queue_id="1"} 5000
# release_rate_total{queue_id="1"} 4500
```

## All Tests

```bash
cd load_tests
export API_KEY=your_api_key
./run_load_tests.sh
```

Reports will be in `reports/` directory.

## Interactive Mode

```bash
locust -f locustfile.py QueueUser \
    --host=http://localhost:8000 \
    --api-key=$API_KEY
```

Then open http://localhost:8089 in your browser.

