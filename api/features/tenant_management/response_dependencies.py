"""
Dependencies for Response with User Context

Provides FastAPI dependencies to automatically include user context in responses.
"""

from fastapi import Depends, Request
from uuid import UUID
from typing import Optional

from api.features.auth.dependencies import get_db_pool
from .response_models import UserContext, get_user_context_from_db


async def get_current_user_context(
    request: Request,
    db_pool = Depends(get_db_pool)
) -> Optional[UserContext]:
    """
    FastAPI dependency to get current user's context
    
    Extracts user ID from request headers and fetches full user context
    including roles, permissions, and hierarchy information.
    
    Usage:
        @router.get("/items/")
        async def get_items(
            user_context: UserContext = Depends(get_current_user_context)
        ):
            return create_success_response(
                data=items,
                user_context=user_context
            )
    
    Args:
        request: FastAPI request object
        db_pool: Database connection pool
        
    Returns:
        UserContext with user's roles and permissions, or None if not authenticated
    """
    # Try to get user ID from header
    user_id_str = request.headers.get("X-User-ID")
    
    if not user_id_str:
        # Check if user_id is in request state (set by middleware)
        user_id = getattr(request.state, "user_id", None)
        if user_id:
            user_id_str = str(user_id)
    
    if not user_id_str:
        return None
    
    try:
        user_id = UUID(user_id_str)
        return await get_user_context_from_db(db_pool, user_id)
    except (ValueError, Exception):
        return None


def get_current_user_id_from_header(request: Request) -> UUID:
    """
    Extract user ID from request header
    
    Args:
        request: FastAPI request object
        
    Returns:
        User's UUID
        
    Raises:
        HTTPException: If user ID is missing or invalid
    """
    from fastapi import HTTPException, status
    
    user_id_str = request.headers.get("X-User-ID")
    
    if not user_id_str:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. X-User-ID header is missing."
        )
    
    try:
        return UUID(user_id_str)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user ID format"
        )

