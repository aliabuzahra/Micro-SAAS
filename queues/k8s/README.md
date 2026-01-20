# Kubernetes Deployment Guide

This directory contains Kubernetes manifests for deploying the Queue Management SaaS with autoscaling capabilities.

## Prerequisites

- Kubernetes cluster (1.19+)
- Prometheus Operator (for ServiceMonitor)
- Prometheus Adapter (for custom metrics HPA)
- kubectl configured

## Files

- `deployment.yaml` - Main application deployment with health checks
- `hpa.yaml` - Horizontal Pod Autoscaler configurations
- `prometheus-adapter-config.yaml` - Prometheus Adapter configuration for custom metrics
- `service-monitor.yaml` - Prometheus ServiceMonitor for metrics scraping

## Deployment Steps

### 1. Create Secrets

```bash
kubectl create secret generic queue-saas-secrets \
  --from-literal=database-url='postgresql://user:pass@postgres:5432/queue_saas' \
  --from-literal=redis-url='redis://redis:6379/0' \
  --from-literal=secret-key='your-secret-key-here'
```

### 2. Deploy Application

```bash
kubectl apply -f deployment.yaml
kubectl apply -f service-monitor.yaml
```

### 3. Configure Prometheus Adapter (if using custom metrics)

```bash
kubectl apply -f prometheus-adapter-config.yaml
```

### 4. Deploy HPA

```bash
# For resource-based scaling
kubectl apply -f hpa.yaml
```

### 5. Verify Deployment

```bash
# Check pods
kubectl get pods -l app=queue-saas

# Check HPA
kubectl get hpa queue-saas-hpa

# Check metrics
kubectl top pods -l app=queue-saas
```

## Autoscaling Configuration

### Resource-Based HPA

The HPA scales based on:
- **CPU**: Target 70% utilization
- **Memory**: Target 80% utilization
- **Replicas**: 3-50 pods

### Custom Metrics HPA

The HPA scales based on Prometheus metrics:
- **Queue Length**: Scale when average > 500
- **Join Rate**: Scale when > 100/sec per pod
- **P95 Latency**: Scale when > 500ms

### Scaling Behavior

**Scale Up:**
- Immediate (0s stabilization window)
- Up to 200% increase or 10 pods per 30s
- Maximum 50 pods

**Scale Down:**
- 5 minute stabilization window
- 25-50% decrease per minute
- Minimum 3 pods

## Health Checks

- **Liveness Probe**: `/health` endpoint
  - Initial delay: 30s
  - Period: 10s
  - Timeout: 5s

- **Readiness Probe**: `/ready` endpoint
  - Initial delay: 10s
  - Period: 5s
  - Timeout: 3s
  - Checks Redis and PostgreSQL connectivity

- **Startup Probe**: `/health` endpoint
  - Allows up to 5 minutes for startup
  - Period: 10s

## Monitoring

### Prometheus Metrics

Metrics are exposed at `/metrics` and scraped by Prometheus via ServiceMonitor.

Key metrics for autoscaling:
- `queue_length{queue_id="X"}` - Current queue length
- `join_rate_total{queue_id="X"}` - Join rate counter
- `release_rate_total{queue_id="X"}` - Release rate counter
- `http_request_duration_seconds` - Request latency histogram

### Viewing Metrics

```bash
# Port-forward to Prometheus
kubectl port-forward -n monitoring svc/prometheus 9090:9090

# Access Prometheus UI
open http://localhost:9090

# Query examples:
# queue_length
# rate(join_rate_total[1m])
# histogram_quantile(0.95, http_request_duration_seconds_bucket)
```

## Load Testing in Kubernetes

```bash
# Run Locust from within cluster
kubectl run locust --image=locustio/locust --rm -it -- \
  -f /path/to/locustfile.py \
  --host=http://queue-saas:80 \
  --users=10000 \
  --spawn-rate=100 \
  --headless
```

## Troubleshooting

### HPA Not Scaling

1. Check HPA status:
```bash
kubectl describe hpa queue-saas-hpa
```

2. Verify metrics are available:
```bash
kubectl get --raw "/apis/custom.metrics.k8s.io/v1beta1/namespaces/default/queue_length"
```

3. Check Prometheus Adapter logs:
```bash
kubectl logs -n kube-system -l app=prometheus-adapter
```

### High Latency

1. Check pod resources:
```bash
kubectl top pods -l app=queue-saas
```

2. Check database connection pool:
```bash
kubectl exec -it <pod-name> -- env | grep DATABASE_URL
```

3. Check Redis connectivity:
```bash
kubectl exec -it <pod-name> -- python -c "from app.redis_client import get_redis; get_redis().ping()"
```

### Pods Not Ready

1. Check pod logs:
```bash
kubectl logs <pod-name>
```

2. Check readiness probe:
```bash
kubectl exec -it <pod-name> -- curl http://localhost:8000/ready
```

3. Verify secrets:
```bash
kubectl get secret queue-saas-secrets -o yaml
```

## Production Recommendations

1. **Resource Limits**: Adjust based on load testing results
2. **HPA Metrics**: Fine-tune thresholds based on actual traffic patterns
3. **Pod Disruption Budget**: Add PDB to ensure minimum availability
4. **Network Policies**: Restrict pod-to-pod communication
5. **Redis Cluster**: Use Redis Cluster for high availability
6. **Database Pooling**: Adjust pool_size based on pod count
7. **Monitoring**: Set up alerts for HPA scaling events

## Example: Pod Disruption Budget

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: queue-saas-pdb
spec:
  minAvailable: 2
  selector:
    matchLabels:
      app: queue-saas
```

