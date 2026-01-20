# Security Guide

This document covers security features including rate limiting and WAF integration.

## Table of Contents

1. [Rate Limiting](#rate-limiting)
2. [WAF Integration](#waf-integration)
3. [Security Headers](#security-headers)
4. [Client IP Forwarding](#client-ip-forwarding)
5. [Monitoring](#monitoring)

## Rate Limiting

### Overview

The application implements Redis-backed rate limiting with tenant awareness to protect against abuse while allowing legitimate traffic.

### Features

- **Redis-backed**: Uses Redis for distributed rate limiting across multiple instances
- **Tenant-aware**: Different limits per tenant (more specific than IP-based)
- **Endpoint-specific**: Different limits for different endpoints
- **Sliding window**: Uses sliding window log algorithm for accurate rate limiting
- **HTTP 429**: Returns proper 429 Too Many Requests with Retry-After header

### Rate Limit Configuration

Rate limits are configured per endpoint in `app/rate_limit_config.py`:

| Endpoint | Limit | Window | Purpose |
|----------|-------|--------|---------|
| `/auth/token` | 10 | 60s | Prevent brute force attacks |
| `/queues/{id}/join` | 100 | 60s | Protect critical join endpoint |
| `/queues/{id}/release` | 200 | 60s | Moderate limit for releases |
| `/queues/{id}/status` | 300 | 60s | Higher limit for read operations |
| `/queues/{id}/metrics` | 60 | 60s | Moderate limit for metrics |
| `/queues` | 20 | 60s | Lower limit for queue creation |
| `/queues/{id}/pause` | 10 | 60s | Low limit for control operations |
| `/queues/{id}/resume` | 10 | 60s | Low limit for control operations |
| `/health`, `/ready`, `/metrics` | No limit | - | Required for monitoring |

### Rate Limit Identification

Rate limits are applied based on priority:

1. **Tenant ID** (highest priority): If authenticated, limits are per tenant
2. **API Key**: If API key is provided in query params
3. **IP Address**: Fallback to IP-based limiting

### Response Headers

Rate limit information is included in response headers:

```
X-RateLimit-Limit: 100
X-RateLimit-Window: 60
X-RateLimit-Remaining: 95
```

When rate limited:

```
HTTP/1.1 429 Too Many Requests
Retry-After: 45
X-RateLimit-Limit: 100
X-RateLimit-Window: 60
X-RateLimit-Retry-After: 45

{
  "error": "Rate limit exceeded",
  "message": "Too many requests. Limit: 100 requests per 60 seconds",
  "retry_after": 45
}
```

### Redis Usage

Rate limiting uses Redis sorted sets (ZSET) with sliding window algorithm:

- **Key format**: `rate_limit:{identifier}:{endpoint}`
- **Algorithm**: Sliding window log
- **Expiration**: Keys expire after window + 1 second
- **Memory efficient**: Old entries are automatically cleaned

### Configuration

Rate limits can be adjusted in `app/rate_limit_config.py`:

```python
RATE_LIMITS = {
    "/queues/{queue_id}/join": (100, 60),  # (limit, window_seconds)
    # ...
}
```

## WAF Integration

### Cloudflare WAF Setup

#### 1. DNS Configuration

Point your domain to Cloudflare and enable proxy (orange cloud):

```
A    queue.example.com    192.0.2.1    Proxied
```

#### 2. SSL/TLS Settings

- **SSL/TLS encryption mode**: Full (strict)
- **Always Use HTTPS**: Enabled
- **Minimum TLS Version**: 1.2

#### 3. WAF Rules

Create custom WAF rules in Cloudflare dashboard:

**Rule 1: Block High-Rate Auth Requests**
```
(http.request.uri.path eq "/auth/token" and 
 rate(10m) > 20)
```
Action: Block

**Rule 2: Challenge Suspicious Join Patterns**
```
(http.request.uri.path contains "/join" and 
 rate(1m) > 200)
```
Action: Challenge (CAPTCHA)

**Rule 3: Block Known Bad IPs**
```
(ip.src.ip in $malicious_ips)
```
Action: Block

#### 4. Rate Limiting Rules

Cloudflare rate limiting (paid feature):

- **Rule**: `/auth/token` endpoint
- **Threshold**: 10 requests per minute per IP
- **Action**: Block for 1 hour

#### 5. Firewall Rules

**Block Countries (if needed)**:
```
(http.geoip.country ne "US" and 
 http.geoip.country ne "CA")
```
Action: Block (if not serving globally)

**Allow Only Specific User-Agents**:
```
(http.user_agent ne "MyApp/1.0")
```
Action: Challenge

### WAF-Friendly Headers

The application automatically adds headers that help WAF identify legitimate traffic:

- `X-Request-ID`: Request tracking
- `X-Client-IP`: Client IP address
- `X-Served-By`: Server identification
- `X-Forwarded-Proto`: Protocol information

### Client IP Forwarding

The application correctly handles client IP forwarding from Cloudflare:

**Priority Order**:
1. `CF-Connecting-IP` (Cloudflare-specific)
2. `X-Forwarded-For` (standard proxy header)
3. `X-Real-IP` (nginx, some proxies)
4. Direct connection IP

**Example**:
```python
# Cloudflare sets CF-Connecting-IP
client_ip = request.headers.get("CF-Connecting-IP")

# Fallback to X-Forwarded-For
if not client_ip:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        client_ip = forwarded.split(",")[0].strip()
```

### Cloudflare Workers (Optional)

For advanced rate limiting, use Cloudflare Workers:

```javascript
addEventListener('fetch', event => {
  event.respondWith(handleRequest(event.request))
})

async function handleRequest(request) {
  // Custom rate limiting logic
  const ip = request.headers.get('CF-Connecting-IP')
  const key = `rate_limit:${ip}`
  
  // Check rate limit in Cloudflare KV
  // ...
  
  return fetch(request)
}
```

## Security Headers

The application automatically adds security headers:

- **X-Content-Type-Options**: `nosniff` - Prevents MIME type sniffing
- **X-Frame-Options**: `DENY` - Prevents clickjacking
- **X-XSS-Protection**: `1; mode=block` - XSS protection
- **Strict-Transport-Security**: `max-age=31536000; includeSubDomains` - HSTS
- **Referrer-Policy**: `strict-origin-when-cross-origin` - Referrer control

### Content Security Policy (CSP)

For API-only services, CSP can be minimal:

```
Content-Security-Policy: default-src 'self'
```

Add to `app/waf_middleware.py` if needed:

```python
response.headers["Content-Security-Policy"] = "default-src 'self'"
```

## Client IP Forwarding

### Behind Cloudflare

When behind Cloudflare, the application correctly identifies client IPs:

```python
# Cloudflare sets CF-Connecting-IP header
client_ip = request.headers.get("CF-Connecting-IP")
```

### Behind Load Balancer

For other load balancers, use `X-Forwarded-For`:

```python
forwarded_for = request.headers.get("X-Forwarded-For")
if forwarded_for:
    client_ip = forwarded_for.split(",")[0].strip()
```

### Testing IP Forwarding

```bash
# Test with X-Forwarded-For
curl -H "X-Forwarded-For: 203.0.113.1" http://localhost:8000/health

# Test with Cloudflare header
curl -H "CF-Connecting-IP: 203.0.113.1" http://localhost:8000/health
```

## Monitoring

### Rate Limit Metrics

Rate limit blocks are tracked in Prometheus:

```
rate_limit_blocks_total{endpoint="/queues/1/join", identifier="tenant:123"}
```

### Key Metrics

- `rate_limit_blocks_total`: Total blocked requests
- `rate_limit_blocks_total{endpoint="/auth/token"}`: Auth endpoint blocks
- `rate_limit_blocks_total{endpoint="/queues/{id}/join"}`: Join endpoint blocks

### Alerting Rules

Create Prometheus alerts for rate limiting:

```yaml
groups:
- name: security
  rules:
  - alert: HighRateLimitBlocks
    expr: rate(rate_limit_blocks_total[5m]) > 10
    for: 5m
    annotations:
      summary: "High rate of blocked requests detected"
  
  - alert: AuthEndpointAbuse
    expr: rate(rate_limit_blocks_total{endpoint="/auth/token"}[5m]) > 5
    for: 2m
    annotations:
      summary: "Potential brute force attack on auth endpoint"
```

### Logging

Rate limit blocks are logged (configure logging):

```python
import logging
logger = logging.getLogger(__name__)

# In rate_limit_middleware.py
logger.warning(
    f"Rate limit exceeded: {identifier} on {endpoint}, "
    f"retry after {retry_after}s"
)
```

## Best Practices

### 1. Rate Limit Tuning

- Start with conservative limits
- Monitor `rate_limit_blocks_total` metric
- Adjust based on legitimate traffic patterns
- Different limits for different endpoints

### 2. WAF Configuration

- Enable Cloudflare WAF for production
- Create custom rules for your API patterns
- Monitor WAF logs for false positives
- Adjust rules based on traffic analysis

### 3. IP Whitelisting

For trusted IPs, bypass rate limiting:

```python
# In rate_limit.py
TRUSTED_IPS = ["203.0.113.0/24"]  # Your office IPs

if client_ip in TRUSTED_IPS:
    return True, None  # Bypass rate limit
```

### 4. Tenant-Specific Limits

For enterprise tenants, increase limits:

```python
# In rate_limit_config.py
TENANT_OVERRIDES = {
    123: {  # Enterprise tenant
        "/queues/{queue_id}/join": (1000, 60),  # Higher limit
    }
}
```

### 5. Redis Protection

Protect Redis from abuse:

- Use Redis AUTH
- Limit Redis connections
- Monitor Redis memory usage
- Set appropriate maxmemory policy

## Testing

### Test Rate Limiting

```bash
# Test auth endpoint (10 req/min limit)
for i in {1..15}; do
  curl -X POST "http://localhost:8000/auth/token?api_key=test"
  sleep 1
done
# Should get 429 after 10 requests

# Test with Retry-After
curl -v -X POST "http://localhost:8000/auth/token?api_key=test"
# Check Retry-After header in 429 response
```

### Test WAF Headers

```bash
# Check security headers
curl -I http://localhost:8000/health

# Should see:
# X-Content-Type-Options: nosniff
# X-Frame-Options: DENY
# X-XSS-Protection: 1; mode=block
# Strict-Transport-Security: max-age=31536000; includeSubDomains
```

### Test Client IP Forwarding

```bash
# Test with Cloudflare header
curl -H "CF-Connecting-IP: 203.0.113.1" http://localhost:8000/health

# Test with X-Forwarded-For
curl -H "X-Forwarded-For: 203.0.113.1" http://localhost:8000/health
```

## Troubleshooting

### Rate Limits Too Strict

1. Check `rate_limit_blocks_total` metric
2. Review legitimate traffic patterns
3. Adjust limits in `rate_limit_config.py`
4. Consider tenant-specific overrides

### Redis Overload

1. Monitor Redis memory usage
2. Check Redis connection count
3. Verify rate limit key expiration
4. Consider Redis Cluster for scale

### WAF False Positives

1. Review Cloudflare WAF logs
2. Identify blocked legitimate requests
3. Adjust WAF rules
4. Whitelist specific IPs/patterns

### Client IP Incorrect

1. Verify proxy headers are set correctly
2. Check Cloudflare settings
3. Verify load balancer configuration
4. Test with different headers

## References

- [Cloudflare WAF Documentation](https://developers.cloudflare.com/waf/)
- [HTTP 429 Status Code](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/429)
- [OWASP Rate Limiting](https://owasp.org/www-community/controls/Blocking_Brute_Force_Attacks)
- [Redis Rate Limiting Patterns](https://redis.io/docs/manual/patterns/rate-limiting/)

