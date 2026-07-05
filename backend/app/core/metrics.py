from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Counter, Histogram, Gauge
from app.core.config import settings

instrumentator = Instrumentator(
    should_group_status_codes=True,
    should_ignore_untemplated=True,
    should_instrument_requests_inprogress=True,
    excluded_handlers=["/metrics", "/health"],
    inprogress_name="neuroguardian_http_requests_inprogress",
    inprogress_labels=True,
)
instrumentator.add(
    instrumentator.registry.latency_histogram(
        name="neuroguardian_http_request_duration_seconds",
        unit="seconds",
    )
)
instrumentator.add(
    instrumentator.registry.requests_total(
        name="neuroguardian_http_requests_total",
    )
)

http_request_duration_seconds = Histogram(
    "neuroguardian_http_request_duration_seconds",
    "HTTP request latency in seconds",
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10),
)

http_requests_inprogress = Gauge(
    "neuroguardian_http_requests_inprogress",
    "Number of HTTP requests in progress",
    labelnames=["method", "endpoint"],
)

http_request_exceptions = Counter(
    "neuroguardian_http_request_exceptions_total",
    "Number of HTTP request exceptions",
    labelnames=["method", "endpoint", "exception_type"],
)

db_connection_pool_size = Gauge(
    "neuroguardian_db_connection_pool_size",
    "Database connection pool size",
)

db_active_connections = Gauge(
    "neuroguardian_db_active_connections",
    "Number of active database connections",
)

redis_operations_total = Counter(
    "neuroguardian_redis_operations_total",
    "Number of Redis operations",
    labelnames=["operation"],
)

redis_operation_duration_seconds = Histogram(
    "neuroguardian_redis_operation_duration_seconds",
    "Redis operation latency in seconds",
    buckets=(0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1),
)

cache_hits = Counter(
    "neuroguardian_cache_hits_total",
    "Number of cache hits",
)

cache_misses = Counter(
    "neuroguardian_cache_misses_total",
    "Number of cache misses",
)

cache_hit_ratio = Gauge(
    "neuroguardian_cache_hit_ratio",
    "Cache hit ratio (0-1)",
)

def setup_metrics(app):
    instrumentator.instrument(app).expose(app, include_in_schema=False)
