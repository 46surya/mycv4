"""
Authentication and Authorization Dependencies for Tenant Management

This module provides FastAPI dependency functions for extracting and validating
user authentication and authorization context in tenant management operations.

Key Responsibilities:
    1. Extract user identity from HTTP requests
    2. Support multiple authentication methods (JWT, header-based)
    3. Provide both required and optional authentication
    4. Initialize repository instances with database connections
    5. Enable dependency injection in route handlers

Authentication Flow:
    ┌─────────────┐
    │   Client    │
    └──────┬──────┘
           │ HTTP Request
           │ (JWT Token or X-User-ID header)
           ▼
    ┌─────────────────┐
    │ Auth Middleware │ Validates token, extracts user info
    └──────┬──────────┘
           │ Sets request.state.user
           ▼
    ┌─────────────────┐
    │ Dependencies    │ Extract user ID from state
    └──────┬──────────┘
           │ user_id: UUID
           ▼
    ┌─────────────────┐
    │  Route Handler  │ Business logic with authenticated user
    └─────────────────┘

Supported Authentication Methods:
    1. **JWT Token (Production)**:
       - Authorization: Bearer <token>
       - Token contains user ID and roles
       - Validated by auth middleware
    
    2. **X-User-ID Header (Development)**:
       - X-User-ID: <uuid>
       - For testing without full auth
       - Should be disabled in production

Example Usage:
    ```python
    @router.post("/tenants/")
    async def create_tenant(
        data: TenantCreate,
        current_user_id: UUID = Depends(get_current_user_id),
        repo: TenantManagementRepository = Depends(get_tenant_repository)
    ):
        # current_user_id is guaranteed to be valid
        # repo is ready for database operations
        return await repo.create_tenant(data, created_by=current_user_id)
    ```

Security Considerations:
    - Always validate user ID format to prevent injection
    - Raise appropriate HTTP 401 for authentication failures
    - Optional authentication should return None, not raise errors
    - X-User-ID header should be restricted in production

Author: PHTN AI Platform Team
Version: 1.0.0
"""
from fastapi import Depends, HTTPException, status, Request
from typing import Optional
from uuid import UUID
import asyncpg

from api.features.auth.dependencies import get_db_pool
from .repository import TenantManagementRepository


async def get_current_user_id(request: Request) -> UUID:
    """
    Extract authenticated user ID from the HTTP request.
    
    This dependency function retrieves the current user's ID from the request context,
    which should be populated by the authentication middleware. It supports multiple
    authentication methods for flexibility in development and production environments.
    
    Authentication Methods (Priority Order):
        1. Request State (Primary): request.state.user
           - Set by authentication middleware after JWT validation
           - Contains full user object with ID and roles
        
        2. X-User-ID Header (Fallback):
           - Direct user ID header for testing
           - Should be restricted in production environments
           - Format: X-User-ID: <uuid>
    
    Business Flow:
        1. Check request.state.user (set by auth middleware)
        2. If not found, check X-User-ID header
        3. Validate user ID format (must be valid UUID)
        4. Return UUID or raise 401 Unauthorized
    
    Args:
        request (Request): FastAPI request object containing authentication context
    
    Returns:
        UUID: Authenticated user's unique identifier
    
    Raises:
        HTTPException(401): If authentication is missing or invalid:
            - No user in request state
            - No X-User-ID header
            - Invalid UUID format
            - User ID not found in user object
    
    Example:
        ```python
        # In route handler
        @router.get("/profile")
        async def get_profile(
            user_id: UUID = Depends(get_current_user_id)
        ):
            # user_id is guaranteed to be a valid UUID
            return {"user_id": str(user_id)}
        
        # Testing with X-User-ID header
        curl -H "X-User-ID: 123e4567-e89b-12d3-a456-426614174000" \\
             http://localhost:8000/api/v1/profile
        
        # Production with JWT
        curl -H "Authorization: Bearer eyJ..." \\
             http://localhost:8000/api/v1/profile
        ```
    
    Security Notes:
        - Always validates UUID format to prevent injection
        - Returns 401 (not 403) to avoid revealing authentication state
        - X-User-ID header should be disabled in production via middleware
        - User object structure is flexible (dict or object)
    """
    # Try to get user from request state (set by auth middleware)
    user = getattr(request.state, "user", None)
    
    if not user:
        # Try to get from headers (for testing/development)
        user_id_header = request.headers.get("X-User-ID")
        if user_id_header:
            try:
                return UUID(user_id_header)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid user ID format"
                )
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    
    # Extract user ID from user object
    if isinstance(user, dict):
        user_id = user.get("id") or user.get("user_id")
    else:
        user_id = getattr(user, "id", None) or getattr(user, "user_id", None)
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User ID not found in authentication token"
        )
    
    return UUID(str(user_id)) if not isinstance(user_id, UUID) else user_id


async def get_optional_user_id(request: Request) -> Optional[UUID]:
    """
    Extract authenticated user ID from request with optional authentication.
    
    This dependency is identical to `get_current_user_id` except it returns None
    instead of raising an exception when authentication is missing. This is useful
    for endpoints that support both authenticated and anonymous access.
    
    Use Cases:
        1. **Public Endpoints**: Allow both logged-in and guest users
        2. **Onboarding**: Initial setup without authentication
        3. **Health Checks**: Status endpoints that don't require auth
        4. **Conditional Features**: Different behavior based on auth status
    
    Business Flow:
        1. Attempt to get user ID using get_current_user_id()
        2. If successful, return the UUID
        3. If authentication fails (HTTPException), return None
        4. Never raises exceptions
    
    Args:
        request (Request): FastAPI request object
    
    Returns:
        Optional[UUID]: User ID if authenticated, None otherwise
    
    Example:
        ```python
        @router.get("/content")
        async def get_content(
            user_id: Optional[UUID] = Depends(get_optional_user_id)
        ):
            if user_id:
                # Return personalized content for authenticated user
                return {"message": f"Welcome back, {user_id}"}
            else:
                # Return public content for anonymous user
                return {"message": "Welcome, guest"}
        
        # Onboarding endpoint (no auth required initially)
        @router.post("/onboard")
        async def onboard(
            data: OnboardingRequest,
            user_id: Optional[UUID] = Depends(get_optional_user_id)
        ):
            # user_id is None during initial setup
            # user_id has value when admin creates new hierarchy
            return await service.onboard(data, user_id)
        ```
    
    Comparison with get_current_user_id:
        ┌──────────────────────┬──────────────────────────┬─────────────────────────┐
        │     Dependency       │   Authentication Required │   Behavior on Failure   │
        ├──────────────────────┼──────────────────────────┼─────────────────────────┤
        │ get_current_user_id  │          Yes             │  Raises HTTPException   │
        │ get_optional_user_id │          No              │  Returns None           │
        └──────────────────────┴──────────────────────────┴─────────────────────────┘
    """
    try:
        return await get_current_user_id(request)
    except HTTPException:
        return None


async def get_tenant_repository(db_pool: asyncpg.Pool = Depends(get_db_pool)) -> TenantManagementRepository:
    """
    Create and return a TenantManagementRepository instance with database connection.
    
    This dependency provides a configured repository instance to route handlers,
    enabling database operations for tenant management. It uses FastAPI's dependency
    injection to manage the database connection pool lifecycle.
    
    Business Flow:
        1. Inject database connection pool via get_db_pool dependency
        2. Create TenantManagementRepository instance with the pool
        3. Return repository ready for database operations
        4. Pool connections are managed automatically by asyncpg
    
    Dependency Chain:
        get_tenant_repository
            └── requires: get_db_pool
                    └── provides: asyncpg.Pool
    
    Args:
        db_pool (asyncpg.Pool): Database connection pool injected by FastAPI.
            Defaults to result of get_db_pool() dependency.
    
    Returns:
        TenantManagementRepository: Repository instance ready for database operations
    
    Example:
        ```python
        # In route handler
        @router.post("/tenant-groups/")
        async def create_tenant_group(
            data: TenantGroupCreate,
            user_id: UUID = Depends(get_current_user_id),
            repo: TenantManagementRepository = Depends(get_tenant_repository)
        ):
            # repo is ready to use
            result = await repo.create_tenant_group(
                data.dict(),
                created_by=user_id
            )
            return result
        
        # FastAPI automatically:
        # 1. Gets DB pool from application state
        # 2. Creates repository instance
        # 3. Injects it into the handler
        # 4. Manages connection lifecycle
        ```
    
    Benefits:
        - **Separation of Concerns**: Routes don't manage DB connections
        - **Testability**: Easy to mock repository in tests
        - **Lifecycle Management**: Connections handled automatically
        - **Type Safety**: Repository type is clear to IDE and linters
        - **Reusability**: Single source of truth for repository creation
    
    Performance Notes:
        - Repository creation is lightweight (just stores pool reference)
        - Actual connections acquired only when executing queries
        - Connection pooling prevents connection exhaustion
        - Async operations prevent blocking
    """
    return TenantManagementRepository(db_pool)

