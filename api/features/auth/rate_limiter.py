"""
Rate limiting utilities for API endpoints

Provides rate limiting functionality to prevent abuse.
"""

from typing import Optional
from datetime import datetime, timedelta
from fastapi import HTTPException, Request, status
from functools import wraps
import asyncio
from collections import defaultdict
from utils.telemetry import get_logger

logger = get_logger(__name__)


class InMemoryRateLimiter:
    """
    Simple in-memory rate limiter.
    For production, consider using Redis-backed rate limiting.
    """
    
    def __init__(self):
        self._attempts = defaultdict(list)
        self._locks = defaultdict(asyncio.Lock)
    
    async def check_rate_limit(
        self,
        identifier: str,
        max_attempts: int = 5,
        window_minutes: int = 15
    ) -> tuple[bool, Optional[int]]:
        """
        Check if request is within rate limit.
        
        Args:
            identifier: Unique identifier (IP, email, etc.)
            max_attempts: Maximum attempts allowed
            window_minutes: Time window in minutes
            
        Returns:
            Tuple of (is_allowed, retry_after_seconds)
        """
        async with self._locks[identifier]:
            now = datetime.utcnow()
            window_start = now - timedelta(minutes=window_minutes)
            
            # Clean old attempts
            self._attempts[identifier] = [
                attempt_time for attempt_time in self._attempts[identifier]
                if attempt_time > window_start
            ]
            
            # Check limit
            if len(self._attempts[identifier]) >= max_attempts:
                oldest_attempt = min(self._attempts[identifier])
                retry_after = int((oldest_attempt + timedelta(minutes=window_minutes) - now).total_seconds())
                return False, max(retry_after, 0)
            
            # Record attempt
            self._attempts[identifier].append(now)
            return True, None
    
    async def reset(self, identifier: str) -> None:
        """Reset rate limit for identifier (e.g., after successful login)."""
        async with self._locks[identifier]:
            if identifier in self._attempts:
                del self._attempts[identifier]
    
    async def cleanup_old_entries(self, hours: int = 24):
        """Cleanup entries older than specified hours."""
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        identifiers_to_remove = []
        
        for identifier in list(self._attempts.keys()):
            async with self._locks[identifier]:
                self._attempts[identifier] = [
                    attempt_time for attempt_time in self._attempts[identifier]
                    if attempt_time > cutoff
                ]
                
                if not self._attempts[identifier]:
                    identifiers_to_remove.append(identifier)
        
        for identifier in identifiers_to_remove:
            del self._attempts[identifier]
            del self._locks[identifier]


# Global rate limiter instance
rate_limiter = InMemoryRateLimiter()


def get_client_identifier(request: Request) -> str:
    """
    Get unique client identifier from request.
    Uses X-Forwarded-For header if available, otherwise client IP.
    
    Args:
        request: FastAPI request object
        
    Returns:
        Client identifier string
    """
    # Check for forwarded IP (when behind proxy/load balancer)
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    
    # Fall back to direct client IP
    if request.client:
        return request.client.host
    
    return "unknown"


async def check_login_rate_limit(request: Request, email: str) -> None:
    """
    Check rate limit for login endpoint.
    Combines IP-based and email-based rate limiting.
    
    Args:
        request: FastAPI request object
        email: Email being used for login
        
    Raises:
        HTTPException: If rate limit exceeded
    """
    # Get client IP
    client_ip = get_client_identifier(request)
    
    # Check IP-based rate limit (10 attempts per 15 minutes per IP)
    ip_allowed, ip_retry = await rate_limiter.check_rate_limit(
        f"login_ip:{client_ip}",
        max_attempts=10,
        window_minutes=15
    )
    
    if not ip_allowed:
        logger.warning(
            "Login rate limit exceeded for IP",
            extra={"ip": client_ip, "retry_after": ip_retry}
        )
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many login attempts. Please try again in {ip_retry} seconds.",
            headers={"Retry-After": str(ip_retry)}
        )
    
    # Check email-based rate limit (5 attempts per 15 minutes per email)
    email_allowed, email_retry = await rate_limiter.check_rate_limit(
        f"login_email:{email}",
        max_attempts=5,
        window_minutes=15
    )
    
    if not email_allowed:
        logger.warning(
            "Login rate limit exceeded for email",
            extra={"email": email, "retry_after": email_retry}
        )
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many login attempts for this account. Please try again in {email_retry} seconds.",
            headers={"Retry-After": str(email_retry)}
        )


async def reset_login_rate_limit(email: str, client_ip: str) -> None:
    """
    Reset rate limits after successful login.
    
    Args:
        email: User email
        client_ip: Client IP address
    """
    await rate_limiter.reset(f"login_ip:{client_ip}")
    await rate_limiter.reset(f"login_email:{email}")


# Background task to cleanup old rate limit entries
async def cleanup_rate_limiter_task():
    """Background task to cleanup old rate limiter entries."""
    while True:
        try:
            await asyncio.sleep(3600)  # Run every hour
            await rate_limiter.cleanup_old_entries(hours=24)
            logger.info("Rate limiter cleanup completed")
        except Exception as e:
            logger.error(f"Rate limiter cleanup error: {str(e)}")

