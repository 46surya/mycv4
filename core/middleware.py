"""
Enterprise middleware stack for production deployment.
Includes security, metrics, logging, and performance monitoring.
"""

import time
import uuid
from typing import Dict, Any, Optional
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from fastapi import HTTPException
from prometheus_client import Counter, Histogram, Gauge
from opentelemetry import trace

from utils.telemetry import get_logger, set_correlation_id, set_request_id, set_user_id
from core.config import get_settings

logger = get_logger(__name__)
settings = get_settings()

# Prometheus metrics
request_count = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status_code']
)

request_duration = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint']
)

active_requests = Gauge(
    'http_active_requests',
    'Number of active HTTP requests'
)

request_size = Histogram(
    'http_request_size_bytes',
    'HTTP request size in bytes',
    ['method', 'endpoint']
)

response_size = Histogram(
    'http_response_size_bytes',
    'HTTP response size in bytes',
    ['method', 'endpoint']
)

class CoreMiddleware(BaseHTTPMiddleware):
    """Core middleware for request logging and basic processing."""
    
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Extract request information
        method = request.method
        url = str(request.url)
        path = request.url.path
        client_ip = self._get_client_ip(request)
        user_agent = request.headers.get("user-agent", "unknown")
        
        # Log incoming request
        logger.info(
            "Incoming request",
            method=method,
            path=path,
            client_ip=client_ip,
            user_agent=user_agent,
            query_params=dict(request.query_params)
        )
        
        try:
            response = await call_next(request)
            duration = time.time() - start_time
            
            # Log response
            logger.info(
                "Request completed",
                method=method,
                path=path,
                status_code=response.status_code,
                duration_ms=duration * 1000,
                client_ip=client_ip
            )
            
            return response
            
        except Exception as e:
            duration = time.time() - start_time
            logger.error(
                "Request failed",
                method=method,
                path=path,
                duration_ms=duration * 1000,
                error=str(e),
                client_ip=client_ip,
                exc_info=True
            )
            raise
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP address from request headers."""
        # Check for forwarded headers (common in load balancers)
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # Fall back to direct client IP
        if hasattr(request, "client") and request.client:
            return request.client.host
        
        return "unknown"

class SecurityMiddleware(BaseHTTPMiddleware):
    """Security middleware with headers and basic protection."""
    
    async def dispatch(self, request: Request, call_next):
        # Security headers
        response = await call_next(request)
        
        # Add security headers
        security_headers = {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "X-XSS-Protection": "1; mode=block",
            "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            "Referrer-Policy": "strict-origin-when-cross-origin",
            "Content-Security-Policy": "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; img-src 'self' data: https:; font-src 'self' https://cdn.jsdelivr.net;",
            "Permissions-Policy": "camera=(), microphone=(), geolocation=()"
        }
        
        for header, value in security_headers.items():
            response.headers[header] = value
        
        # Remove server information
        if "server" in response.headers:
            del response.headers["server"]
        
        return response

class MetricsMiddleware(BaseHTTPMiddleware):
    """Prometheus metrics collection middleware."""
    
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        method = request.method
        path = self._normalize_path(request.url.path)
        
        # Track active requests
        active_requests.inc()
        
        # Get request size
        content_length = request.headers.get("content-length")
        if content_length:
            request_size.labels(method=method, endpoint=path).observe(int(content_length))
        
        try:
            response = await call_next(request)
            
            # Record metrics
            duration = time.time() - start_time
            status_code = str(response.status_code)
            
            request_count.labels(
                method=method,
                endpoint=path,
                status_code=status_code
            ).inc()
            
            request_duration.labels(
                method=method,
                endpoint=path
            ).observe(duration)
            
            # Track response size
            if hasattr(response, 'headers'):
                content_length = response.headers.get("content-length")
                if content_length:
                    response_size.labels(method=method, endpoint=path).observe(int(content_length))
            
            return response
            
        except Exception as e:
            # Record error metrics
            request_count.labels(
                method=method,
                endpoint=path,
                status_code="500"
            ).inc()
            
            duration = time.time() - start_time
            request_duration.labels(
                method=method,
                endpoint=path
            ).observe(duration)
            
            raise
        finally:
            active_requests.dec()
    
    def _normalize_path(self, path: str) -> str:
        """Normalize path for metrics to avoid high cardinality."""
        # Replace UUIDs and IDs with placeholders
        import re
        
        # Replace UUIDs
        path = re.sub(
            r'/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}',
            '/{uuid}',
            path,
            flags=re.IGNORECASE
        )
        
        # Replace numeric IDs
        path = re.sub(r'/\d+', '/{id}', path)
        
        # Limit path length
        if len(path) > 100:
            path = path[:100] + "..."
        
        return path

class TracingMiddleware(BaseHTTPMiddleware):
    """OpenTelemetry distributed tracing middleware."""
    
    async def dispatch(self, request: Request, call_next):
        tracer = trace.get_tracer(__name__)
        
        with tracer.start_as_current_span(
            f"{request.method} {request.url.path}",
            attributes={
                "http.method": request.method,
                "http.url": str(request.url),
                "http.scheme": request.url.scheme,
                "http.host": request.url.hostname,
                "http.target": request.url.path,
                "http.user_agent": request.headers.get("user-agent", ""),
                "http.client_ip": self._get_client_ip(request),
            }
        ) as span:
            try:
                response = await call_next(request)
                
                # Add response attributes to span
                span.set_attributes({
                    "http.status_code": response.status_code,
                    "http.response.size": len(response.body) if hasattr(response, 'body') else 0
                })
                
                # Set span status
                if response.status_code >= 400:
                    span.set_status(trace.Status(trace.StatusCode.ERROR))
                
                return response
                
            except Exception as e:
                span.record_exception(e)
                span.set_status(trace.Status(trace.StatusCode.ERROR, str(e)))
                raise
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP address."""
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        if hasattr(request, "client") and request.client:
            return request.client.host
        
        return "unknown"

class RequestValidationMiddleware(BaseHTTPMiddleware):
    """Request validation and sanitization middleware."""
    
    def __init__(self, app, max_request_size: int = 10 * 1024 * 1024):  # 10MB default
        super().__init__(app)
        self.max_request_size = max_request_size
    
    async def dispatch(self, request: Request, call_next):
        # Validate request size
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > self.max_request_size:
            logger.warning(
                "Request too large",
                content_length=content_length,
                max_size=self.max_request_size,
                client_ip=self._get_client_ip(request)
            )
            raise HTTPException(status_code=413, detail="Request entity too large")
        
        # Validate content type for POST/PUT requests
        if request.method in ["POST", "PUT", "PATCH"]:
            content_type = request.headers.get("content-type", "")
            if not self._is_valid_content_type(content_type):
                logger.warning(
                    "Invalid content type",
                    content_type=content_type,
                    method=request.method,
                    client_ip=self._get_client_ip(request)
                )
                raise HTTPException(status_code=415, detail="Unsupported media type")
        
        return await call_next(request)
    
    def _is_valid_content_type(self, content_type: str) -> bool:
        """Validate content type."""
        allowed_types = [
            "application/json",
            "application/x-www-form-urlencoded",
            "multipart/form-data",
            "text/plain",
            "application/xml"
        ]
        
        return any(content_type.startswith(allowed) for allowed in allowed_types)
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP address."""
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        if hasattr(request, "client") and request.client:
            return request.client.host
        
        return "unknown"
