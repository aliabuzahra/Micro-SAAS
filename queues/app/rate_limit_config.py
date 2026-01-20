"""
Rate limit configuration per endpoint
"""
from typing import Dict, Tuple

# Rate limit configuration: (requests_per_window, window_seconds)
# Format: "endpoint_pattern": (limit, window_seconds)

RATE_LIMITS: Dict[str, Tuple[int, int]] = {
    # Authentication endpoints - stricter limits to prevent brute force
    "/auth/token": (10, 60),  # 10 requests per minute
    
    # Queue join - critical endpoint, protect from abuse
    "/queues/{queue_id}/join": (100, 60),  # 100 requests per minute per tenant
    
    # Queue release - moderate limits
    "/queues/{queue_id}/release": (200, 60),  # 200 requests per minute
    
    # Status checks - higher limits (read operations)
    "/queues/{queue_id}/status": (300, 60),  # 300 requests per minute
    
    # Metrics - moderate limits
    "/queues/{queue_id}/metrics": (60, 60),  # 60 requests per minute
    
    # Queue creation - lower limits
    "/queues": (20, 60),  # 20 requests per minute
    
    # Pause/Resume - lower limits
    "/queues/{queue_id}/pause": (10, 60),  # 10 requests per minute
    "/queues/{queue_id}/resume": (10, 60),  # 10 requests per minute
    
    # Health/readiness - no limits (needed for K8s probes)
    "/health": (0, 0),  # No limit
    "/ready": (0, 0),  # No limit
    "/": (0, 0),  # No limit
    "/metrics": (0, 0),  # No limit (Prometheus scraping)
}

# Default rate limit for unconfigured endpoints
DEFAULT_RATE_LIMIT: Tuple[int, int] = (100, 60)  # 100 requests per minute


def get_rate_limit_for_endpoint(endpoint: str) -> Tuple[int, int]:
    """
    Get rate limit configuration for an endpoint
    
    Args:
        endpoint: Request path (e.g., "/queues/1/join")
    
    Returns:
        (limit, window_seconds) tuple
    """
    # Try exact match first
    if endpoint in RATE_LIMITS:
        limit, window = RATE_LIMITS[endpoint]
        if limit == 0:  # No limit
            return (0, 0)
        return (limit, window)
    
    # Try pattern matching for parameterized endpoints
    for pattern, (limit, window) in RATE_LIMITS.items():
        if limit == 0:  # Skip no-limit endpoints
            continue
        
        # Simple pattern matching: replace {queue_id} with regex
        import re
        pattern_regex = pattern.replace("{queue_id}", r"\d+")
        if re.match(f"^{pattern_regex}$", endpoint):
            return (limit, window)
    
    # Return default
    return DEFAULT_RATE_LIMIT

