"""
Enhanced Response Models with User Context

All API responses include current user's roles and permissions for client-side validation.
This enables the UI to:
- Show/hide features based on permissions
- Enable/disable buttons based on roles
- Display appropriate error messages
- Provide better user experience
"""

from typing import Generic, TypeVar, Optional, List, Dict, Any
from uuid import UUID
from pydantic import BaseModel, Field
from datetime import datetime


# Generic type for data payload
T = TypeVar('T')


class UserRole(BaseModel):
    """User role information for client-side validation"""
    role_id: str = Field(..., description="Role identifier (e.g., PLATFORM-ADMIN)")
    role_name: str = Field(..., description="Human-readable role name")
    scope_level: str = Field(..., description="Hierarchy level (PLATFORM, TENANT_GROUP, TENANT, DOMAIN, TEAM)")
    scope_id: Optional[UUID] = Field(None, description="ID of the scope entity")


class UserContext(BaseModel):
    """Current user context included in every response"""
    user_id: UUID = Field(..., description="Current user's ID")
    username: Optional[str] = Field(None, description="Current user's username")
    email: Optional[str] = Field(None, description="Current user's email")
    roles: List[UserRole] = Field(default_factory=list, description="User's assigned roles")
    permissions: List[str] = Field(default_factory=list, description="User's effective permissions")
    tenant_group_id: Optional[UUID] = Field(None, description="User's tenant group")
    tenant_id: Optional[UUID] = Field(None, description="User's tenant")
    domain_id: Optional[UUID] = Field(None, description="User's domain")
    team_id: Optional[UUID] = Field(None, description="User's primary team")


class APIResponse(BaseModel, Generic[T]):
    """
    Standard API response wrapper with user context
    
    All API responses follow this structure to provide:
    - Consistent response format
    - User role information for client-side validation
    - Request metadata (timestamp, request_id)
    - Error information when applicable
    
    Usage:
        @router.get("/")
        async def get_items() -> APIResponse[List[ItemSchema]]:
            items = await service.get_items()
            user_context = await get_user_context(current_user_id)
            return APIResponse(
                success=True,
                data=items,
                user_context=user_context,
                message="Items retrieved successfully"
            )
    """
    success: bool = Field(..., description="Whether the request was successful")
    data: Optional[T] = Field(None, description="Response data payload")
    user_context: Optional[UserContext] = Field(None, description="Current user's context and permissions")
    message: Optional[str] = Field(None, description="Human-readable message")
    errors: Optional[List[Dict[str, Any]]] = Field(None, description="List of errors if any")
    meta: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")
    request_id: Optional[str] = Field(None, description="Request correlation ID")


class PaginatedResponse(BaseModel, Generic[T]):
    """
    Paginated list response with user context
    
    Used for list endpoints that support pagination.
    """
    success: bool = Field(True, description="Whether the request was successful")
    items: List[T] = Field(..., description="List of items for current page")
    total_count: int = Field(..., description="Total number of items across all pages")
    page: int = Field(..., description="Current page number (1-indexed)")
    page_size: int = Field(..., description="Number of items per page")
    total_pages: int = Field(..., description="Total number of pages")
    user_context: Optional[UserContext] = Field(None, description="Current user's context and permissions")
    message: Optional[str] = Field(None, description="Human-readable message")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Response timestamp")
    request_id: Optional[str] = Field(None, description="Request correlation ID")


class ErrorResponse(BaseModel):
    """
    Error response with user context
    
    Used for error scenarios to provide consistent error format.
    """
    success: bool = Field(False, description="Always false for error responses")
    error: str = Field(..., description="Error type or code")
    message: str = Field(..., description="Human-readable error message")
    details: Optional[List[Dict[str, Any]]] = Field(None, description="Additional error details")
    user_context: Optional[UserContext] = Field(None, description="Current user's context (if authenticated)")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")
    request_id: Optional[str] = Field(None, description="Request correlation ID")
    path: Optional[str] = Field(None, description="API endpoint path")
    method: Optional[str] = Field(None, description="HTTP method")


async def get_user_context_from_db(
    db_pool,
    user_id: UUID
) -> UserContext:
    """
    Retrieve user context including roles and permissions from database
    
    Args:
        db_pool: Database connection pool
        user_id: User's UUID
        
    Returns:
        UserContext with user's roles, permissions, and hierarchy info
    """
    async with db_pool.acquire() as conn:
        # Get user details
        user = await conn.fetchrow(
            """
            SELECT 
                id, username, email, 
                tenant_group_id, tenant_id, domain_id, primary_team_id
            FROM phtnai_users
            WHERE id = $1 AND deleted_at IS NULL
            """,
            user_id
        )
        
        if not user:
            # User not found, return minimal context
            return UserContext(
                user_id=user_id,
                roles=[],
                permissions=[]
            )
        
        # Get user's roles with scope information
        roles_data = await conn.fetch(
            """
            SELECT DISTINCT
                r.role_id,
                r.name as role_name,
                r.scope_level,
                ur.scope_id
            FROM phtnai_users_roles ur
            JOIN phtnai_roles r ON ur.role_id = r.id
            WHERE ur.user_id = $1 
              AND ur.deleted_at IS NULL
              AND r.deleted_at IS NULL
            ORDER BY r.scope_level
            """,
            user_id
        )
        
        roles = [
            UserRole(
                role_id=role['role_id'],
                role_name=role['role_name'],
                scope_level=role['scope_level'],
                scope_id=role['scope_id']
            )
            for role in roles_data
        ]
        
        # Get user's effective permissions
        permissions_data = await conn.fetch(
            """
            SELECT DISTINCT p.permission_code
            FROM phtnai_users_roles ur
            JOIN phtnai_roles_permissions rp ON ur.role_id = rp.role_id
            JOIN phtnai_permissions p ON rp.permission_id = p.id
            WHERE ur.user_id = $1 
              AND ur.deleted_at IS NULL
              AND rp.deleted_at IS NULL
              AND p.deleted_at IS NULL
            ORDER BY p.permission_code
            """,
            user_id
        )
        
        permissions = [row['permission_code'] for row in permissions_data]
        
        return UserContext(
            user_id=user_id,
            username=user.get('username'),
            email=user.get('email'),
            roles=roles,
            permissions=permissions,
            tenant_group_id=user.get('tenant_group_id'),
            tenant_id=user.get('tenant_id'),
            domain_id=user.get('domain_id'),
            team_id=user.get('primary_team_id')
        )


def create_success_response(
    data: Any,
    user_context: Optional[UserContext] = None,
    message: Optional[str] = None,
    meta: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Helper function to create success response
    
    Args:
        data: Response data payload
        user_context: Current user's context
        message: Optional success message
        meta: Optional metadata
        
    Returns:
        Dictionary representing APIResponse
    """
    return {
        "success": True,
        "data": data,
        "user_context": user_context.dict() if user_context else None,
        "message": message,
        "meta": meta,
        "timestamp": datetime.utcnow().isoformat()
    }


def create_paginated_response(
    items: List[Any],
    total_count: int,
    page: int,
    page_size: int,
    user_context: Optional[UserContext] = None,
    message: Optional[str] = None
) -> Dict[str, Any]:
    """
    Helper function to create paginated response
    
    Args:
        items: List of items for current page
        total_count: Total number of items
        page: Current page number
        page_size: Items per page
        user_context: Current user's context
        message: Optional message
        
    Returns:
        Dictionary representing PaginatedResponse
    """
    total_pages = (total_count + page_size - 1) // page_size if page_size > 0 else 0
    
    return {
        "success": True,
        "items": items,
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "user_context": user_context.dict() if user_context else None,
        "message": message,
        "timestamp": datetime.utcnow().isoformat()
    }


def create_error_response(
    error: str,
    message: str,
    details: Optional[List[Dict[str, Any]]] = None,
    user_context: Optional[UserContext] = None,
    path: Optional[str] = None,
    method: Optional[str] = None
) -> Dict[str, Any]:
    """
    Helper function to create error response
    
    Args:
        error: Error type or code
        message: Human-readable error message
        details: Additional error details
        user_context: Current user's context (if authenticated)
        path: API endpoint path
        method: HTTP method
        
    Returns:
        Dictionary representing ErrorResponse
    """
    return {
        "success": False,
        "error": error,
        "message": message,
        "details": details,
        "user_context": user_context.dict() if user_context else None,
        "timestamp": datetime.utcnow().isoformat(),
        "path": path,
        "method": method
    }

