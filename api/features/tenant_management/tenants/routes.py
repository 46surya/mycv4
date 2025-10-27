"""
API Routes for Tenant Management

This module provides RESTful API endpoints for managing Tenants, which represent
business divisions or major organizational units within a Tenant Group.

Hierarchy Position:
    ┌─────────────────┐
    │  Tenant Group   │  Level 1: Top-level organization
    └────────┬────────┘
             │ contains
    ┌────────▼────────┐
    │     Tenant      │  ◄─── YOU ARE HERE (Level 2)
    └────────┬────────┘
             │ contains
    ┌────────▼────────┐
    │     Domain      │
    └─────────────────┘

Endpoints (prefix: /api/v1/organization/tenants):
    POST   /                            - Create new tenant
    GET    /by-group/{group_id}         - List tenants by group
    GET    /{id}                        - Get tenant by ID
    PUT    /{id}                        - Update tenant
    DELETE /{id}                        - Soft delete tenant
    
    Note: All endpoints temporarily operate without authentication

Authentication:
    JWT authentication temporarily disabled for testing purposes.
    All endpoints currently operate without authentication requirements.
    
    Note: When re-enabled, endpoints will require JWT token authentication
    and appropriate permissions for each operation.

Permissions (Currently Disabled):
    - Create: CAN_MANAGE_TENANT (temp unused)
    - Read:   CAN_VIEW_TENANT (temp unused)
    - Update: CAN_EDIT_TENANT (temp unused)
    - Delete: CAN_MANAGE_TENANT (temp unused)

Business Rules:
    1. tenant_id must be unique within the tenant group
    2. Cannot delete if active domains exist (validation temporarily disabled)
    3. Inherits resource limits from parent tenant group
    4. Soft delete preserves audit trail
    5. Enhanced fields (region, budget, isolation_settings) stored in settings JSONB
    
    Note: Admin-only access restrictions temporarily disabled for testing

Example Usage:
    ```bash
    # Create tenant with enhanced schema
    curl -X POST http://localhost:8000/api/v1/organization/tenants/ \\
      -H "Content-Type: application/json" \\
      -d '{
        "tenant_id": "uspb-prod",
        "tenant_group_id": "550e8400-e29b-41d4-a716-446655440000",
        "name": "US Personal Banking",
        "display_name": "USPB Production Environment",
        "tenant_type": "BUSINESS",
        "environment": "PRODUCTION",
        "region": "US East (N. Virginia)",
        "primary_email": "uspb@company.com",
        "max_users": 100,
        "max_agents": 50,
        "budget": 10000,
        "isolation_settings": {
          "data_isolation": true,
          "log_isolation": true,
          "agent_isolation": true,
          "network_isolation": false
        }
      }'
    
    # List tenants in a group
    curl -X GET "http://localhost:8000/api/v1/tenants/by-group/<group-uuid>?page=1&page_size=50" \\
      -H "X-User-ID: <user-uuid>"
    ```

Related Entities:
    - Parent: Tenant Group (1:many relationship)
    - Children: Domains (many relationship)
    - Associated: Users, Roles, Compliance Policies

Author: PHTN AI Platform Team
Version: 1.1.0 - Enhanced schema with JWT auth temporarily disabled for testing
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID
import asyncpg
import math

from ..schemas import (
    TenantCreate,
    TenantUpdate,
    TenantResponse,
    TenantListResponse
)
from ..service import TenantManagementService
from ..exceptions import handle_tenant_management_exceptions
from api.features.auth.models import UserInfo
from api.features.auth.dependencies import get_db_pool, get_current_user, require_permission


router = APIRouter(
    prefix="/organization/tenants",
    tags=["2. Organization Admin - Tenants"]
)


@router.post("/", status_code=status.HTTP_201_CREATED)
@handle_tenant_management_exceptions
async def create_tenant(
    data: TenantCreate,
    current_user: UserInfo = Depends(require_permission("CAN_MANAGE_TENANT")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Create a new tenant within a tenant group.

    **Authentication:** Requires Bearer token in Authorization header
    **Permission:** CAN_MANAGE_TENANT

    **Request Body Example:**
    ```json
    {
      "tenant_id": "uspb-prod",
      "tenant_group_id": "00000000-0000-0000-0000-000000000001",
      "name": "US Personal Banking",
      "display_name": "USPB Production Environment",
      "tenant_type": "BUSINESS",
      "environment": "PRODUCTION",
      "primary_email": "uspb@company.com",
      "region": "US East (N. Virginia)",
      "max_users": 100,
      "max_agents": 50,
      "budget": 10000,
      "isolation_settings": {
        "data_isolation": true,
        "log_isolation": true,
        "agent_isolation": true,
        "network_isolation": false
      }
    }
    ```

    **Key Features:**
    - Uses only TenantBase schema fields for insert
    - Regional deployment and budget stored in settings JSONB
    - Security isolation settings configuration  
    - Simplified resource limits (max_users, max_agents only)
    - Returns success message instead of full tenant data
    """
    service = TenantManagementService(db_pool)
    result = await service.create_tenant(data, current_user.id)
    return result  # Returns success message: {"message": "Tenant created successfully", "status": "success"}


@router.get("/by-group/{tenant_group_id}")
@handle_tenant_management_exceptions
async def list_tenants_by_group(
    tenant_group_id: UUID,
    page: int = 1,
    page_size: int = 100,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_TENANT")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all tenants in a tenant group with custom format.

    **Authentication:** Requires Bearer token in Authorization header
    **Permission:** CAN_VIEW_TENANT
    
    Returns tenant data in dashboard format with hardcoded headers and 
    formatted data including health status, usage metrics, and regional info.
    """
    service = TenantManagementService(db_pool)
    
    # Get formatted tenant data for dashboard
    dashboard_data = await service.list_tenants_by_group_dashboard(
        tenant_group_id, current_user.id, page, page_size
    )

    # Return the exact format requested with hardcoded headers
    return {
        "headers": [
            {"key": "Tenant", "header": "Tenant"},
            {"key": "Environment", "header": "Environment"},
            {"key": "Status", "header": "Status"},
            {"key": "Health", "header": "Health"},
            {"key": "Users", "header": "Users"},
            {"key": "Agents", "header": "Agents"},
            {"key": "Spend", "header": "Spend"},
            {"key": "LastActivity", "header": "Last Activity"},
            {"key": "Actions", "header": "Action"}
        ],
        "data": dashboard_data
    }


@router.get("/cards")
@handle_tenant_management_exceptions
async def get_tenant_cards(
    tenant_group_id: UUID,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_TENANT")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Get tenant cards with statistics for a tenant group.

    **Authentication:** Requires Bearer token in Authorization header
    **Permission:** CAN_VIEW_TENANT
    
    Returns dashboard cards with tenant statistics including total tenants,
    active environments, total users, and health issues count.
    """
    service = TenantManagementService(db_pool)
    
    # Get tenant cards data
    cards_data = await service.get_tenant_cards(
        tenant_group_id, current_user.id
    )

    return {"cards": cards_data}


@router.get("/{tenant_id}", response_model=TenantResponse)
@handle_tenant_management_exceptions
async def get_tenant(
    tenant_id: UUID,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_TENANT")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Get tenant by ID.

    **Authentication:** Requires Bearer token in Authorization header
    **Permission:** CAN_VIEW_TENANT
    
    Returns complete tenant data including enhanced fields like region,
    budget, and isolation settings extracted from storage.
    """
    service = TenantManagementService(db_pool)
    tenant = await service.get_tenant(tenant_id, current_user.id)
    return TenantResponse(**tenant)


@router.put("/{tenant_id}", response_model=TenantResponse)
@handle_tenant_management_exceptions
async def update_tenant(
    tenant_id: UUID,
    data: TenantUpdate,
    current_user: UserInfo = Depends(require_permission("CAN_EDIT_TENANT")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Update tenant with enhanced field support.

    **Authentication:** Requires Bearer token in Authorization header
    **Permission:** CAN_EDIT_TENANT
    
    Supports updating all tenant fields including enhanced fields:
    - Regional deployment settings (region)
    - Budget allocation (budget)
    - Security isolation settings (isolation_settings)
    - Resource limits and configuration
    """
    service = TenantManagementService(db_pool)
    tenant = await service.update_tenant(tenant_id, data, current_user.id)
    return TenantResponse(**tenant)


@router.delete("/{tenant_id}", status_code=status.HTTP_204_NO_CONTENT)
@handle_tenant_management_exceptions
async def delete_tenant(
    tenant_id: UUID,
    current_user: UserInfo = Depends(require_permission("CAN_MANAGE_TENANT")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Delete tenant (soft delete).

    **Authentication:** Requires Bearer token in Authorization header
    **Permission:** CAN_MANAGE_TENANT
    
    Performs soft delete operation preserving audit trail.
    Tenant is marked as deleted but data is retained for compliance.
    """
    service = TenantManagementService(db_pool)
    await service.delete_tenant(tenant_id, current_user.id)
    return None

