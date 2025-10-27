"""
API Routes for Tenant Group Management

This module provides RESTful API endpoints for managing Tenant Groups, which are
the top-level entities in the organizational hierarchy. Tenant Groups represent
entire corporations or large organizations.

Hierarchy Position:
    ┌─────────────────┐
    │  Tenant Group   │ ◄─── YOU ARE HERE (Level 1)
    └────────┬────────┘
             │ contains
    ┌────────▼────────┐
    │    Tenant       │
    └─────────────────┘

Endpoints:
    POST   /tenant-groups/          - Create new tenant group
    GET    /tenant-groups/          - List all tenant groups (paginated)
    GET    /tenant-groups/{id}      - Get tenant group by ID
    PUT    /tenant-groups/{id}      - Update tenant group
    DELETE /tenant-groups/{id}      - Soft delete tenant group

Authentication:
    All endpoints require authentication via JWT token or X-User-ID header.
    The authenticated user must have appropriate permissions for each operation.

Permissions Required:
    - Create: CAN_MANAGE_TENANT_GROUP
    - Read:   CAN_VIEW_TENANT_GROUP
    - Update: CAN_EDIT_TENANT_GROUP
    - Delete: CAN_MANAGE_TENANT_GROUP

Business Rules:
    1. Only PHTN-PLATFORM-ADMIN can create tenant groups
    2. tenant_group_id must be globally unique
    3. Cannot delete if active tenants exist
    4. Resource limits apply to all child tenants
    5. Soft delete preserves audit trail

Example Usage:
    ```bash
    # Create tenant group
    curl -X POST http://localhost:8000/api/v1/tenant-groups/ \\
      -H "Content-Type: application/json" \\
      -H "X-User-ID: <admin-uuid>" \\
      -d '{
        "tenant_group_id": "citi-group",
        "name": "Citi Group",
        "primary_email": "admin@citigroup.com",
        "max_tenants": 50,
        "subscription_tier": "ENTERPRISE"
      }'
    
    # List tenant groups
    curl http://localhost:8000/api/v1/tenant-groups/?page=1&page_size=10
    
    # Get specific tenant group
    curl http://localhost:8000/api/v1/tenant-groups/{id}
    ```

Author: PHTN AI Platform Team
Version: 1.0.0
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID
import asyncpg
import math

from ..schemas import (
    TenantGroupCreate,
    TenantGroupUpdate,
    TenantGroupResponse,
    TenantGroupListResponse
)
from ..service import TenantManagementService
from ..exceptions import handle_tenant_management_exceptions
from api.features.auth.models import UserInfo
from api.features.auth.dependencies import get_current_user, require_permission, get_db_pool


router = APIRouter(
    prefix="/platform/tenant-groups",
    tags=["1. Platform Admin - Tenant Groups"]
)


@router.post("/", response_model=TenantGroupResponse, status_code=status.HTTP_201_CREATED)
@handle_tenant_management_exceptions
async def create_tenant_group(
    data: TenantGroupCreate,
    current_user: UserInfo = Depends(require_permission("CAN_MANAGE_TENANT_GROUP")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Create a new tenant group (top-level organization).

    **Authentication:** Requires Bearer token in Authorization header

    This endpoint creates the highest level entity in the hierarchy. Only platform
    administrators with CAN_MANAGE_TENANT_GROUP permission can create tenant groups.

    Business Flow:
        1. Authenticate user and verify CAN_MANAGE_TENANT_GROUP permission
        2. Validate tenant_group_id uniqueness
        3. Validate all required fields
        4. Insert tenant group into database
        5. Record audit trail (created_by)
        6. Return created tenant group with system-generated fields

    Hierarchy Position:
        ┌─────────────────┐
        │  Tenant Group   │ ◄─── CREATES THIS
        └────────┬────────┘
                 │ will contain
        ┌────────▼────────┐
        │    Tenant       │ (created later)
        └─────────────────┘

    Resource Limits:
        The tenant group defines limits for all child entities:
        - max_tenants: How many business divisions can be created
        - max_users_per_tenant: User limit for each tenant
        - max_agents_per_tenant: AI agent limit for each tenant

    Subscription Tiers:
        - BASIC: Limited features and support
        - PRO: Enhanced features and support
        - ENTERPRISE: Full features and premium support

    Required Permission:
        - CAN_MANAGE_TENANT_GROUP (typically only PHTN-PLATFORM-ADMIN role)

    Args:
        data (TenantGroupCreate): Tenant group creation data including:
            - tenant_group_id: Unique identifier (e.g., "citi-group")
            - name: Organization name (e.g., "Citi Group")
            - primary_email: Contact email
            - max_tenants: Tenant limit (default: 10)
            - max_users_per_tenant: User limit per tenant (default: 100)
            - subscription_tier: Billing tier (default: "BASIC")
        current_user_id (UUID): Authenticated user ID (from JWT or header)
        db_pool (asyncpg.Pool): Database connection pool

    Returns:
        TenantGroupResponse: Created tenant group with:
            - id: System-generated UUID
            - created_at: Creation timestamp
            - version: Optimistic locking version
            - All input fields

    Raises:
        HTTPException(401): User not authenticated
        HTTPException(403): User lacks CAN_MANAGE_TENANT_GROUP permission
        HTTPException(409): tenant_group_id already exists
        HTTPException(422): Invalid input data

    Example:
        ```python
        # Request
        POST /api/v1/tenant-groups/
        {
          "tenant_group_id": "citi-group",
          "name": "Citi Group",
          "display_name": "Citigroup Inc.",
          "primary_email": "admin@citigroup.com",
          "industry": "FINANCIAL_SERVICES",
          "size_category": "LARGE_ENTERPRISE",
          "max_tenants": 50,
          "max_users_per_tenant": 500,
          "max_agents_per_tenant": 250,
          "subscription_tier": "ENTERPRISE"
        }

        # Response (201 Created)
        {
          "id": "123e4567-e89b-12d3-a456-426614174000",
          "tenant_group_id": "citi-group",
          "name": "Citi Group",
          "status": "ACTIVE",
          "created_at": "2025-10-13T10:30:00Z",
          "version": 1,
          ...
        }
        ```
    """
    service = TenantManagementService(db_pool)
    tenant_group = await service.create_tenant_group(data, current_user.id)
    return TenantGroupResponse(**tenant_group)


@router.get("/", response_model=TenantGroupListResponse)
@handle_tenant_management_exceptions
async def list_tenant_groups(
    page: int = 1,
    page_size: int = 100,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_TENANT_GROUP")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all tenant groups with pagination.

    **Authentication:** Requires Bearer token in Authorization header
    **Permission:** CAN_VIEW_TENANT_GROUP
    """
    service = TenantManagementService(db_pool)
    tenant_groups, total = await service.list_tenant_groups(current_user.id, page, page_size)

    return TenantGroupListResponse(
        items=[TenantGroupResponse(**tg) for tg in tenant_groups],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 0
    )


@router.get("/{tenant_group_id}", response_model=TenantGroupResponse)
@handle_tenant_management_exceptions
async def get_tenant_group(
    tenant_group_id: UUID,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_TENANT_GROUP")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Get tenant group by ID.

    **Authentication:** Requires Bearer token in Authorization header
    **Permission:** CAN_VIEW_TENANT_GROUP
    """
    service = TenantManagementService(db_pool)
    tenant_group = await service.get_tenant_group(tenant_group_id, current_user.id)
    return TenantGroupResponse(**tenant_group)


@router.put("/{tenant_group_id}", response_model=TenantGroupResponse)
@handle_tenant_management_exceptions
async def update_tenant_group(
    tenant_group_id: UUID,
    data: TenantGroupUpdate,
    current_user: UserInfo = Depends(require_permission("CAN_EDIT_TENANT_GROUP")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Update tenant group.

    **Authentication:** Requires Bearer token in Authorization header
    **Permission:** CAN_EDIT_TENANT_GROUP
    """
    service = TenantManagementService(db_pool)
    tenant_group = await service.update_tenant_group(tenant_group_id, data, current_user.id)
    return TenantGroupResponse(**tenant_group)


@router.delete("/{tenant_group_id}", status_code=status.HTTP_204_NO_CONTENT)
@handle_tenant_management_exceptions
async def delete_tenant_group(
    tenant_group_id: UUID,
    current_user: UserInfo = Depends(require_permission("CAN_MANAGE_TENANT_GROUP")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Delete tenant group (soft delete).

    **Authentication:** Requires Bearer token in Authorization header
    **Permission:** CAN_MANAGE_TENANT_GROUP
    """
    service = TenantManagementService(db_pool)
    await service.delete_tenant_group(tenant_group_id, current_user.id)
    return None

