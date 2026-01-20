# Security Quick Start

Quick reference for rate limiting and WAF integration.

## Rate Limiting

### Test Rate Limiting

```bash
# Test auth endpoint (10 req/min limit)
for i in {1..15}; do
  curl -X POST "http://localhost:8000/auth/token?api_key=test"
  sleep 1
done
# Should get 429 after 10 requests
```

### Check Rate Limit Status

```bash
# Make a request and check headers
curl -I -X POST "http://localhost:8000/auth/token?api_key=test"

# Response headers:
# X-RateLimit-Limit: 10
# X-RateLimit-Window: 60
# X-RateLimit-Remaining: 9
```

### When Rate Limited

```bash
# 429 Response
HTTP/1.1 429 Too Many Requests
Retry-After: 45
X-RateLimit-Limit: 10
X-RateLimit-Window: 60
X-RateLimit-Retry-After: 45

{
  "error": "Rate limit exceeded",
  "message": "Too many requests. Limit: 10 requests per 60 seconds",
  "retry_after": 45
}
```

## Rate Limits by Endpoint

| Endpoint | Limit | Window |
|----------|-------|--------|
| `/auth/token` | 10 | 60s |
| `/queues/{id}/join` | 100 | 60s |
| `/queues/{id}/release` | 200 | 60s |
| `/queues/{id}/status` | 300 | 60s |
| `/queues` | 20 | 60s |

## WAF Integration

### Cloudflare Setup

1. **Point DNS to Cloudflare** (enable proxy)
2. **Enable SSL/TLS**: Full (strict)
3. **Create WAF Rules**:
   - Block high-rate auth requests
   - Challenge suspicious join patterns
   - Block known bad IPs

### Test Client IP Forwarding

```bash
# With Cloudflare header
curl -H "CF-Connecting-IP: 203.0.113.1" http://localhost:8000/health

# With X-Forwarded-For
curl -H "X-Forwarded-For: 203.0.113.1" http://localhost:8000/health
```

### Security Headers

All responses include:
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- `Strict-Transport-Security: max-age=31536000`

## Monitoring

### Check Rate Limit Blocks

```bash
# Prometheus metric
curl http://localhost:8000/metrics | grep rate_limit_blocks_total
```

### Key Metrics

- `rate_limit_blocks_total{endpoint="/auth/token"}` - Auth blocks
- `rate_limit_blocks_total{endpoint="/queues/{id}/join"}` - Join blocks

## Configuration

### Adjust Rate Limits

Edit `app/rate_limit_config.py`:

```python
RATE_LIMITS = {
    "/queues/{queue_id}/join": (200, 60),  # Increase to 200/min
}
```

## Troubleshooting

### Too Many 429s

1. Check `rate_limit_blocks_total` metric
2. Review legitimate traffic patterns
3. Adjust limits in `rate_limit_config.py`

### Redis Overload

1. Monitor Redis memory
2. Check connection count
3. Verify key expiration

## Full Documentation

See [SECURITY.md](SECURITY.md) for complete documentation.

