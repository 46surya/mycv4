"""
Security utilities for authentication

Handles password hashing, verification, and security-related functions.
"""

import bcrypt
from typing import Optional
from datetime import datetime, timedelta
import asyncpg
from utils.telemetry import get_logger

logger = get_logger(__name__)


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password string
    """
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against a hashed password.
    
    Args:
        plain_password: Plain text password to verify
        hashed_password: Hashed password from database
        
    Returns:
        True if password matches, False otherwise
    """
    try:
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    except Exception as e:
        logger.error(f"Password verification error: {str(e)}")
        return False


async def track_failed_login(conn: asyncpg.Connection, email: str, ip_address: str, user_agent: str) -> None:
    """
    Track failed login attempt.
    
    Args:
        conn: Database connection
        email: Email attempted
        ip_address: IP address of request
        user_agent: User agent string
    """
    try:
        await conn.execute(
            """
            INSERT INTO phtnai_login_attempts (
                email,
                ip_address,
                user_agent,
                attempt_type,
                attempt_time,
                success
            ) VALUES ($1, $2, $3, $4, $5, $6)
            """,
            email,
            ip_address,
            user_agent,
            'FAILED',
            datetime.utcnow(),
            False
        )
    except Exception as e:
        # Don't fail login process if audit logging fails
        logger.error(f"Failed to track login attempt: {str(e)}")


async def track_successful_login(
    conn: asyncpg.Connection,
    user_id: str,
    email: str,
    ip_address: str,
    user_agent: str,
    session_id: str
) -> None:
    """
    Track successful login attempt.
    
    Args:
        conn: Database connection
        user_id: User UUID
        email: User email
        ip_address: IP address of request
        user_agent: User agent string
        session_id: Session ID
    """
    try:
        await conn.execute(
            """
            INSERT INTO phtnai_login_attempts (
                user_id,
                email,
                ip_address,
                user_agent,
                attempt_type,
                attempt_time,
                success,
                session_id
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            """,
            user_id,
            email,
            ip_address,
            user_agent,
            'SUCCESS',
            datetime.utcnow(),
            True,
            session_id
        )
    except Exception as e:
        # Don't fail login process if audit logging fails
        logger.error(f"Failed to track successful login: {str(e)}")


async def check_account_locked(conn: asyncpg.Connection, email: str) -> tuple[bool, Optional[datetime]]:
    """
    Check if account is locked due to failed login attempts.
    
    Args:
        conn: Database connection
        email: User email
        
    Returns:
        Tuple of (is_locked, unlock_time)
    """
    try:
        # Check failed attempts in last 15 minutes
        result = await conn.fetchrow(
            """
            SELECT COUNT(*) as failed_count,
                   MAX(attempt_time) as last_attempt
            FROM phtnai_login_attempts
            WHERE email = $1
              AND success = FALSE
              AND attempt_time > NOW() - INTERVAL '15 minutes'
            """,
            email
        )
        
        if result and result['failed_count'] >= 5:
            unlock_time = result['last_attempt'] + timedelta(minutes=15)
            return True, unlock_time
        
        return False, None
        
    except Exception as e:
        logger.error(f"Error checking account lock: {str(e)}")
        # If check fails, don't lock account
        return False, None


async def reset_failed_attempts(conn: asyncpg.Connection, email: str) -> None:
    """
    Reset failed login attempts after successful login.
    
    Args:
        conn: Database connection
        email: User email
    """
    try:
        await conn.execute(
            """
            DELETE FROM phtnai_login_attempts
            WHERE email = $1
              AND success = FALSE
              AND attempt_time > NOW() - INTERVAL '24 hours'
            """,
            email
        )
    except Exception as e:
        logger.error(f"Error resetting failed attempts: {str(e)}")


async def store_session(
    conn: asyncpg.Connection,
    session_id: str,
    user_id: str,
    access_token: str,
    expires_at: datetime,
    ip_address: str,
    user_agent: str
) -> None:
    """
    Store active session for logout support.
    
    Args:
        conn: Database connection
        session_id: Unique session ID
        user_id: User UUID
        access_token: JWT token
        expires_at: Token expiration time
        ip_address: IP address
        user_agent: User agent
    """
    try:
        await conn.execute(
            """
            INSERT INTO phtnai_user_sessions (
                session_id,
                user_id,
                access_token,
                created_at,
                expires_at,
                ip_address,
                user_agent,
                is_active
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            ON CONFLICT (session_id) DO UPDATE
            SET access_token = EXCLUDED.access_token,
                expires_at = EXCLUDED.expires_at,
                is_active = EXCLUDED.is_active
            """,
            session_id,
            user_id,
            access_token,
            datetime.utcnow(),
            expires_at,
            ip_address,
            user_agent,
            True
        )
    except Exception as e:
        # Don't fail login if session storage fails
        logger.error(f"Failed to store session: {str(e)}")


async def invalidate_session(conn: asyncpg.Connection, session_id: str) -> bool:
    """
    Invalidate a session (logout).
    
    Args:
        conn: Database connection
        session_id: Session ID to invalidate
        
    Returns:
        True if session was invalidated, False otherwise
    """
    try:
        result = await conn.execute(
            """
            UPDATE phtnai_user_sessions
            SET is_active = FALSE,
                invalidated_at = NOW()
            WHERE session_id = $1
              AND is_active = TRUE
            """,
            session_id
        )
        return result == 'UPDATE 1'
    except Exception as e:
        logger.error(f"Error invalidating session: {str(e)}")
        return False

