"""
API Routes for Project Management

This module provides RESTful API endpoints for managing Projects within teams.
Projects are where actual work happens and AI agents are deployed.

Hierarchy Position:
    Team → **Project** → Agent Specification

Endpoints:
    POST   /projects/                 - Create new project
    GET    /projects/by-team/{team_id} - List projects by team
    GET    /projects/{id}             - Get project by ID
    PUT    /projects/{id}             - Update project
    DELETE /projects/{id}             - Soft delete project

Permissions Required:
    - Create: CAN_MANAGE_PROJECT
    - Read:   CAN_VIEW_PROJECT
    - Update: CAN_EDIT_PROJECT
    - Delete: CAN_MANAGE_PROJECT

Author: PHTN AI Platform Team
Version: 1.0.0
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID
import asyncpg
import math

from ..schemas import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectListResponse
)
from ..service import TenantManagementService
from ..exceptions import handle_tenant_management_exceptions
from api.features.auth.models import UserInfo
from api.features.auth.dependencies import get_current_user, get_db_pool, require_permission


router = APIRouter(
    prefix="/workspace/projects",
    tags=["6. Workspace - Projects"]
)


@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
@handle_tenant_management_exceptions
async def create_project(
    data: ProjectCreate,
    current_user: UserInfo = Depends(require_permission("CAN_MANAGE_DASHBOARD")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Create a new project within a team.

    Projects represent specific initiatives, development efforts, or work packages
    where actual work happens and AI agents are deployed.

    Business Flow:
        1. Authenticate user
        2. Verify CAN_MANAGE_DASHBOARD permission
        3. Validate team exists
        4. Check resource limits
        5. Create project
        6. Return created project

    Required Permission:
        - CAN_MANAGE_DASHBOARD

    Example:
        ```python
        POST /api/v1/projects/
        {
          "project_id": "customer-portal-v2",
          "name": "Customer Portal Redesign",
          "description": "Complete redesign of customer portal",
          "primary_team_id": "team-uuid",
          "project_type": "DEVELOPMENT",
          "category": "Web Application",
          "priority": "HIGH",
          "budget_allocated": 250000.00,
          "methodology": "AGILE"
        }
        ```
    """
    service = TenantManagementService(db_pool)
    project = await service.create_project(data, current_user.id)
    return ProjectResponse(**project)


@router.get("/by-team/{team_id}", response_model=ProjectListResponse)
@handle_tenant_management_exceptions
async def list_projects_by_team(
    team_id: UUID,
    page: int = 1,
    page_size: int = 100,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_DASHBOARD")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all projects for a specific team with pagination.

    Returns paginated list of projects belonging to the specified team.

    Required Permission:
        - CAN_VIEW_DASHBOARD

    Args:
        team_id (UUID): Team ID to list projects for
        page (int): Page number (default: 1)
        page_size (int): Items per page (default: 100)

    Returns:
        ProjectListResponse: Paginated list of projects
    """
    service = TenantManagementService(db_pool)
    projects, total = await service.list_projects_by_team(team_id, current_user.id, page, page_size)

    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return ProjectListResponse(
        projects=[ProjectResponse(**p) for p in projects],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/{project_id}", response_model=ProjectResponse)
@handle_tenant_management_exceptions
async def get_project(
    project_id: UUID,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_DASHBOARD")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Get a specific project by ID.

    Required Permission:
        - CAN_VIEW_DASHBOARD

    Args:
        project_id (UUID): Project ID

    Returns:
        ProjectResponse: Project details

    Raises:
        HTTPException(404): Project not found
        HTTPException(403): Permission denied
    """
    service = TenantManagementService(db_pool)
    project = await service.get_project(project_id, current_user.id)
    return ProjectResponse(**project)


@router.put("/{project_id}", response_model=ProjectResponse)
@handle_tenant_management_exceptions
async def update_project(
    project_id: UUID,
    data: ProjectUpdate,
    current_user: UserInfo = Depends(require_permission("CAN_EDIT_DASHBOARD")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Update a project.

    Allows partial updates - only provided fields will be updated.

    Required Permission:
        - CAN_EDIT_DASHBOARD

    Args:
        project_id (UUID): Project ID
        data (ProjectUpdate): Fields to update

    Returns:
        ProjectResponse: Updated project

    Raises:
        HTTPException(404): Project not found
        HTTPException(403): Permission denied
    """
    service = TenantManagementService(db_pool)
    project = await service.update_project(project_id, data, current_user.id)
    return ProjectResponse(**project)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
@handle_tenant_management_exceptions
async def delete_project(
    project_id: UUID,
    current_user: UserInfo = Depends(require_permission("CAN_MANAGE_DASHBOARD")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Soft delete a project.

    Projects are soft-deleted, not permanently removed from the database.
    This preserves audit trail and allows potential recovery.

    Required Permission:
        - CAN_MANAGE_DASHBOARD

    Args:
        project_id (UUID): Project ID to delete

    Raises:
        HTTPException(404): Project not found
        HTTPException(403): Permission denied

    Returns:
        204 No Content on success
    """
    service = TenantManagementService(db_pool)
    await service.delete_project(project_id, current_user.id)
    return None

