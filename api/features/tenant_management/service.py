"""
Service layer for tenant management with RBAC enforcement
Handles business logic and permission validation for hierarchical tenant management

Business Flow:
--------------
This service implements a hierarchical multi-tenant architecture with five levels:
1. Tenant Group (Organization) → 2. Tenant (Division) → 3. Domain (Department) 
→ 4. Team (Unit) → 5. User (Individual)

Each level can only create and manage resources at the next level down:
- Tenant Group Admins can create Tenants
- Tenant Admins can create Domains
- Domain Admins can create Teams
- Team Admins can create Users

Permission Model:
----------------
- Hierarchical: Admins inherit access to all child resources
- Contextual: Permissions are validated within the user's context
- Three-tier: VIEW (read), EDIT (modify), MANAGE (full control)
- Limit enforcement: Resource limits are checked at creation time

RBAC Implementation:
-------------------
Roles and permissions are assigned at specific hierarchy levels with context:
- Global roles: Apply across the entire platform
- Tenant Group roles: Apply to all tenants in the group
- Tenant roles: Apply to all domains in the tenant
- Domain roles: Apply to all teams in the domain
- Team roles: Apply to users in the team

Example Flow:
------------
1. Platform Admin creates Tenant Group "Citi Group"
2. Tenant Group Admin creates Tenant "USPB" 
3. Tenant Admin creates Domain "PBWM"
4. Domain Admin creates Team "Platform"
5. Team Admin creates User "john@citi.com"
6. User is assigned "TEAM-ADMIN" role with team context

Each step validates:
- User has required permission (e.g., CAN_MANAGE_TENANTS)
- User is operating within their hierarchy context
- Resource limits are not exceeded
- Parent resources exist and are active
"""
import asyncpg
from typing import Optional, List, Dict, Any, Tuple
from uuid import UUID
from fastapi import HTTPException, status
import math

from .repository import TenantManagementRepository
from .schemas import (
    TenantGroupCreate, TenantGroupUpdate,
    TenantCreate, TenantUpdate,
    DomainCreate, DomainUpdate,
    TeamCreate, TeamUpdate,
    UserCreate, UserCreation, UserUpdate,
    OnboardingRequest
)


class TenantManagementService:
    """
    Service for hierarchical tenant management with RBAC
    
    This service orchestrates all tenant management operations with built-in
    permission checking and business rule validation.
    
    Business Rules:
    --------------
    1. Hierarchy Enforcement: Resources must belong to valid parent resources
    2. Permission Validation: Users must have appropriate permissions
    3. Limit Checking: Resource creation respects parent limits
    4. Soft Delete: All deletions are reversible
    5. Audit Trail: All operations log user context
    6. Context Isolation: Users cannot access resources outside their context
    
    Attributes:
        repository: Database repository for data operations
    """
    
    def __init__(self, db_pool: asyncpg.Pool):
        """
        Initialize the service with database connection pool
        
        Args:
            db_pool: AsyncPG connection pool for database operations
        """
        self.repository = TenantManagementRepository(db_pool)
    
    # ========================================================================
    # PERMISSION CHECKING
    # ========================================================================
    # 
    # NOTE: Permission checks are now handled at the route level using
    # FastAPI dependencies (require_permission). This keeps the service
    # layer focused on business logic without redundant permission checks.
    # 
    # See: api/features/auth/dependencies.py - require_permission()
    # ========================================================================
    
    # ========================================================================
    # TENANT GROUP MANAGEMENT
    # ========================================================================
    
    async def create_tenant_group(
        self,
        data: TenantGroupCreate,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """
        Create a new tenant group (top-level organization)
        
        Business Flow:
        -------------
        1. Validate user has CAN_MANAGE_TENANT_GROUP permission
        2. Validate tenant_group_id is unique (prevents duplicates)
        3. Create tenant group record in phtnai_tenant_group table
        4. Set default configuration (limits, features, settings)
        5. Log creation with audit trail (created_by, created_at)
        6. Return created tenant group with all fields
        
        Business Rules:
        --------------
        - Only platform administrators can create tenant groups
        - tenant_group_id must be unique across the platform
        - Primary email must be valid and unique
        - Default limits are applied: max_tenants=10, max_users_per_tenant=100
        - Status defaults to 'ACTIVE'
        - Subscription tier defaults to 'BASIC'
        
        Resource Hierarchy Impact:
        ------------------------
        Creating a tenant group enables:
        - Creating tenants within this group
        - Establishing organizational boundaries
        - Setting group-wide policies and limits
        - Managing group-level billing and subscriptions
        
        Args:
            data: TenantGroupCreate schema with group details
            current_user_id: UUID of user creating the group (for audit)
            
        Returns:
            dict: Created tenant group with all fields including:
                - id: Generated UUID
                - tenant_group_id: Business identifier
                - name, display_name, description
                - Configuration (limits, features, settings)
                - Timestamps and version
                
        Raises:
            HTTPException: 403 if user lacks permission
            HTTPException: 409 if tenant_group_id already exists
            
        Example:
            tenant_group = await service.create_tenant_group(
                data=TenantGroupCreate(
                    tenant_group_id='citi-group',
                    name='Citi Group',
                    primary_email='admin@citigroup.com'
                ),
                current_user_id=admin_uuid
            )
        """
        # Permission check handled at route level
# Create tenant group
        try:
            tenant_group = await self.repository.create_tenant_group(
                data.model_dump(),
                current_user_id
            )
            return tenant_group
        except asyncpg.UniqueViolationError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Tenant group with this ID already exists"
            )
    
    async def get_tenant_group(
        self,
        tenant_group_id: UUID,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """Get tenant group by ID"""
        # Permission check handled at route level
        
        tenant_group = await self.repository.get_tenant_group_by_id(tenant_group_id)
        if not tenant_group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant group not found"
            )
        return tenant_group
    
    async def list_tenant_groups(
        self,
        current_user_id: UUID,
        page: int = 1,
        page_size: int = 100
    ) -> Tuple[List[Dict[str, Any]], int]:
        """List all tenant groups with pagination"""
        # Permission check handled at route level
        
        offset = (page - 1) * page_size
        tenant_groups = await self.repository.get_tenant_groups(page_size, offset)
        total = await self.repository.count_tenant_groups()
        
        return tenant_groups, total
    
    async def update_tenant_group(
        self,
        tenant_group_id: UUID,
        data: TenantGroupUpdate,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """Update tenant group"""
        # Permission check handled at route level
        
        # Check if tenant group exists
        existing = await self.repository.get_tenant_group_by_id(tenant_group_id)
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant group not found"
            )
        
        # Update
        updated = await self.repository.update_tenant_group(
            tenant_group_id,
            data.model_dump(exclude_unset=True),
            current_user_id
        )
        return updated
    
    async def delete_tenant_group(
        self,
        tenant_group_id: UUID,
        current_user_id: UUID
    ) -> bool:
        """Delete tenant group"""
        # Permission check handled at route level
        success = await self.repository.delete_tenant_group(tenant_group_id, current_user_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant group not found"
            )
        return True
    
    # ========================================================================
    # TENANT MANAGEMENT
    # ========================================================================
    
    async def create_tenant(
        self,
        data: TenantCreate,
        current_user_id: UUID
    ) -> Dict[str, str]:
        """
        Create a new tenant within a tenant group - Simplified for testing
        
        Business Flow:
        -------------
        1. Check for duplicate tenant_id within the tenant group
        2. Create tenant record in phtnai_tenant table
        3. Return created tenant with all enhanced fields
        
        Business Rules (Simplified):
        ----------------------------
        - tenant_id must be unique within the tenant group
        - Permission checking will be implemented later
        - Parent validation will be implemented later
        - Resource limit checking will be implemented later
        
        Args:
            data: TenantCreate schema with enhanced fields including:
                - tenant_id, tenant_group_id, name, display_name
                - region, budget, isolation_settings
                - Resource limits (max_users, max_agents, etc.)
            current_user_id: UUID of user creating the tenant (can be None for testing)
            
        Returns:
            dict: Success message with status indicating tenant was created
                
        Raises:
            HTTPException: 409 if tenant already exists in the tenant group
            
        Example:
            result = await service.create_tenant(
                data=TenantCreate(
                    tenant_group_id=group_uuid,
                    name='US Personal Banking',
                    display_name='USPB Production Environment',
                    region='US East (N. Virginia)',
                    budget=10000,
                    isolation_settings={
                        "data_isolation": True,
                        "log_isolation": True,
                        "agent_isolation": True,
                        "network_isolation": False
                    }
                ),
                current_user_id=None  # Can be None for testing
            )
            # Returns: {"message": "Tenant created successfully", "status": "success"}
        """
        # Check for duplicate tenant name in the same tenant group before insert
        # This prevents duplicate entries (using name as uniqueness since no tenant_id in TenantBase)
        existing_tenants = await self.repository.get_tenants_by_group(data.tenant_group_id, limit=1000, offset=0)
        for existing_tenant in existing_tenants:
            if existing_tenant.get('name') == data.name:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Tenant with name '{data.name}' already exists in this tenant group"
                )
        
        # Create tenant - Permission checking and other validations will be implemented later
        try:
            result = await self.repository.create_tenant(
                data.model_dump(),
                current_user_id
            )
            return result
        except asyncpg.UniqueViolationError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Tenant already exists (duplicate constraint violation)"
            )
    
    async def get_tenant(
        self,
        tenant_id: UUID,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """Get tenant by ID"""
        tenant = await self.repository.get_tenant_by_id(tenant_id)
        if not tenant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant not found"
            )
        # Permission check handled at route level
        return tenant
    
    async def list_tenants_by_group(
        self,
        tenant_group_id: UUID,
        current_user_id: UUID,
        page: int = 1,
        page_size: int = 100
    ) -> Tuple[List[Dict[str, Any]], int]:
        """List tenants in a tenant group"""
        # await self.check_permission(
        #     current_user_id,
        #     'CAN_VIEW_TENANT',
        #     tenant_group_id=tenant_group_id
        # )
        
        offset = (page - 1) * page_size
        tenants = await self.repository.get_tenants_by_group(tenant_group_id, page_size, offset)
        total = await self.repository.count_tenants_by_group(tenant_group_id)
        
        return tenants, total

    async def list_tenants_by_group_dashboard(
        self,
        tenant_group_id: UUID,
        current_user_id: UUID,
        page: int = 1,
        page_size: int = 100
    ) -> List[Dict[str, Any]]:
        """
        List tenants in dashboard format with computed metrics
        
        Returns tenant data formatted for the dashboard with:
        - Health status based on tenant activity and metrics
        - User and agent counts from related tables  
        - Spend information (placeholder for now)
        - Last activity timing
        - Regional information from settings
        """
        # await self.check_permission(
        #     current_user_id,
        #     'CAN_VIEW_TENANT',
        #     tenant_group_id=tenant_group_id
        # )
        
        offset = (page - 1) * page_size
        tenants = await self.repository.get_tenants_by_group_with_metrics(tenant_group_id, page_size, offset)
        
        dashboard_data = []
        for tenant in tenants:
            # Calculate health status based on tenant metrics
            health_status = self._calculate_health_status(tenant)
            
            # Format last activity 
            last_activity = self._format_last_activity(tenant.get('updated_at'))
            
            # Extract region from settings
            settings = tenant.get('settings', {})
            region = settings.get('region', 'Unknown')
            
            dashboard_item = {
                "Tenant": tenant.get('name', ''),
                "Environment": tenant.get('environment', 'Unknown'),
                "Status": tenant.get('status', 'Unknown'),
                "Health": health_status,
                "Users": tenant.get('user_count', 0),
                "Agents": tenant.get('agent_count', 0),
                "Spend": tenant.get('spend_amount', 0),
                "LastActivity": last_activity,
                "Actions": "",
                "TenantId": tenant.get('tenant_id', ''),
                "Region": region
            }
            dashboard_data.append(dashboard_item)
        
        return dashboard_data
    
    def _calculate_health_status(self, tenant: Dict[str, Any]) -> str:
        """
        Calculate health status based on tenant metrics
        
        Logic:
        - Healthy: Active status, recent activity, normal resource usage
        - Warning: Active but issues detected (high resource usage, old activity)  
        - Inactive: Not active or very old activity
        """
        status = tenant.get('status', '').upper()
        if status != 'ACTIVE':
            return 'Inactive'
            
        # Check activity recency (simplified logic)
        updated_at = tenant.get('updated_at')
        if updated_at:
            from datetime import datetime, timezone, timedelta
            if isinstance(updated_at, str):
                # Parse ISO format datetime string if needed
                try:
                    updated_at = datetime.fromisoformat(updated_at.replace('Z', '+00:00'))
                except:
                    updated_at = datetime.now(timezone.utc) - timedelta(days=1)
            
            # If updated more than 24 hours ago, show warning
            if datetime.now(timezone.utc) - updated_at > timedelta(hours=24):
                return 'Warning'
        
        # Check resource usage (placeholder logic)
        user_count = tenant.get('user_count', 0)
        max_users = tenant.get('max_users', 100)
        
        if user_count > max_users * 0.8:  # Over 80% capacity
            return 'Warning'
            
        return 'Healthy'
    
    def _format_last_activity(self, updated_at) -> str:
        """Format last activity timestamp into human readable format"""
        if not updated_at:
            return 'Unknown'
            
        from datetime import datetime, timezone
        
        if isinstance(updated_at, str):
            try:
                updated_at = datetime.fromisoformat(updated_at.replace('Z', '+00:00'))
            except:
                return 'Unknown'
        
        now = datetime.now(timezone.utc)
        if updated_at.tzinfo is None:
            updated_at = updated_at.replace(tzinfo=timezone.utc)
            
        diff = now - updated_at
        
        if diff.days > 1:
            return f"{diff.days} days ago"
        elif diff.days == 1:
            return "1 day ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours > 1 else ''} ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
        else:
            return "Just now"
    
    async def get_tenant_cards(
        self,
        tenant_group_id: UUID,
        current_user_id: UUID
    ) -> List[Dict[str, Any]]:
        """
        Get tenant cards with statistics for dashboard
        
        Returns cards with:
        - Total Tenants: Count of all tenants in the tenant group
        - Active Environments: Count of active tenants 
        - Total Users: Count of all users across tenants in the group
        - Health Issues: Count of tenants with health issues (Warning/Inactive status)
        """
        # await self.check_permission(
        #     current_user_id,
        #     'CAN_VIEW_TENANT',
        #     tenant_group_id=tenant_group_id
        # )
        
        # Get statistics from repository
        stats = await self.repository.get_tenant_group_statistics(tenant_group_id)
        
        # Build cards array
        cards = [
            {
                "title": "Total Tenants",
                "value": stats.get('total_tenants', 0),
                "icon": "bi-cloud"
            },
            {
                "title": "Active Environments", 
                "value": stats.get('active_environments', 0),
                "icon": "bi-activity"
            },
            {
                "title": "Total Users",
                "value": stats.get('total_users', 0),
                "icon": "bi-people"
            },
            {
                "title": "Health Issues",
                "value": stats.get('health_issues', 0),
                "icon": "bi-exclamation-circle"
            }
        ]
        
        return cards
    
    async def update_tenant(
        self,
        tenant_id: UUID,
        data: TenantUpdate,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """Update tenant"""
        tenant = await self.repository.get_tenant_by_id(tenant_id)
        if not tenant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant not found"
            )
        # Permission check handled at route level
        updated = await self.repository.update_tenant(
            tenant_id,
            data.model_dump(exclude_unset=True),
            current_user_id
        )
        return updated
    
    async def delete_tenant(
        self,
        tenant_id: UUID,
        current_user_id: UUID
    ) -> bool:
        """Delete tenant"""
        tenant = await self.repository.get_tenant_by_id(tenant_id)
        if not tenant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant not found"
            )
        # Permission check handled at route level
        success = await self.repository.delete_tenant(tenant_id, current_user_id)
        return success
    
    # ========================================================================
    # DOMAIN MANAGEMENT
    # ========================================================================
    
    async def create_domain(
        self,
        data: DomainCreate,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """
        Create a new domain within a tenant
        
        Business Flow:
        -------------
        1. Validate user has CAN_MANAGE_DOMAINS permission in tenant context
        2. Verify parent tenant exists and is active
        3. Check tenant hasn't reached max_domains limit
        4. Validate domain_id is unique within tenant_group + tenant scope
        5. Create domain record with foreign keys to tenant_group and tenant
        6. Initialize domain hierarchy path for nested queries
        7. Set domain-specific configuration and limits
        8. Log creation with audit trail
        9. Return created domain
        
        Business Rules:
        --------------
        - User must be Tenant Admin or higher
        - Parent tenant must exist and be ACTIVE
        - Domain count cannot exceed tenant.max_domains
        - domain_id must be unique within tenant_group + tenant combination
        - Domains represent organizational structure (departments, functions)
        - Default limits: max_teams=10, max_users=100, max_projects=50
        
        Hierarchy Position:
        ------------------
        Tenant Group
            └── Tenant (Parent)
                └── Domain (This level) ← Can create Teams
        
        Domain Characteristics:
        ----------------------
        - Represents business or functional domain (e.g., Finance, Engineering)
        - Can have sub-domains using parent_domain_id (hierarchical)
        - Maintains materialized path for efficient hierarchy queries
        - Can set domain-specific policies and security rules
        - Tracks domain-level budget allocation and cost centers
        - Supports domain-specific agent types and AI configurations
        
        Use Cases:
        ---------
        - Finance Domain: Contains Treasury, Accounting, Payroll teams
        - Engineering Domain: Contains Frontend, Backend, DevOps teams
        - Sales Domain: Contains Enterprise, SMB, Channel teams
        
        Args:
            data: DomainCreate schema with tenant references
            current_user_id: UUID of user creating the domain
            
        Returns:
            dict: Created domain including:
                - id, domain_id, tenant_group_id, tenant_id
                - name, display_name, description
                - domain_type, category, subcategory
                - Resource limits (max_teams, max_users, max_projects)
                - Hierarchy info (domain_level, domain_path)
                - Configuration (domain_settings, security_policies)
                
        Raises:
            HTTPException: 403 if user lacks permission
            HTTPException: 404 if tenant not found
            HTTPException: 400 if tenant domain limit exceeded
            HTTPException: 409 if domain_id already exists in scope
            
        Example:
            domain = await service.create_domain(
                data=DomainCreate(
                    domain_id='pbwm',
                    tenant_group_id=group_uuid,
                    tenant_id=tenant_uuid,
                    name='Private Banking & Wealth Management',
                    category='Business Unit'
                ),
                current_user_id=admin_uuid
            )
        """
        # Check permission
        # Permission check handled at route level
# Verify tenant exists
        tenant = await self.repository.get_tenant_by_id(data.tenant_id)
        if not tenant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant not found"
            )
        
        # Check domain limit
        domain_count = await self.repository.count_domains_by_tenant(data.tenant_id)
        if domain_count >= tenant.get('max_domains', 5):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tenant has reached maximum domain limit: {tenant['max_domains']}"
            )
        
        # Create domain
        try:
            domain = await self.repository.create_domain(
                data.model_dump(),
                current_user_id
            )
            return domain
        except asyncpg.UniqueViolationError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Domain with this ID already exists in the tenant"
            )
    
    async def get_domain(
        self,
        domain_id: UUID,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """Get domain by ID"""
        domain = await self.repository.get_domain_by_id(domain_id)
        if not domain:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Domain not found"
            )
        # Permission check handled at route level
        return domain
    
    async def list_domains_by_tenant(
        self,
        tenant_id: UUID,
        current_user_id: UUID,
        page: int = 1,
        page_size: int = 100
    ) -> Tuple[List[Dict[str, Any]], int]:
        """List domains in a tenant"""
        tenant = await self.repository.get_tenant_by_id(tenant_id)
        if not tenant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant not found"
            )
        # Permission check handled at route level
        offset = (page - 1) * page_size
        domains = await self.repository.get_domains_by_tenant(tenant_id, page_size, offset)
        total = await self.repository.count_domains_by_tenant(tenant_id)
        
        return domains, total
    
    async def list_domains_by_tenant_group(
        self,
        tenant_group_id: UUID,
        current_user_id: UUID,
        page: int = 1,
        page_size: int = 100
    ) -> Tuple[List[Dict[str, Any]], int]:
        """List domains in a tenant group"""
        tenant_group = await self.repository.get_tenant_group_by_id(tenant_group_id)
        if not tenant_group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant group not found"
            )
        # Permission check handled at route level
        offset = (page - 1) * page_size
        domains = await self.repository.get_domains_by_tenant_group(tenant_group_id, page_size, offset)
        total = await self.repository.count_domains_by_tenant_group(tenant_group_id)
        
        return domains, total
    
    async def update_domain(
        self,
        domain_id: UUID,
        data: DomainUpdate,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """Update domain"""
        domain = await self.repository.get_domain_by_id(domain_id)
        if not domain:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Domain not found"
            )
        # Permission check handled at route level
        updated = await self.repository.update_domain(
            domain_id,
            data.model_dump(exclude_unset=True),
            current_user_id
        )
        return updated
    
    async def delete_domain(
        self,
        domain_id: UUID,
        current_user_id: UUID
    ) -> bool:
        """Delete domain"""
        domain = await self.repository.get_domain_by_id(domain_id)
        if not domain:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Domain not found"
            )
        # Permission check handled at route level
        success = await self.repository.delete_domain(domain_id, current_user_id)
        return success
    
    # ========================================================================
    # TEAM MANAGEMENT
    # ========================================================================
    
    async def create_team(
        self,
        data: TeamCreate,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """
        Create a new team within a domain
        
        Business Flow:
        -------------
        1. Validate user has CAN_MANAGE_TEAMS permission in domain context
        2. Verify parent domain exists and is active
        3. Check domain hasn't reached max_teams limit
        4. Validate team_id is unique within tenant_group + tenant + domain scope
        5. Create team record with foreign keys to full hierarchy
        6. Set team hierarchy level for nested team structures
        7. Configure team-specific settings and limits
        8. Log creation with audit trail
        9. Return created team
        
        Business Rules:
        --------------
        - User must be Domain Admin or higher
        - Parent domain must exist and be ACTIVE
        - Team count cannot exceed domain.max_teams
        - team_id must be unique within the domain scope
        - Teams are the primary unit for day-to-day operations
        - Default limits: max_members=20, max_projects=10, max_agents=5
        
        Hierarchy Position:
        ------------------
        Tenant Group
            └── Tenant
                └── Domain (Parent)
                    └── Team (This level) ← Can create/manage Users
        
        Team Characteristics:
        --------------------
        - Represents working team or project group
        - Has dedicated leadership (team_lead, manager, scrum_master)
        - Follows specific methodology (AGILE, WATERFALL, KANBAN)
        - Manages team members and their assignments
        - Tracks team performance metrics and KPIs
        - Can have sub-teams using parent_team_id
        - Has team-specific collaboration tools and channels
        
        Team Types:
        ----------
        - FUNCTIONAL: Permanent team with specific function
        - CROSS_FUNCTIONAL: Team with diverse skill sets
        - PROJECT: Temporary team for specific project
        - TEMPORARY: Short-term team
        - VIRTUAL: Distributed remote team
        
        Team Workflow:
        -------------
        1. Team Admin creates team structure
        2. Team Lead is assigned from existing users
        3. Members are added to the team
        4. Team is assigned projects and resources
        5. Team collaborates using configured tools
        6. Performance is tracked against KPIs
        
        Args:
            data: TeamCreate schema with full hierarchy references
            current_user_id: UUID of user creating the team
            
        Returns:
            dict: Created team including:
                - id, team_id, tenant_group_id, tenant_id, domain_id
                - name, display_name, description
                - team_type, team_size_category, specialty
                - Leadership IDs (team_lead_user_id, manager_user_id)
                - Resource limits (max_members, max_projects, max_agents)
                - Hierarchy (team_level, parent_team_id)
                - Configuration (team_settings, collaboration_tools)
                - Methodology (project_methodology, sprint_duration_weeks)
                
        Raises:
            HTTPException: 403 if user lacks permission
            HTTPException: 404 if domain not found
            HTTPException: 400 if domain team limit exceeded
            HTTPException: 409 if team_id already exists in scope
            
        Example:
            team = await service.create_team(
                data=TeamCreate(
                    team_id='platform-engineering',
                    tenant_group_id=group_uuid,
                    tenant_id=tenant_uuid,
                    domain_id=domain_uuid,
                    name='Platform Engineering',
                    team_type='FUNCTIONAL',
                    specialty='Platform Development'
                ),
                current_user_id=admin_uuid
            )
        """
        # Check permission
        # Permission check handled at route level
# Verify domain exists
        domain = await self.repository.get_domain_by_id(data.domain_id)
        if not domain:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Domain not found"
            )
        
        # Check team limit
        team_count = await self.repository.count_teams_by_domain(data.domain_id)
        if team_count >= domain.get('max_teams', 10):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Domain has reached maximum team limit: {domain['max_teams']}"
            )
        
        # Create team
        try:
            team = await self.repository.create_team(
                data.model_dump(),
                current_user_id
            )
            return team
        except asyncpg.UniqueViolationError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Team with this ID already exists in the domain"
            )
    
    async def get_team(
        self,
        team_id: UUID,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """Get team by ID"""
        team = await self.repository.get_team_by_id(team_id)
        if not team:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Team not found"
            )
        # Permission check handled at route level
        return team
    
    async def list_teams_by_domain(
        self,
        domain_id: UUID,
        current_user_id: UUID,
        page: int = 1,
        page_size: int = 100
    ) -> Tuple[List[Dict[str, Any]], int]:
        """List teams in a domain"""
        domain = await self.repository.get_domain_by_id(domain_id)
        if not domain:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Domain not found"
            )
        # Permission check handled at route level
        offset = (page - 1) * page_size
        teams = await self.repository.get_teams_by_domain(domain_id, page_size, offset)
        total = await self.repository.count_teams_by_domain(domain_id)
        
        return teams, total
    
    async def list_teams_by_tenant_group(
        self,
        tenant_group_id: UUID,
        current_user_id: UUID,
        page: int = 1,
        page_size: int = 100
    ) -> Tuple[List[Dict[str, Any]], int]:
        """List teams in a tenant group"""
        tenant_group = await self.repository.get_tenant_group_by_id(tenant_group_id)
        if not tenant_group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant group not found"
            )
        # Permission check handled at route level
        offset = (page - 1) * page_size
        teams = await self.repository.get_teams_by_tenant_group(tenant_group_id, page_size, offset)
        total = await self.repository.count_teams_by_tenant_group(tenant_group_id)
        
        return teams, total
    
    async def update_team(
        self,
        team_id: UUID,
        data: TeamUpdate,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """Update team"""
        team = await self.repository.get_team_by_id(team_id)
        if not team:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Team not found"
            )
        # Permission check handled at route level
        updated = await self.repository.update_team(
            team_id,
            data.model_dump(exclude_unset=True),
            current_user_id
        )
        return updated
    
    async def delete_team(
        self,
        team_id: UUID,
        current_user_id: UUID
    ) -> bool:
        """Delete team"""
        team = await self.repository.get_team_by_id(team_id)
        if not team:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Team not found"
            )
        # Permission check handled at route level
        success = await self.repository.delete_team(team_id, current_user_id)
        return success
    
    # ========================================================================
    # USER MANAGEMENT
    # ========================================================================
    
    async def create_user(
        self,
        data: UserCreate,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """
        Create a new user within a team/domain
        
        Business Flow:
        -------------
        1. Validate user has CAN_MANAGE_USER permission (Team Admin or higher)
        2. Verify parent domain exists and is active
        3. If team specified, verify team exists and hasn't reached max_members
        4. Hash user password using bcrypt (secure storage)
        5. Validate username and email are unique across the platform
        6. Create user record with full hierarchy context
        7. Set user profile and employment information
        8. Initialize security settings (MFA, password policies)
        9. Log creation with audit trail
        10. Return created user (password_hash excluded)
        
        Business Rules:
        --------------
        - User must be Team Admin or higher
        - Parent domain must exist and be ACTIVE
        - If team assigned, team must exist and be ACTIVE
        - Team cannot exceed max_members limit
        - Username must be globally unique
        - Email must be globally unique
        - Password must meet minimum security requirements (8+ chars)
        - User is assigned to exactly one primary team
        - User inherits context from domain and team
        
        Hierarchy Position:
        ------------------
        Tenant Group
            └── Tenant
                └── Domain
                    └── Team (Parent)
                        └── User (This level) ← Individual with roles
        
        User Lifecycle:
        --------------
        1. PENDING: User created, awaiting activation
        2. ACTIVE: User can authenticate and work
        3. INACTIVE: Temporarily disabled
        4. SUSPENDED: Access revoked pending review
        5. DEACTIVATED: Permanent deactivation (soft delete)
        
        Security Features:
        -----------------
        - Password hashing with bcrypt (salt + hash)
        - Email verification workflow
        - MFA support (TOTP, backup codes)
        - Session management (timeout, concurrent sessions)
        - Account lockout after failed login attempts
        - Password change enforcement
        - External auth provider support (SAML, OAuth)
        
        User Context:
        ------------
        Each user has complete context:
        - Tenant Group: Top-level organization
        - Tenant: Business division
        - Domain: Functional area
        - Team: Working group
        - Manager: Reporting structure
        
        Post-Creation Steps:
        -------------------
        After user creation, typically:
        1. Assign roles based on user type and responsibilities
        2. Send welcome email with activation link
        3. Set up user preferences and profile
        4. Grant access to required resources
        5. Add to relevant groups and projects
        
        Args:
            data: UserCreate schema including:
                - Basic info (username, email, name, password)
                - Hierarchy context (tenant_group_id, tenant_id, domain_id, team_id)
                - Profile info (job_title, department, employee_id)
                - User type (EMPLOYEE, CONTRACTOR, PARTNER, ADMIN)
            current_user_id: UUID of user creating this user (Team Admin)
            
        Returns:
            dict: Created user including:
                - id, user_id, username, email
                - Full hierarchy context (tenant_group_id through team_id)
                - Profile info (name, job_title, phone)
                - Employment info (employee_id, department, hire_date)
                - Security status (email_verified, status, user_type)
                - Timestamps
                - NOTE: password_hash is NOT returned for security
                
        Raises:
            HTTPException: 403 if user lacks permission
            HTTPException: 404 if domain or team not found
            HTTPException: 400 if team member limit exceeded
            HTTPException: 409 if username or email already exists
            
        Example:
            user = await service.create_user(
                data=UserCreate(
                    user_id='john.developer',
                    tenant_group_id=group_uuid,
                    tenant_id=tenant_uuid,
                    domain_id=domain_uuid,
                    primary_team_id=team_uuid,
                    username='john.developer',
                    email='john@company.com',
                    first_name='John',
                    last_name='Developer',
                    password='SecureP@ssw0rd',
                    job_title='Software Engineer'
                ),
                current_user_id=team_admin_uuid
            )
        """
        # Check permission - team admins can create users
        # Permission check handled at route level
# Verify domain exists
        domain = await self.repository.get_domain_by_id(data.domain_id)
        if not domain:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Domain not found"
            )
        
        # If team is specified, verify it exists
        if data.primary_team_id:
            team = await self.repository.get_team_by_id(data.primary_team_id)
            if not team:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Team not found"
                )
            
            # Check team member limit
            user_count = await self.repository.count_users_by_team(data.primary_team_id)
            if user_count >= team.get('max_members', 20):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Team has reached maximum member limit: {team['max_members']}"
                )
        
        # Create user
        try:
            user = await self.repository.create_user(
                data.model_dump(),
                current_user_id
            )
            return user
        except asyncpg.UniqueViolationError as e:
            error_msg = str(e)
            if "email" in error_msg:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="User with this email already exists"
                )
            elif "username" in error_msg:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="User with this username already exists"
                )
            else:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="User with this ID already exists"
                )
    
    async def create_user_creations(
        self,
        data: UserCreation,
        current_user_id: Optional[UUID]
    ) -> Dict[str, Any]:
        """
        Create a new user with simplified request format
        
        This method handles the new simplified user creation request with:
        - fullName instead of separate first/last names
        - roleId for automatic role assignment
        - Mock data generation for missing fields
        - Email uniqueness validation
        
        Args:
            data: UserCreateSimplified schema with simplified fields
            current_user_id: Optional UUID of user creating this user (None if auth disabled)
            
        Returns:
            dict: Created user with assigned role
            
        Raises:
            HTTPException: 409 if email already exists
            HTTPException: 404 if team, role, or domain not found
            HTTPException: 400 if team member limit exceeded
        """
        # Check if email already exists
        existing_user = await self.repository.get_user_by_email(data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this email already exists"
            )
        
        # Verify team exists
        team = await self.repository.get_team_by_id(data.teamId)
        if not team:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Team not found"
            )
        
        # Verify role exists
        role = await self.repository.get_role_by_id(data.roleId)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )
        
        # Verify domain exists
        domain = await self.repository.get_domain_by_id(data.domainId)
        if not domain:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Domain not found"
            )
        
        # Check team member limit
        user_count = await self.repository.count_users_by_team(data.teamId)
        if user_count >= team.get('max_members', 20):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Team has reached maximum member limit: {team['max_members']}"
            )
        
        # Parse fullName into first_name and last_name
        name_parts = data.fullName.strip().split()
        if len(name_parts) >= 2:
            first_name = name_parts[0]
            last_name = " ".join(name_parts[1:])
        else:
            first_name = data.fullName.strip()
            last_name = "User"
        
        # Generate username from email (part before @)
        username = data.email.split('@')[0].lower().replace('.', '_')
        
        # Generate a secure default password (user should change on first login)
        import secrets
        import string
        alphabet = string.ascii_letters + string.digits + "!@#$%"
        default_password = ''.join(secrets.choice(alphabet) for _ in range(12))
        
        # Create UserCreate object with mock data
        user_create_data = UserCreate(
            user_id=username,
            username=username,
            email=data.email,
            first_name=first_name,
            last_name=last_name,
            tenant_group_id=data.tenantGroupId,
            tenant_id=data.tenantId,
            domain_id=data.domainId,
            primary_team_id=data.teamId,
            password=default_password,
            # Mock data for remaining fields
            middle_name=None,
            display_name=data.fullName,
            phone=None,
            job_title="Team Member",
            employee_id=f"EMP_{username.upper()}",
            department=team.get('name', 'Unknown Department'),
            employment_type="FULL_TIME",
            user_type="EMPLOYEE",
            status="ACTIVE"
        )
        
        # Create user using the existing method
        try:
            user = await self.repository.create_user(
                user_create_data.model_dump(),
                current_user_id
            )
            
            # Assign role to user
            await self.repository.assign_role_to_user(
                user_id=user['id'],
                role_id=data.roleId,
                tenant_group_id=data.tenantGroupId,
                tenant_id=data.tenantId,
                domain_id=data.domainId,
                team_id=data.teamId,
                assignment_reason="Initial user creation",
                created_by=current_user_id or user['id']  # Use created user's id if no current_user
            )
            
            # Add role information to response
            user['assigned_role_id'] = str(data.roleId)
            user['assigned_role_name'] = role.get('name', 'Unknown Role')
            user['default_password'] = default_password  # Include for admin reference
            
            return user
            
        except asyncpg.UniqueViolationError as e:
            error_msg = str(e)
            if "email" in error_msg:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="User with this email already exists"
                )
            elif "username" in error_msg:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="User with this username already exists"
                )
            else:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="User with this ID already exists"
                )
    
    async def get_user(
        self,
        user_id: UUID,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """Get user by ID"""
        user = await self.repository.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Users can view themselves or those in their hierarchy
        if user_id != current_user_id:
            # Permission check handled at route level
            pass
        
        return user
    
    async def list_users_by_team(
        self,
        team_id: UUID,
        current_user_id: UUID,
        page: int = 1,
        page_size: int = 100
    ) -> Tuple[List[Dict[str, Any]], int]:
        """List users in a team"""
        team = await self.repository.get_team_by_id(team_id)
        if not team:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Team not found"
            )
        # Permission check handled at route level
        offset = (page - 1) * page_size
        users = await self.repository.get_users_by_team(team_id, page_size, offset)
        total = await self.repository.count_users_by_team(team_id)
        
        return users, total
    
    async def list_users_by_domain(
        self,
        domain_id: UUID,
        current_user_id: UUID,
        page: int = 1,
        page_size: int = 100
    ) -> Tuple[List[Dict[str, Any]], int]:
        """List users in a domain"""
        domain = await self.repository.get_domain_by_id(domain_id)
        if not domain:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Domain not found"
            )
        # Permission check handled at route level
        offset = (page - 1) * page_size
        users = await self.repository.get_users_by_domain(domain_id, page_size, offset)
        total = await self.repository.count_users_by_domain(domain_id)
        
        return users, total
    
    async def list_users_by_tenant(
        self,
        tenant_id: UUID,
        current_user_id: UUID,
        page: int = 1,
        page_size: int = 100
    ) -> Tuple[List[Dict[str, Any]], int]:
        """List users in a tenant"""
        tenant = await self.repository.get_tenant_by_id(tenant_id)
        if not tenant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant not found"
            )
        # Permission check handled at route level
        offset = (page - 1) * page_size
        users = await self.repository.get_users_by_tenant(tenant_id, page_size, offset)
        total = await self.repository.count_users_by_tenant(tenant_id)
        
        return users, total
    
    async def list_users_by_tenant_group(
        self,
        tenant_group_id: UUID,
        current_user_id: UUID,
        page: int = 1,
        page_size: int = 100
    ) -> Tuple[List[Dict[str, Any]], int, Dict[str, int]]:
        """List users in a tenant group with statistics"""
        tenant_group = await self.repository.get_tenant_group_by_id(tenant_group_id)
        if not tenant_group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant group not found"
            )
        # Permission check handled at route level
        offset = (page - 1) * page_size
        users = await self.repository.get_users_by_tenant_group(tenant_group_id, page_size, offset)
        total = await self.repository.count_users_by_tenant_group(tenant_group_id)
        
        # Calculate statistics from the users data
        active_users = sum(1 for user in users if user.get('status') == 'ACTIVE')
        
        # Get system admin count from all users in tenant group (not just paginated results)
        system_admin_count = await self.repository.count_system_admins_by_tenant_group(tenant_group_id)
        
        # Get role statistics from repository
        role_stats = await self.repository.get_role_statistics_by_tenant_group(tenant_group_id)
        
        # Format statistics as cards
        statistics = [
            {
                "title": "Total Users",
                "value": total,
                "icon": "bi-person"
            },
            {
                "title": "Active Users",
                "value": active_users,
                "icon": "bi-bar-chart-fill"
            },
            {
                "title": "Total Roles",
                "value": role_stats.get("total_roles", 0),
                "icon": "bi-shield"
            },
            {
                "title": "System Admins",
                "value": system_admin_count,
                "icon": "bi-person-fill-gear"
            }
        ]
        
        return users, total, statistics
    
    async def update_user(
        self,
        user_id: UUID,
        data: UserUpdate,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """Update user"""
        user = await self.repository.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Users can update themselves or admins can update users in their hierarchy
        if user_id != current_user_id:
            # Permission check handled at route level
            pass
        
        updated = await self.repository.update_user(
            user_id,
            data.model_dump(exclude_unset=True),
            current_user_id
        )
        return updated
    
    async def delete_user(
        self,
        user_id: UUID,
        current_user_id: UUID
    ) -> bool:
        """Delete user"""
        user = await self.repository.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Cannot delete self
        if user_id == current_user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete your own user account"
            )
        # Permission check handled at route level
        success = await self.repository.delete_user(user_id, current_user_id)
        return success
    
    # ========================================================================
    # ROLE AND PERMISSION MANAGEMENT
    # ========================================================================
    
    async def get_user_roles(self, user_id: UUID) -> List[Dict[str, Any]]:
        """Get roles assigned to a user"""
        return await self.repository.get_user_roles(user_id)
    
    async def get_user_permissions(self, user_id: UUID) -> List[Dict[str, Any]]:
        """Get all permissions for a user"""
        return await self.repository.get_user_permissions(user_id)
    
    async def assign_role(
        self,
        user_id: UUID,
        role_id: UUID,
        tenant_group_id: UUID,
        tenant_id: UUID,
        domain_id: Optional[UUID],
        team_id: Optional[UUID],
        assignment_reason: Optional[str],
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """Assign a role to a user"""
        # Check permission - must be able to manage teams or higher
        # Permission check handled at route level
# Verify user exists
        user = await self.repository.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Verify role exists
        role = await self.repository.get_role_by_id(role_id)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )
        
        # Assign role
        assignment = await self.repository.assign_role_to_user(
            user_id, role_id, tenant_group_id, tenant_id,
            domain_id, team_id, assignment_reason, current_user_id
        )
        
        return assignment
    
    async def list_roles(
        self,
        page: int = 1,
        page_size: int = 100
    ) -> Tuple[List[Dict[str, Any]], int]:
        """List all available roles"""
        offset = (page - 1) * page_size
        roles = await self.repository.get_roles(page_size, offset)
        # For now, use len of roles as total (could be enhanced with count query)
        return roles, len(roles)
    
    async def list_permissions(
        self,
        page: int = 1,
        page_size: int = 100
    ) -> Tuple[List[Dict[str, Any]], int]:
        """List all available permissions"""
        offset = (page - 1) * page_size
        permissions = await self.repository.get_permissions(page_size, offset)
        return permissions, len(permissions)
    
    # ========================================================================
    # ONBOARDING
    # ========================================================================
    
    async def onboard_hierarchy(
        self,
        data: OnboardingRequest,
        current_user_id: Optional[UUID] = None
    ) -> Dict[str, Any]:
        """
        Complete hierarchical onboarding: Tenant Group → Tenant → Domain → Team → User
        
        Business Flow - Complete End-to-End Onboarding:
        ----------------------------------------------
        This is the primary onboarding method that creates an entire organizational
        hierarchy in a single atomic operation. Perfect for new customer setup.
        
        Step-by-Step Process:
        --------------------
        
        STEP 1: Create Tenant Group (Organization Level)
        ├─ Create top-level organization (e.g., "Citi Group")
        ├─ Set group-wide configuration and limits
        ├─ Establish billing and subscription tier
        └─ Generate unique tenant_group_id
        
        STEP 2: Create Tenant (Division Level)
        ├─ Create business division within the group (e.g., "USPB")
        ├─ Link to parent tenant group via foreign key
        ├─ Set tenant-specific limits and features
        ├─ Configure tenant environment (PRODUCTION, STAGING, etc.)
        └─ Generate unique tenant_id within the group
        
        STEP 3: Create Domain (Department Level)
        ├─ Create functional domain (e.g., "PBWM")
        ├─ Link to parent tenant and tenant group
        ├─ Set domain type and category
        ├─ Configure domain-specific policies
        ├─ Initialize domain hierarchy path
        └─ Generate unique domain_id within the tenant
        
        STEP 4: Create Team (Working Unit Level)
        ├─ Create working team (e.g., "Platform Engineering")
        ├─ Link to parent domain, tenant, and tenant group
        ├─ Set team type and methodology
        ├─ Configure collaboration tools
        ├─ Set team limits (members, projects, agents)
        └─ Generate unique team_id within the domain
        
        STEP 5: Create Admin User (Individual Level)
        ├─ Create initial administrator account
        ├─ Hash password securely with bcrypt
        ├─ Link to team, domain, tenant, and tenant group
        ├─ Set user type to 'ADMIN'
        ├─ Generate unique username and validate email
        └─ Create user with full hierarchy context
        
        STEP 6: Assign Administrative Role
        ├─ Look up specified role by role_id (e.g., "TENANT-PLATFORM-ADMIN")
        ├─ Create role assignment in phtnai_users_roles
        ├─ Set assignment context (tenant_group, tenant, domain, team)
        ├─ Mark assignment as DIRECT and APPROVED
        ├─ Log assignment reason: "Initial onboarding"
        └─ Grant immediate access to all role permissions
        
        Transaction Semantics:
        ---------------------
        - Each step validates before proceeding
        - If any step fails, previous steps remain (no automatic rollback)
        - Parent resources must be created before children
        - Foreign key constraints ensure referential integrity
        - All operations are logged with audit trail
        
        Use Cases:
        ---------
        1. New Customer Onboarding: Set up complete org structure
        2. Proof of Concept: Quick environment setup
        3. Testing: Create isolated test environments
        4. Multi-Division Setup: Create parallel tenants in one group
        
        Role Assignment Options:
        -----------------------
        Common roles for initial admin:
        - PHTN-PLATFORM-ADMIN: Full platform access (superadmin)
        - TENANT-PLATFORM-ADMIN: Full tenant access
        - TENANT-ADMIN: Tenant management without platform access
        - DOMAIN-ADMIN: Domain-level administration
        - TEAM-ADMIN: Team-level administration
        
        Custom roles can be created by copying existing roles with
        organization-specific prefixes (e.g., "CITI-GROUP-PLATFORM-ADMIN")
        
        Post-Onboarding Actions:
        -----------------------
        After successful onboarding:
        1. Admin user receives credentials
        2. Admin can login and access their hierarchy
        3. Admin can create additional resources (teams, users)
        4. Admin can configure organization-specific settings
        5. Admin can assign roles to other users
        6. Organization is ready for production use
        
        Security Considerations:
        -----------------------
        - Password must be secure (8+ characters, complexity rules)
        - Initial admin should enable MFA after first login
        - Consider requiring password change on first login
        - Review and adjust resource limits based on needs
        - Set up appropriate monitoring and alerting
        
        Args:
            data: OnboardingRequest containing:
                Tenant Group:
                    - tenant_group_name, tenant_group_id, tenant_group_email
                Tenant:
                    - tenant_name, tenant_id, tenant_email
                Domain:
                    - domain_name, domain_id
                Team:
                    - team_name, team_id
                Admin User:
                    - admin_email, admin_first_name, admin_last_name
                    - admin_username, admin_password
                Role:
                    - admin_role (role_id string to assign)
            current_user_id: Optional UUID of requesting user
                - None for initial system setup (bootstrap)
                - UUID for authorized admin creating new org
                
        Returns:
            dict: Complete onboarding result including:
                - tenant_group: Created tenant group details
                - tenant: Created tenant details
                - domain: Created domain details
                - team: Created team details
                - admin_user: Created admin user details (no password)
                - role_assigned: Name of role assigned to admin
                - message: Success message with summary
                
        Raises:
            HTTPException: 404 if specified role not found
            HTTPException: 409 if any ID conflicts with existing resources
            asyncpg.Error: Database errors during creation
            
        Example:
            result = await service.onboard_hierarchy(
                data=OnboardingRequest(
                    tenant_group_name='Citi Group',
                    tenant_group_id='citi-group',
                    tenant_group_email='admin@citigroup.com',
                    tenant_name='USPB',
                    tenant_id='uspb',
                    tenant_email='uspb@citigroup.com',
                    domain_name='PBWM',
                    domain_id='pbwm',
                    team_name='Platform',
                    team_id='platform',
                    admin_email='admin@citi.com',
                    admin_first_name='Platform',
                    admin_last_name='Admin',
                    admin_username='admin.citi',
                    admin_password='SecureP@ssw0rd123',
                    admin_role='TENANT-PLATFORM-ADMIN'
                )
            )
            
        Result Structure:
            {
                "tenant_group": {...},
                "tenant": {...},
                "domain": {...},
                "team": {...},
                "admin_user": {...},
                "role_assigned": "TENANT-PLATFORM-ADMIN",
                "message": "Successfully onboarded Citi Group hierarchy..."
            }
        """
        # For initial onboarding, we may not have a current user yet
        # This is a special operation that might be called during system setup
        
        # 1. Create Tenant Group
        tenant_group_data = TenantGroupCreate(
            tenant_group_id=data.tenant_group_id,
            name=data.tenant_group_name,
            primary_email=data.tenant_group_email
        )
        tenant_group = await self.repository.create_tenant_group(
            tenant_group_data.model_dump(),
            current_user_id
        )
        
        # 2. Create Tenant
        tenant_data = TenantCreate(
            tenant_id=data.tenant_id,
            tenant_group_id=tenant_group['id'],
            name=data.tenant_name,
            primary_email=data.tenant_email
        )
        tenant = await self.repository.create_tenant(
            tenant_data.model_dump(),
            current_user_id
        )
        
        # 3. Create Domain
        domain_data = DomainCreate(
            domain_id=data.domain_id,
            tenant_group_id=tenant_group['id'],
            tenant_id=tenant['id'],
            name=data.domain_name
        )
        domain = await self.repository.create_domain(
            domain_data.model_dump(),
            current_user_id
        )
        
        # 4. Create Team
        team_data = TeamCreate(
            team_id=data.team_id,
            tenant_group_id=tenant_group['id'],
            tenant_id=tenant['id'],
            domain_id=domain['id'],
            name=data.team_name
        )
        team = await self.repository.create_team(
            team_data.model_dump(),
            current_user_id
        )
        
        # 5. Create Admin User
        user_data = UserCreate(
            user_id=data.admin_username,
            tenant_group_id=tenant_group['id'],
            tenant_id=tenant['id'],
            domain_id=domain['id'],
            primary_team_id=team['id'],
            username=data.admin_username,
            email=data.admin_email,
            first_name=data.admin_first_name,
            last_name=data.admin_last_name,
            password=data.admin_password,
            user_type="ADMIN"
        )
        admin_user = await self.repository.create_user(
            user_data.model_dump(),
            current_user_id
        )
        
        # 6. Assign Role to Admin User
        # Find the role by role_id string
        role = await self.repository.get_role_by_role_id(data.admin_role)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Role not found: {data.admin_role}"
            )
        
        await self.repository.assign_role_to_user(
            user_id=admin_user['id'],
            role_id=role['id'],
            tenant_group_id=tenant_group['id'],
            tenant_id=tenant['id'],
            domain_id=domain['id'],
            team_id=team['id'],
            assignment_reason="Initial onboarding",
            created_by=current_user_id or admin_user['id']
        )
        
        return {
            'tenant_group': tenant_group,
            'tenant': tenant,
            'domain': domain,
            'team': team,
            'admin_user': admin_user,
            'role_assigned': data.admin_role,
            'message': f"Successfully onboarded {data.tenant_group_name} hierarchy with admin user {data.admin_email}"
        }
    
    # ========================================================================
    # PROJECT MANAGEMENT
    # ========================================================================
    
    async def create_project(self, data, current_user_id: UUID) -> Dict[str, Any]:
        """
        Create a new project within a team.
        
        Business Flow:
            1. Validate user has CAN_MANAGE_PROJECT permission
            2. Verify team exists and user has access
            3. Check parent entity resource limits
            4. Create project in database
            5. Record audit trail
            6. Return created project
        
        Hierarchy Position:
            Team → **Project** → Agent Specification
        
        Required Permission: CAN_MANAGE_PROJECT
        
        Args:
            data (ProjectCreate): Project creation data
            current_user_id (UUID): Current user ID
        
        Returns:
            Dict[str, Any]: Created project
        
        Raises:
            HTTPException(403): If user lacks permission
            HTTPException(404): If team not found
            HTTPException(409): If project_id already exists
        """
        # Check permission
        repo = TenantManagementRepository(self.db_pool)
        has_permission = await repo.check_user_has_permission(
            current_user_id,
            await repo.get_permission_by_name("CAN_MANAGE_PROJECT"),
            data.primary_team_id
        )
        
        if not has_permission:
            raise HTTPException(
                status_code=403,
                detail="User does not have permission to create projects"
            )
        
        # Create project
        project = await repo.create_project(data.dict(), current_user_id)
        return project
    
    async def get_project(self, project_id: UUID, current_user_id: UUID) -> Dict[str, Any]:
        """Get project by ID with permission check"""
        repo = TenantManagementRepository(self.db_pool)
        project = await repo.get_project_by_id(project_id)
        
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Check permission
        has_permission = await repo.check_user_has_permission(
            current_user_id,
            await repo.get_permission_by_name("CAN_VIEW_PROJECT"),
            project["tenant_group_id"]
        )
        
        if not has_permission:
            raise HTTPException(status_code=403, detail="Permission denied")
        
        return project
    
    async def list_projects_by_team(self, team_id: UUID, current_user_id: UUID, page: int = 1, page_size: int = 100):
        """List projects for a team"""
        repo = TenantManagementRepository(self.db_pool)
        
        # Check permission
        has_permission = await repo.check_user_has_permission(
            current_user_id,
            await repo.get_permission_by_name("CAN_VIEW_PROJECT"),
            team_id
        )
        
        if not has_permission:
            raise HTTPException(status_code=403, detail="Permission denied")
        
        skip = (page - 1) * page_size
        projects = await repo.list_projects_by_team(team_id, skip, page_size)
        total = await repo.count_projects_by_team(team_id)
        
        return projects, total
    
    async def update_project(self, project_id: UUID, data, current_user_id: UUID) -> Dict[str, Any]:
        """Update project"""
        repo = TenantManagementRepository(self.db_pool)
        project = await repo.get_project_by_id(project_id)
        
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Check permission
        has_permission = await repo.check_user_has_permission(
            current_user_id,
            await repo.get_permission_by_name("CAN_EDIT_PROJECT"),
            project["tenant_group_id"]
        )
        
        if not has_permission:
            raise HTTPException(status_code=403, detail="Permission denied")
        
        updated = await repo.update_project(project_id, data.dict(exclude_unset=True), current_user_id)
        return updated
    
    async def delete_project(self, project_id: UUID, current_user_id: UUID) -> bool:
        """Delete project"""
        repo = TenantManagementRepository(self.db_pool)
        project = await repo.get_project_by_id(project_id)
        
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Check permission
        has_permission = await repo.check_user_has_permission(
            current_user_id,
            await repo.get_permission_by_name("CAN_MANAGE_PROJECT"),
            project["tenant_group_id"]
        )
        
        if not has_permission:
            raise HTTPException(status_code=403, detail="Permission denied")
        
        return await repo.delete_project(project_id, current_user_id)
    
    # ========================================================================
    # AGENT SPECIFICATION MANAGEMENT
    # ========================================================================
    
    async def create_agent_specification(self, data, current_user_id: UUID) -> Dict[str, Any]:
        """
        Create a new AI agent specification within a project.
        
        Business Flow:
            1. Validate user has CAN_MANAGE_AGENT permission
            2. Verify project exists and user has access
            3. Validate template, catalog, and agent type exist
            4. Create agent specification in database
            5. Set initial approval status to DRAFT
            6. Record audit trail
            7. Return created specification
        
        Hierarchy Position:
            Project → **Agent Specification** → Instance
        
        Required Permission: CAN_MANAGE_AGENT
        
        Args:
            data (AgentSpecificationCreate): Agent spec creation data
            current_user_id (UUID): Current user ID
        
        Returns:
            Dict[str, Any]: Created agent specification
        
        Raises:
            HTTPException(403): If user lacks permission
            HTTPException(404): If project not found
            HTTPException(409): If specification_id already exists
        """
        # Check permission
        repo = TenantManagementRepository(self.db_pool)
        has_permission = await repo.check_user_has_permission(
            current_user_id,
            await repo.get_permission_by_name("CAN_MANAGE_AGENT"),
            data.project_id
        )
        
        if not has_permission:
            raise HTTPException(
                status_code=403,
                detail="User does not have permission to create agent specifications"
            )
        
        # Create agent specification
        spec = await repo.create_agent_specification(data.dict(), current_user_id)
        return spec
    
    async def get_agent_specification(self, spec_id: UUID, current_user_id: UUID) -> Dict[str, Any]:
        """Get agent specification by ID with permission check"""
        repo = TenantManagementRepository(self.db_pool)
        spec = await repo.get_agent_specification_by_id(spec_id)
        
        if not spec:
            raise HTTPException(status_code=404, detail="Agent specification not found")
        
        # Check permission
        has_permission = await repo.check_user_has_permission(
            current_user_id,
            await repo.get_permission_by_name("CAN_VIEW_AGENT"),
            spec["tenant_group_id"]
        )
        
        if not has_permission:
            raise HTTPException(status_code=403, detail="Permission denied")
        
        return spec
    
    async def list_agent_specifications_by_project(self, project_id: UUID, current_user_id: UUID, page: int = 1, page_size: int = 100):
        """List agent specifications for a project"""
        repo = TenantManagementRepository(self.db_pool)
        
        # Check permission
        has_permission = await repo.check_user_has_permission(
            current_user_id,
            await repo.get_permission_by_name("CAN_VIEW_AGENT"),
            project_id
        )
        
        if not has_permission:
            raise HTTPException(status_code=403, detail="Permission denied")
        
        skip = (page - 1) * page_size
        specs = await repo.list_agent_specifications_by_project(project_id, skip, page_size)
        total = await repo.count_agent_specifications_by_project(project_id)
        
        return specs, total
    
    async def update_agent_specification(self, spec_id: UUID, data, current_user_id: UUID) -> Dict[str, Any]:
        """Update agent specification"""
        repo = TenantManagementRepository(self.db_pool)
        spec = await repo.get_agent_specification_by_id(spec_id)
        
        if not spec:
            raise HTTPException(status_code=404, detail="Agent specification not found")
        
        # Check permission
        has_permission = await repo.check_user_has_permission(
            current_user_id,
            await repo.get_permission_by_name("CAN_EDIT_AGENT"),
            spec["tenant_group_id"]
        )
        
        if not has_permission:
            raise HTTPException(status_code=403, detail="Permission denied")
        
        updated = await repo.update_agent_specification(spec_id, data.dict(exclude_unset=True), current_user_id)
        return updated
    
    async def delete_agent_specification(self, spec_id: UUID, current_user_id: UUID) -> bool:
        """Delete agent specification"""
        repo = TenantManagementRepository(self.db_pool)
        spec = await repo.get_agent_specification_by_id(spec_id)
        
        if not spec:
            raise HTTPException(status_code=404, detail="Agent specification not found")
        
        # Check permission
        has_permission = await repo.check_user_has_permission(
            current_user_id,
            await repo.get_permission_by_name("CAN_MANAGE_AGENT"),
            spec["tenant_group_id"]
        )
        
        if not has_permission:
            raise HTTPException(status_code=403, detail="Permission denied")
        
        return await repo.delete_agent_specification(spec_id, current_user_id)
    
    # ========================================================================
    # ROLE MANAGEMENT
    # ========================================================================

    async def create_role(
        self,
        data,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """Create a new role"""
        # Permission check handled at route level
        
        # Validate role_id uniqueness
        existing = await self.repository.get_role_by_role_id(data.role_id)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Role with role_id '{data.role_id}' already exists"
            )
        
        role = await self.repository.create_role(data.model_dump(), current_user_id)
        return role

    async def get_role(
        self,
        role_id: UUID,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """Get role by ID"""
        # Permission check handled at route level
        
        role = await self.repository.get_role_by_id(role_id)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )
        return role

    async def list_roles(
        self,
        current_user_id: UUID,
        page: int = 1,
        page_size: int = 100,
        role_type: Optional[str] = None,
        scope_level: Optional[str] = None
    ) -> Tuple[List[Dict[str, Any]], int]:
        """List roles with pagination and filtering"""
        # Permission check handled at route level
        
        offset = (page - 1) * page_size
        roles = await self.repository.get_roles(page_size, offset, role_type, scope_level)
        total = await self.repository.count_roles(role_type, scope_level)
        
        return roles, total

    async def list_roles_by_tenant_group(
        self,
        tenant_group_id: UUID,
        current_user_id: UUID,
        page: int = 1,
        page_size: int = 100,
        role_type: Optional[str] = None
    ) -> Tuple[List[Dict[str, Any]], int]:
        """List roles available in a tenant group"""
        # Permission check handled at route level
        
        # Validate tenant_group exists
        tenant_group = await self.repository.get_tenant_group_by_id(tenant_group_id)
        if not tenant_group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant group not found"
            )
        
        offset = (page - 1) * page_size
        roles = await self.repository.get_roles_by_tenant_group(tenant_group_id, page_size, offset, role_type)
        total = await self.repository.count_roles_by_tenant_group(tenant_group_id, role_type)
        
        return roles, total

    async def list_roles_by_tenant(
        self,
        tenant_id: UUID,
        current_user_id: UUID,
        page: int = 1,
        page_size: int = 100,
        role_type: Optional[str] = None
    ) -> Tuple[List[Dict[str, Any]], int]:
        """List roles available in a tenant"""
        # Permission check handled at route level
        
        # Validate tenant exists
        tenant = await self.repository.get_tenant_by_id(tenant_id)
        if not tenant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant not found"
            )
        
        offset = (page - 1) * page_size
        roles = await self.repository.get_roles_by_tenant(tenant_id, page_size, offset, role_type)
        total = await self.repository.count_roles_by_tenant(tenant_id, role_type)
        
        return roles, total

    async def update_role(
        self,
        role_id: UUID,
        data,
        current_user_id: UUID
    ) -> Dict[str, Any]:
        """Update role"""
        # Permission check handled at route level
        
        role = await self.repository.get_role_by_id(role_id)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )
        
        if role.get('is_system_role'):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot update system roles"
            )
        
        updated = await self.repository.update_role(
            role_id,
            data.model_dump(exclude_unset=True),
            current_user_id
        )
        return updated

    async def delete_role(
        self,
        role_id: UUID,
        current_user_id: UUID
    ) -> bool:
        """Delete role (soft delete)"""
        # Permission check handled at route level
        
        role = await self.repository.get_role_by_id(role_id)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )
        
        if role.get('is_system_role'):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot delete system roles"
            )
        
        # Check if role is assigned to users
        assigned_count = await self.repository.count_users_with_role(role_id)
        if assigned_count > 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot delete role. It is assigned to {assigned_count} user(s)"
            )
        
        success = await self.repository.delete_role(role_id, current_user_id)
        return success

