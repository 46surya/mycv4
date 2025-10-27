from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, HTTPException
from utils.logger import get_logger

logger = get_logger()

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip authentication for health checks, metrics, API docs, and auth endpoints
        exempt_paths = [
            "/health", "/health/live", "/health/ready", "/metrics",
            "/api/docs", "/api/redoc", "/api/openapi.json",
            "/auth/token", "/auth/validate", "/auth/logout"  # Allow auth endpoints
        ]
        
        if request.url.path in exempt_paths:
            return await call_next(request)
            
        # For now, disable auth middleware to allow testing
        # TODO: Implement proper JWT token validation here
        logger.info(f"Request to: {request.url.path} (auth disabled for testing)")
        return await call_next(request)
