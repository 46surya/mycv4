# Chapter 21: Observability - Logging, Metrics, and Tracing

**Chapter Goal:** Master observability for production systems - monitor, debug, and optimize like PHTN.

**Time to Complete:** 1-2 weeks  
**Hands-On Projects:** 5  
**Exercises:** 15  

---

## Table of Contents
21.1 The Three Pillars  
21.2 Structured Logging  
21.3 Metrics and Monitoring  
21.4 Distributed Tracing  
21.5 Error Tracking  
21.6 APM Tools  
21.7 Alerting Strategies  
21.8 PHTN's Observability Stack  
21.9 Hands-On Projects  
21.10 Key Takeaways  

---

## 21.1 The Three Pillars

### Logs, Metrics, Traces

**Logs:** What happened (events)
```
2025-10-30 10:15:23 INFO User login: user_id=123
2025-10-30 10:15:24 ERROR Database connection failed
```

**Metrics:** How much/often (numbers)
```
http_requests_total{method="GET", status="200"} 1542
response_time_seconds{endpoint="/api/users"} 0.245
```

**Traces:** Request flow (distributed systems)
```
Request → API Gateway → Auth Service → User Service → Database
  50ms      10ms          20ms           15ms          5ms
```

---

## 21.2 Structured Logging

### JSON Logging

```python
import logging
import json
from datetime import datetime

class JSONFormatter(logging.Formatter):
    """Format logs as JSON"""
    
    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Add custom fields
        if hasattr(record, 'user_id'):
            log_data['user_id'] = record.user_id
        
        if hasattr(record, 'request_id'):
            log_data['request_id'] = record.request_id
        
        if hasattr(record, 'tenant_id'):
            log_data['tenant_id'] = record.tenant_id
        
        # Add exception info
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_data)

# Setup
logger = logging.getLogger(__name__)
handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logger.addHandler(handler)
logger.setLevel(logging.INFO)

# Usage
logger.info("User logged in", extra={"user_id": "123", "request_id": "abc"})
# {"timestamp": "2025-10-30T10:15:23.123456", "level": "INFO", ...}
```

### Request Logging Middleware

```python
from fastapi import Request
import time
import uuid

@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    # Generate request ID
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    
    # Log request
    logger.info(
        "Request started",
        extra={
            "request_id": request_id,
            "method": request.method,
            "url": str(request.url),
            "client_ip": request.client.host if request.client else None,
            "user_agent": request.headers.get("user-agent")
        }
    )
    
    # Process request
    start_time = time.time()
    
    try:
        response = await call_next(request)
        duration = time.time() - start_time
        
        # Log response
        logger.info(
            "Request completed",
            extra={
                "request_id": request_id,
                "status_code": response.status_code,
                "duration": duration
            }
        )
        
        # Add request ID to response
        response.headers["X-Request-ID"] = request_id
        
        return response
    
    except Exception as e:
        duration = time.time() - start_time
        
        # Log error
        logger.error(
            "Request failed",
            extra={
                "request_id": request_id,
                "duration": duration,
                "error": str(e)
            },
            exc_info=True
        )
        raise
```

### Context-Aware Logging

```python
from contextvars import ContextVar

# Context variables
request_id_var: ContextVar[str] = ContextVar("request_id", default=None)
user_id_var: ContextVar[str] = ContextVar("user_id", default=None)
tenant_id_var: ContextVar[str] = ContextVar("tenant_id", default=None)

class ContextFilter(logging.Filter):
    """Add context to log records"""
    
    def filter(self, record):
        record.request_id = request_id_var.get()
        record.user_id = user_id_var.get()
        record.tenant_id = tenant_id_var.get()
        return True

# Add filter
logger.addFilter(ContextFilter())

# Set context in middleware
@app.middleware("http")
async def context_middleware(request: Request, call_next):
    request_id_var.set(str(uuid.uuid4()))
    
    # Extract user/tenant from token
    if hasattr(request.state, 'user_id'):
        user_id_var.set(request.state.user_id)
    
    if hasattr(request.state, 'tenant_id'):
        tenant_id_var.set(request.state.tenant_id)
    
    response = await call_next(request)
    return response

# Now all logs automatically include context
logger.info("Processing order")  # Includes request_id, user_id, tenant_id
```

---

## 21.3 Metrics and Monitoring

### Prometheus Metrics

```python
from prometheus_client import Counter, Histogram, Gauge, generate_latest
from prometheus_client import CONTENT_TYPE_LATEST

# Define metrics
http_requests_total = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status_code']
)

http_request_duration_seconds = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint']
)

active_users = Gauge(
    'active_users',
    'Number of active users'
)

# Metrics middleware
@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    
    # Process request
    response = await call_next(request)
    
    # Record metrics
    duration = time.time() - start_time
    
    http_requests_total.labels(
        method=request.method,
        endpoint=request.url.path,
        status_code=response.status_code
    ).inc()
    
    http_request_duration_seconds.labels(
        method=request.method,
        endpoint=request.url.path
    ).observe(duration)
    
    return response

# Metrics endpoint
@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
```

### Custom Metrics

```python
# Business metrics
user_registrations = Counter('user_registrations_total', 'Total user registrations')
orders_total = Counter('orders_total', 'Total orders', ['status'])
revenue = Counter('revenue_total', 'Total revenue in cents')

# Database metrics
db_connection_pool_size = Gauge('db_connection_pool_size', 'DB pool size')
db_connection_pool_available = Gauge('db_connection_pool_available', 'Available connections')

# Update metrics
@app.post("/users")
async def create_user(user_data: UserCreate):
    user = await create_user_in_db(user_data)
    
    # Increment metric
    user_registrations.inc()
    
    return user

@app.post("/orders")
async def create_order(order_data: OrderCreate):
    order = await create_order_in_db(order_data)
    
    # Increment metrics
    orders_total.labels(status=order.status).inc()
    revenue.inc(order.total_cents)
    
    return order

# Update DB metrics periodically
async def update_db_metrics():
    while True:
        pool_status = get_pool_status(engine)
        db_connection_pool_size.set(pool_status['pool_size'])
        db_connection_pool_available.set(pool_status['available'])
        await asyncio.sleep(10)
```

---

## 21.4 Distributed Tracing

### OpenTelemetry

```python
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

# Setup tracing
trace.set_tracer_provider(TracerProvider())
tracer = trace.get_tracer(__name__)

# Export to Jaeger
jaeger_exporter = JaegerExporter(
    agent_host_name="localhost",
    agent_port=6831,
)
trace.get_tracer_provider().add_span_processor(
    BatchSpanProcessor(jaeger_exporter)
)

# Auto-instrument FastAPI
FastAPIInstrumentor.instrument_app(app)

# Manual spans
@app.get("/users/{user_id}")
async def get_user(user_id: str):
    with tracer.start_as_current_span("get_user") as span:
        # Add attributes
        span.set_attribute("user_id", user_id)
        
        # Database operation
        with tracer.start_as_current_span("db_query"):
            user = await db.get_user(user_id)
        
        # External API call
        with tracer.start_as_current_span("fetch_profile"):
            profile = await fetch_external_profile(user_id)
        
        return {"user": user, "profile": profile}
```

### Trace Context Propagation

```python
import httpx
from opentelemetry.propagate import inject

async def call_external_service(data: dict):
    """Call external service with trace context"""
    headers = {}
    
    # Inject trace context into headers
    inject(headers)
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://external-service.com/api",
            json=data,
            headers=headers  # Trace context passed!
        )
    
    return response.json()
```

---

## 21.5 Error Tracking

### Sentry Integration

```python
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

# Initialize Sentry
sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[FastApiIntegration()],
    traces_sample_rate=0.1,  # 10% of requests
    environment="production"
)

# Errors automatically captured
@app.get("/users/{user_id}")
async def get_user(user_id: str):
    user = await db.get_user(user_id)
    
    if not user:
        # This exception sent to Sentry
        raise HTTPException(status_code=404, detail="User not found")
    
    return user

# Add context
with sentry_sdk.configure_scope() as scope:
    scope.set_user({"id": user_id, "email": user.email})
    scope.set_tag("tenant_id", tenant_id)
    scope.set_context("request_data", {"params": params})
```

### Custom Error Tracking

```python
class ErrorTracker:
    """Track errors and send to monitoring service"""
    
    @staticmethod
    def capture_exception(
        exception: Exception,
        context: dict = None
    ):
        """Capture exception"""
        error_data = {
            "exception_type": type(exception).__name__,
            "message": str(exception),
            "timestamp": datetime.utcnow().isoformat(),
            "context": context or {}
        }
        
        # Log
        logger.error(
            "Exception captured",
            extra=error_data,
            exc_info=True
        )
        
        # Send to error tracking service
        send_to_error_service(error_data)

# Use in exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    ErrorTracker.capture_exception(
        exc,
        context={
            "url": str(request.url),
            "method": request.method,
            "user_id": getattr(request.state, 'user_id', None)
        }
    )
    
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )
```

---

## 21.6 APM Tools

### Application Performance Monitoring

**Popular APM tools:**
- **Datadog APM**
- **New Relic**
- **Dynatrace**
- **AppDynamics**
- **Elastic APM**

### Datadog Example

```python
from ddtrace import tracer, patch_all

# Auto-instrument
patch_all()

# Custom spans
@tracer.wrap("calculate_total")
def calculate_total(items):
    total = sum(item.price for item in items)
    return total

# Add tags
@app.get("/orders/{order_id}")
async def get_order(order_id: str):
    span = tracer.current_span()
    span.set_tag("order_id", order_id)
    span.set_tag("service", "order-api")
    
    order = await db.get_order(order_id)
    return order
```

---

## 21.7 Alerting Strategies

### Alert Rules

```yaml
# Prometheus alert rules
groups:
  - name: api_alerts
    rules:
      - alert: HighErrorRate
        expr: rate(http_requests_total{status_code=~"5.."}[5m]) > 0.05
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High error rate detected"
          description: "Error rate is {{ $value }} errors/sec"
      
      - alert: SlowRequests
        expr: http_request_duration_seconds{quantile="0.95"} > 2
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "Slow requests detected"
          description: "95th percentile is {{ $value }}s"
      
      - alert: LowDatabaseConnections
        expr: db_connection_pool_available < 3
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Low database connections"
```

### Health Checks

```python
from enum import Enum

class HealthStatus(str, Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"

@app.get("/health")
async def health_check():
    """Comprehensive health check"""
    checks = {}
    overall_status = HealthStatus.HEALTHY
    
    # Database check
    try:
        await db.execute("SELECT 1")
        checks["database"] = {"status": HealthStatus.HEALTHY}
    except Exception as e:
        checks["database"] = {"status": HealthStatus.UNHEALTHY, "error": str(e)}
        overall_status = HealthStatus.UNHEALTHY
    
    # Redis check
    try:
        redis_client.ping()
        checks["redis"] = {"status": HealthStatus.HEALTHY}
    except Exception as e:
        checks["redis"] = {"status": HealthStatus.DEGRADED, "error": str(e)}
        if overall_status == HealthStatus.HEALTHY:
            overall_status = HealthStatus.DEGRADED
    
    # External API check
    try:
        response = await httpx.get("https://external-api.com/health", timeout=5)
        checks["external_api"] = {"status": HealthStatus.HEALTHY}
    except Exception as e:
        checks["external_api"] = {"status": HealthStatus.DEGRADED, "error": str(e)}
    
    return {
        "status": overall_status,
        "checks": checks,
        "timestamp": datetime.utcnow().isoformat()
    }
```

---

## 21.8 PHTN's Observability Stack

### Complete Setup

```python
# phtn_observability.py
import logging
import json
from datetime import datetime
from prometheus_client import Counter, Histogram, Gauge
from opentelemetry import trace

# Structured logging
class PHTNLogger:
    def __init__(self):
        self.logger = logging.getLogger("phtn")
        handler = logging.StreamHandler()
        handler.setFormatter(JSONFormatter())
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
    
    def log(self, level: str, message: str, **kwargs):
        extra = {
            "service": "phtn",
            "environment": os.getenv("ENVIRONMENT"),
            **kwargs
        }
        getattr(self.logger, level)(message, extra=extra)

# Metrics
class PHTNMetrics:
    # HTTP metrics
    http_requests = Counter('phtn_http_requests_total', 'Total requests', ['method', 'endpoint', 'status'])
    http_duration = Histogram('phtn_http_duration_seconds', 'Request duration', ['method', 'endpoint'])
    
    # Business metrics
    ai_executions = Counter('phtn_ai_executions_total', 'AI agent executions', ['agent_type'])
    langflow_messages = Counter('phtn_langflow_messages_total', 'LangFlow messages')
    
    # System metrics
    active_websockets = Gauge('phtn_active_websockets', 'Active WebSocket connections')
    db_pool_size = Gauge('phtn_db_pool_size', 'Database pool size')

# Tracing
tracer = trace.get_tracer("phtn")

# Complete observability
logger = PHTNLogger()
metrics = PHTNMetrics()
```

---

## 21.9 Hands-On Projects

### Project 21.1: Structured Logging
Implement JSON logging with context.

### Project 21.2: Prometheus Metrics
Add metrics to application.

### Project 21.3: Distributed Tracing
Implement OpenTelemetry tracing.

### Project 21.4: Error Tracking
Integrate Sentry for error tracking.

### Project 21.5: Health Checks
Build comprehensive health check system.

---

## 21.10 Key Takeaways

✅ **Three pillars: Logs, Metrics, Traces**  
✅ **Use structured logging (JSON)**  
✅ **Prometheus for metrics**  
✅ **OpenTelemetry for distributed tracing**  
✅ **Sentry for error tracking**  
✅ **Monitor business AND technical metrics**  
✅ **Set up alerts for critical issues**  
✅ **PHTN uses complete observability stack**  

---

## 🎉 Part III Complete!

**Congratulations!** You've completed **Part III: Advanced Backend** (Chapters 15-21).

You now understand:
- ✅ JWT tokens and security
- ✅ Password security best practices
- ✅ Database connection pooling
- ✅ Async Python programming
- ✅ WebSocket architecture
- ✅ Message queuing systems
- ✅ Production observability

---

## What's Next?

In **Part IV: PHTN Middleware** (Chapters 22-27), you'll learn:

- The 8-level hierarchical system
- LangFlow integration
- Ontological intelligence
- Complete request flow walkthrough
- Building PHTN middleware from scratch
- Production deployment

**Ready to continue?** Tell me when you want Part IV!

---

**End of Chapter 21 & Part III**

Total Pages: ~50
