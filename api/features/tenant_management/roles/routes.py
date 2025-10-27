"""
API Routes for Role Management

This module provides RESTful API endpoints for managing Roles in the RBAC system.
Roles define sets of permissions that can be assigned to users.

Endpoints:
    POST   /roles/          - Create new role
    GET    /roles/          - List all roles (paginated)
    GET    /roles/{id}      - Get role by ID
    PUT    /roles/{id}      - Update role
    DELETE /roles/{id}      - Soft delete role

Authentication:
    All endpoints require authentication via JWT token.
    The authenticated user must have appropriate permissions for each operation.

Permissions Required:
    - Create: CAN_MANAGE_ROLES (or platform/tenant admin)
    - Read:   CAN_VIEW_ROLES
    - Update: CAN_EDIT_ROLES
    - Delete: CAN_MANAGE_ROLES

Business Rules:
    1. role_id must be unique
    2. System roles (is_system_role=True) cannot be deleted
    3. Cannot delete role if assigned to users
    4. Roles have scope_level (PLATFORM, TENANT_GROUP, TENANT, DOMAIN, TEAM)

Example Usage:
    ```bash
    # Create role
    curl -X POST http://localhost:8000/api/v1/roles/ \\
      -H "Content-Type: application/json" \\
      -H "Authorization: Bearer <token>" \\
      -d '{
        "role_id": "CUSTOM-MANAGER",
        "name": "Custom Manager Role",
        "description": "Custom role for managers",
        "role_type": "CUSTOM",
        "scope_level": "TEAM"
      }'
    
    # List roles
    curl -X GET "http://localhost:8000/api/v1/roles/?page=1&page_size=20" \\
      -H "Authorization: Bearer <token>"
    ```

Author: PHTN AI Platform Team
Version: 1.0.0
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from uuid import UUID
import asyncpg
import math

from ..schemas import (
    RoleCreate,
    RoleUpdate,
    RoleResponse,
    RoleListResponse
)
from ..service import TenantManagementService
from ..exceptions import handle_tenant_management_exceptions
from api.features.auth.models import UserInfo
from api.features.auth.dependencies import get_current_user, require_permission, get_db_pool


router = APIRouter(
    prefix="/roles",
    tags=["9. Roles Management"]
)


@router.post("/", response_model=RoleResponse, status_code=status.HTTP_201_CREATED)
@handle_tenant_management_exceptions
async def create_role(
    data: RoleCreate,
    current_user: UserInfo = Depends(get_current_user),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Create a new role
    
    Creates a custom role with specified permissions. Only platform admins
    or users with CAN_MANAGE_ROLES permission can create roles.
    """
    service = TenantManagementService(db_pool)
    role = await service.create_role(data, current_user.id)
    return RoleResponse(**role)


@router.get("/", response_model=RoleListResponse)
@handle_tenant_management_exceptions
async def list_roles(
    page: int = 1,
    page_size: int = 100,
    role_type: Optional[str] = None,
    scope_level: Optional[str] = None,
    current_user: UserInfo = Depends(get_current_user),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all roles with pagination and optional filtering
    
    Query Parameters:
        - page: Page number (default: 1)
        - page_size: Items per page (default: 100)
        - role_type: Filter by role type (SYSTEM, CUSTOM)
        - scope_level: Filter by scope (PLATFORM, TENANT, DOMAIN, TEAM)
    """
    service = TenantManagementService(db_pool)
    roles, total = await service.list_roles(
        current_user.id, 
        page, 
        page_size,
        role_type=role_type,
        scope_level=scope_level
    )

    return RoleListResponse(
        items=[RoleResponse(**r) for r in roles],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 0
    )


@router.get("/by-tenant-group/{tenant_group_id}", response_model=RoleListResponse)
@handle_tenant_management_exceptions
async def list_roles_by_tenant_group(
    tenant_group_id: UUID,
    page: int = 1,
    page_size: int = 100,
    role_type: Optional[str] = None,
    current_user: UserInfo = Depends(get_current_user),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all roles in a tenant group with pagination
    
    Returns roles that are scoped to or available within the specified tenant group.
    Includes both global roles and tenant-group-specific roles.
    
    Query Parameters:
        - page: Page number (default: 1)
        - page_size: Items per page (default: 100)
        - role_type: Filter by role type (SYSTEM, CUSTOM)
    """
    service = TenantManagementService(db_pool)
    roles, total = await service.list_roles_by_tenant_group(
        tenant_group_id,
        current_user.id, 
        page, 
        page_size,
        role_type=role_type
    )

    return RoleListResponse(
        items=[RoleResponse(**r) for r in roles],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 0
    )


@router.get("/by-tenant/{tenant_id}", response_model=RoleListResponse)
@handle_tenant_management_exceptions
async def list_roles_by_tenant(
    tenant_id: UUID,
    page: int = 1,
    page_size: int = 100,
    role_type: Optional[str] = None,
    current_user: UserInfo = Depends(get_current_user),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all roles in a tenant with pagination
    
    Returns roles that are scoped to or available within the specified tenant.
    Includes global, tenant-group-level, and tenant-specific roles.
    
    Query Parameters:
        - page: Page number (default: 1)
        - page_size: Items per page (default: 100)
        - role_type: Filter by role type (SYSTEM, CUSTOM)
    """
    service = TenantManagementService(db_pool)
    roles, total = await service.list_roles_by_tenant(
        tenant_id,
        current_user.id, 
        page, 
        page_size,
        role_type=role_type
    )

    return RoleListResponse(
        items=[RoleResponse(**r) for r in roles],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 0
    )


@router.get("/{role_id}", response_model=RoleResponse)
@handle_tenant_management_exceptions
async def get_role(
    role_id: UUID,
    current_user: UserInfo = Depends(get_current_user),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Get role by ID
    
    Returns detailed information about a specific role including
    its permissions and metadata.
    """
    service = TenantManagementService(db_pool)
    role = await service.get_role(role_id, current_user.id)
    return RoleResponse(**role)


@router.put("/{role_id}", response_model=RoleResponse)
@handle_tenant_management_exceptions
async def update_role(
    role_id: UUID,
    data: RoleUpdate,
    current_user: UserInfo = Depends(get_current_user),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Update role
    
    Updates role metadata. System roles cannot be updated.
    Permissions are managed separately via role-permission endpoints.
    """
    service = TenantManagementService(db_pool)
    role = await service.update_role(role_id, data, current_user.id)
    return RoleResponse(**role)


@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
@handle_tenant_management_exceptions
async def delete_role(
    role_id: UUID,
    current_user: UserInfo = Depends(get_current_user),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Delete role (soft delete)
    
    Soft deletes a role. System roles cannot be deleted.
    Roles assigned to users cannot be deleted - unassign first.
    """
    service = TenantManagementService(db_pool)
    await service.delete_role(role_id, current_user.id)
    return None

