"""
API Routes for User Management

This module provides RESTful API endpoints for managing Users, who are individual
members within teams. Users are the foundation of the RBAC system and can be
assigned various roles and permissions.

Hierarchy Position:
    ┌─────────────────┐
    │      Team       │  Level 4: Working unit
    └────────┬────────┘
             │ contains
    ┌────────▼────────┐
    │      User       │  ◄─── YOU ARE HERE (Level 5)
    └────────┬────────┘
             │ creates
    ┌────────▼────────┐
    │     Project     │  Level 6: Initiative
    └─────────────────┘

Endpoints:
    POST   /users/                     - Create new user
    GET    /users/by-team/{team_id}   - List users by team
    GET    /users/by-domain/{did}     - List users by domain
    GET    /users/by-tenant/{tid}     - List users by tenant
    GET    /users/by-tenant-group/{tgid} - List users by tenant group
    GET    /users/{id}                 - Get user by ID
    PUT    /users/{id}                 - Update user
    DELETE /users/{id}                 - Soft delete user

Authentication:
    All endpoints require authentication via JWT token or X-User-ID header.
    The authenticated user must have appropriate permissions for each operation.

Permissions Required:
    - Create: CAN_MANAGE_USER (Team Admin or higher)
    - Read:   CAN_VIEW_USER
    - Update: CAN_EDIT_USER (or self)
    - Delete: CAN_MANAGE_USER

Business Rules:
    1. Team Admin can create users within their team
    2. Username and email must be globally unique
    3. Password must meet security requirements (8+ chars)
    4. User must be assigned to exactly one primary team
    5. Cannot exceed team's max_members limit
    6. Users can update their own profile
    7. Cannot delete own account
    8. Soft delete preserves audit trail

User Capabilities:
    Once created, a User can:
    - Create Projects within their team
    - Create AI Agent Specifications within their projects
    - Be assigned roles with various permissions
    - Collaborate with other team members
    - Access resources based on assigned permissions

Example Usage:
    ```bash
    # Team Admin creates user
    curl -X POST http://localhost:8000/api/v1/users/ \\
      -H "Content-Type: application/json" \\
      -H "X-User-ID: <team-admin-uuid>" \\
      -d '{
        "user_id": "john.developer",
        "username": "john.developer",
        "email": "john@citigroup.com",
        "first_name": "John",
        "last_name": "Developer",
        "primary_team_id": "<team-uuid>",
        "tenant_group_id": "<group-uuid>",
        "tenant_id": "<tenant-uuid>",
        "domain_id": "<domain-uuid>",
        "password": "SecurePassword123!",
        "job_title": "Software Engineer"
      }'
    
    # List users in a team
    curl -X GET "http://localhost:8000/api/v1/users/by-team/<team-uuid>?page=1&page_size=50" \\
      -H "X-User-ID: <user-uuid>"
    
    # List users in a tenant
    curl -X GET "http://localhost:8000/api/v1/users/by-tenant/<tenant-uuid>?page=1&page_size=50" \\
      -H "X-User-ID: <user-uuid>"
    
    # List users in a tenant group
    curl -X GET "http://localhost:8000/api/v1/users/by-tenant-group/<tenant-group-uuid>?page=1&page_size=50" \\
      -H "X-User-ID: <user-uuid>"
    ```

Related Entities:
    - Parent: Team (1:many relationship)
    - Children: Projects (many relationship), User Sessions
    - Associated: Roles, Permissions, Agent Specifications

Security Features:
    - Password hashing with bcrypt (cost factor 12)
    - Email verification workflow
    - MFA support (TOTP, backup codes)
    - Session management
    - Account lockout after failed attempts
    - External auth provider support (SAML, OAuth)

Author: PHTN AI Platform Team
Version: 1.0.0
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID
import asyncpg
import math

from ..schemas import (
    UserCreate,
    UserCreation,
    UserUpdate,
    UserResponse,
    UserListResponse,
    UserWithDetailsResponse,
    UserWithDetailsListResponse,
    UserStatisticsCard,
    TableHeader,
    TableData
)
from ..service import TenantManagementService
from ..exceptions import handle_tenant_management_exceptions
from api.features.auth.models import UserInfo
from api.features.auth.dependencies import get_current_user, get_db_pool, require_permission

# Table headers configuration
USER_TABLE_HEADERS = [
    {
        "key": "display_name",
        "label": "Full Name"
    },
    {
        "key": "email",
        "label": "Email"
    },
    {
        "key": "role_name",
        "label": "Role"
    },
    {
        "key": "team_name",
        "label": "Team"
    },
    {
        "key": "domain_name",
        "label": "Domain"
    },
    {
        "key": "tenant_name",
        "label": "Org"
    },
    {
        "key": "status",
        "label": "Status"
    }
]
router = APIRouter(
    prefix="/team/users",
    tags=["5. Team Admin - Users"]
)


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@handle_tenant_management_exceptions
async def create_user(
    data: UserCreation,
    # current_user: UserInfo = Depends(require_permission("CAN_MANAGE_TEAMS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Create a new user with simplified request format
    
    This endpoint accepts a simplified request format:
    {
        "fullName": "John Smith",
        "email": "john.smith@company.com",
        "roleId": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
        "teamId": "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
        "tenantGroupId": "00000000-0000-0000-0000-000000000001",
        "tenantId": "bccfaee0-0aa7-4af7-876c-76a79325e89f",
        "domainId": "245b5109-f34f-4692-92d5-2d43b08dde09"
    }
    
    Features:
    - Email uniqueness validation (returns error if email exists)
    - Automatic mock data generation for remaining fields
    - Automatic role assignment
    - Full name parsing into first/last names
    - Secure password generation
    
    Requires: CAN_MANAGE_TEAMS permission (Team admin or higher)
    """
    service = TenantManagementService(db_pool)
    # Pass None for current_user_id since authentication is commented out
    user = await service.create_user_creations(data, None)
    return UserResponse(**user)


@router.get("/by-team/{team_id}", response_model=UserListResponse)
@handle_tenant_management_exceptions
async def list_users_by_team(
    team_id: UUID,
    page: int = 1,
    page_size: int = 100,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_TEAMS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all users in a team with pagination
    Requires: CAN_VIEW_TEAMS permission
    """
    service = TenantManagementService(db_pool)
    users, total = await service.list_users_by_team(
        team_id, current_user.id, page, page_size
    )

    return UserListResponse(
        items=[UserResponse(**u) for u in users],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 0
    )


@router.get("/by-domain/{domain_id}", response_model=UserListResponse)
@handle_tenant_management_exceptions
async def list_users_by_domain(
    domain_id: UUID,
    page: int = 1,
    page_size: int = 100,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_DOMAINS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all users in a domain with pagination
    Requires: CAN_VIEW_DOMAINS permission
    """
    service = TenantManagementService(db_pool)
    users, total = await service.list_users_by_domain(
        domain_id, current_user.id, page, page_size
    )

    return UserListResponse(
        items=[UserResponse(**u) for u in users],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 0
    )


@router.get("/by-tenant/{tenant_id}", response_model=UserWithDetailsListResponse)
@handle_tenant_management_exceptions
async def list_users_by_tenant(
    tenant_id: UUID,
    page: int = 1,
    page_size: int = 100,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_TENANTS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all users in a tenant with pagination
    Includes team name, domain name, and role names for each user
    Requires: CAN_VIEW_TENANTS permission
    """
    service = TenantManagementService(db_pool)
    users, total = await service.list_users_by_tenant(
        tenant_id, current_user.id, page, page_size
    )

    return UserWithDetailsListResponse(
        items=TableData(
            headers=[TableHeader(**header) for header in USER_TABLE_HEADERS],
            data=[UserWithDetailsResponse(**u) for u in users]
        ),
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 0,
        statistics=[]  # No statistics for tenant-level listing
    )


@router.get("/by-tenant-group/{tenant_group_id}", response_model=UserWithDetailsListResponse)
@handle_tenant_management_exceptions
async def list_users_by_tenant_group(
    tenant_group_id: UUID,
    page: int = 1,
    page_size: int = 100,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_TENANT_GROUP")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all users in a tenant group with pagination
    Includes team name, domain name, and role names for each user
    Requires: CAN_VIEW_TENANT_GROUP permission
    """
    service = TenantManagementService(db_pool)
    users, total, statistics = await service.list_users_by_tenant_group(
        tenant_group_id, current_user.id, page, page_size
    )

    return UserWithDetailsListResponse(
        items=TableData(
            headers=[TableHeader(**header) for header in USER_TABLE_HEADERS],
            data=[UserWithDetailsResponse(**u) for u in users]
        ),
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 0,
        statistics=[UserStatisticsCard(**stat) for stat in statistics]
    )


@router.get("/{user_id}", response_model=UserResponse)
@handle_tenant_management_exceptions
async def get_user(
    user_id: UUID,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_TEAMS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Get user by ID
    Requires: CAN_VIEW_TEAMS permission (users can view themselves or team members)
    """
    service = TenantManagementService(db_pool)
    user = await service.get_user(user_id, current_user.id)
    return UserResponse(**user)


@router.put("/{user_id}", response_model=UserResponse)
@handle_tenant_management_exceptions
async def update_user(
    user_id: UUID,
    data: UserUpdate,
    current_user: UserInfo = Depends(require_permission("CAN_EDIT_TEAMS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Update user
    Requires: CAN_EDIT_TEAMS permission (users can update themselves or team members)
    """
    service = TenantManagementService(db_pool)
    user = await service.update_user(user_id, data, current_user.id)
    return UserResponse(**user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
@handle_tenant_management_exceptions
async def delete_user(
    user_id: UUID,
    current_user: UserInfo = Depends(require_permission("CAN_MANAGE_TEAMS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Delete user (soft delete)
    Requires: CAN_MANAGE_TEAMS permission
    """
    service = TenantManagementService(db_pool)
    await service.delete_user(user_id, current_user.id)
    return None

