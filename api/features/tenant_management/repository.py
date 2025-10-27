"""
Repository Layer for Hierarchical Tenant Management with RBAC

This module implements the data access layer for a multi-level tenant hierarchy system
with role-based access control. It provides CRUD operations for all hierarchy levels
and manages the relationships between them.

Architecture:
    Five-Level Hierarchy:
    ┌──────────────────┐
    │  Tenant Group    │  Level 1: Top-level organization (e.g., "Citi Group")
    └────────┬─────────┘
             │ contains
    ┌────────▼─────────┐
    │     Tenant       │  Level 2: Business division (e.g., "USPB")
    └────────┬─────────┘
             │ contains
    ┌────────▼─────────┐
    │     Domain       │  Level 3: Department (e.g., "PBWM")
    └────────┬─────────┘
             │ contains
    ┌────────▼─────────┐
    │      Team        │  Level 4: Working unit (e.g., "Platform Team")
    └────────┬─────────┘
             │ contains
    ┌────────▼─────────┐
    │      User        │  Level 5: Individual team member
    └──────────────────┘

Database Tables:
    - phtnai_tenant_group: Top-level organizations
    - phtnai_tenant: Business divisions within tenant groups
    - phtnai_domain: Departments within tenants
    - phtnai_team: Working units within domains
    - phtnai_users: Individual users within teams
    - phtnai_roles: Role definitions with hierarchical scope
    - phtnai_permissions: Granular permissions
    - phtnai_users_roles: User-role assignments with context
    - phtnai_roles_permissions: Role-permission mappings

Key Features:
    1. **Soft Delete**: All entities support soft deletion (deleted_at timestamp)
    2. **Audit Trail**: Automatic tracking of created_by, updated_by, deleted_by
    3. **Versioning**: Optimistic locking with version numbers
    4. **Pagination**: Efficient list operations with skip/limit
    5. **Security**: Password hashing with bcrypt (cost factor 12)
    6. **Context-Aware**: Operations respect hierarchical boundaries
    7. **Resource Limits**: Enforces parent-defined limits
    8. **Flexible Queries**: Support for filtering, counting, existence checks

Security Considerations:
    - All sensitive data (passwords) are hashed before storage
    - Queries filter out soft-deleted records by default
    - Foreign key constraints maintain referential integrity
    - UUID primary keys prevent enumeration attacks

Performance:
    - Uses connection pooling for efficient database access
    - Indexed foreign keys for fast relationship queries
    - Prepared statement support via asyncpg
    - Batch operations for role/permission lookups

Example Usage:
    ```python
    # Initialize repository with connection pool
    repo = TenantManagementRepository(db_pool)
    
    # Create a tenant group
    tenant_group = await repo.create_tenant_group({
        "tenant_group_id": "citi-group",
        "name": "Citi Group",
        "primary_email": "admin@citigroup.com"
    }, created_by=admin_user_id)
    
    # Create a tenant under the group
    tenant = await repo.create_tenant({
        "tenant_id": "uspb",
        "name": "USPB",
        "tenant_group_id": tenant_group["id"],
        "primary_email": "uspb@citigroup.com"
    }, created_by=admin_user_id)
    ```

Author: PHTN AI Platform Team
Version: 1.0.0
"""
import asyncpg
import json
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime
import bcrypt


class TenantManagementRepository:
    """
    Repository for hierarchical tenant management and RBAC operations.
    
    This class provides database access methods for all tenant hierarchy levels,
    user management, role-based access control, and permission management.
    It abstracts the complexity of database interactions and provides a clean
    interface for the service layer.
    
    Responsibilities:
        1. Execute CRUD operations for all hierarchy levels
        2. Manage user authentication data (password hashing/verification)
        3. Handle role and permission assignments
        4. Enforce soft delete patterns
        5. Maintain audit trails
        6. Support pagination and filtering
        7. Perform relationship queries across hierarchy
    
    Design Patterns:
        - Repository Pattern: Abstracts data access logic
        - Connection Pooling: Efficient database connection management
        - Async/Await: Non-blocking I/O operations
        - Parameterized Queries: SQL injection prevention
    
    Thread Safety:
        - Thread-safe when using asyncpg connection pool
        - Each operation acquires a connection from the pool
        - Connections are automatically returned after use
    
    Attributes:
        db_pool (asyncpg.Pool): PostgreSQL connection pool for database operations
    
    Example:
        ```python
        # Create repository instance
        async with get_db_pool() as pool:
            repo = TenantManagementRepository(pool)
            
            # Perform operations
            user = await repo.get_user_by_id(user_id)
            roles = await repo.get_user_roles(user_id)
        ```
    """
    
    def __init__(self, db_pool: asyncpg.Pool):
        """
        Initialize the repository with a database connection pool.
        
        Args:
            db_pool (asyncpg.Pool): PostgreSQL connection pool configured with
                appropriate timeouts, min/max connections, and command timeout settings.
        
        Example:
            ```python
            pool = await asyncpg.create_pool(
                dsn="postgresql://user:pass@localhost/dbname",
                min_size=10,
                max_size=100,
                command_timeout=60
            )
            repo = TenantManagementRepository(pool)
            ```
        """
        self.db_pool = db_pool
    
    # ========================================================================
    # TENANT GROUP OPERATIONS
    # ========================================================================
    
    async def create_tenant_group(self, data: Dict[str, Any], created_by: Optional[UUID] = None) -> Dict[str, Any]:
        """
        Create a new tenant group (top-level organization).
        
        Business Flow:
            1. Validate tenant_group_id uniqueness
            2. Insert record with all provided attributes
            3. Set default values for optional fields
            4. Record audit trail (created_by)
            5. Return complete tenant group data
        
        Tenant Group Characteristics:
            - Top of the organizational hierarchy
            - Can contain multiple tenants
            - Defines resource limits for child tenants
            - Has subscription tier and billing settings
            - Industry and size categorization
        
        Args:
            data (Dict[str, Any]): Tenant group attributes including:
                - tenant_group_id (str): Unique identifier
                - name (str): Organization name
                - primary_email (str): Contact email
                - max_tenants (int): Maximum allowed tenants
                - max_users_per_tenant (int): User limit per tenant
                - max_agents_per_tenant (int): Agent limit per tenant
                - subscription_tier (str): Billing tier (BASIC, PRO, ENTERPRISE)
                - Optional: display_name, description, industry, etc.
            created_by (Optional[UUID]): User ID who created this tenant group
        
        Returns:
            Dict[str, Any]: Created tenant group with all fields including:
                - id (UUID): Primary key
                - created_at (datetime): Creation timestamp
                - version (int): Optimistic locking version
        
        Raises:
            asyncpg.UniqueViolationError: If tenant_group_id already exists
            asyncpg.ForeignKeyViolationError: If created_by user doesn't exist
        
        Example:
            ```python
            tenant_group = await repo.create_tenant_group({
                "tenant_group_id": "citi-group",
                "name": "Citi Group",
                "display_name": "Citigroup Inc.",
                "primary_email": "admin@citigroup.com",
                "industry": "FINANCIAL_SERVICES",
                "size_category": "LARGE_ENTERPRISE",
                "max_tenants": 50,
                "max_users_per_tenant": 500,
                "subscription_tier": "ENTERPRISE"
            }, created_by=admin_id)
            
            # Result includes generated fields
            assert tenant_group["id"] is not None
            assert tenant_group["status"] == "ACTIVE"
            ```
        """
        query = """
            INSERT INTO phtnai_tenant_group (
                tenant_group_id, name, display_name, description, group_type,
                industry, size_category, primary_email, primary_phone, website,
                max_tenants, max_users_per_tenant, max_agents_per_tenant,
                features, settings, status, subscription_tier, created_by
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18)
            RETURNING id, tenant_group_id, name, display_name, description, group_type,
                      primary_email, max_tenants, max_users_per_tenant, max_agents_per_tenant,
                      features, settings, status, subscription_tier, created_at, updated_at, version
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(
                query,
                data.get("tenant_group_id"),
                data.get("name"),
                data.get("display_name"),
                data.get("description"),
                data.get("group_type", "ENTERPRISE"),
                data.get("industry"),
                data.get("size_category"),
                data.get("primary_email"),
                data.get("primary_phone"),
                data.get("website"),
                data.get("max_tenants", 10),
                data.get("max_users_per_tenant", 100),
                data.get("max_agents_per_tenant", 50),
                data.get("features", {}),
                data.get("settings", {}),
                data.get("status", "ACTIVE"),
                data.get("subscription_tier", "BASIC"),
                created_by
            )
            return dict(row) if row else None
    
    async def get_tenant_group_by_id(self, tenant_group_id: UUID) -> Optional[Dict[str, Any]]:
        """Get tenant group by ID"""
        query = """
            SELECT id, tenant_group_id, name, display_name, description, group_type,
                   industry, size_category, primary_email, primary_phone, website,
                   max_tenants, max_users_per_tenant, max_agents_per_tenant,
                   features, settings, status, subscription_tier,
                   created_at, updated_at, version
            FROM phtnai_tenant_group
            WHERE id = $1 AND is_deleted = FALSE
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, tenant_group_id)
            return dict(row) if row else None
    
    async def get_tenant_groups(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get all tenant groups"""
        query = """
            SELECT id, tenant_group_id, name, display_name, description, group_type,
                   primary_email, max_tenants, status, subscription_tier,
                   created_at, updated_at, version
            FROM phtnai_tenant_group
            WHERE is_deleted = FALSE
            ORDER BY created_at DESC
            LIMIT $1 OFFSET $2
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, limit, offset)
            return [dict(row) for row in rows]
    
    async def update_tenant_group(self, tenant_group_id: UUID, data: Dict[str, Any], updated_by: Optional[UUID] = None) -> Optional[Dict[str, Any]]:
        """Update tenant group"""
        # Build dynamic update query
        update_fields = []
        values = []
        param_count = 1
        
        for key, value in data.items():
            if value is not None:
                update_fields.append(f"{key} = ${param_count}")
                values.append(value)
                param_count += 1
        
        if not update_fields:
            return await self.get_tenant_group_by_id(tenant_group_id)
        
        update_fields.append(f"updated_by = ${param_count}")
        values.append(updated_by)
        param_count += 1
        
        values.append(tenant_group_id)
        
        query = f"""
            UPDATE phtnai_tenant_group
            SET {', '.join(update_fields)}
            WHERE id = ${param_count} AND is_deleted = FALSE
            RETURNING id, tenant_group_id, name, display_name, description, group_type,
                      primary_email, max_tenants, status, subscription_tier,
                      created_at, updated_at, version
        """
        
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, *values)
            return dict(row) if row else None
    
    async def delete_tenant_group(self, tenant_group_id: UUID, deleted_by: Optional[UUID] = None) -> bool:
        """Soft delete tenant group"""
        query = """
            UPDATE phtnai_tenant_group
            SET is_deleted = TRUE, deleted_at = CURRENT_TIMESTAMP, deleted_by = $2
            WHERE id = $1 AND is_deleted = FALSE
            RETURNING id
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, tenant_group_id, deleted_by)
            return row is not None
    
    async def count_tenant_groups(self) -> int:
        """Count total tenant groups"""
        query = "SELECT COUNT(*) FROM phtnai_tenant_group WHERE is_deleted = FALSE"
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query)
    
    # ========================================================================
    # TENANT OPERATIONS
    # ========================================================================
    
    async def create_tenant(self, data: Dict[str, Any], created_by: Optional[UUID] = None) -> Dict[str, str]:
        """
        Create a new tenant - Based on TenantBase schema fields only
        
        Only inserts columns that are in TenantBase schema:
        - Basic tenant info: tenant_group_id, name, display_name, description
        - Tenant configuration: environment  
        - Resource limits: max_users, max_agents
        - Enhanced settings: budget, region, isolation_settings (stored in settings JSONB)
        
        Returns:
            Dict with success message instead of full tenant data
        """
        # Prepare enhanced settings with new fields
        settings = data.get("settings", {}).copy()
        
        # Store budget in settings if provided
        if data.get("budget") is not None:
            settings["budget"] = data.get("budget")
            
        # Store region in settings if provided
        if data.get("region") is not None:
            settings["region"] = data.get("region")
            
        # Store isolation_settings in settings if provided
        if data.get("isolation_settings") is not None:
            # Convert Pydantic model to dict if needed
            isolation_settings = data.get("isolation_settings")
            if hasattr(isolation_settings, 'model_dump'):
                settings["isolation_settings"] = isolation_settings.model_dump()
            elif isinstance(isolation_settings, dict):
                settings["isolation_settings"] = isolation_settings
        
        query = """
            INSERT INTO phtnai_tenant (
                tenant_id, tenant_group_id, name, display_name, description,
                environment, primary_email, max_users, max_agents, settings
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
        """
        async with self.db_pool.acquire() as conn:
            await conn.execute(
                query,
                data.get("tenant_id"),
                data.get("tenant_group_id"),
                data.get("name"),
                data.get("display_name"),
                data.get("description"),
                data.get("environment", "PRODUCTION"),
                data.get("primary_email","admin@phtn.com"),
                data.get("max_users", 100),
                data.get("max_agents", 50),
                json.dumps(settings) if settings else "{}"
            )
            
            # Return success message instead of tenant data
            return {"message": "Tenant created successfully", "status": "success"}
    
    async def get_tenant_by_id(self, tenant_id: UUID) -> Optional[Dict[str, Any]]:
        """
        Get tenant by ID - Enhanced to extract additional fields from settings
        
        Extracts budget, region, and isolation_settings from the settings JSONB
        column and adds them to the top-level response for API consistency.
        """
        query = """
            SELECT id, tenant_id, tenant_group_id, name, display_name,
                   tenant_type, environment, primary_email, max_users, max_agents,
                   settings, created_at, updated_at, version
            FROM phtnai_tenant
            WHERE id = $1 AND is_deleted = FALSE
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, tenant_id)
            if row:
                result = dict(row)
                stored_settings = result.get("settings", {})
                
                # Parse settings JSONB if it's a string
                if isinstance(stored_settings, str):
                    import json
                    try:
                        stored_settings = json.loads(stored_settings)
                    except:
                        stored_settings = {}
                
                # Extract enhanced fields from settings for API response
                if "budget" in stored_settings:
                    result["budget"] = stored_settings["budget"]
                    
                if "region" in stored_settings:
                    result["region"] = stored_settings["region"]
                    
                if "isolation_settings" in stored_settings:
                    result["isolation_settings"] = stored_settings["isolation_settings"]
                    
                return result
            return None
    
    async def get_tenants_by_group(self, tenant_group_id: UUID, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """
        Get tenants by tenant group - Enhanced to include additional fields
        
        Returns tenant list with enhanced fields extracted from settings JSONB
        for consistent API responses.
        """
        query = """
            SELECT id, tenant_id, tenant_group_id, name, display_name,
                   tenant_type, environment, primary_email, max_users, max_agents,
                   settings, created_at, updated_at
            FROM phtnai_tenant
            WHERE tenant_group_id = $1 AND is_deleted = FALSE
            ORDER BY created_at DESC
            LIMIT $2 OFFSET $3
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, tenant_group_id, limit, offset)
            results = []
            
            for row in rows:
                result = dict(row)
                stored_settings = result.get("settings", {})
                
                # Parse settings JSONB if it's a string
                if isinstance(stored_settings, str):
                    import json
                    try:
                        stored_settings = json.loads(stored_settings)
                    except:
                        stored_settings = {}
                
                # Extract enhanced fields from settings for API response
                if "budget" in stored_settings:
                    result["budget"] = stored_settings["budget"]
                    
                if "region" in stored_settings:
                    result["region"] = stored_settings["region"]
                    
                if "isolation_settings" in stored_settings:
                    result["isolation_settings"] = stored_settings["isolation_settings"]
                    
                results.append(result)
                
            return results

    async def get_tenants_by_group_with_metrics(self, tenant_group_id: UUID, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """
        Get tenants by tenant group with metrics for dashboard display
        
        Returns tenant list with:
        - Basic tenant info
        - User count from phtnai_users table
        - Agent count (placeholder for now)
        - Spend amount (placeholder for now) 
        - Enhanced fields from settings JSONB
        """
        query = """
            SELECT t.id, t.tenant_id, t.tenant_group_id, t.name, t.display_name,
                   t.tenant_type, t.environment, t.primary_email, t.max_users, t.max_agents,
                   t.settings, t.status, t.created_at, t.updated_at,
                   COALESCE(user_counts.user_count, 0) as user_count,
                   0 as agent_count,  -- Placeholder for agent count
                   0 as spend_amount  -- Placeholder for spend tracking
            FROM phtnai_tenant t
            LEFT JOIN (
                SELECT tenant_id, COUNT(*) as user_count
                FROM phtnai_users
                WHERE is_deleted = FALSE
                GROUP BY tenant_id
            ) user_counts ON t.id = user_counts.tenant_id
            WHERE t.tenant_group_id = $1 AND t.is_deleted = FALSE
            ORDER BY t.created_at DESC
            LIMIT $2 OFFSET $3
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, tenant_group_id, limit, offset)
            results = []
            
            for row in rows:
                result = dict(row)
                stored_settings = result.get("settings", {})
                
                # Parse settings JSONB if it's a string
                if isinstance(stored_settings, str):
                    import json
                    try:
                        stored_settings = json.loads(stored_settings)
                    except:
                        stored_settings = {}
                
                # Extract enhanced fields from settings for API response
                if "budget" in stored_settings:
                    result["budget"] = stored_settings["budget"]
                    
                if "region" in stored_settings:
                    result["region"] = stored_settings["region"]
                    
                if "isolation_settings" in stored_settings:
                    result["isolation_settings"] = stored_settings["isolation_settings"]
                
                # Add settings back to result for service layer access
                result["settings"] = stored_settings
                    
                results.append(result)
                
            return results
    
    async def update_tenant(self, tenant_id: UUID, data: Dict[str, Any], updated_by: Optional[UUID] = None) -> Optional[Dict[str, Any]]:
        """
        Update tenant - Enhanced to handle production request format fields
        
        Handles both standard database fields and enhanced fields that are
        stored in the settings JSONB column (budget, region, isolation_settings).
        """
        # Get current tenant to merge settings
        current_tenant = await self.get_tenant_by_id(tenant_id)
        if not current_tenant:
            return None
            
        # Prepare enhanced settings by merging with existing settings
        current_settings = current_tenant.get("settings", {})
        
        # Parse settings JSONB if it's a string (from get_tenant_by_id)
        if isinstance(current_settings, str):
            import json
            try:
                current_settings = json.loads(current_settings)
            except:
                current_settings = {}
        enhanced_fields = ["budget", "region", "isolation_settings"]
        
        # Extract enhanced fields and update settings
        for field in enhanced_fields:
            if field in data:
                if data[field] is not None:
                    # Convert Pydantic model to dict if needed
                    if field == "isolation_settings" and hasattr(data[field], 'model_dump'):
                        current_settings[field] = data[field].model_dump()
                    else:
                        current_settings[field] = data[field]
                else:
                    # Remove field if explicitly set to None
                    current_settings.pop(field, None)
        
        # Prepare standard update fields (excluding enhanced fields)
        standard_data = {k: v for k, v in data.items() if k not in enhanced_fields}
        
        # Add merged settings to standard data
        if any(field in data for field in enhanced_fields):
            standard_data["settings"] = json.dumps(current_settings)
        
        update_fields = []
        values = []
        param_count = 1
        
        for key, value in standard_data.items():
            if value is not None:
                update_fields.append(f"{key} = ${param_count}")
                values.append(value)
                param_count += 1
        
        if not update_fields:
            return await self.get_tenant_by_id(tenant_id)
        
        update_fields.append(f"updated_by = ${param_count}")
        values.append(updated_by)
        param_count += 1
        
        values.append(tenant_id)
        
        query = f"""
            UPDATE phtnai_tenant
            SET {', '.join(update_fields)}
            WHERE id = ${param_count} AND is_deleted = FALSE
            RETURNING id, tenant_id, tenant_group_id, name, display_name,
                      tenant_type, environment, primary_email, max_users, max_agents,
                      settings, created_at, updated_at, version
        """
        
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, *values)
            if row:
                result = dict(row)
                stored_settings = result.get("settings", {})
                
                # Parse settings JSONB if it's a string
                if isinstance(stored_settings, str):
                    import json
                    try:
                        stored_settings = json.loads(stored_settings)
                    except:
                        stored_settings = {}
                
                # Extract enhanced fields from settings for API response
                if "budget" in stored_settings:
                    result["budget"] = stored_settings["budget"]
                    
                if "region" in stored_settings:
                    result["region"] = stored_settings["region"]
                    
                if "isolation_settings" in stored_settings:
                    result["isolation_settings"] = stored_settings["isolation_settings"]
                    
                return result
            return None
    
    async def delete_tenant(self, tenant_id: UUID, deleted_by: Optional[UUID] = None) -> bool:
        """Soft delete tenant"""
        query = """
            UPDATE phtnai_tenant
            SET is_deleted = TRUE, deleted_at = CURRENT_TIMESTAMP, deleted_by = $2
            WHERE id = $1 AND is_deleted = FALSE
            RETURNING id
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, tenant_id, deleted_by)
            return row is not None
    
    async def count_tenants_by_group(self, tenant_group_id: UUID) -> int:
        """Count tenants in a tenant group"""
        query = "SELECT COUNT(*) FROM phtnai_tenant WHERE tenant_group_id = $1 AND is_deleted = FALSE"
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, tenant_group_id)

    async def get_tenant_group_statistics(self, tenant_group_id: UUID) -> Dict[str, int]:
        """
        Get comprehensive statistics for a tenant group
        
        Returns statistics including:
        - total_tenants: Total count of tenants in the group
        - active_environments: Count of tenants with ACTIVE status
        - total_users: Total count of users across all tenants in the group
        - health_issues: Count of tenants with potential health issues
        """
        async with self.db_pool.acquire() as conn:
            # Get total tenant count
            total_tenants = await conn.fetchval(
                "SELECT COUNT(*) FROM phtnai_tenant WHERE tenant_group_id = $1 AND is_deleted = FALSE",
                tenant_group_id
            )
            
            # Get active environments count
            active_environments = await conn.fetchval(
                "SELECT COUNT(*) FROM phtnai_tenant WHERE tenant_group_id = $1 AND is_deleted = FALSE AND status = 'ACTIVE'",
                tenant_group_id
            )
            
            # Get total users count across all tenants in the group
            total_users = await conn.fetchval(
                """SELECT COUNT(*) FROM phtnai_users u
                   JOIN phtnai_tenant t ON u.tenant_id = t.id
                   WHERE t.tenant_group_id = $1 AND u.is_deleted = FALSE AND t.is_deleted = FALSE""",
                tenant_group_id
            )
            
            # Get health issues count (inactive tenants or old updated_at)
            health_issues = await conn.fetchval(
                """SELECT COUNT(*) FROM phtnai_tenant 
                   WHERE tenant_group_id = $1 AND is_deleted = FALSE 
                   AND (status != 'ACTIVE' OR updated_at < NOW() - INTERVAL '24 hours')""",
                tenant_group_id
            )
            
            return {
                'total_tenants': total_tenants or 0,
                'active_environments': active_environments or 0,
                'total_users': total_users or 0,
                'health_issues': health_issues or 0
            }
    
    # ========================================================================
    # DOMAIN OPERATIONS
    # ========================================================================
    
    async def create_domain(self, data: Dict[str, Any], created_by: Optional[UUID] = None) -> Dict[str, Any]:
        """Create a new domain"""
        query = """
            INSERT INTO phtnai_domain (
                domain_id, tenant_group_id, tenant_id, name, display_name, description,
                domain_type, category, subcategory, max_teams, max_users,
                max_projects, max_agents, domain_settings, status, created_by
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16)
            RETURNING id, domain_id, tenant_group_id, tenant_id, name, display_name,
                      description, domain_type, category, max_teams, max_users,
                      max_projects, max_agents, domain_settings, domain_level, domain_path,
                      status, created_at, updated_at, version
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(
                query,
                data.get("domain_id"),
                data.get("tenant_group_id"),
                data.get("tenant_id"),
                data.get("name"),
                data.get("display_name"),
                data.get("description"),
                data.get("domain_type", "BUSINESS"),
                data.get("category"),
                data.get("subcategory"),
                data.get("max_teams", 10),
                data.get("max_users", 100),
                data.get("max_projects", 50),
                data.get("max_agents", 20),
                data.get("domain_settings", {}),
                data.get("status", "ACTIVE"),
                created_by
            )
            if row:
                domain_dict = dict(row)
                # Parse JSONB fields if they're strings
                if isinstance(domain_dict.get('domain_settings'), str):
                    domain_dict['domain_settings'] = json.loads(domain_dict['domain_settings'])
                return domain_dict
            return None
    
    async def get_domain_by_id(self, domain_id: UUID) -> Optional[Dict[str, Any]]:
        """Get domain by ID"""
        query = """
            SELECT id, domain_id, tenant_group_id, tenant_id, name, display_name,
                   description, domain_type, category, subcategory, max_teams,
                   max_users, max_projects, max_agents, domain_settings,
                   domain_level, domain_path, status, created_at, updated_at, version
            FROM phtnai_domain
            WHERE id = $1 AND is_deleted = FALSE
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, domain_id)
            if row:
                domain_dict = dict(row)
                # Parse JSONB fields if they're strings
                if isinstance(domain_dict.get('domain_settings'), str):
                    domain_dict['domain_settings'] = json.loads(domain_dict['domain_settings'])
                return domain_dict
            return None
    
    async def get_domains_by_tenant(self, tenant_id: UUID, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get domains by tenant"""
        query = """
            SELECT id, domain_id, tenant_group_id, tenant_id, name, display_name,
                   description, domain_type, category, subcategory, max_teams,
                   max_users, max_projects, max_agents, domain_settings,
                   domain_level, domain_path, status, created_at, updated_at, version
            FROM phtnai_domain
            WHERE tenant_id = $1 AND is_deleted = FALSE
            ORDER BY created_at DESC
            LIMIT $2 OFFSET $3
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, tenant_id, limit, offset)
            result = []
            for row in rows:
                domain_dict = dict(row)
                # Parse JSONB fields if they're strings
                if isinstance(domain_dict.get('domain_settings'), str):
                    domain_dict['domain_settings'] = json.loads(domain_dict['domain_settings'])
                result.append(domain_dict)
            return result
    
    async def update_domain(self, domain_id: UUID, data: Dict[str, Any], updated_by: Optional[UUID] = None) -> Optional[Dict[str, Any]]:
        """Update domain"""
        update_fields = []
        values = []
        param_count = 1
        
        for key, value in data.items():
            if value is not None:
                update_fields.append(f"{key} = ${param_count}")
                values.append(value)
                param_count += 1
        
        if not update_fields:
            return await self.get_domain_by_id(domain_id)
        
        update_fields.append(f"updated_by = ${param_count}")
        values.append(updated_by)
        param_count += 1
        
        values.append(domain_id)
        
        query = f"""
            UPDATE phtnai_domain
            SET {', '.join(update_fields)}
            WHERE id = ${param_count} AND is_deleted = FALSE
            RETURNING id, domain_id, tenant_group_id, tenant_id, name, display_name,
                      description, domain_type, category, subcategory, max_teams,
                      max_users, max_projects, max_agents, domain_settings,
                      domain_level, domain_path, status, created_at, updated_at, version
        """
        
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, *values)
            if row:
                domain_dict = dict(row)
                # Parse JSONB fields if they're strings
                if isinstance(domain_dict.get('domain_settings'), str):
                    domain_dict['domain_settings'] = json.loads(domain_dict['domain_settings'])
                return domain_dict
            return None
    
    async def delete_domain(self, domain_id: UUID, deleted_by: Optional[UUID] = None) -> bool:
        """Soft delete domain"""
        query = """
            UPDATE phtnai_domain
            SET is_deleted = TRUE, deleted_at = CURRENT_TIMESTAMP, deleted_by = $2
            WHERE id = $1 AND is_deleted = FALSE
            RETURNING id
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, domain_id, deleted_by)
            return row is not None
    
    async def count_domains_by_tenant(self, tenant_id: UUID) -> int:
        """Count domains in a tenant"""
        query = "SELECT COUNT(*) FROM phtnai_domain WHERE tenant_id = $1 AND is_deleted = FALSE"
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, tenant_id)
    
    async def get_domains_by_tenant_group(self, tenant_group_id: UUID, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get domains by tenant group"""
        query = """
            SELECT id, domain_id, tenant_group_id, tenant_id, name, display_name,
                   description, domain_type, category, subcategory, max_teams,
                   max_users, max_projects, max_agents, domain_settings,
                   domain_level, domain_path, status, created_at, updated_at, version
            FROM phtnai_domain
            WHERE tenant_group_id = $1 AND is_deleted = FALSE
            ORDER BY created_at DESC
            LIMIT $2 OFFSET $3
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, tenant_group_id, limit, offset)
            result = []
            for row in rows:
                domain_dict = dict(row)
                # Parse JSONB fields if they're strings
                if isinstance(domain_dict.get('domain_settings'), str):
                    domain_dict['domain_settings'] = json.loads(domain_dict['domain_settings'])
                result.append(domain_dict)
            return result
    
    async def count_domains_by_tenant_group(self, tenant_group_id: UUID) -> int:
        """Count domains in a tenant group"""
        query = "SELECT COUNT(*) FROM phtnai_domain WHERE tenant_group_id = $1 AND is_deleted = FALSE"
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, tenant_group_id)
    
    # ========================================================================
    # TEAM OPERATIONS
    # ========================================================================
    
    async def create_team(self, data: Dict[str, Any], created_by: Optional[UUID] = None) -> Dict[str, Any]:
        """Create a new team"""
        query = """
            INSERT INTO phtnai_team (
                team_id, tenant_group_id, tenant_id, domain_id, name, display_name,
                description, team_type, team_size_category, specialty, primary_email,
                max_members, max_projects, max_agents, team_settings, status, created_by
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17)
            RETURNING id, team_id, tenant_group_id, tenant_id, domain_id, name,
                      display_name, description, team_type, team_size_category,
                      specialty, primary_email, max_members, max_projects, max_agents,
                      team_settings, team_level, status, created_at, updated_at, version
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(
                query,
                data.get("team_id"),
                data.get("tenant_group_id"),
                data.get("tenant_id"),
                data.get("domain_id"),
                data.get("name"),
                data.get("display_name"),
                data.get("description"),
                data.get("team_type", "FUNCTIONAL"),
                data.get("team_size_category", "SMALL"),
                data.get("specialty"),
                data.get("primary_email"),
                data.get("max_members", 20),
                data.get("max_projects", 10),
                data.get("max_agents", 5),
                data.get("team_settings", {}),
                data.get("status", "ACTIVE"),
                created_by
            )
            return dict(row) if row else None
    
    async def get_team_by_id(self, team_id: UUID) -> Optional[Dict[str, Any]]:
        """Get team by ID"""
        query = """
            SELECT id, team_id, tenant_group_id, tenant_id, domain_id, name,
                   display_name, description, team_type, team_size_category,
                   specialty, primary_email, max_members, max_projects, max_agents,
                   team_settings, team_level, status, created_at, updated_at, version
            FROM phtnai_team
            WHERE id = $1 AND is_deleted = FALSE
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, team_id)
            if row:
                team_dict = dict(row)
                # Parse JSONB fields if they're strings
                if isinstance(team_dict.get('team_settings'), str):
                    team_dict['team_settings'] = json.loads(team_dict['team_settings'])
                return team_dict
            return None
    
    async def get_teams_by_domain(self, domain_id: UUID, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get teams by domain"""
        query = """
            SELECT id, team_id, tenant_group_id, tenant_id, domain_id, name,
                   display_name, description, team_type, team_size_category,
                   specialty, primary_email, max_members, max_projects, max_agents,
                   team_settings, team_level, status, created_at, updated_at, version
            FROM phtnai_team
            WHERE domain_id = $1 AND is_deleted = FALSE
            ORDER BY created_at DESC
            LIMIT $2 OFFSET $3
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, domain_id, limit, offset)
            result = []
            for row in rows:
                team_dict = dict(row)
                # Parse JSONB fields if they're strings
                if isinstance(team_dict.get('team_settings'), str):
                    team_dict['team_settings'] = json.loads(team_dict['team_settings'])
                result.append(team_dict)
            return result
    
    async def get_teams_by_tenant_group(self, tenant_group_id: UUID, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get teams by tenant group"""
        query = """
            SELECT id, team_id, tenant_group_id, tenant_id, domain_id, name,
                   display_name, description, team_type, team_size_category,
                   specialty, primary_email, max_members, max_projects, max_agents,
                   team_settings, team_level, status, created_at, updated_at, version
            FROM phtnai_team
            WHERE tenant_group_id = $1 AND is_deleted = FALSE
            ORDER BY created_at DESC
            LIMIT $2 OFFSET $3
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, tenant_group_id, limit, offset)
            result = []
            for row in rows:
                team_dict = dict(row)
                # Parse JSONB fields if they're strings
                if isinstance(team_dict.get('team_settings'), str):
                    team_dict['team_settings'] = json.loads(team_dict['team_settings'])
                result.append(team_dict)
            return result
    
    async def update_team(self, team_id: UUID, data: Dict[str, Any], updated_by: Optional[UUID] = None) -> Optional[Dict[str, Any]]:
        """Update team"""
        update_fields = []
        values = []
        param_count = 1
        
        for key, value in data.items():
            if value is not None:
                update_fields.append(f"{key} = ${param_count}")
                values.append(value)
                param_count += 1
        
        if not update_fields:
            return await self.get_team_by_id(team_id)
        
        update_fields.append(f"updated_by = ${param_count}")
        values.append(updated_by)
        param_count += 1
        
        values.append(team_id)
        
        query = f"""
            UPDATE phtnai_team
            SET {', '.join(update_fields)}
            WHERE id = ${param_count} AND is_deleted = FALSE
            RETURNING id, team_id, tenant_group_id, tenant_id, domain_id, name,
                      display_name, description, team_type, team_size_category,
                      specialty, primary_email, max_members, max_projects, max_agents,
                      team_settings, team_level, status, created_at, updated_at, version
        """
        
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, *values)
            return dict(row) if row else None
    
    async def delete_team(self, team_id: UUID, deleted_by: Optional[UUID] = None) -> bool:
        """Soft delete team"""
        query = """
            UPDATE phtnai_team
            SET is_deleted = TRUE, deleted_at = CURRENT_TIMESTAMP, deleted_by = $2
            WHERE id = $1 AND is_deleted = FALSE
            RETURNING id
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, team_id, deleted_by)
            return row is not None
    
    async def count_teams_by_domain(self, domain_id: UUID) -> int:
        """Count teams in a domain"""
        query = "SELECT COUNT(*) FROM phtnai_team WHERE domain_id = $1 AND is_deleted = FALSE"
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, domain_id)
    
    async def count_teams_by_tenant_group(self, tenant_group_id: UUID) -> int:
        """Count teams in a tenant group"""
        query = "SELECT COUNT(*) FROM phtnai_team WHERE tenant_group_id = $1 AND is_deleted = FALSE"
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, tenant_group_id)
    
    # ========================================================================
    # USER OPERATIONS
    # ========================================================================
    
    async def create_user(self, data: Dict[str, Any], created_by: Optional[UUID] = None) -> Dict[str, Any]:
        """Create a new user"""
        # Hash password
        password_hash = None
        if data.get("password"):
            password_hash = bcrypt.hashpw(data["password"].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        query = """
            INSERT INTO phtnai_users (
                user_id, tenant_group_id, tenant_id, domain_id, primary_team_id,
                username, email, password_hash, first_name, last_name, middle_name,
                display_name, phone, job_title, employee_id, department,
                employment_type, user_type, status, created_by
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18, $19, $20)
            RETURNING id, user_id, tenant_group_id, tenant_id, domain_id, primary_team_id,
                      username, email, email_verified, first_name, last_name, middle_name,
                      display_name, phone, job_title, employee_id, department,
                      employment_type, user_type, status, created_at, updated_at, version
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(
                query,
                data.get("user_id"),
                data.get("tenant_group_id"),
                data.get("tenant_id"),
                data.get("domain_id"),
                data.get("primary_team_id"),
                data.get("username"),
                data.get("email"),
                password_hash,
                data.get("first_name"),
                data.get("last_name"),
                data.get("middle_name"),
                data.get("display_name"),
                data.get("phone"),
                data.get("job_title"),
                data.get("employee_id"),
                data.get("department"),
                data.get("employment_type", "FULL_TIME"),
                data.get("user_type", "EMPLOYEE"),
                data.get("status", "ACTIVE"),
                created_by
            )
            return dict(row) if row else None
    
    async def get_user_by_id(self, user_id: UUID) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        query = """
            SELECT id, user_id, tenant_group_id, tenant_id, domain_id, primary_team_id,
                   username, email, email_verified, first_name, last_name, middle_name,
                   display_name, phone, job_title, employee_id, department,
                   employment_type, user_type, status, created_at, updated_at, version
            FROM phtnai_users
            WHERE id = $1 AND is_deleted = FALSE
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, user_id)
            return dict(row) if row else None
    
    async def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get user by email"""
        query = """
            SELECT id, user_id, tenant_group_id, tenant_id, domain_id, primary_team_id,
                   username, email, password_hash, email_verified, first_name, last_name,
                   status, created_at
            FROM phtnai_users
            WHERE email = $1 AND is_deleted = FALSE
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, email)
            return dict(row) if row else None
    
    async def get_users_by_team(self, team_id: UUID, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get users by team with team name"""
        query = """
            SELECT 
                u.id, u.user_id, u.username, u.email, u.first_name, u.last_name,
                u.display_name, u.job_title, u.primary_team_id, u.domain_id, 
                u.tenant_id, u.tenant_group_id, u.email_verified, u.status, 
                u.created_at, u.updated_at, u.version,
                t.name as team_name
            FROM phtnai_users u
            LEFT JOIN phtnai_team t ON u.primary_team_id = t.id AND t.is_deleted = FALSE
            WHERE u.primary_team_id = $1 AND u.is_deleted = FALSE
            ORDER BY u.created_at DESC
            LIMIT $2 OFFSET $3
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, team_id, limit, offset)
            return [dict(row) for row in rows]
    
    async def get_users_by_domain(self, domain_id: UUID, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get users by domain with team name"""
        query = """
            SELECT 
                u.id, u.user_id, u.username, u.email, u.first_name, u.last_name,
                u.display_name, u.job_title, u.primary_team_id, u.domain_id, 
                u.tenant_id, u.tenant_group_id, u.email_verified, u.status, 
                u.created_at, u.updated_at, u.version,
                t.name as team_name
            FROM phtnai_users u
            LEFT JOIN phtnai_team t ON u.primary_team_id = t.id AND t.is_deleted = FALSE
            WHERE u.domain_id = $1 AND u.is_deleted = FALSE
            ORDER BY u.created_at DESC
            LIMIT $2 OFFSET $3
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, domain_id, limit, offset)
            return [dict(row) for row in rows]
    
    async def get_users_by_tenant(self, tenant_id: UUID, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get users by tenant with team, domain, and role information"""
        query = """
            SELECT 
                u.id, u.user_id, u.username, u.email, u.first_name, u.last_name,
                u.display_name, u.job_title, u.primary_team_id, u.domain_id, 
                u.tenant_id, u.tenant_group_id, u.email_verified, u.status, 
                u.created_at, u.updated_at, u.version,
                t.name as team_name,
                d.name as domain_name,
                tn.name as tenant_name,
                r.name as role_name
            FROM phtnai_users u
            LEFT JOIN phtnai_team t ON u.primary_team_id = t.id AND t.is_deleted = FALSE
            LEFT JOIN phtnai_domain d ON u.domain_id = d.id AND d.is_deleted = FALSE
            LEFT JOIN phtnai_tenant tn ON u.tenant_id = tn.id AND tn.is_deleted = FALSE
            LEFT JOIN LATERAL (
                SELECT r.name
                FROM phtnai_users_roles ur
                JOIN phtnai_roles r ON ur.role_id = r.id
                WHERE ur.user_id = u.id 
                AND ur.is_deleted = FALSE 
                AND r.is_deleted = FALSE
                ORDER BY ur.created_at DESC
                LIMIT 1
            ) r ON true
            WHERE u.tenant_id = $1 AND u.is_deleted = FALSE
            ORDER BY u.created_at DESC
            LIMIT $2 OFFSET $3
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, tenant_id, limit, offset)
            return [dict(row) for row in rows]
    
    async def update_user(self, user_id: UUID, data: Dict[str, Any], updated_by: Optional[UUID] = None) -> Optional[Dict[str, Any]]:
        """Update user"""
        update_fields = []
        values = []
        param_count = 1
        
        for key, value in data.items():
            if value is not None and key != "password":
                update_fields.append(f"{key} = ${param_count}")
                values.append(value)
                param_count += 1
        
        if not update_fields:
            return await self.get_user_by_id(user_id)
        
        update_fields.append(f"updated_by = ${param_count}")
        values.append(updated_by)
        param_count += 1
        
        values.append(user_id)
        
        query = f"""
            UPDATE phtnai_users
            SET {', '.join(update_fields)}
            WHERE id = ${param_count} AND is_deleted = FALSE
            RETURNING id, user_id, username, email, first_name, last_name,
                      display_name, status, created_at, updated_at
        """
        
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, *values)
            return dict(row) if row else None
    
    async def delete_user(self, user_id: UUID, deleted_by: Optional[UUID] = None) -> bool:
        """Soft delete user"""
        query = """
            UPDATE phtnai_users
            SET is_deleted = TRUE, deleted_at = CURRENT_TIMESTAMP, deleted_by = $2
            WHERE id = $1 AND is_deleted = FALSE
            RETURNING id
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, user_id, deleted_by)
            return row is not None
    
    async def count_users_by_team(self, team_id: UUID) -> int:
        """Count users in a team"""
        query = "SELECT COUNT(*) FROM phtnai_users WHERE primary_team_id = $1 AND is_deleted = FALSE"
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, team_id)
    
    async def count_users_by_domain(self, domain_id: UUID) -> int:
        """Count users in a domain"""
        query = "SELECT COUNT(*) FROM phtnai_users WHERE domain_id = $1 AND is_deleted = FALSE"
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, domain_id)
    
    async def get_users_by_tenant(self, tenant_id: UUID, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get users by tenant with team, domain, and role information"""
        query = """
            SELECT 
                u.id, u.user_id, u.username, u.email, u.first_name, u.last_name,
                u.display_name, u.job_title, u.primary_team_id, u.domain_id, 
                u.tenant_id, u.tenant_group_id, u.email_verified, u.status, 
                u.created_at, u.updated_at, u.version,
                t.name as team_name,
                d.name as domain_name,
                COALESCE(
                    array_agg(DISTINCT r.name) FILTER (WHERE r.name IS NOT NULL),
                    ARRAY[]::text[]
                ) as role_names
            FROM phtnai_users u
            LEFT JOIN phtnai_team t ON u.primary_team_id = t.id
            LEFT JOIN phtnai_domain d ON u.domain_id = d.id
            LEFT JOIN phtnai_users_roles ur ON u.id = ur.user_id
            LEFT JOIN phtnai_roles r ON ur.role_id = r.id
            WHERE u.tenant_id = $1 AND u.is_deleted = FALSE
            GROUP BY u.id, u.user_id, u.username, u.email, u.first_name, u.last_name,
                     u.display_name, u.job_title, u.primary_team_id, u.domain_id,
                     u.tenant_id, u.tenant_group_id, u.email_verified, u.status, 
                     u.created_at, u.updated_at, u.version, t.name, d.name
            ORDER BY u.created_at DESC
            LIMIT $2 OFFSET $3
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, tenant_id, limit, offset)
            return [dict(row) for row in rows]
    
    async def count_users_by_tenant(self, tenant_id: UUID) -> int:
        """Count users in a tenant"""
        query = "SELECT COUNT(*) FROM phtnai_users WHERE tenant_id = $1 AND is_deleted = FALSE"
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, tenant_id)
    
    async def get_users_by_tenant_group(self, tenant_group_id: UUID, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get users by tenant group with team, domain, tenant, and role information"""
        query = """
            SELECT 
                u.id, u.user_id, u.username, u.email, u.first_name, u.last_name,
                u.display_name, u.job_title, u.primary_team_id, u.domain_id, 
                u.tenant_id, u.tenant_group_id, u.email_verified, u.status, 
                u.created_at, u.updated_at, u.version,
                t.name as team_name,
                d.name as domain_name,
                tn.name as tenant_name,
                r.name as role_name
            FROM phtnai_users u
            LEFT JOIN phtnai_team t ON u.primary_team_id = t.id AND t.is_deleted = FALSE
            LEFT JOIN phtnai_domain d ON u.domain_id = d.id AND d.is_deleted = FALSE
            LEFT JOIN phtnai_tenant tn ON u.tenant_id = tn.id AND tn.is_deleted = FALSE
            LEFT JOIN LATERAL (
                SELECT r.name
                FROM phtnai_users_roles ur
                JOIN phtnai_roles r ON ur.role_id = r.id
                WHERE ur.user_id = u.id 
                AND ur.is_deleted = FALSE 
                AND r.is_deleted = FALSE
                ORDER BY ur.created_at DESC
                LIMIT 1
            ) r ON true
            WHERE u.tenant_group_id = $1 AND u.is_deleted = FALSE
            ORDER BY u.created_at DESC
            LIMIT $2 OFFSET $3
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, tenant_group_id, limit, offset)
            return [dict(row) for row in rows]
    
    async def count_users_by_tenant_group(self, tenant_group_id: UUID) -> int:
        """Count users in a tenant group"""
        query = "SELECT COUNT(*) FROM phtnai_users WHERE tenant_group_id = $1 AND is_deleted = FALSE"
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, tenant_group_id)


    async def count_system_admins_by_tenant_group(self, tenant_group_id: UUID) -> int:
        """Count system admin users in a tenant group"""
        query = """
            SELECT COUNT(*) 
            FROM phtnai_users 
            WHERE tenant_group_id = $1 AND is_deleted = FALSE AND user_type = 'System Admin'
        """
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, tenant_group_id)
            
    
    async def get_role_statistics_by_tenant_group(self, tenant_group_id: UUID) -> Dict[str, int]:
        """Get role statistics for a tenant group from phtnai_roles table"""
        query = """
            SELECT COUNT(DISTINCT r.id) as total_roles
            FROM phtnai_roles r
            WHERE r.is_deleted = FALSE AND r.status = 'ACTIVE'
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query)
            return dict(row) if row else {"total_roles": 0}
    
    # ========================================================================
    # ROLE AND PERMISSION OPERATIONS
    # ========================================================================
    
    async def get_roles(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get all roles"""
        query = """
            SELECT id, role_id, name, display_name, description, role_type,
                   role_category, scope_level, is_system_role, is_assignable,
                   created_at
            FROM phtnai_roles
            WHERE is_deleted = FALSE AND status = 'ACTIVE'
            ORDER BY name
            LIMIT $1 OFFSET $2
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, limit, offset)
            return [dict(row) for row in rows]
    
    async def get_role_by_id(self, role_id: UUID) -> Optional[Dict[str, Any]]:
        """Get role by ID"""
        query = """
            SELECT id, role_id, name, display_name, description, role_type,
                   role_category, scope_level, is_system_role
            FROM phtnai_roles
            WHERE id = $1 AND is_deleted = FALSE
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, role_id)
            return dict(row) if row else None
    
    async def get_role_by_role_id(self, role_id: str) -> Optional[Dict[str, Any]]:
        """Get role by role_id string"""
        query = """
            SELECT id, role_id, name, display_name, description, role_type,
                   role_category, scope_level, is_system_role
            FROM phtnai_roles
            WHERE role_id = $1 AND is_deleted = FALSE AND status = 'ACTIVE'
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, role_id)
            return dict(row) if row else None
    
    async def assign_role_to_user(
        self,
        user_id: UUID,
        role_id: UUID,
        tenant_group_id: UUID,
        tenant_id: UUID,
        domain_id: Optional[UUID] = None,
        team_id: Optional[UUID] = None,
        assignment_reason: Optional[str] = None,
        created_by: Optional[UUID] = None
    ) -> Dict[str, Any]:
        """Assign role to user"""
        query = """
            INSERT INTO phtnai_users_roles (
                user_id, role_id, tenant_group_id, tenant_id, domain_id, team_id,
                assignment_type, assignment_reason, assignment_source,
                approval_status, created_by
            ) VALUES ($1, $2, $3, $4, $5, $6, 'DIRECT', $7, 'MANUAL', 'APPROVED', $8)
            RETURNING id, user_id, role_id, tenant_group_id, tenant_id, domain_id,
                      team_id, assignment_type, status, created_at
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(
                query, user_id, role_id, tenant_group_id, tenant_id,
                domain_id, team_id, assignment_reason, created_by
            )
            return dict(row) if row else None
    
    async def get_user_roles(self, user_id: UUID) -> List[Dict[str, Any]]:
        """Get roles assigned to a user"""
        query = """
            SELECT ur.id, ur.user_id, ur.role_id, ur.tenant_group_id, ur.tenant_id,
                   ur.domain_id, ur.team_id, ur.assignment_type, ur.status,
                   r.role_id as role_code, r.name as role_name, r.display_name,
                   r.scope_level, r.role_category
            FROM phtnai_users_roles ur
            JOIN phtnai_roles r ON ur.role_id = r.id
            WHERE ur.user_id = $1 AND ur.is_deleted = FALSE AND ur.status = 'ACTIVE'
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, user_id)
            return [dict(row) for row in rows]
    
    async def get_permissions(self, limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get all permissions"""
        query = """
            SELECT id, permission_id, name, display_name, description,
                   permission_type, category, resource_type, action, scope_level
            FROM phtnai_permissions
            WHERE is_deleted = FALSE AND status = 'ACTIVE'
            ORDER BY category, name
            LIMIT $1 OFFSET $2
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, limit, offset)
            return [dict(row) for row in rows]
    
    async def get_role_permissions(self, role_id: UUID) -> List[Dict[str, Any]]:
        """Get permissions for a role"""
        query = """
            SELECT p.id, p.permission_id, p.name, p.display_name,
                   p.permission_type, p.category, p.resource_type, p.action
            FROM phtnai_roles_permissions rp
            JOIN phtnai_permissions p ON rp.permission_id = p.id
            WHERE rp.role_id = $1 AND rp.is_deleted = FALSE
              AND p.is_deleted = FALSE AND p.status = 'ACTIVE'
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, role_id)
            return [dict(row) for row in rows]
    
    async def get_user_permissions(self, user_id: UUID) -> List[Dict[str, Any]]:
        """Get all permissions for a user (via their roles)"""
        query = """
            SELECT DISTINCT p.id, p.permission_id, p.name, p.display_name,
                   p.permission_type, p.category, p.resource_type, p.action, p.scope_level
            FROM phtnai_users_roles ur
            JOIN phtnai_roles r ON ur.role_id = r.id
            JOIN phtnai_roles_permissions rp ON r.id = rp.role_id
            JOIN phtnai_permissions p ON rp.permission_id = p.id
            WHERE ur.user_id = $1 
              AND ur.is_deleted = FALSE AND ur.status = 'ACTIVE'
              AND r.is_deleted = FALSE AND r.status = 'ACTIVE'
              AND rp.is_deleted = FALSE
              AND p.is_deleted = FALSE AND p.status = 'ACTIVE'
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, user_id)
            return [dict(row) for row in rows]
    
    async def check_user_permission(
        self,
        user_id: UUID,
        permission_id: str,
        tenant_group_id: Optional[UUID] = None,
        tenant_id: Optional[UUID] = None,
        domain_id: Optional[UUID] = None
    ) -> bool:
        """
        Check if user has a specific permission in the given context.
        Implements permission hierarchy where MANAGE > EDIT > VIEW.
        """
        # First check for exact permission match
        query = """
            SELECT EXISTS (
                SELECT 1
                FROM phtnai_users_roles ur
                JOIN phtnai_roles r ON ur.role_id = r.id
                JOIN phtnai_roles_permissions rp ON r.id = rp.role_id
                JOIN phtnai_permissions p ON rp.permission_id = p.id
                WHERE ur.user_id = $1::uuid
                  AND p.permission_id = $2
                  AND ur.is_deleted = FALSE AND ur.status = 'ACTIVE'
                  AND r.is_deleted = FALSE AND r.status = 'ACTIVE'
                  AND rp.is_deleted = FALSE
                  AND p.is_deleted = FALSE AND p.status = 'ACTIVE'
                  AND (
                      $3::uuid IS NULL OR ur.tenant_group_id = $3::uuid OR ur.tenant_group_id IS NULL
                  )
                  AND (
                      $4::uuid IS NULL OR ur.tenant_id = $4::uuid OR ur.tenant_id IS NULL
                  )
                  AND (
                      $5::uuid IS NULL OR ur.domain_id = $5::uuid OR ur.domain_id IS NULL
                  )
            )
        """
        async with self.db_pool.acquire() as conn:
            has_exact_permission = await conn.fetchval(
                query, user_id, permission_id, tenant_group_id, tenant_id, domain_id
            )
            
            if has_exact_permission:
                return True
            
            # Check for higher-level permissions that imply the required one
            # Permission hierarchy: MANAGE > EDIT > VIEW
            implied_by = []
            
            if permission_id.startswith('CAN_VIEW_'):
                # VIEW can be implied by EDIT or MANAGE
                resource = permission_id.replace('CAN_VIEW_', '')
                implied_by = [f'CAN_EDIT_{resource}', f'CAN_MANAGE_{resource}']
            elif permission_id.startswith('CAN_EDIT_'):
                # EDIT can be implied by MANAGE
                resource = permission_id.replace('CAN_EDIT_', '')
                implied_by = [f'CAN_MANAGE_{resource}']
            
            # Check if user has any of the higher-level permissions
            for higher_permission in implied_by:
                has_higher = await conn.fetchval(
                    query, user_id, higher_permission, tenant_group_id, tenant_id, domain_id
                )
                if has_higher:
                    return True
            
            return False
    
    # ========================================================================
    # PROJECT OPERATIONS
    # ========================================================================
    
    async def create_project(self, data: Dict[str, Any], created_by: Optional[UUID] = None) -> Dict[str, Any]:
        """
        Create a new project within a team.
        
        Business Flow:
            1. Validate project_id uniqueness within team context
            2. Fetch team's hierarchical context (tenant_group, tenant, domain)
            3. Insert project with complete hierarchical references
            4. Record audit trail (created_by)
            5. Return complete project data
        
        Projects sit within the hierarchy:
            Tenant Group → Tenant → Domain → Team → **Project** → Agent
        
        Args:
            data (Dict[str, Any]): Project attributes including:
                - project_id (str): Unique identifier
                - name (str): Project name
                - primary_team_id (UUID): Team this project belongs to
                - project_type (str): DEVELOPMENT, RESEARCH, MAINTENANCE, INTEGRATION
                - Optional: description, budget, timeline, etc.
            created_by (Optional[UUID]): User ID who created this project
        
        Returns:
            Dict[str, Any]: Created project with all fields including:
                - id (UUID): Primary key
                - tenant_group_id, tenant_id, domain_id: Inherited from team
                - created_at (datetime): Creation timestamp
        
        Raises:
            asyncpg.UniqueViolationError: If project_id already exists in this context
            asyncpg.ForeignKeyViolationError: If team doesn't exist
        
        Example:
            ```python
            project = await repo.create_project({
                "project_id": "customer-portal-v2",
                "name": "Customer Portal Redesign",
                "primary_team_id": team_uuid,
                "project_type": "DEVELOPMENT",
                "category": "Web Application",
                "priority": "HIGH",
                "budget_allocated": 250000.00,
                "planned_start_date": "2025-11-01",
                "planned_end_date": "2026-03-31"
            }, created_by=user_id)
            ```
        """
        # First, get team's hierarchical context
        team_query = """
            SELECT tenant_group_id, tenant_id, domain_id
            FROM phtnai_team
            WHERE id = $1 AND is_deleted = FALSE
        """
        async with self.db_pool.acquire() as conn:
            team_context = await conn.fetchrow(team_query, data.get("primary_team_id"))
            if not team_context:
                raise ValueError("Team not found")
            
            # Insert project with hierarchical context
            query = """
                INSERT INTO phtnai_projects (
                    project_id, name, display_name, description, project_code,
                    project_type, category, subcategory, priority,
                    tenant_group_id, tenant_id, domain_id, primary_team_id,
                    project_manager_id, project_owner_id, tech_lead_id,
                    planned_start_date, planned_end_date,
                    budget_allocated, cost_center,
                    max_team_size, methodology, sprint_duration_weeks,
                    status, health_status, tech_stack,
                    created_by
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18, $19, $20, $21, $22, $23, $24, $25, $26, $27)
                RETURNING id, project_id, name, display_name, description,
                          tenant_group_id, tenant_id, domain_id, primary_team_id,
                          project_type, category, priority, status, health_status,
                          project_level, progress_percentage,
                          created_at, updated_at, version
            """
            row = await conn.fetchrow(
                query,
                data.get("project_id"),
                data.get("name"),
                data.get("display_name"),
                data.get("description"),
                data.get("project_code"),
                data.get("project_type", "DEVELOPMENT"),
                data.get("category"),
                data.get("subcategory"),
                data.get("priority", "MEDIUM"),
                team_context["tenant_group_id"],
                team_context["tenant_id"],
                team_context["domain_id"],
                data.get("primary_team_id"),
                data.get("project_manager_id"),
                data.get("project_owner_id"),
                data.get("tech_lead_id"),
                data.get("planned_start_date"),
                data.get("planned_end_date"),
                data.get("budget_allocated"),
                data.get("cost_center"),
                data.get("max_team_size", 10),
                data.get("methodology", "AGILE"),
                data.get("sprint_duration_weeks", 2),
                data.get("status", "PLANNING"),
                data.get("health_status", "GREEN"),
                data.get("tech_stack", []),
                created_by
            )
            return dict(row)
    
    async def get_project_by_id(self, project_id: UUID) -> Optional[Dict[str, Any]]:
        """Get project by ID"""
        query = """
            SELECT id, project_id, name, display_name, description, project_code,
                   project_type, category, subcategory, priority,
                   tenant_group_id, tenant_id, domain_id, primary_team_id,
                   project_manager_id, project_owner_id, tech_lead_id,
                   planned_start_date, planned_end_date,
                   budget_allocated, cost_center, max_team_size,
                   methodology, sprint_duration_weeks,
                   status, health_status, project_level, progress_percentage,
                   tech_stack, created_at, updated_at, version
            FROM phtnai_projects
            WHERE id = $1 AND is_deleted = FALSE
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, project_id)
            return dict(row) if row else None
    
    async def list_projects_by_team(self, team_id: UUID, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """List projects for a specific team"""
        query = """
            SELECT id, project_id, name, display_name, description,
                   project_type, category, priority, status, health_status,
                   progress_percentage, created_at, updated_at
            FROM phtnai_projects
            WHERE primary_team_id = $1 AND is_deleted = FALSE
            ORDER BY created_at DESC
            LIMIT $2 OFFSET $3
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, team_id, limit, skip)
            return [dict(row) for row in rows]
    
    async def count_projects_by_team(self, team_id: UUID) -> int:
        """Count projects for a team"""
        query = "SELECT COUNT(*) FROM phtnai_projects WHERE primary_team_id = $1 AND is_deleted = FALSE"
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, team_id)
    
    async def update_project(self, project_id: UUID, data: Dict[str, Any], updated_by: Optional[UUID] = None) -> Dict[str, Any]:
        """Update project"""
        set_clauses = []
        values = []
        param_count = 1
        
        for key, value in data.items():
            if value is not None:
                set_clauses.append(f"{key} = ${param_count}")
                values.append(value)
                param_count += 1
        
        if updated_by:
            set_clauses.append(f"updated_by = ${param_count}")
            values.append(updated_by)
            param_count += 1
        
        values.append(project_id)
        
        query = f"""
            UPDATE phtnai_projects
            SET {', '.join(set_clauses)}
            WHERE id = ${param_count} AND is_deleted = FALSE
            RETURNING id, project_id, name, display_name, description,
                      project_type, status, created_at, updated_at, version
        """
        
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, *values)
            return dict(row) if row else None
    
    async def delete_project(self, project_id: UUID, deleted_by: Optional[UUID] = None) -> bool:
        """Soft delete project"""
        query = """
            UPDATE phtnai_projects
            SET is_deleted = TRUE, deleted_at = CURRENT_TIMESTAMP, deleted_by = $2
            WHERE id = $1 AND is_deleted = FALSE
            RETURNING id
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, project_id, deleted_by)
            return row is not None
    
    # ========================================================================
    # AI AGENT SPECIFICATION OPERATIONS
    # ========================================================================
    
    async def create_agent_specification(self, data: Dict[str, Any], created_by: Optional[UUID] = None) -> Dict[str, Any]:
        """
        Create a new AI agent specification within a project.
        
        Business Flow:
            1. Validate specification_id uniqueness within project
            2. Fetch project's hierarchical context
            3. Validate template_id, catalog_id, agent_type_id exist
            4. Insert agent specification with all relationships
            5. Record audit trail (created_by)
            6. Return complete specification data
        
        Agent Specification Lifecycle:
            Template → **Specification** (DRAFT → REVIEW → APPROVED) → Instance
        
        Args:
            data (Dict[str, Any]): Agent specification attributes:
                - specification_id (str): Unique identifier
                - name (str): Agent name
                - project_id (UUID): Project this agent belongs to
                - template_id (UUID): Base agent template
                - catalog_id (UUID): Agent category
                - agent_type_id (UUID): Agent architecture type
                - agent_configuration (Dict): Agent config
                - Optional: parameters, requirements, etc.
            created_by (Optional[UUID]): User ID who created this specification
        
        Returns:
            Dict[str, Any]: Created specification with:
                - id (UUID): Primary key
                - Hierarchical context inherited from project
                - approval_status: DRAFT (initial state)
        
        Raises:
            asyncpg.UniqueViolationError: If specification_id exists in project
            asyncpg.ForeignKeyViolationError: If referenced entities don't exist
        
        Example:
            ```python
            agent_spec = await repo.create_agent_specification({
                "specification_id": "customer-support-bot-v1",
                "name": "Customer Support Chatbot",
                "description": "24/7 customer support agent",
                "project_id": project_uuid,
                "template_id": template_uuid,
                "catalog_id": catalog_uuid,
                "agent_type_id": agent_type_uuid,
                "agent_configuration": {
                    "model": "gpt-4",
                    "temperature": 0.7,
                    "max_tokens": 1000
                },
                "functional_requirements": [
                    "Handle customer inquiries",
                    "Escalate complex issues",
                    "Provide 24/7 availability"
                ]
            }, created_by=user_id)
            ```
        """
        # Get project's hierarchical context
        project_query = """
            SELECT tenant_group_id, tenant_id, domain_id, primary_team_id
            FROM phtnai_projects
            WHERE id = $1 AND is_deleted = FALSE
        """
        async with self.db_pool.acquire() as conn:
            project_context = await conn.fetchrow(project_query, data.get("project_id"))
            if not project_context:
                raise ValueError("Project not found")
            
            # Insert agent specification
            query = """
                INSERT INTO phtnai_ai_agent_catalog_specifications (
                    specification_id, name, display_name, description, business_justification,
                    tenant_group_id, tenant_id, domain_id, team_id, project_id,
                    template_id, catalog_id, agent_type_id,
                    specification_type, customization_level,
                    agent_configuration, custom_parameters, environment_variables,
                    functional_requirements, non_functional_requirements,
                    resource_specifications, deployment_specifications,
                    security_requirements, compliance_requirements,
                    approval_status, implementation_status, status,
                    created_by
                ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18, $19, $20, $21, $22, $23, $24, $25, $26, $27, $28)
                RETURNING id, specification_id, name, display_name, description,
                          tenant_group_id, tenant_id, domain_id, team_id, project_id,
                          template_id, catalog_id, agent_type_id,
                          specification_version, approval_status, implementation_status,
                          implementation_progress, status,
                          created_at, updated_at, version
            """
            row = await conn.fetchrow(
                query,
                data.get("specification_id"),
                data.get("name"),
                data.get("display_name"),
                data.get("description"),
                data.get("business_justification"),
                project_context["tenant_group_id"],
                project_context["tenant_id"],
                project_context["domain_id"],
                project_context["primary_team_id"],
                data.get("project_id"),
                data.get("template_id"),
                data.get("catalog_id"),
                data.get("agent_type_id"),
                data.get("specification_type", "CUSTOM"),
                data.get("customization_level", "MODERATE"),
                data.get("agent_configuration", {}),
                data.get("custom_parameters", {}),
                data.get("environment_variables", {}),
                data.get("functional_requirements", []),
                data.get("non_functional_requirements", {}),
                data.get("resource_specifications", {}),
                data.get("deployment_specifications", {}),
                data.get("security_requirements", {}),
                data.get("compliance_requirements", []),
                data.get("approval_status", "DRAFT"),
                data.get("implementation_status", "PLANNED"),
                data.get("status", "ACTIVE"),
                created_by
            )
            return dict(row)
    
    async def get_agent_specification_by_id(self, spec_id: UUID) -> Optional[Dict[str, Any]]:
        """Get agent specification by ID"""
        query = """
            SELECT id, specification_id, name, display_name, description, business_justification,
                   tenant_group_id, tenant_id, domain_id, team_id, project_id,
                   template_id, catalog_id, agent_type_id,
                   specification_type, customization_level,
                   agent_configuration, custom_parameters, environment_variables,
                   functional_requirements, non_functional_requirements,
                   resource_specifications, deployment_specifications,
                   security_requirements, compliance_requirements,
                   specification_version, approval_status, implementation_status,
                   implementation_progress, status,
                   approved_by_user_id, approved_at,
                   created_at, updated_at, version
            FROM phtnai_ai_agent_catalog_specifications
            WHERE id = $1 AND is_deleted = FALSE
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, spec_id)
            return dict(row) if row else None
    
    async def list_agent_specifications_by_project(self, project_id: UUID, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """List agent specifications for a specific project"""
        query = """
            SELECT id, specification_id, name, display_name, description,
                   specification_type, approval_status, implementation_status,
                   status, created_at, updated_at
            FROM phtnai_ai_agent_catalog_specifications
            WHERE project_id = $1 AND is_deleted = FALSE
            ORDER BY created_at DESC
            LIMIT $2 OFFSET $3
        """
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, project_id, limit, skip)
            return [dict(row) for row in rows]
    
    async def count_agent_specifications_by_project(self, project_id: UUID) -> int:
        """Count agent specifications for a project"""
        query = "SELECT COUNT(*) FROM phtnai_ai_agent_catalog_specifications WHERE project_id = $1 AND is_deleted = FALSE"
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, project_id)
    
    async def update_agent_specification(self, spec_id: UUID, data: Dict[str, Any], updated_by: Optional[UUID] = None) -> Dict[str, Any]:
        """Update agent specification"""
        set_clauses = []
        values = []
        param_count = 1
        
        for key, value in data.items():
            if value is not None:
                set_clauses.append(f"{key} = ${param_count}")
                values.append(value)
                param_count += 1
        
        if updated_by:
            set_clauses.append(f"updated_by = ${param_count}")
            values.append(updated_by)
            param_count += 1
        
        values.append(spec_id)
        
        query = f"""
            UPDATE phtnai_ai_agent_catalog_specifications
            SET {', '.join(set_clauses)}
            WHERE id = ${param_count} AND is_deleted = FALSE
            RETURNING id, specification_id, name, display_name, description,
                      approval_status, implementation_status, status,
                      created_at, updated_at, version
        """
        
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, *values)
            return dict(row) if row else None
    
    async def delete_agent_specification(self, spec_id: UUID, deleted_by: Optional[UUID] = None) -> bool:
        """Soft delete agent specification"""
        query = """
            UPDATE phtnai_ai_agent_catalog_specifications
            SET is_deleted = TRUE, deleted_at = CURRENT_TIMESTAMP, deleted_by = $2
            WHERE id = $1 AND is_deleted = FALSE
            RETURNING id
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, spec_id, deleted_by)
            return row is not None
    
    # ========================================================================
    # ROLE OPERATIONS
    # ========================================================================

    async def create_role(self, data: Dict[str, Any], created_by: Optional[UUID] = None) -> Dict[str, Any]:
        """Create a new role"""
        query = """
            INSERT INTO phtnai_roles (
                id, role_id, name, display_name, description, role_type,
                role_category, scope_level, is_system_role, is_assignable,
                status, created_by, created_at, updated_at
            ) VALUES (
                gen_random_uuid(), $1, $2, $3, $4, $5, $6, $7, FALSE, $8,
                'ACTIVE', $9, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
            )
            RETURNING id, role_id, name, display_name, description, role_type,
                      role_category, scope_level, is_system_role, is_assignable,
                      status, created_at, updated_at
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(
                query,
                data.get("role_id"),
                data.get("name"),
                data.get("display_name"),
                data.get("description"),
                data.get("role_type", "CUSTOM"),
                data.get("role_category"),
                data.get("scope_level"),
                data.get("is_assignable", True),
                created_by
            )
            return dict(row) if row else None

    async def get_role_by_id(self, role_id: UUID) -> Optional[Dict[str, Any]]:
        """Get role by ID"""
        query = """
            SELECT id, role_id, name, display_name, description, role_type,
                   role_category, scope_level, is_system_role, is_assignable,
                   status, created_at, updated_at
            FROM phtnai_roles
            WHERE id = $1 AND is_deleted = FALSE
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, role_id)
            return dict(row) if row else None

    async def get_role_by_role_id(self, role_id_str: str) -> Optional[Dict[str, Any]]:
        """Get role by role_id string"""
        query = """
            SELECT id, role_id, name, display_name, description, role_type,
                   role_category, scope_level, is_system_role, is_assignable,
                   status, created_at, updated_at
            FROM phtnai_roles
            WHERE role_id = $1 AND is_deleted = FALSE
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, role_id_str)
            return dict(row) if row else None

    async def get_roles(
        self, 
        limit: int = 100, 
        offset: int = 0,
        role_type: Optional[str] = None,
        scope_level: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get roles with optional filtering"""
        conditions = ["is_deleted = FALSE"]
        params = []
        param_count = 1
        
        if role_type:
            conditions.append(f"role_type = ${param_count}")
            params.append(role_type)
            param_count += 1
        
        if scope_level:
            conditions.append(f"scope_level = ${param_count}")
            params.append(scope_level)
            param_count += 1
        
        where_clause = " AND ".join(conditions)
        params.extend([limit, offset])
        
        query = f"""
            SELECT id, role_id, name, display_name, description, role_type,
                   role_category, scope_level, is_system_role, is_assignable,
                   status, created_at, updated_at
            FROM phtnai_roles
            WHERE {where_clause}
            ORDER BY created_at DESC
            LIMIT ${param_count} OFFSET ${param_count + 1}
        """
        
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, *params)
            return [dict(row) for row in rows]

    async def count_roles(
        self,
        role_type: Optional[str] = None,
        scope_level: Optional[str] = None
    ) -> int:
        """Count roles with optional filtering"""
        conditions = ["is_deleted = FALSE"]
        params = []
        param_count = 1
        
        if role_type:
            conditions.append(f"role_type = ${param_count}")
            params.append(role_type)
            param_count += 1
        
        if scope_level:
            conditions.append(f"scope_level = ${param_count}")
            params.append(scope_level)
            param_count += 1
        
        where_clause = " AND ".join(conditions)
        
        query = f"""
            SELECT COUNT(*) 
            FROM phtnai_roles 
            WHERE {where_clause}
        """
        
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, *params)

    async def get_roles_by_tenant_group(
        self,
        tenant_group_id: UUID,
        limit: int = 100,
        offset: int = 0,
        role_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get roles available in a tenant group (includes global and tenant-group-scoped roles)"""
        conditions = ["is_deleted = FALSE"]
        params = []
        param_count = 1
        
        if role_type:
            conditions.append(f"role_type = ${param_count}")
            params.append(role_type)
            param_count += 1
        
        where_clause = " AND ".join(conditions)
        params.extend([limit, offset])
        
        query = f"""
            SELECT id, role_id, name, display_name, description, 
                   role_type, role_category, scope_level, is_system_role, 
                   is_assignable, status, created_at, updated_at
            FROM phtnai_roles
            WHERE {where_clause}
            ORDER BY created_at DESC
            LIMIT ${param_count} OFFSET ${param_count + 1}
        """
        
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, *params)
            return [dict(row) for row in rows]

    async def count_roles_by_tenant_group(
        self,
        tenant_group_id: UUID,
        role_type: Optional[str] = None
    ) -> int:
        """Count roles available in a tenant group"""
        conditions = ["is_deleted = FALSE"]
        conditions.append("(scope_level IN ('PLATFORM', 'TENANT_GROUP'))")
        params = []
        param_count = 1
        
        if role_type:
            conditions.append(f"role_type = ${param_count}")
            params.append(role_type)
            param_count += 1
        
        where_clause = " AND ".join(conditions)
        
        query = f"""
            SELECT COUNT(*)
            FROM phtnai_roles
            WHERE {where_clause}
        """
        
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, *params)

    async def get_roles_by_tenant(
        self,
        tenant_id: UUID,
        limit: int = 100,
        offset: int = 0,
        role_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get roles available in a tenant (includes global, tenant-group, and tenant-scoped roles)"""
        conditions = ["is_deleted = FALSE"]
        conditions.append("(scope_level IN ('PLATFORM', 'TENANT_GROUP', 'TENANT'))")
        params = []
        param_count = 1
        
        if role_type:
            conditions.append(f"role_type = ${param_count}")
            params.append(role_type)
            param_count += 1
        
        where_clause = " AND ".join(conditions)
        params.extend([limit, offset])
        
        query = f"""
            SELECT id, role_id, name, display_name, description,
                   role_type, role_category, scope_level, is_system_role,
                   is_assignable, status, created_at, updated_at
            FROM phtnai_roles
            WHERE {where_clause}
            ORDER BY created_at DESC
            LIMIT ${param_count} OFFSET ${param_count + 1}
        """
        
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(query, *params)
            return [dict(row) for row in rows]

    async def count_roles_by_tenant(
        self,
        tenant_id: UUID,
        role_type: Optional[str] = None
    ) -> int:
        """Count roles available in a tenant"""
        conditions = ["is_deleted = FALSE"]
        conditions.append("(scope_level IN ('PLATFORM', 'TENANT_GROUP', 'TENANT'))")
        params = []
        param_count = 1
        
        if role_type:
            conditions.append(f"role_type = ${param_count}")
            params.append(role_type)
            param_count += 1
        
        where_clause = " AND ".join(conditions)
        
        query = f"""
            SELECT COUNT(*)
            FROM phtnai_roles
            WHERE {where_clause}
        """
        
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, *params)

    async def update_role(
        self, 
        role_id: UUID, 
        data: Dict[str, Any], 
        updated_by: Optional[UUID] = None
    ) -> Optional[Dict[str, Any]]:
        """Update role"""
        update_fields = []
        values = []
        param_count = 1
        
        for key, value in data.items():
            if value is not None:
                update_fields.append(f"{key} = ${param_count}")
                values.append(value)
                param_count += 1
        
        if not update_fields:
            return await self.get_role_by_id(role_id)
        
        update_fields.append(f"updated_at = CURRENT_TIMESTAMP")
        update_fields.append(f"updated_by = ${param_count}")
        values.append(updated_by)
        param_count += 1
        
        values.append(role_id)
        
        query = f"""
            UPDATE phtnai_roles
            SET {', '.join(update_fields)}
            WHERE id = ${param_count} AND is_deleted = FALSE
            RETURNING id, role_id, name, display_name, description, role_type,
                      role_category, scope_level, is_system_role, is_assignable,
                      status, created_at, updated_at
        """
        
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, *values)
            return dict(row) if row else None

    async def delete_role(self, role_id: UUID, deleted_by: Optional[UUID] = None) -> bool:
        """Soft delete role"""
        query = """
            UPDATE phtnai_roles
            SET is_deleted = TRUE,
                deleted_at = CURRENT_TIMESTAMP,
                deleted_by = $2,
                status = 'DELETED'
            WHERE id = $1 AND is_deleted = FALSE
            RETURNING id
        """
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(query, role_id, deleted_by)
            return row is not None

    async def count_users_with_role(self, role_id: UUID) -> int:
        """Count how many users have this role assigned"""
        query = """
            SELECT COUNT(*) 
            FROM phtnai_users_roles 
            WHERE role_id = $1 
              AND is_deleted = FALSE 
              AND status = 'ACTIVE'
        """
        async with self.db_pool.acquire() as conn:
            return await conn.fetchval(query, role_id)

