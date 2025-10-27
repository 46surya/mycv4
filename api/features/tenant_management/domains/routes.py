"""
API Routes for Domain Management

This module provides RESTful API endpoints for managing Domains, which represent
functional departments or business areas within a Tenant.

Hierarchy Position:
    ┌─────────────────┐
    │     Tenant      │  Level 2: Business division
    └────────┬────────┘
             │ contains
    ┌────────▼────────┐
    │     Domain      │  ◄─── YOU ARE HERE (Level 3)
    └────────┬────────┘
             │ contains
    ┌────────▼────────┐
    │      Team       │
    └─────────────────┘

Endpoints:
    POST   /domains/                   - Create new domain
    GET    /domains/by-tenant/{tid}   - List domains by tenant
    GET    /domains/{id}               - Get domain by ID
    PUT    /domains/{id}               - Update domain
    DELETE /domains/{id}               - Soft delete domain

Authentication:
    All endpoints require authentication via JWT token or X-User-ID header.
    The authenticated user must have appropriate permissions for each operation.

Permissions Required:
    - Create: CAN_MANAGE_DOMAINS
    - Read:   CAN_VIEW_DOMAINS
    - Update: CAN_EDIT_DOMAINS
    - Delete: CAN_MANAGE_DOMAINS

Business Rules:
    1. Only Tenant admins or higher can create domains
    2. domain_id must be unique within the tenant
    3. Cannot delete if active teams exist
    4. Each domain has a designated domain admin
    5. Soft delete cascades to teams and users

Example Usage:
    ```bash
    # Create domain
    curl -X POST http://localhost:8000/api/v1/domains/ \\
      -H "Content-Type: application/json" \\
      -H "X-User-ID: <admin-uuid>" \\
      -d '{
        "domain_id": "pbwm",
        "name": "Private Banking & Wealth Management",
        "tenant_id": "<tenant-uuid>",
        "tenant_group_id": "<group-uuid>",
        "domain_email": "pbwm@citigroup.com",
        "domain_type": "BUSINESS_LINE"
      }'
    
    # List domains in a tenant
    curl -X GET "http://localhost:8000/api/v1/domains/by-tenant/<tenant-uuid>?page=1&page_size=50" \\
      -H "X-User-ID: <user-uuid>"
    ```

Related Entities:
    - Parent: Tenant (1:many relationship)
    - Children: Teams (many relationship)
    - Associated: Users, Compliance Policies, Projects

Author: PHTN AI Platform Team
Version: 1.0.0
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID
import asyncpg
import math

from ..schemas import (
    DomainCreate,
    DomainUpdate,
    DomainResponse,
    DomainListResponse
)
from ..service import TenantManagementService
from ..exceptions import handle_tenant_management_exceptions
from api.features.auth.models import UserInfo
from api.features.auth.dependencies import get_current_user, get_db_pool, require_permission


router = APIRouter(
    prefix="/tenant/domains",
    tags=["3. Tenant Admin - Domains"]
)


@router.post("/", response_model=DomainResponse, status_code=status.HTTP_201_CREATED)
@handle_tenant_management_exceptions
async def create_domain(
    data: DomainCreate,
    current_user: UserInfo = Depends(require_permission("CAN_MANAGE_DOMAINS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Create a new domain within a tenant
    Requires: CAN_MANAGE_DOMAINS permission
    """
    service = TenantManagementService(db_pool)
    domain = await service.create_domain(data, current_user.id)
    return DomainResponse(**domain)


@router.get("/by-tenant-group/{tenant_group_id}", response_model=DomainListResponse)
@handle_tenant_management_exceptions
async def list_domains_by_tenant_group(
    tenant_group_id: UUID,
    page: int = 1,
    page_size: int = 100,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_DOMAINS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all domains in a tenant group with pagination
    Requires: CAN_VIEW_DOMAINS permission
    """
    service = TenantManagementService(db_pool)
    domains, total = await service.list_domains_by_tenant_group(
        tenant_group_id, current_user.id, page, page_size
    )

    return DomainListResponse(
        items=[DomainResponse(**d) for d in domains],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 0
    )


@router.get("/by-tenant/{tenant_id}", response_model=DomainListResponse)
@handle_tenant_management_exceptions
async def list_domains_by_tenant(
    tenant_id: UUID,
    page: int = 1,
    page_size: int = 100,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_DOMAINS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    List all domains in a tenant with pagination
    Requires: CAN_VIEW_DOMAINS permission
    """
    service = TenantManagementService(db_pool)
    domains, total = await service.list_domains_by_tenant(
        tenant_id, current_user.id, page, page_size
    )

    return DomainListResponse(
        items=[DomainResponse(**d) for d in domains],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total > 0 else 0
    )


@router.get("/{domain_id}", response_model=DomainResponse)
@handle_tenant_management_exceptions
async def get_domain(
    domain_id: UUID,
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_DOMAINS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Get domain by ID
    Requires: CAN_VIEW_DOMAINS permission
    """
    service = TenantManagementService(db_pool)
    domain = await service.get_domain(domain_id, current_user.id)
    return DomainResponse(**domain)


@router.put("/{domain_id}", response_model=DomainResponse)
@handle_tenant_management_exceptions
async def update_domain(
    domain_id: UUID,
    data: DomainUpdate,
    current_user: UserInfo = Depends(require_permission("CAN_EDIT_DOMAINS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Update domain
    Requires: CAN_EDIT_DOMAINS permission
    """
    service = TenantManagementService(db_pool)
    domain = await service.update_domain(domain_id, data, current_user.id)
    return DomainResponse(**domain)


@router.delete("/{domain_id}", status_code=status.HTTP_204_NO_CONTENT)
@handle_tenant_management_exceptions
async def delete_domain(
    domain_id: UUID,
    current_user: UserInfo = Depends(require_permission("CAN_MANAGE_DOMAINS")),
    db_pool: asyncpg.Pool = Depends(get_db_pool)
):
    """
    Delete domain (soft delete)
    Requires: CAN_MANAGE_DOMAINS permission
    """
    service = TenantManagementService(db_pool)
    await service.delete_domain(domain_id, current_user.id)
    return None

