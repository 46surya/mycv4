"""
Session Management Utilities for PHTN AI Middleware
Handles session ID generation, storage, and validation
"""

import uuid
import secrets
import time
from typing import Dict, Any, Optional
from datetime import datetime, timezone, timedelta
import json
import asyncio
import structlog

logger = structlog.get_logger(__name__)

class SessionManager:
    """
    Session management for user authentication and tracking
    Supports both in-memory and Redis-backed session storage
    """
    
    def __init__(self, redis_client=None, default_ttl: int = 86400):
        """
        Initialize session manager
        
        Args:
            redis_client: Optional Redis client for persistent sessions
            default_ttl: Default session TTL in seconds (24 hours)
        """
        self.redis_client = redis_client
        self.default_ttl = default_ttl
        self.in_memory_sessions: Dict[str, Dict[str, Any]] = {}
        
    def generate_session_id(self) -> str:
        """
        Generate a secure session ID
        
        Returns:
            str: Cryptographically secure session ID
        """
        # Combine UUID4 with secure random token for extra entropy
        session_uuid = str(uuid.uuid4())
        random_token = secrets.token_urlsafe(16)
        
        # Create session ID with timestamp for uniqueness
        timestamp = int(time.time())
        session_id = f"sess_{timestamp}_{session_uuid.replace('-', '')[:16]}_{random_token}"
        
        logger.info(
            "Generated new session ID",
            session_id_prefix=session_id[:20] + "...",
            timestamp=timestamp,
            event_type="session_id_generated"
        )
        
        return session_id
    
    async def create_session(self, user_id: str, user_data: Dict[str, Any], 
                           ttl: Optional[int] = None) -> str:
        """
        Create a new user session
        
        Args:
            user_id: User identifier
            user_data: User information to store in session
            ttl: Session TTL in seconds (optional)
            
        Returns:
            str: Generated session ID
        """
        session_id = self.generate_session_id()
        session_ttl = ttl or self.default_ttl
        
        # Prepare session data
        session_data = {
            "session_id": session_id,
            "user_id": user_id,
            "user_data": user_data,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "expires_at": (datetime.now(timezone.utc) + timedelta(seconds=session_ttl)).isoformat(),
            "last_accessed": datetime.now(timezone.utc).isoformat(),
            "ttl": session_ttl,
            "is_active": True
        }
        
        try:
            if self.redis_client:
                # Store in Redis with TTL
                await self.redis_client.setex(
                    f"session:{session_id}",
                    session_ttl,
                    json.dumps(session_data, default=str)
                )
                logger.info(
                    "Session stored in Redis",
                    session_id=session_id[:20] + "...",
                    user_id=user_id,
                    ttl=session_ttl,
                    event_type="session_created_redis"
                )
            else:
                # Store in memory (for development)
                self.in_memory_sessions[session_id] = session_data
                logger.info(
                    "Session stored in memory",
                    session_id=session_id[:20] + "...",
                    user_id=user_id,
                    ttl=session_ttl,
                    event_type="session_created_memory"
                )
            
            return session_id
            
        except Exception as e:
            logger.error(
                "Failed to create session",
                session_id=session_id[:20] + "...",
                user_id=user_id,
                error=str(e),
                event_type="session_creation_failed"
            )
            raise

# Global session manager instance
_session_manager: Optional[SessionManager] = None

def get_session_manager() -> SessionManager:
    """Get the global session manager instance"""
    global _session_manager
    if _session_manager is None:
        _session_manager = SessionManager()
    return _session_manager

def initialize_session_manager(redis_client=None, default_ttl: int = 86400) -> SessionManager:
    """Initialize the global session manager"""
    global _session_manager
    _session_manager = SessionManager(redis_client, default_ttl)
    return _session_manager

# Utility functions
async def create_user_session(user_id: str, user_data: Dict[str, Any], ttl: Optional[int] = None) -> str:
    """Convenience function to create a user session"""
    session_manager = get_session_manager()
    return await session_manager.create_session(user_id, user_data, ttl)
