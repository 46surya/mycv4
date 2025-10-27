"""
API Routes for AI Agent Specification Management

This module provides RESTful API endpoints for managing AI Agent Specifications
within projects. Agent Specifications define the configuration and requirements
for AI agents before they're deployed.

Hierarchy Position:
    Project → **Agent Specification** → Instance

Agent Lifecycle:
    Template → Specification (DRAFT → REVIEW → APPROVED) → Instance

Endpoints:
    POST   /agents/                        - Create new agent specification
    GET    /agents/by-project/{project_id} - List agent specs by project
    GET    /agents/{id}                    - Get agent spec by ID
    PUT    /agents/{id}                    - Update agent spec
    DELETE /agents/{id}                    - Soft delete agent spec

Permissions Required:
    - Create: CAN_MANAGE_AGENT
    - Read:   CAN_VIEW_AGENT
    - Update: CAN_EDIT_AGENT
    - Delete: CAN_MANAGE_AGENT

Author: PHTN AI Platform Team
Version: 1.0.0
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID
import asyncpg
import math

from ..schemas import (
    AgentSpecificationCreate,
    AgentSpecificationUpdate,
    AgentSpecificationResponse,
    AgentSpecificationListResponse
)
from ..service import TenantManagementService
from ..exceptions import handle_tenant_management_exceptions
from api.features.auth.models import UserInfo
from api.features.auth.dependencies import get_current_user, get_db_pool, require_permission


router = APIRouter(
    prefix="/workspace/agents",
    tags=["7. Workspace - AI Agents"]
)


@router.post("/", response_model=AgentSpecificationResponse, status_code=status.HTTP_201_CREATED)
@handle_tenant_management_exceptions
async def create_agent_specification(
    data: AgentSpecificationCreate,
    current_user: UserInfo = Depends(require_permission("CAN_MANAGE_AGENTS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Create a new AI agent specification within a project.

    Agent Specifications define the configuration, parameters, and requirements
    for an AI agent before it's deployed. They are based on templates and can
    be customized for specific needs.

    Business Flow:
        1. Authenticate user
        2. Verify CAN_MANAGE_AGENTS permission
        3. Validate project exists
        4. Validate template, catalog, and agent type exist
        5. Create agent specification with DRAFT status
        6. Return created specification

    Required Permission:
        - CAN_MANAGE_AGENTS

    Approval Workflow:
        DRAFT → REVIEW → APPROVED → DEPLOYED

    Example:
        ```python
        POST /api/v1/agents/
        {
          "specification_id": "customer-support-bot-v1",
          "name": "Customer Support Chatbot",
          "description": "24/7 AI-powered customer support",
          "project_id": "project-uuid",
          "template_id": "template-uuid",
          "catalog_id": "catalog-uuid",
          "agent_type_id": "agent-type-uuid",
          "agent_configuration": {
            "model": "gpt-4",
            "temperature": 0.7,
            "max_tokens": 1000
          },
          "functional_requirements": [
            "Handle customer inquiries",
            "Escalate complex issues",
            "24/7 availability"
          ]
        }
        ```
    """
    service = TenantManagementService(db_pool)
    spec = await service.create_agent_specification(data, current_user.id)
    return AgentSpecificationResponse(**spec)


@router.get("/by-project/{project_id}", response_model=AgentSpecificationListResponse)
@handle_tenant_management_exceptions
async def list_agent_specifications_by_project(
    project_id: UUID,
    page: int = 1,
    page_size: int = 100,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_AGENTS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all agent specifications for a specific project with pagination.

    Returns paginated list of agent specifications belonging to the specified project.

    Required Permission:
        - CAN_VIEW_AGENTS

    Args:
        project_id (UUID): Project ID to list agent specs for
        page (int): Page number (default: 1)
        page_size (int): Items per page (default: 100)

    Returns:
        AgentSpecificationListResponse: Paginated list of agent specifications
    """
    service = TenantManagementService(db_pool)
    specs, total = await service.list_agent_specifications_by_project(project_id, current_user.id, page, page_size)

    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return AgentSpecificationListResponse(
        specifications=[AgentSpecificationResponse(**s) for s in specs],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/{spec_id}", response_model=AgentSpecificationResponse)
@handle_tenant_management_exceptions
async def get_agent_specification(
    spec_id: UUID,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_AGENTS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Get a specific agent specification by ID.

    Required Permission:
        - CAN_VIEW_AGENTS

    Args:
        spec_id (UUID): Agent specification ID

    Returns:
        AgentSpecificationResponse: Agent specification details

    Raises:
        HTTPException(404): Agent specification not found
        HTTPException(403): Permission denied
    """
    service = TenantManagementService(db_pool)
    spec = await service.get_agent_specification(spec_id, current_user.id)
    return AgentSpecificationResponse(**spec)


@router.put("/{spec_id}", response_model=AgentSpecificationResponse)
@handle_tenant_management_exceptions
async def update_agent_specification(
    spec_id: UUID,
    data: AgentSpecificationUpdate,
    current_user: UserInfo = Depends(require_permission("CAN_EDIT_AGENTS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Update an agent specification.

    Allows partial updates - only provided fields will be updated.

    Required Permission:
        - CAN_EDIT_AGENTS

    Common Update Scenarios:
        - Update configuration parameters
        - Change approval status (DRAFT → REVIEW → APPROVED)
        - Update implementation status (PLANNED → IN_PROGRESS → DEPLOYED)
        - Add/modify requirements
        - Update resource specifications

    Args:
        spec_id (UUID): Agent specification ID
        data (AgentSpecificationUpdate): Fields to update

    Returns:
        AgentSpecificationResponse: Updated agent specification

    Raises:
        HTTPException(404): Agent specification not found
        HTTPException(403): Permission denied
    """
    service = TenantManagementService(db_pool)
    spec = await service.update_agent_specification(spec_id, data, current_user.id)
    return AgentSpecificationResponse(**spec)


@router.delete("/{spec_id}", status_code=status.HTTP_204_NO_CONTENT)
@handle_tenant_management_exceptions
async def delete_agent_specification(
    spec_id: UUID,
    current_user: UserInfo = Depends(require_permission("CAN_MANAGE_AGENTS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Soft delete an agent specification.

    Agent specifications are soft-deleted, not permanently removed from the database.
    This preserves audit trail and allows potential recovery.

    Required Permission:
        - CAN_MANAGE_AGENTS

    Args:
        spec_id (UUID): Agent specification ID to delete

    Raises:
        HTTPException(404): Agent specification not found
        HTTPException(403): Permission denied

    Returns:
        204 No Content on success
    """
    service = TenantManagementService(db_pool)
    await service.delete_agent_specification(spec_id, current_user.id)
    return None

