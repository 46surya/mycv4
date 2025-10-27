"""
Main router that combines all tenant management routes with RBAC-based structure

This module aggregates all tenant management API routers organized by role hierarchy:

RBAC Route Structure (REST API Standard):
------------------------------------------

**Platform Administration** (/platform/...)
    - /platform/tenant-groups/          → Tenant Group Management
    Required Role: PHTN-PLATFORM-ADMIN

**Organization Administration** (/organization/...)
    - /organization/tenants/            → Tenant Management
    Required Role: TENANT-GROUP-ADMIN

**Tenant Administration** (/tenant/...)
    - /tenant/domains/                  → Domain Management
    Required Role: TENANT-ADMIN

**Domain Administration** (/domain/...)
    - /domain/teams/                    → Team Management
    Required Role: DOMAIN-ADMIN

**Team Administration** (/team/...)
    - /team/users/                      → User Management
    Required Role: TEAM-ADMIN

**Workspace** (/workspace/...)
    - /workspace/projects/              → Project Management
    - /workspace/agents/                → AI Agent Management
    Required Role: DEVELOPER, USER

**System Management** (/tenant-management/...)
    - /tenant-management/onboard        → Initial Setup
    - /tenant-management/roles          → Role Management
    - /tenant-management/permissions    → Permission Management

Complete 7-Level Hierarchy:
    1. Tenant Group (Organization)      → Platform Admin
    2. Tenant (Business Division)       → Organization Admin
    3. Domain (Department)              → Tenant Admin
    4. Team (Working Unit)              → Domain Admin
    5. User (Individual)                → Team Admin
    6. Project (Initiative)             → User/Developer
    7. Agent Specification (AI Agent)   → User/Developer

Author: PHTN AI Platform Team
Version: 2.0.0 (RBAC Restructured)
"""
from fastapi import APIRouter

from .routes import router as onboarding_router
from .tenant_groups.routes import router as tenant_group_router
from .tenants.routes import router as tenant_router
from .domains.routes import router as domain_router
from .teams.routes import router as team_router
from .users.routes import router as user_router
from .projects.routes import router as project_router
from .agents.routes import router as agent_router


# Create main tenant management router with RBAC structure
# Note: No tags here - each sub-router defines its own tags for proper Swagger grouping
tenant_management_router = APIRouter(prefix="/api/v1")

# ============================================================================
# PLATFORM ADMINISTRATION - Highest Level (Platform Admins)
# ============================================================================
tenant_management_router.include_router(tenant_group_router)     # /platform/tenant-groups/

# ============================================================================
# ORGANIZATION ADMINISTRATION (Tenant Group Admins)
# ============================================================================
tenant_management_router.include_router(tenant_router)           # /organization/tenants/

# ============================================================================
# TENANT ADMINISTRATION (Tenant Admins)
# ============================================================================
tenant_management_router.include_router(domain_router)           # /tenant/domains/

# ============================================================================
# DOMAIN ADMINISTRATION (Domain Admins)
# ============================================================================
tenant_management_router.include_router(team_router)             # /domain/teams/

# ============================================================================
# TEAM ADMINISTRATION (Team Admins)
# ============================================================================
tenant_management_router.include_router(user_router)             # /team/users/

# ============================================================================
# USER WORKSPACE - Developer & End User Level
# ============================================================================
tenant_management_router.include_router(project_router)          # /workspace/projects/
tenant_management_router.include_router(agent_router)            # /workspace/agents/

# ============================================================================
# SYSTEM MANAGEMENT - Onboarding & Role Management
# ============================================================================
tenant_management_router.include_router(onboarding_router)       # /tenant-management/onboard, /roles, /permissions


__all__ = ["tenant_management_router"]

