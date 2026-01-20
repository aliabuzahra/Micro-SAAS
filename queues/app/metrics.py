from prometheus_client import Counter, Histogram, Gauge

# Queue metrics
queue_operations = Counter(
    'queue_operations_total',
    'Total number of queue operations',
    ['operation', 'queue_id']
)

queue_entry_operations = Counter(
    'queue_entry_operations_total',
    'Total number of queue entry operations',
    ['operation', 'state']
)

queue_wait_time = Histogram(
    'queue_wait_time_seconds',
    'Time spent waiting in queue',
    ['queue_id'],
    buckets=[1, 5, 10, 30, 60, 120, 300, 600]
)

queue_processing_time = Histogram(
    'queue_processing_time_seconds',
    'Time spent processing in queue',
    ['queue_id'],
    buckets=[1, 5, 10, 30, 60, 120, 300, 600]
)

queue_size = Gauge(
    'queue_size',
    'Current size of the queue',
    ['queue_id', 'state']
)

# Autoscaling metrics
queue_length = Gauge(
    'queue_length',
    'Current length of the queue (waiting + active entries)',
    ['queue_id']
)

join_rate = Counter(
    'queue_join_rate_total',
    'Total number of queue joins',
    ['queue_id']
)

release_rate = Counter(
    'queue_release_rate_total',
    'Total number of queue releases',
    ['queue_id']
)

# Request latency for autoscaling
request_latency = Histogram(
    'http_request_duration_seconds',
    'HTTP request latency',
    ['method', 'endpoint', 'status'],
    buckets=[0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0]
)

# Rate limiting metrics
rate_limit_blocks = Counter(
    'rate_limit_blocks_total',
    'Total number of requests blocked by rate limiting',
    ['endpoint', 'identifier']
)

