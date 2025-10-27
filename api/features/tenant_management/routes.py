"""
Main Routes for Tenant Management - Onboarding and Role/Permission Management

This module provides core tenant management API endpoints for:
1. Complete hierarchical onboarding (Tenant Group → Tenant → Domain → Team → User)
2. Role and permission management
3. User-role assignments

These endpoints handle system-wide operations that aren't specific to a single
hierarchy level.

Key Endpoints:
    1. **Onboarding**:
       - POST /tenant-management/onboard - Complete hierarchy setup
    
    2. **Role Management**:
       - GET  /tenant-management/roles          - List all roles
       - GET  /tenant-management/roles/{id}     - Get role details
       - POST /tenant-management/roles/copy     - Copy existing role
       - POST /tenant-management/users/roles/assign - Assign role to user
    
    3. **Permission Management**:
       - GET /tenant-management/permissions     - List all permissions
       - GET /tenant-management/permissions/{id} - Get permission details

Onboarding Process:
    ┌──────────────────────────────────────────────────────────────┐
    │                    ONBOARDING WORKFLOW                        │
    └──────────────────────────────────────────────────────────────┘
    
    1. Create Tenant Group (Organization)
       ↓
    2. Create Tenant (Business Division)
       ↓
    3. Create Domain (Department)
       ↓
    4. Create Team (Working Unit)
       ↓
    5. Create Admin User
       ↓
    6. Assign Admin Role
       ↓
    7. Return Complete Hierarchy
    
    All in one atomic operation!

Role Types:
    - **PHTN-PLATFORM-ADMIN**: Super admin with all permissions
    - **TENANT-PLATFORM-ADMIN**: Tenant-level platform admin
    - **TENANT-ADMIN**: Tenant administrator
    - **DOMAIN-ADMIN**: Domain administrator
    - **TEAM-ADMIN**: Team administrator (can create users)
    - **PROJECT-ADMIN**: Project administrator
    - **DEVELOPER**: Can create projects and agents
    - **USER**: Basic user permissions

Example Usage:
    ```bash
    # Complete onboarding
    curl -X POST http://localhost:8000/api/v1/tenant-management/onboard \\
      -H "Content-Type: application/json" \\
      -d '{
        "tenant_group": {
          "tenant_group_id": "citi-group",
          "name": "Citi Group"
        },
        "tenant": {
          "tenant_id": "uspb",
          "name": "US Personal Banking"
        },
        "domain": {
          "domain_id": "pbwm",
          "name": "Private Banking"
        },
        "team": {
          "team_id": "platform-team",
          "name": "Platform Team"
        },
        "admin_user": {
          "username": "admin",
          "email": "admin@citi.com",
          "password": "SecurePassword123!"
        },
        "admin_role": "TENANT-ADMIN"
      }'
    
    # List all roles
    curl -X GET http://localhost:8000/api/v1/tenant-management/roles
    
    # Assign role to user
    curl -X POST http://localhost:8000/api/v1/tenant-management/users/roles/assign \\
      -H "Content-Type: application/json" \\
      -H "X-User-ID: <admin-uuid>" \\
      -d '{
        "user_id": "<user-uuid>",
        "role_id": "DEVELOPER",
        "team_id": "<team-uuid>"
      }'
    ```

Security Considerations:
    - Onboarding can be used without auth (first-time setup)
    - After onboarding, all operations require authentication
    - Role assignment requires appropriate permissions
    - Role copying validates source role exists

Business Rules:
    - Onboarding creates complete hierarchy atomically
    - Admin user is automatically assigned specified role
    - Role copying allows tenant-specific customization
    - Each user can have multiple roles in different contexts

Author: PHTN AI Platform Team
Version: 1.0.0
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Dict, Any
from uuid import UUID
import asyncpg
import math

from .schemas import (
    OnboardingRequest,
    OnboardingResponse,
    RoleResponse,
    PermissionResponse,
    UserRoleAssignment
)
from .service import TenantManagementService
from .exceptions import handle_tenant_management_exceptions
from api.features.auth.models import UserInfo
from api.features.auth.dependencies import get_current_user, get_db_pool, require_permission
from typing import Optional


router = APIRouter(prefix="/tenant-management", tags=["8. System Management - Onboarding & Roles"])


# =============================================================================
# ONBOARDING
# =============================================================================

@router.post("/onboard", response_model=OnboardingResponse, status_code=status.HTTP_201_CREATED)
@handle_tenant_management_exceptions
async def onboard_tenant_hierarchy(
    data: OnboardingRequest,
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Complete hierarchical tenant onboarding.
    Creates: Tenant Group → Tenant → Domain → Team → Admin User
    Assigns specified role to the admin user

    **Authentication:** Optional - Can be used for initial system setup

    This endpoint can be used for initial system setup (no authentication required)
    or by authorized administrators (with Bearer token authentication)

    Example roles:
    - PHTN-PLATFORM-ADMIN: Full platform administrator
    - TENANT-PLATFORM-ADMIN: Tenant-level platform administrator
    - TENANT-ADMIN: Tenant administrator
    - DOMAIN-ADMIN: Domain administrator
    - TEAM-ADMIN: Team administrator

    You can also copy roles with modified prefix, e.g.:
    - CITI-GROUP-PLATFORM-ADMIN (copy of TENANT-PLATFORM-ADMIN)
    """
    service = TenantManagementService(db_pool)
    # Onboarding doesn't require user ID - creates the initial hierarchy
    result = await service.onboard_hierarchy(data, None)
    return OnboardingResponse(**result)


# =============================================================================
# ROLE MANAGEMENT
# =============================================================================

@router.get("/roles", response_model=List[RoleResponse])
@handle_tenant_management_exceptions
async def list_roles(
    page: int = 1,
    page_size: int = 100,
    current_user: UserInfo = Depends(get_current_user),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all available roles in the system
    
    **Authentication:** Requires Bearer token in Authorization header
    **Permission:** Requires authenticated user (any role)
    """
    service = TenantManagementService(db_pool)
    roles, total = await service.list_roles(page, page_size)
    return [RoleResponse(**role) for role in roles]


@router.get("/permissions", response_model=List[PermissionResponse])
@handle_tenant_management_exceptions
async def list_permissions(
    page: int = 1,
    page_size: int = 100,
    current_user: UserInfo = Depends(get_current_user),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all available permissions in the system
    
    **Authentication:** Requires Bearer token in Authorization header
    **Permission:** Requires authenticated user (any role)
    """
    service = TenantManagementService(db_pool)
    permissions, total = await service.list_permissions(page, page_size)
    return [PermissionResponse(**perm) for perm in permissions]


@router.get("/users/{user_id}/roles", response_model=List[Dict[str, Any]])
@handle_tenant_management_exceptions
async def get_user_roles(
    user_id: UUID,
    current_user: UserInfo = Depends(get_current_user),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Get all roles assigned to a user.

    **Authentication:** Requires Bearer token in Authorization header
    **Permission:** Users can view their own roles, or requires CAN_VIEW_TEAMS permission
    """
    # Users can view their own roles, otherwise need permission
    if user_id != current_user.id:
        # Check if user has permission to view other users' roles
        user_permissions = []
        for role in current_user.roles:
            user_permissions.extend(role.get('permissions', []))
        
        if 'CAN_VIEW_TEAMS' not in user_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions. Required: CAN_VIEW_TEAMS or viewing own roles"
            )

    service = TenantManagementService(db_pool)
    roles = await service.get_user_roles(user_id)
    return roles


@router.get("/users/{user_id}/permissions", response_model=List[PermissionResponse])
@handle_tenant_management_exceptions
async def get_user_permissions(
    user_id: UUID,
    current_user: UserInfo = Depends(get_current_user),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Get all permissions for a user (via their assigned roles).

    **Authentication:** Requires Bearer token in Authorization header
    **Permission:** Users can view their own permissions, or requires CAN_VIEW_TEAMS permission
    """
    # Users can view their own permissions, otherwise need permission
    if user_id != current_user.id:
        # Check if user has permission to view other users' permissions
        user_permissions = []
        for role in current_user.roles:
            user_permissions.extend(role.get('permissions', []))
        
        if 'CAN_VIEW_TEAMS' not in user_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions. Required: CAN_VIEW_TEAMS or viewing own permissions"
            )

    service = TenantManagementService(db_pool)
    permissions = await service.get_user_permissions(user_id)
    return [PermissionResponse(**perm) for perm in permissions]


@router.post("/users/roles/assign", response_model=Dict[str, Any])
@handle_tenant_management_exceptions
async def assign_role_to_user(
    assignment: UserRoleAssignment,
    current_user: UserInfo = Depends(require_permission("CAN_MANAGE_TEAMS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Assign a role to a user
    
    **Authentication:** Requires Bearer token in Authorization header
    **Permission:** Requires CAN_MANAGE_TEAMS permission or higher in the relevant context
    
    Only users with appropriate permissions can assign roles to other users.
    The permission level required depends on the context:
    - Team level: CAN_MANAGE_TEAMS
    - Domain level: CAN_MANAGE_DOMAINS
    - Tenant level: CAN_MANAGE_TENANT
    - Platform level: CAN_MANAGE_TENANT_GROUP
    """
    service = TenantManagementService(db_pool)
    result = await service.assign_role(
        user_id=assignment.user_id,
        role_id=assignment.role_id,
        tenant_group_id=assignment.tenant_group_id,
        tenant_id=assignment.tenant_id,
        domain_id=assignment.domain_id,
        team_id=assignment.team_id,
        assignment_reason=assignment.assignment_reason,
        current_user_id=current_user.id
    )
    return result


# =============================================================================
# HEALTH CHECK
# =============================================================================

@router.get("/health", tags=["Health"])
@handle_tenant_management_exceptions
async def health_check():
    """
    Health check endpoint for tenant management service
    """
    return {
        "status": "healthy",
        "service": "tenant-management",
        "message": "Tenant management service is operational"
    }

