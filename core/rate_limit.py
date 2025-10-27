from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, HTTPException
from utils.logger import get_logger
from core.config import get_settings
import time

logger = get_logger()
settings = get_settings()

# Use settings from configuration
RATE_LIMIT = settings.security.rate_limit_per_minute  # requests per minute
WINDOW = 60     # seconds (1 minute)
client_requests = {}

class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting for health checks and metrics
        if request.url.path in ["/health", "/health/live", "/health/ready", "/metrics"]:
            return await call_next(request)
            
        client_ip = request.client.host
        now = time.time()

        if client_ip not in client_requests:
            client_requests[client_ip] = []

        # Remove expired timestamps
        client_requests[client_ip] = [t for t in client_requests[client_ip] if now - t < WINDOW]

        if len(client_requests[client_ip]) >= RATE_LIMIT:
            logger.warning(f"Rate limit exceeded for {client_ip}: {len(client_requests[client_ip])}/{RATE_LIMIT} requests per minute")
            raise HTTPException(status_code=429, detail=f"Rate limit exceeded: {RATE_LIMIT} requests per minute")

        client_requests[client_ip].append(now)
        return await call_next(request)
