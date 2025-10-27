"""
API Routes for Team Management

This module provides RESTful API endpoints for managing Teams, which represent
working units or project groups within a Domain.

Hierarchy Position:
    ┌─────────────────┐
    │     Domain      │  Level 3: Department
    └────────┬────────┘
             │ contains
    ┌────────▼────────┐
    │      Team       │  ◄─── YOU ARE HERE (Level 4)
    └────────┬────────┘
             │ contains
    ┌────────▼────────┐
    │      User       │
    └─────────────────┘

Endpoints:
    POST   /teams/                    - Create new team
    GET    /teams/by-domain/{did}    - List teams by domain
    GET    /teams/{id}                - Get team by ID
    PUT    /teams/{id}                - Update team
    DELETE /teams/{id}                - Soft delete team

Authentication:
    All endpoints require authentication via JWT token or X-User-ID header.
    The authenticated user must have appropriate permissions for each operation.

Permissions Required:
    - Create: CAN_MANAGE_TEAMS
    - Read:   CAN_VIEW_TEAMS
    - Update: CAN_EDIT_TEAMS
    - Delete: CAN_MANAGE_TEAMS

Business Rules:
    1. Only Domain admins or higher can create teams
    2. team_id must be unique within the domain
    3. Cannot exceed max_teams limit set by parent domain
    4. Team admin must be assigned upon creation
    5. Teams can have a maximum member limit (default: 20)
    6. Soft delete cascades to team members

Example Usage:
    ```bash
    # Create team
    curl -X POST http://localhost:8000/api/v1/teams/ \\
      -H "Content-Type: application/json" \\
      -H "X-User-ID: <admin-uuid>" \\
      -d '{
        "team_id": "platform-team",
        "name": "Platform Development Team",
        "domain_id": "<domain-uuid>",
        "tenant_id": "<tenant-uuid>",
        "tenant_group_id": "<group-uuid>",
        "team_email": "platform@citigroup.com",
        "team_type": "ENGINEERING",
        "max_members": 25
      }'
    
    # List teams in a domain
    curl -X GET "http://localhost:8000/api/v1/teams/by-domain/<domain-uuid>?page=1&page_size=50" \\
      -H "X-User-ID: <user-uuid>"
    ```

Related Entities:
    - Parent: Domain (1:many relationship)
    - Children: Users (many relationship), Projects (many relationship)
    - Associated: Roles, Agent Specifications

Special Notes:
    - Team Admin can create users within the team
    - Teams are the primary organizational unit for project work
    - Resource allocation and quotas are typically set at team level

Author: PHTN AI Platform Team
Version: 1.0.0
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID
import asyncpg
import math

from ..schemas import (
    TeamCreate,
    TeamUpdate,
    TeamResponse,
    TeamListResponse
)
from ..service import TenantManagementService
from ..exceptions import handle_tenant_management_exceptions
from api.features.auth.models import UserInfo
from api.features.auth.dependencies import get_current_user, get_db_pool, require_permission


router = APIRouter(
    prefix="/domain/teams",
    tags=["4. Domain Admin - Teams"]
)


@router.post("/", response_model=TeamResponse, status_code=status.HTTP_201_CREATED)
@handle_tenant_management_exceptions
async def create_team(
    data: TeamCreate,
    current_user: UserInfo = Depends(require_permission("CAN_MANAGE_TEAMS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Create a new team within a domain
    Requires: CAN_MANAGE_TEAMS permission
    """
    service = TenantManagementService(db_pool)
    team = await service.create_team(data, current_user.id)
    return TeamResponse(**team)


@router.get("/by-domain/{domain_id}", response_model=TeamListResponse)
@handle_tenant_management_exceptions
async def list_teams_by_domain(
    domain_id: UUID,
    page: int = 1,
    page_size: int = 100,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_TEAMS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all teams in a domain with pagination
    Requires: CAN_VIEW_TEAMS permission
    """
    service = TenantManagementService(db_pool)
    teams, total = await service.list_teams_by_domain(
        domain_id, current_user.id, page, page_size
    )

    return TeamListResponse(
        items=[TeamResponse(**t) for t in teams],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 0
    )


@router.get("/by-tenant-group/{tenant_group_id}", response_model=TeamListResponse)
@handle_tenant_management_exceptions
async def list_teams_by_tenant_group(
    tenant_group_id: UUID,
    page: int = 1,
    page_size: int = 100,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_TEAMS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all teams in a tenant group with pagination
    Requires: CAN_VIEW_TEAMS permission
    """
    service = TenantManagementService(db_pool)
    teams, total = await service.list_teams_by_tenant_group(
        tenant_group_id, current_user.id, page, page_size
    )

    return TeamListResponse(
        items=[TeamResponse(**t) for t in teams],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 0
    )


@router.get("/{team_id}", response_model=TeamResponse)
@handle_tenant_management_exceptions
async def get_team(
    team_id: UUID,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_TEAMS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Get team by ID
    Requires: CAN_VIEW_TEAMS permission
    """
    service = TenantManagementService(db_pool)
    team = await service.get_team(team_id, current_user.id)
    return TeamResponse(**team)


@router.put("/{team_id}", response_model=TeamResponse)
@handle_tenant_management_exceptions
async def update_team(
    team_id: UUID,
    data: TeamUpdate,
    current_user: UserInfo = Depends(require_permission("CAN_EDIT_TEAMS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Update team
    Requires: CAN_EDIT_TEAMS permission
    """
    service = TenantManagementService(db_pool)
    team = await service.update_team(team_id, data, current_user.id)
    return TeamResponse(**team)


@router.delete("/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
@handle_tenant_management_exceptions
async def delete_team(
    team_id: UUID,
    current_user: UserInfo = Depends(require_permission("CAN_MANAGE_TEAMS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Delete team (soft delete)
    Requires: CAN_MANAGE_TEAMS permission
    """
    service = TenantManagementService(db_pool)
    await service.delete_team(team_id, current_user.id)
    return None

