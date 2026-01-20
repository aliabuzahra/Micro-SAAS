# Autoscaling and Load Testing Guide

This document provides comprehensive guidance on load testing and autoscaling the Queue Management SaaS.

## Table of Contents

1. [Load Testing](#load-testing)
2. [Autoscaling Readiness](#autoscaling-readiness)
3. [Prometheus Metrics](#prometheus-metrics)
4. [Kubernetes HPA](#kubernetes-hpa)
5. [Acceptance Criteria](#acceptance-criteria)
6. [Performance Tuning](#performance-tuning)

## Load Testing

### Overview

The load testing suite uses Locust to simulate various traffic patterns and verify system performance under load.

### Test Scenarios

#### 1. Mass Queue Joins (10k Concurrent)

**Purpose**: Verify system can handle 10k concurrent join operations without FIFO violations.

```bash
cd load_tests
locust -f locustfile.py MassJoinUser \
    --host=http://localhost:8000 \
    --users=10000 \
    --spawn-rate=100 \
    --run-time=2m \
    --headless \
    --html=reports/mass_joins.html \
    --api-key=YOUR_API_KEY \
    --queue-id=1
```

**Success Criteria**:
- No FIFO violations
- P95 latency < 500ms
- Error rate < 0.1%

#### 2. Concurrent Status Checks

**Purpose**: Test read-heavy workload with high concurrency.

```bash
locust -f locustfile.py StatusCheckUser \
    --host=http://localhost:8000 \
    --users=5000 \
    --spawn-rate=50 \
    --run-time=3m \
    --headless \
    --html=reports/concurrent_status.html \
    --api-key=YOUR_API_KEY \
    --queue-id=1
```

#### 3. Release Burst

**Purpose**: Test release operations under high load.

```bash
locust -f locustfile.py ReleaseBurstUser \
    --host=http://localhost:8000 \
    --users=1000 \
    --spawn-rate=20 \
    --run-time=2m \
    --headless \
    --html=reports/release_burst.html \
    --api-key=YOUR_API_KEY \
    --queue-id=1
```

#### 4. Spike Scenario

**Purpose**: Simulate realistic traffic spike pattern.

```bash
locust -f locustfile.py MassJoinUser \
    --host=http://localhost:8000 \
    --users=5000 \
    --spawn-rate=200 \
    --run-time=5m \
    --headless \
    --html=reports/spike_scenario.html \
    --api-key=YOUR_API_KEY \
    --queue-id=1
```

### Running All Tests

```bash
cd load_tests
export API_KEY=your_api_key
./run_load_tests.sh
```

### Monitoring During Tests

#### Prometheus Metrics

```bash
# Watch key metrics
watch -n 1 'curl -s http://localhost:8000/metrics | grep -E "(queue_length|join_rate|release_rate|http_request_duration)"'
```

#### Key Metrics to Monitor

- `queue_length{queue_id="X"}` - Current queue length
- `rate(join_rate_total[1m])` - Join rate per minute
- `rate(release_rate_total[1m])` - Release rate per minute
- `histogram_quantile(0.95, http_request_duration_seconds_bucket)` - P95 latency

## Autoscaling Readiness

### Stateless Architecture

The application is designed to be stateless for horizontal scaling:

✅ **No Session State**: All state stored in PostgreSQL/Redis
✅ **No File Storage**: No local file dependencies
✅ **Connection Pooling**: Database and Redis connections are pooled
✅ **JWT Authentication**: Stateless token-based auth
✅ **Health Checks**: Liveness and readiness probes configured

### Connection Pooling

#### Database

- **Pool Size**: 20 connections per pod
- **Max Overflow**: 40 additional connections
- **Pool Recycle**: 1 hour
- **Pre-ping**: Enabled for connection verification

#### Redis

- **Connection Pool**: 50 max connections per pod
- **Keepalive**: Enabled
- **Retry on Timeout**: Enabled

### Health Checks

- **Liveness**: `/health` - Basic health check
- **Readiness**: `/ready` - Checks Redis and PostgreSQL connectivity
- **Startup**: Allows up to 5 minutes for initialization

## Prometheus Metrics

### Autoscaling Metrics

The following metrics are exposed for autoscaling:

#### 1. Queue Length

```
queue_length{queue_id="1"} 1234
```

**Usage**: Scale based on queue backlog
**HPA Target**: Average value < 1000

#### 2. Join Rate

```
join_rate_total{queue_id="1"} 5000
```

**Usage**: Scale based on incoming request rate
**HPA Target**: Rate < 100/sec per pod

#### 3. Release Rate

```
release_rate_total{queue_id="1"} 4500
```

**Usage**: Monitor processing throughput
**HPA Target**: Rate should match join rate

#### 4. Request Latency

```
http_request_duration_seconds_bucket{endpoint="/queues/1/join",le="0.5"} 9500
```

**Usage**: Scale based on P95 latency
**HPA Target**: P95 < 500ms

### Metrics Endpoint

```bash
curl http://localhost:8000/metrics
```

## Kubernetes HPA

### Resource-Based Scaling

Scales based on CPU and memory utilization:

```yaml
metrics:
- type: Resource
  resource:
    name: cpu
    target:
      type: Utilization
      averageUtilization: 70
- type: Resource
  resource:
    name: memory
    target:
      type: Utilization
      averageUtilization: 80
```

### Custom Metrics Scaling

Scales based on Prometheus metrics:

```yaml
metrics:
- type: External
  external:
    metric:
      name: queue_length
    target:
      type: AverageValue
      averageValue: "1000"
```

### Scaling Behavior

**Scale Up**:
- Immediate response (0s stabilization)
- Up to 200% increase or 10 pods per 30s
- Maximum 50 pods

**Scale Down**:
- 5 minute stabilization window
- 25-50% decrease per minute
- Minimum 3 pods

### Deploying HPA

```bash
# Deploy application
kubectl apply -f k8s/deployment.yaml

# Deploy HPA
kubectl apply -f k8s/hpa.yaml

# Check HPA status
kubectl get hpa queue-saas-hpa
kubectl describe hpa queue-saas-hpa
```

## Acceptance Criteria

### 1. System Survives 10k Concurrent Joins

**Test**: Mass join test with 10,000 concurrent users

**Verification**:
```bash
# Run test
locust -f locustfile.py MassJoinUser --users=10000 --spawn-rate=100 --run-time=2m --headless

# Check results
# - Error rate < 0.1%
# - All requests completed
# - No FIFO violations
```

**Success**: System handles 10k concurrent joins without errors

### 2. No FIFO Violations

**Verification**:
- Monitor queue order during load tests
- Verify entries processed in order
- Check logs for out-of-order processing

**Test**:
```python
# In load test, verify order
entries = []
for i in range(100):
    response = join_queue()
    entries.append((response.entry_id, response.position))

# Verify positions are sequential
assert all(entries[i][1] < entries[i+1][1] for i in range(len(entries)-1))
```

**Success**: All entries processed in FIFO order

### 3. Latency < 500ms (P95)

**Verification**:
```bash
# Check Prometheus
histogram_quantile(0.95, http_request_duration_seconds_bucket{endpoint="/queues/1/join"})

# Check Locust report
# P95 latency should be < 500ms
```

**Success**: P95 latency consistently < 500ms

### 4. Metrics Visible in Prometheus

**Verification**:
```bash
# Check metrics endpoint
curl http://localhost:8000/metrics | grep -E "(queue_length|join_rate|release_rate)"

# Verify in Prometheus
# All metrics should be visible and updating
```

**Success**: All metrics visible and updating in Prometheus

## Performance Tuning

### Database Optimization

1. **Connection Pooling**
   - Adjust `pool_size` based on pod count
   - Monitor connection usage
   - Set `max_overflow` for peak loads

2. **Query Optimization**
   - Add indexes on frequently queried columns
   - Monitor slow queries
   - Use connection pooling

3. **Read Replicas**
   - Use read replicas for status checks
   - Route reads to replicas
   - Keep writes on primary

### Redis Optimization

1. **Connection Pooling**
   - Adjust `max_connections` per pod
   - Monitor connection usage
   - Use Redis Cluster for high availability

2. **Memory Management**
   - Set appropriate maxmemory policy
   - Monitor memory usage
   - Use eviction policies

3. **Persistence**
   - Configure AOF or RDB
   - Balance performance vs durability
   - Use Redis Sentinel for HA

### Application Optimization

1. **Worker Processes**
   - Use multiple Uvicorn workers
   - Balance CPU cores vs workers
   - Monitor worker utilization

2. **Async Operations**
   - Use async database operations
   - Async Redis operations
   - Non-blocking I/O

3. **Caching**
   - Cache frequently accessed data
   - Use Redis for caching
   - Set appropriate TTLs

## Monitoring and Alerts

### Key Metrics to Alert On

1. **High Latency**
   - P95 > 500ms for > 5 minutes
   - P99 > 1s for > 2 minutes

2. **High Error Rate**
   - Error rate > 1% for > 1 minute
   - 5xx errors > 0.1%

3. **Queue Backlog**
   - Queue length > 10,000
   - Growing queue length

4. **Resource Exhaustion**
   - CPU > 80% for > 5 minutes
   - Memory > 90% for > 2 minutes

### Prometheus Alerts

```yaml
groups:
- name: queue_saas
  rules:
  - alert: HighLatency
    expr: histogram_quantile(0.95, http_request_duration_seconds_bucket) > 0.5
    for: 5m
    annotations:
      summary: "High request latency detected"
  
  - alert: HighErrorRate
    expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.01
    for: 1m
    annotations:
      summary: "High error rate detected"
  
  - alert: QueueBacklog
    expr: queue_length > 10000
    for: 5m
    annotations:
      summary: "Large queue backlog detected"
```

## Troubleshooting

### High Latency

1. Check database connection pool
2. Verify Redis performance
3. Monitor CPU/memory usage
4. Check network latency

### FIFO Violations

1. Verify Redis connection stability
2. Check for race conditions
3. Monitor Redis latency
4. Review queue service logic

### Scaling Issues

1. Check HPA status
2. Verify metrics availability
3. Check resource limits
4. Review scaling policies

## Best Practices

1. **Start Small**: Begin with 3 replicas, scale based on metrics
2. **Monitor Continuously**: Set up dashboards and alerts
3. **Test Regularly**: Run load tests before deployments
4. **Tune Gradually**: Adjust HPA thresholds based on real traffic
5. **Plan for Spikes**: Configure aggressive scale-up policies
6. **Protect Resources**: Set appropriate resource limits
7. **Health Checks**: Ensure proper liveness/readiness probes

## References

- [Load Testing Guide](load_tests/README.md)
- [Kubernetes HPA Guide](k8s/README.md)
- [Prometheus Metrics](app/metrics.py)
- [Locust Documentation](https://docs.locust.io/)

