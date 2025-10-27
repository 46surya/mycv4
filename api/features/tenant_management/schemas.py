"""
Pydantic Schemas for Hierarchical Tenant Management and RBAC

This module defines all Pydantic models for request validation, response serialization,
and data transfer in the tenant management system. These schemas enforce data integrity,
provide automatic validation, and generate OpenAPI documentation.

Schema Architecture:
    For each entity in the hierarchy, we define:
    1. **Base Schema**: Common fields shared across operations
    2. **Create Schema**: Fields required for creation (includes parent references)
    3. **Update Schema**: Optional fields for partial updates
    4. **Response Schema**: Complete entity with system-generated fields
    5. **List Response**: Paginated collection with metadata

Five-Level Hierarchy:
    ┌───────────────────┐
    │  Tenant Group     │  Organization (e.g., "Citi Group")
    └────────┬──────────┘
             │ has many
    ┌────────▼──────────┐
    │     Tenant        │  Business Division (e.g., "USPB")
    └────────┬──────────┘
             │ has many
    ┌────────▼──────────┐
    │     Domain        │  Department (e.g., "PBWM")
    └────────┬──────────┘
             │ has many
    ┌────────▼──────────┐
    │      Team         │  Working Unit (e.g., "Platform Team")
    └────────┬──────────┘
             │ has many
    ┌────────▼──────────┐
    │      User         │  Individual (e.g., "john@citi.com")
    └───────────────────┘

Key Features:
    - **Field Validation**: Type checking, string length, numeric ranges
    - **Email Validation**: Automatic email format validation
    - **Optional Fields**: Clear distinction between required and optional
    - **Default Values**: Sensible defaults for optional fields
    - **Nested Models**: Support for complex hierarchical data
    - **JSON Serialization**: Automatic conversion to/from JSON
    - **OpenAPI**: Auto-generated API documentation

Design Patterns:
    - **DTO Pattern**: Data Transfer Objects for API communication
    - **Inheritance**: Base models reduce code duplication
    - **Composition**: Nested models for hierarchical data
    - **Immutability**: Response models are read-only

Usage Examples:
    ```python
    # Request validation
    @router.post("/tenants/")
    async def create_tenant(data: TenantCreate):
        # data is automatically validated
        # Invalid data returns 422 Unprocessable Entity
        pass
    
    # Response serialization
    @router.get("/tenants/{id}", response_model=TenantResponse)
    async def get_tenant(id: UUID):
        tenant_dict = await repo.get_tenant(id)
        # Automatically serialized to JSON
        return TenantResponse(**tenant_dict)
    
    # Update with partial data
    @router.put("/tenants/{id}")
    async def update_tenant(id: UUID, data: TenantUpdate):
        # Only provided fields are updated
        # None values are ignored
        pass
    ```

Validation Rules:
    - **UUIDs**: All IDs are validated as proper UUID format
    - **Emails**: Must be valid email addresses
    - **String Lengths**: Min/max length constraints
    - **Numeric Ranges**: Positive integers for limits/counts
    - **Enums**: Status values from predefined sets
    - **Required Fields**: Enforced at creation time
    - **Optional Fields**: Can be omitted or null

Author: PHTN AI Platform Team
Version: 1.0.0
"""
from datetime import datetime, date
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from uuid import UUID


# ============================================================================
# TENANT GROUP SCHEMAS
# ============================================================================

class TenantGroupBase(BaseModel):
    """
    Base schema for Tenant Group (top-level organization entity).
    
    A Tenant Group represents the highest level in the organizational hierarchy,
    typically corresponding to an entire corporation, enterprise, or large organization.
    It defines resource limits and configuration for all child entities.
    
    Examples:
        - "Citi Group" - Financial services corporation
        - "Amazon Web Services" - Technology company
        - "General Motors" - Automotive manufacturer
    
    Key Characteristics:
        - Top of the hierarchy (no parent)
        - Contains multiple tenants (business divisions)
        - Defines global resource limits
        - Has subscription and billing configuration
        - Industry and size classification
    
    Business Rules:
        - tenant_group_id must be globally unique
        - Name must be unique within the system
        - Max limits apply to all child tenants
        - Cannot be deleted if active tenants exist
    
    Resource Limits:
        - max_tenants: How many business divisions allowed
        - max_users_per_tenant: User limit for each tenant
        - max_agents_per_tenant: AI agent limit for each tenant
    """
    tenant_group_id: str = Field(..., min_length=1, max_length=100)
    name: str = Field(..., min_length=1, max_length=255)
    display_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    group_type: str = Field(default="ENTERPRISE", max_length=50)
    industry: Optional[str] = Field(None, max_length=100)
    size_category: Optional[str] = Field(None, max_length=50)
    primary_email: EmailStr
    primary_phone: Optional[str] = Field(None, max_length=50)
    website: Optional[str] = Field(None, max_length=255)
    max_tenants: int = Field(default=10, ge=1)
    max_users_per_tenant: int = Field(default=100, ge=1)
    max_agents_per_tenant: int = Field(default=50, ge=1)
    features: Optional[Dict[str, Any]] = Field(default_factory=dict)
    settings: Optional[Dict[str, Any]] = Field(default_factory=dict)
    status: str = Field(default="ACTIVE", max_length=20)
    subscription_tier: str = Field(default="BASIC", max_length=50)


class TenantGroupCreate(TenantGroupBase):
    """Schema for creating a new Tenant Group"""
    pass


class TenantGroupUpdate(BaseModel):
    """Schema for updating Tenant Group"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    display_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    primary_email: Optional[EmailStr] = None
    primary_phone: Optional[str] = Field(None, max_length=50)
    website: Optional[str] = Field(None, max_length=255)
    max_tenants: Optional[int] = Field(None, ge=1)
    max_users_per_tenant: Optional[int] = Field(None, ge=1)
    max_agents_per_tenant: Optional[int] = Field(None, ge=1)
    features: Optional[Dict[str, Any]] = None
    settings: Optional[Dict[str, Any]] = None
    status: Optional[str] = Field(None, max_length=20)
    subscription_tier: Optional[str] = Field(None, max_length=50)


class TenantGroupResponse(TenantGroupBase):
    """Schema for Tenant Group response"""
    id: UUID
    created_at: datetime
    updated_at: datetime
    version: int
    
    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# TENANT SCHEMAS - Enhanced for Production Request Format
# ============================================================================
#
# Example Request Format (POST /api/v1/organization/tenants/):
# {
#   "tenant_id": "uspb-prod",
#   "tenant_group_id": "550e8400-e29b-41d4-a716-446655440000",
#   "name": "US Personal Banking",
#   "display_name": "USPB Production Environment",
#   "tenant_type": "BUSINESS",
#   "environment": "PRODUCTION",
#   "region": "US East (N. Virginia)",
#   "primary_email": "uspb@company.com",
#   "max_users": 100,
#   "max_agents": 50,
#   "budget": 10000,
#   "isolation_settings": {
#     "data_isolation": true,
#     "log_isolation": true,
#     "agent_isolation": true,
#     "network_isolation": false
#   }
# }
#
# Key Schema Features:
# - IsolationSettings: Nested model for security configuration
# - Regional deployment support with 'region' field
# - Budget allocation tracking with 'budget' field
# - Enhanced resource limits (max_users: 100, max_agents: 50)
# - Comprehensive field descriptions for API documentation
# - Backward compatibility with existing tenant fields
# ============================================================================

class IsolationSettings(BaseModel):
    """Schema for tenant isolation settings"""
    data_isolation: bool = Field(default=True, description="Enable data isolation between tenants")
    log_isolation: bool = Field(default=True, description="Enable log isolation between tenants")
    agent_isolation: bool = Field(default=True, description="Enable agent isolation between tenants")
    network_isolation: bool = Field(default=False, description="Enable network isolation between tenants")


class TenantBase(BaseModel):
    """
    Base schema for Tenant - Enhanced to match production request format
    
    This schema supports the complete tenant creation request format including:
    - Regional deployment settings
    - Budget allocation
    - Isolation security settings
    - Resource limits and constraints
    """
    tenant_id: str = Field(..., min_length=1, max_length=100, description="Unique business identifier for tenant")
    name: str = Field(..., min_length=1, max_length=255, description="Tenant display name")
    display_name: Optional[str] = Field(None, max_length=255, description="Extended display name for UI")
    description: Optional[str] = Field(None, description="Detailed tenant description")
    
    # Tenant classification and environment
    environment: str = Field(default="PRODUCTION", max_length=20, description="PRODUCTION, STAGING, DEVELOPMENT, SANDBOX")
    region: Optional[str] = Field(None, max_length=100, description="Geographic region for deployment")
    
    # Contact information
    primary_email: EmailStr = Field(..., description="Primary contact email for tenant")
    
    # Resource limits - Updated defaults to match request format
    max_users: int = Field(default=100, ge=1, description="Maximum number of users allowed")
    max_agents: int = Field(default=50, ge=1, description="Maximum number of AI agents allowed")
    
    # Financial settings
    budget: Optional[float] = Field(None, ge=0, description="Allocated budget for tenant operations")
    
    # Security and isolation settings
    isolation_settings: Optional[IsolationSettings] = Field(
        default_factory=lambda: IsolationSettings(),
        description="Tenant isolation and security settings"
    )


class TenantCreate(TenantBase):
    """Schema for creating a new Tenant"""
    tenant_group_id: UUID


class TenantUpdate(BaseModel):
    """
    Schema for updating Tenant - Enhanced with new fields
    
    All fields are optional for partial updates. Supports the same
    comprehensive tenant configuration as the creation schema.
    """
    name: Optional[str] = Field(None, min_length=1, max_length=255, description="Tenant display name")
    display_name: Optional[str] = Field(None, max_length=255, description="Extended display name for UI")
    description: Optional[str] = Field(None, description="Detailed tenant description")
    
    # Environment and regional settings
    tenant_type: Optional[str] = Field(None, max_length=50, description="BUSINESS, DEPARTMENT, PROJECT, PERSONAL")
    environment: Optional[str] = Field(None, max_length=20, description="PRODUCTION, STAGING, DEVELOPMENT, SANDBOX")
    region: Optional[str] = Field(None, max_length=100, description="Geographic region for deployment")
    
    # Contact information
    primary_email: Optional[EmailStr] = Field(None, description="Primary contact email for tenant")
    primary_phone: Optional[str] = Field(None, max_length=50, description="Primary contact phone number")
    
    # Resource limits
    max_users: Optional[int] = Field(None, ge=1, description="Maximum number of users allowed")
    max_domains: Optional[int] = Field(None, ge=1, description="Maximum number of domains allowed")
    max_teams: Optional[int] = Field(None, ge=1, description="Maximum number of teams allowed")
    max_projects: Optional[int] = Field(None, ge=1, description="Maximum number of projects allowed")
    max_agents: Optional[int] = Field(None, ge=1, description="Maximum number of AI agents allowed")
    
    # Financial settings
    budget: Optional[float] = Field(None, ge=0, description="Allocated budget for tenant operations")
    
    # Security and isolation settings
    isolation_settings: Optional[IsolationSettings] = Field(None, description="Tenant isolation and security settings")
    
    # Additional configuration
    features: Optional[Dict[str, Any]] = Field(None, description="Feature flags and enabled features")
    settings: Optional[Dict[str, Any]] = Field(None, description="Custom tenant settings")
    status: Optional[str] = Field(None, max_length=20, description="ACTIVE, INACTIVE, SUSPENDED, DELETED")
    subscription_tier: Optional[str] = Field(None, max_length=50, description="BASIC, PROFESSIONAL, ENTERPRISE, CUSTOM")


class TenantResponse(TenantBase):
    """
    Schema for Tenant response - Complete tenant data with system fields
    
    Inherits all fields from TenantBase and adds system-generated fields:
    - Primary key (id)
    - Parent relationship (tenant_group_id)  
    - Audit timestamps (created_at, updated_at)
    - Version control (version)
    
    Used for API responses after tenant creation, retrieval, and updates.
    """
    id: UUID = Field(..., description="System-generated unique identifier")
    tenant_group_id: UUID = Field(..., description="Parent tenant group reference")
    created_at: datetime = Field(..., description="Timestamp when tenant was created")
    updated_at: datetime = Field(..., description="Timestamp when tenant was last updated")
    version: int = Field(..., description="Version number for optimistic locking")
    
    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# DOMAIN SCHEMAS
# ============================================================================

class DomainBase(BaseModel):
    """Base schema for Domain"""
    domain_id: str = Field(..., min_length=1, max_length=100)
    name: str = Field(..., min_length=1, max_length=255)
    display_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    domain_type: str = Field(default="BUSINESS", max_length=50)
    category: Optional[str] = Field(None, max_length=100)
    subcategory: Optional[str] = Field(None, max_length=100)
    max_teams: int = Field(default=10, ge=1)
    max_users: int = Field(default=100, ge=1)
    max_projects: int = Field(default=50, ge=1)
    max_agents: int = Field(default=20, ge=1)
    domain_settings: Optional[Dict[str, Any]] = Field(default_factory=dict)
    status: str = Field(default="ACTIVE", max_length=20)


class DomainCreate(DomainBase):
    """Schema for creating a new Domain"""
    tenant_group_id: UUID
    tenant_id: UUID


class DomainUpdate(BaseModel):
    """Schema for updating Domain"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    display_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    domain_type: Optional[str] = Field(None, max_length=50)
    category: Optional[str] = Field(None, max_length=100)
    subcategory: Optional[str] = Field(None, max_length=100)
    max_teams: Optional[int] = Field(None, ge=1)
    max_users: Optional[int] = Field(None, ge=1)
    max_projects: Optional[int] = Field(None, ge=1)
    max_agents: Optional[int] = Field(None, ge=1)
    domain_settings: Optional[Dict[str, Any]] = None
    status: Optional[str] = Field(None, max_length=20)


class DomainResponse(DomainBase):
    """Schema for Domain response"""
    id: UUID
    tenant_group_id: UUID
    tenant_id: UUID
    domain_level: int
    domain_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    version: int
    
    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# TEAM SCHEMAS
# ============================================================================

class TeamBase(BaseModel):
    """Base schema for Team"""
    team_id: str = Field(..., min_length=1, max_length=100)
    name: str = Field(..., min_length=1, max_length=255)
    display_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    team_type: str = Field(default="FUNCTIONAL", max_length=50)
    team_size_category: str = Field(default="SMALL", max_length=20)
    specialty: Optional[str] = Field(None, max_length=100)
    primary_email: Optional[EmailStr] = None
    max_members: int = Field(default=20, ge=1)
    max_projects: int = Field(default=10, ge=1)
    max_agents: int = Field(default=5, ge=1)
    team_settings: Optional[Dict[str, Any]] = Field(default_factory=dict)
    status: str = Field(default="ACTIVE", max_length=20)


class TeamCreate(TeamBase):
    """Schema for creating a new Team"""
    tenant_group_id: UUID
    tenant_id: UUID
    domain_id: UUID


class TeamUpdate(BaseModel):
    """Schema for updating Team"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    display_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    team_type: Optional[str] = Field(None, max_length=50)
    team_size_category: Optional[str] = Field(None, max_length=20)
    specialty: Optional[str] = Field(None, max_length=100)
    primary_email: Optional[EmailStr] = None
    max_members: Optional[int] = Field(None, ge=1)
    max_projects: Optional[int] = Field(None, ge=1)
    max_agents: Optional[int] = Field(None, ge=1)
    team_settings: Optional[Dict[str, Any]] = None
    status: Optional[str] = Field(None, max_length=20)


class TeamResponse(TeamBase):
    """Schema for Team response"""
    id: UUID
    tenant_group_id: UUID
    tenant_id: UUID
    domain_id: UUID
    team_level: int
    created_at: datetime
    updated_at: datetime
    version: int
    
    model_config = ConfigDict(from_attributes=True)


# ============================================================================
# USER SCHEMAS
# ============================================================================

class UserBase(BaseModel):
    """Base schema for User"""
    user_id: str = Field(..., min_length=1, max_length=100)
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    middle_name: Optional[str] = Field(None, max_length=100)
    display_name: Optional[str] = Field(None, max_length=200)
    phone: Optional[str] = Field(None, max_length=50)
    job_title: Optional[str] = Field(None, max_length=200)
    employee_id: Optional[str] = Field(None, max_length=100)
    department: Optional[str] = Field(None, max_length=100)
    employment_type: str = Field(default="FULL_TIME", max_length=50)
    user_type: str = Field(default="EMPLOYEE", max_length=50)
    status: str = Field(default="ACTIVE", max_length=20)


class UserCreate(UserBase):
    """Schema for creating a new User"""
    tenant_group_id: UUID
    tenant_id: UUID
    domain_id: UUID
    primary_team_id: Optional[UUID] = None
    password: str = Field(..., min_length=8)


class UserCreation(BaseModel):
    """
    Simplified schema for creating a new User with minimal required fields
    
    This schema matches the frontend request format with:
    - fullName instead of separate first/last names
    - roleId for role assignment
    - teamId instead of primary_team_id
    - Auto-populated tenant context fields
    """
    fullName: str = Field(..., min_length=1, max_length=200, description="Full name of the user")
    email: EmailStr = Field(..., description="Email address - must be unique")
    roleId: UUID = Field(..., description="UUID of the role to assign to the user")
    teamId: UUID = Field(..., description="UUID of the team the user belongs to")
    tenantGroupId: UUID = Field(..., description="UUID of the tenant group (auto-populated)")
    tenantId: UUID = Field(..., description="UUID of the tenant (auto-populated)")
    domainId: UUID = Field(..., description="UUID of the domain (auto-populated)")


class UserUpdate(BaseModel):
    """Schema for updating User"""
    email: Optional[EmailStr] = None
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    middle_name: Optional[str] = Field(None, max_length=100)
    display_name: Optional[str] = Field(None, max_length=200)
    phone: Optional[str] = Field(None, max_length=50)
    job_title: Optional[str] = Field(None, max_length=200)
    employee_id: Optional[str] = Field(None, max_length=100)
    department: Optional[str] = Field(None, max_length=100)
    employment_type: Optional[str] = Field(None, max_length=50)
    user_type: Optional[str] = Field(None, max_length=50)
    status: Optional[str] = Field(None, max_length=20)
    primary_team_id: Optional[UUID] = None


class UserResponse(UserBase):
    """Schema for User response"""
    id: UUID
    tenant_group_id: UUID
    tenant_id: UUID
    domain_id: UUID
    primary_team_id: Optional[UUID] = None
    email_verified: bool
    created_at: datetime
    updated_at: datetime
    version: int
    
    model_config = ConfigDict(from_attributes=True)


class UserWithDetailsResponse(UserBase):
    """Schema for User response with additional team, domain, and role information"""
    id: UUID
    tenant_group_id: UUID
    tenant_id: UUID
    domain_id: UUID
    primary_team_id: Optional[UUID] = None
    email_verified: bool
    created_at: datetime
    updated_at: datetime
    version: int
    team_name: Optional[str] = None
    domain_name: Optional[str] = None
    tenant_name: Optional[str] = None  # Tenant name from phtnai_tenant.name
    role_name: Optional[str] = None  # Single role name from phtnai_roles.name (most recent)
    
    model_config = ConfigDict(from_attributes=True)

class TableHeader(BaseModel):
    """Schema for table column headers"""
    key: str
    label: str

class TableData(BaseModel):
    """Schema for table data structure"""
    headers: List[TableHeader]
    data: List[UserWithDetailsResponse]
class UserStatisticsCard(BaseModel):
    """Schema for user statistics card"""
    title: str
    value: int
    icon: str
class UserWithDetailsListResponse(BaseModel):
    """Schema for paginated list of users with details"""
    items: TableData
    total: int
    page: int
    page_size: int
    total_pages: int
    statistics: List[UserStatisticsCard]


# ============================================================================
# ROLE AND PERMISSION SCHEMAS
# ============================================================================

class PermissionResponse(BaseModel):
    """Schema for Permission response"""
    id: UUID
    permission_id: str
    name: str
    display_name: Optional[str] = None
    description: Optional[str] = None
    permission_type: str
    category: str
    resource_type: str
    action: str
    scope_level: str
    
    model_config = ConfigDict(from_attributes=True)


class RoleResponse(BaseModel):
    """Schema for Role response"""
    id: UUID
    role_id: str
    name: str
    display_name: Optional[str] = None
    description: Optional[str] = None
    role_type: str
    role_category: str
    scope_level: str
    is_system_role: bool
    is_assignable: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    status: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


class RoleCreate(BaseModel):
    """Schema for creating a new Role"""
    role_id: str = Field(..., min_length=1, max_length=100)
    name: str = Field(..., min_length=1, max_length=255)
    display_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    role_type: str = Field(default="CUSTOM", max_length=50)
    role_category: Optional[str] = Field(None, max_length=50)
    scope_level: str = Field(..., max_length=50)
    is_assignable: bool = Field(default=True)


class RoleUpdate(BaseModel):
    """Schema for updating Role"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    display_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    role_category: Optional[str] = Field(None, max_length=50)
    is_assignable: Optional[bool] = None


class RoleListResponse(BaseModel):
    """Paginated Role list"""
    items: List[RoleResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class UserRoleAssignment(BaseModel):
    """Schema for assigning a role to a user"""
    user_id: UUID
    role_id: UUID
    tenant_group_id: UUID
    tenant_id: UUID
    domain_id: Optional[UUID] = None
    team_id: Optional[UUID] = None
    assignment_reason: Optional[str] = None
    effective_start_date: Optional[date] = None
    effective_end_date: Optional[date] = None


# ============================================================================
# ONBOARDING SCHEMAS
# ============================================================================

class OnboardingRequest(BaseModel):
    """Schema for hierarchical tenant onboarding"""
    # Tenant Group
    tenant_group_name: str = Field(..., min_length=1)
    tenant_group_id: str = Field(..., min_length=1)
    tenant_group_email: EmailStr
    
    # Tenant
    tenant_name: str = Field(..., min_length=1)
    tenant_id: str = Field(..., min_length=1)
    tenant_email: EmailStr
    
    # Domain
    domain_name: str = Field(..., min_length=1)
    domain_id: str = Field(..., min_length=1)
    
    # Team
    team_name: str = Field(..., min_length=1)
    team_id: str = Field(..., min_length=1)
    
    # Admin User
    admin_email: EmailStr
    admin_first_name: str = Field(..., min_length=1)
    admin_last_name: str = Field(..., min_length=1)
    admin_username: str = Field(..., min_length=3)
    admin_password: str = Field(..., min_length=8)
    
    # Role to assign (e.g., "TENANT-PLATFORM-ADMIN", "CITI-GROUP-PLATFORM-ADMIN")
    admin_role: str = Field(..., min_length=1)


class OnboardingResponse(BaseModel):
    """Schema for onboarding response"""
    tenant_group: TenantGroupResponse
    tenant: TenantResponse
    domain: DomainResponse
    team: TeamResponse
    admin_user: UserResponse
    role_assigned: str
    message: str


# ============================================================================
# LIST RESPONSES
# ============================================================================

class PaginatedResponse(BaseModel):
    """Generic paginated response"""
    items: List[Any]
    total: int
    page: int
    page_size: int
    total_pages: int


class TenantGroupListResponse(BaseModel):
    """Paginated Tenant Group list"""
    items: List[TenantGroupResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class TenantListResponse(BaseModel):
    """Paginated Tenant list"""
    items: List[TenantResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class DomainListResponse(BaseModel):
    """Paginated Domain list"""
    items: List[DomainResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class TeamListResponse(BaseModel):
    """Paginated Team list"""
    items: List[TeamResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class UserListResponse(BaseModel):
    """Paginated User list"""
    items: List[UserResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# ============================================================================
# PROJECT SCHEMAS
# ============================================================================

class ProjectBase(BaseModel):
    """
    Base schema for Project entity.
    
    A Project represents a specific initiative, development effort, or work package
    within a team. Projects are where actual work happens and AI agents are deployed.
    
    Hierarchy Position:
        Tenant Group → Tenant → Domain → Team → **Project** → Agent
    
    Examples:
        - "Customer Portal Redesign" - Web development project
        - "Sales Forecasting AI" - AI/ML project  
        - "Infrastructure Modernization" - DevOps project
    
    Key Characteristics:
        - Belongs to a team (primary_team_id)
        - Can have project manager, owner, and tech lead
        - Tracks timeline, budget, and resources
        - Contains AI agent specifications and instances
        - Supports project hierarchy (parent/sub-projects)
    
    Project Lifecycle:
        PLANNING → ACTIVE → ON_HOLD → COMPLETED → CANCELLED → ARCHIVED
    
    Project Types:
        - DEVELOPMENT: Software development projects
        - RESEARCH: Research and experimentation
        - MAINTENANCE: Ongoing maintenance work
        - INTEGRATION: System integration projects
    """
    project_id: str = Field(..., min_length=1, max_length=100, description="Unique project identifier")
    name: str = Field(..., min_length=1, max_length=255, description="Project name")
    display_name: Optional[str] = Field(None, max_length=255, description="Display name for UI")
    description: Optional[str] = Field(None, description="Detailed project description")
    project_code: Optional[str] = Field(None, max_length=50, description="Short code for identification")
    
    # Classification
    project_type: str = Field(default="DEVELOPMENT", max_length=50, description="DEVELOPMENT, RESEARCH, MAINTENANCE, INTEGRATION")
    category: Optional[str] = Field(None, max_length=100, description="e.g., 'Web Application', 'AI/ML', 'Infrastructure'")
    subcategory: Optional[str] = Field(None, max_length=100, description="e.g., 'Frontend', 'Backend', 'Data Pipeline'")
    priority: str = Field(default="MEDIUM", max_length=20, description="LOW, MEDIUM, HIGH, CRITICAL")
    
    # Timeline
    planned_start_date: Optional[date] = Field(None, description="Planned start date")
    planned_end_date: Optional[date] = Field(None, description="Planned end date")
    
    # Budget
    budget_allocated: Optional[float] = Field(None, ge=0, description="Allocated budget")
    cost_center: Optional[str] = Field(None, max_length=50, description="Cost center code")
    
    # Resources
    max_team_size: int = Field(default=10, ge=1, le=100, description="Maximum team members")
    
    # Methodology
    methodology: str = Field(default="AGILE", max_length=50, description="AGILE, WATERFALL, KANBAN, SCRUM, HYBRID")
    sprint_duration_weeks: int = Field(default=2, ge=1, le=8, description="Sprint duration in weeks")
    
    # Status
    status: str = Field(default="PLANNING", max_length=20, description="PLANNING, ACTIVE, ON_HOLD, COMPLETED, CANCELLED, ARCHIVED")
    health_status: str = Field(default="GREEN", max_length=20, description="GREEN, YELLOW, RED")
    
    # Additional data
    tech_stack: Optional[List[str]] = Field(default_factory=list, description="Technologies used")
    tags: Optional[List[str]] = Field(default_factory=list, description="Project tags")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")


class ProjectCreate(ProjectBase):
    """
    Schema for creating a new Project.
    
    Projects are created within the context of a team and inherit the hierarchical
    context (tenant_group, tenant, domain) from the team.
    
    Required Permission: CAN_MANAGE_PROJECT
    """
    primary_team_id: UUID = Field(..., description="Team this project belongs to")
    project_manager_id: Optional[UUID] = Field(None, description="Project manager user ID")
    project_owner_id: Optional[UUID] = Field(None, description="Business owner user ID")
    tech_lead_id: Optional[UUID] = Field(None, description="Technical lead user ID")


class ProjectUpdate(BaseModel):
    """Schema for updating an existing Project"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    display_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    project_code: Optional[str] = Field(None, max_length=50)
    project_type: Optional[str] = Field(None, max_length=50)
    category: Optional[str] = Field(None, max_length=100)
    subcategory: Optional[str] = Field(None, max_length=100)
    priority: Optional[str] = Field(None, max_length=20)
    planned_start_date: Optional[date] = None
    planned_end_date: Optional[date] = None
    budget_allocated: Optional[float] = Field(None, ge=0)
    cost_center: Optional[str] = Field(None, max_length=50)
    max_team_size: Optional[int] = Field(None, ge=1, le=100)
    methodology: Optional[str] = Field(None, max_length=50)
    sprint_duration_weeks: Optional[int] = Field(None, ge=1, le=8)
    status: Optional[str] = Field(None, max_length=20)
    health_status: Optional[str] = Field(None, max_length=20)
    project_manager_id: Optional[UUID] = None
    project_owner_id: Optional[UUID] = None
    tech_lead_id: Optional[UUID] = None
    tech_stack: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None


class ProjectResponse(ProjectBase):
    """Schema for Project response with all fields"""
    id: UUID
    tenant_group_id: UUID
    tenant_id: UUID
    domain_id: UUID
    primary_team_id: UUID
    project_manager_id: Optional[UUID] = None
    project_owner_id: Optional[UUID] = None
    tech_lead_id: Optional[UUID] = None
    project_level: int
    progress_percentage: float
    created_at: datetime
    updated_at: datetime
    version: int
    
    model_config = ConfigDict(from_attributes=True)


class ProjectListResponse(BaseModel):
    """Response for paginated project list"""
    projects: List[ProjectResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# ============================================================================
# AI AGENT SPECIFICATION SCHEMAS
# ============================================================================

class AgentSpecificationBase(BaseModel):
    """
    Base schema for AI Agent Specification.
    
    An Agent Specification defines the configuration and requirements for an AI agent
    before it's deployed. It's based on a template and customized for specific needs.
    
    Hierarchy Position:
        Tenant Group → Tenant → Domain → Team → Project → **Agent Specification** → Instance
    
    Agent Lifecycle:
        Template → **Specification** (DRAFT → REVIEW → APPROVED) → Instance
        
    Examples:
        - "Customer Support Chatbot" - Conversational agent specification
        - "Sales Lead Scoring Model" - Analytical agent specification
        - "Code Review Assistant" - Development agent specification
    
    Key Characteristics:
        - Created within a project
        - Based on an agent template
        - Defines configuration and parameters
        - Can be approved before deployment
        - Multiple instances can be created from one specification
    
    Approval Status:
        - DRAFT: Being designed
        - REVIEW: Under review
        - APPROVED: Ready for implementation
        - REJECTED: Not approved
        - DEPRECATED: No longer recommended
    
    Implementation Status:
        - PLANNED: Not yet started
        - IN_PROGRESS: Being implemented
        - IMPLEMENTED: Code complete
        - DEPLOYED: Running in environment
        - RETIRED: No longer in use
    """
    specification_id: str = Field(..., min_length=1, max_length=100, description="Unique specification identifier")
    name: str = Field(..., min_length=1, max_length=255, description="Agent name")
    display_name: Optional[str] = Field(None, max_length=255, description="Display name")
    description: Optional[str] = Field(None, description="Agent description")
    business_justification: Optional[str] = Field(None, description="Why this agent is needed")
    
    # Classification
    specification_type: str = Field(default="CUSTOM", max_length=50, description="CUSTOM, MODIFIED_TEMPLATE, COMPOSITE, EXPERIMENTAL")
    customization_level: str = Field(default="MODERATE", max_length=20, description="MINIMAL, MODERATE, EXTENSIVE, COMPLETE_CUSTOM")
    
    # Configuration
    agent_configuration: Dict[str, Any] = Field(default_factory=dict, description="Agent configuration")
    custom_parameters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Custom parameters")
    environment_variables: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Environment variables")
    
    # Requirements
    functional_requirements: Optional[List[str]] = Field(default_factory=list, description="Functional requirements")
    non_functional_requirements: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Non-functional requirements")
    
    # Resources
    resource_specifications: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Resource requirements")
    deployment_specifications: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Deployment specs")
    
    # Security
    security_requirements: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Security requirements")
    compliance_requirements: Optional[List[str]] = Field(default_factory=list, description="Compliance requirements")
    
    # Status
    approval_status: str = Field(default="DRAFT", max_length=20, description="DRAFT, REVIEW, APPROVED, REJECTED, DEPRECATED")
    implementation_status: str = Field(default="PLANNED", max_length=20, description="PLANNED, IN_PROGRESS, IMPLEMENTED, DEPLOYED, RETIRED")
    status: str = Field(default="ACTIVE", max_length=20, description="ACTIVE, INACTIVE, DEPRECATED, ARCHIVED")
    
    # Metadata
    tags: Optional[List[str]] = Field(default_factory=list, description="Agent tags")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")


class AgentSpecificationCreate(AgentSpecificationBase):
    """
    Schema for creating a new Agent Specification.
    
    Agent specifications are created within projects based on predefined templates.
    
    Required Permission: CAN_MANAGE_AGENT
    """
    project_id: UUID = Field(..., description="Project this agent belongs to")
    template_id: UUID = Field(..., description="Base template ID")
    catalog_id: UUID = Field(..., description="Agent catalog/category ID")
    agent_type_id: UUID = Field(..., description="Agent architecture type ID")


class AgentSpecificationUpdate(BaseModel):
    """Schema for updating an Agent Specification"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    display_name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    business_justification: Optional[str] = None
    specification_type: Optional[str] = Field(None, max_length=50)
    customization_level: Optional[str] = Field(None, max_length=20)
    agent_configuration: Optional[Dict[str, Any]] = None
    custom_parameters: Optional[Dict[str, Any]] = None
    environment_variables: Optional[Dict[str, Any]] = None
    functional_requirements: Optional[List[str]] = None
    non_functional_requirements: Optional[Dict[str, Any]] = None
    resource_specifications: Optional[Dict[str, Any]] = None
    deployment_specifications: Optional[Dict[str, Any]] = None
    security_requirements: Optional[Dict[str, Any]] = None
    compliance_requirements: Optional[List[str]] = None
    approval_status: Optional[str] = Field(None, max_length=20)
    implementation_status: Optional[str] = Field(None, max_length=20)
    status: Optional[str] = Field(None, max_length=20)
    tags: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None


class AgentSpecificationResponse(AgentSpecificationBase):
    """Schema for Agent Specification response"""
    id: UUID
    tenant_group_id: UUID
    tenant_id: UUID
    domain_id: UUID
    team_id: UUID
    project_id: UUID
    template_id: UUID
    catalog_id: UUID
    agent_type_id: UUID
    specification_version: str
    implementation_progress: float
    approved_by_user_id: Optional[UUID] = None
    approved_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    version: int
    
    model_config = ConfigDict(from_attributes=True)


class AgentSpecificationListResponse(BaseModel):
    """Response for paginated agent specification list"""
    specifications: List[AgentSpecificationResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

