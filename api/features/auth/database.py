"""
Database connection utilities for authentication and tenant management
"""

import asyncpg
import os
from typing import Optional

# Global database pool instance
_db_pool: Optional[asyncpg.Pool] = None


async def get_db_connection():
    """
    Get single database connection for authentication operations.

    Note: For production use, prefer get_db_pool() for connection pooling.
    """
    # Load development environment configuration only if DATABASE_URL is not set
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        from dotenv import load_dotenv
        env_file = 'config/development.env'
        if os.path.exists(env_file):
            load_dotenv(env_file)
        database_url = os.getenv("DATABASE_URL")
    
    # Use DATABASE_URL if available
    if database_url:
        return await asyncpg.connect(database_url)
    
    # Fallback to individual environment variables
    return await asyncpg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        database=os.getenv("DB_NAME", "phtnai_platform_db")
    )


async def create_db_pool() -> asyncpg.Pool:
    """
    Create database connection pool.

    This should be called during application startup.

    Returns:
        asyncpg.Pool: Database connection pool
    """
    # Load development environment configuration only if DATABASE_URL is not set
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        from dotenv import load_dotenv
        env_file = 'config/development.env'
        if os.path.exists(env_file):
            load_dotenv(env_file)
        database_url = os.getenv("DATABASE_URL")
    
    # Use DATABASE_URL if available
    if database_url:
        return await asyncpg.create_pool(
            database_url,
            min_size=int(os.getenv("DATABASE_POOL_MIN_SIZE", "5")),
            max_size=int(os.getenv("DATABASE_POOL_SIZE", "20")),
            command_timeout=int(os.getenv("DATABASE_POOL_TIMEOUT", "30"))
        )
    
    # Fallback to individual environment variables
    return await asyncpg.create_pool(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        database=os.getenv("DB_NAME", "phtnai_platform_db"),
        min_size=int(os.getenv("DATABASE_POOL_MIN_SIZE", "5")),
        max_size=int(os.getenv("DATABASE_POOL_SIZE", "20")),
        command_timeout=int(os.getenv("DATABASE_POOL_TIMEOUT", "30"))
    )


async def init_db_pool():
    """Initialize global database pool."""
    global _db_pool
    if _db_pool is None:
        _db_pool = await create_db_pool()
    return _db_pool


async def close_db_pool():
    """Close global database pool."""
    global _db_pool
    if _db_pool is not None:
        await _db_pool.close()
        _db_pool = None


async def get_db_pool() -> asyncpg.Pool:
    """
    Get database connection pool for tenant management operations.

    This is a FastAPI dependency that can be used in route handlers.
    If the pool doesn't exist, it will be created.

    Usage:
        @router.get("/")
        async def my_route(db_pool: asyncpg.Pool = Depends(get_db_pool)):
            async with db_pool.acquire() as conn:
                result = await conn.fetchrow("SELECT 1")

    Returns:
        asyncpg.Pool: Database connection pool
    """
    global _db_pool
    if _db_pool is None:
        _db_pool = await create_db_pool()
    return _db_pool

