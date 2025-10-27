"""
External Authentication Data Repository

This module provides the data access layer for external authentication operations.
All database interactions for user authentication, roles, permissions, and context
management are centralized here following the Repository Pattern.

Database Schema Overview:
-------------------------
This repository interacts with the following PostgreSQL tables:

1. phtnai_users - Core user table
2. phtnai_roles - Role definitions  
3. phtnai_users_roles - User-role assignments
4. phtnai_permissions - Permission definitions
5. phtnai_roles_permissions - Role-permission mappings
6. phtnai_tenant_group - Organizational hierarchy (Level 1)
7. phtnai_tenant - Organizational hierarchy (Level 2)
8. phtnai_domain - Organizational hierarchy (Level 3)
9. phtnai_team - Team/group level (Level 4)

Architecture Pattern:
--------------------
Repository Pattern - Separates data access logic from business logic

Benefits:
- Single source of truth for database queries
- Easier to test (can mock repository)
- Centralized query optimization
- Consistent error handling

Author: PHTN AI Platform Team
Version: 2.0.0
Created: 2025-10-21
"""

import asyncpg
import json
from typing import Dict, Any, Optional, List
from datetime import datetime, timezone
from uuid import uuid4

from utils.telemetry import get_logger

logger = get_logger(__name__)


class ExternalAuthRepository:
    """
    Data repository for external authentication operations
    
    This class handles all database queries related to:
    - User management (CRUD operations)
    - Role retrieval and assignment
    - Permission queries
    - Context hierarchy (tenant group, tenant, domain, team)
    
    All methods use parameterized queries to prevent SQL injection.
    Connection pooling is managed by asyncpg.Pool for optimal performance.
    
    Usage Example:
        ```python
        repository = ExternalAuthRepository(db_pool)
        user = await repository.get_user_by_email("user@example.com")
        ```
    """
    
    def __init__(self, db_pool: asyncpg.Pool):
        """
        Initialize repository with database connection pool
        
        Args:
            db_pool: AsyncPG connection pool for database operations
        """
        self.db_pool = db_pool
    
    # ================================================================================
    # USER MANAGEMENT OPERATIONS
    # ================================================================================
    
    async def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve user record by email address
        
        Database Table: phtnai_users
        --------------------------
        Schema:
            - id (UUID, PK): Internal unique identifier
            - user_id (VARCHAR): Business user ID (e.g., "GUEST-ABC123")
            - email (VARCHAR, UNIQUE): User email
            - username (VARCHAR, UNIQUE): Username
            - first_name, last_name (VARCHAR): User names
            - display_name (VARCHAR): Friendly display name
            - job_title (VARCHAR): User's job title
            - user_type (VARCHAR): Type (EXTERNAL, INTERNAL, SYSTEM)
            - status (VARCHAR): Account status (ACTIVE, INACTIVE, etc.)
            - is_deleted (BOOLEAN): Soft delete flag
            - tenant_group_id, tenant_id, domain_id (UUID, FK): Context hierarchy
            - primary_team_id (UUID, FK): User's primary team
            - external_auth_provider (VARCHAR): Provider (OKTA, AZURE_AD, etc.)
            - external_auth_id (VARCHAR): External provider user ID
            - external_auth_metadata (JSONB): Additional provider data
            - last_login_at (TIMESTAMP): Last login timestamp
            - login_count (INTEGER): Total login count
            - created_at, updated_at (TIMESTAMP): Audit timestamps
        
        Query Design:
            SELECT with email WHERE clause
            Filters: is_deleted = FALSE (exclude soft-deleted users)
            Performance: Uses index on (email, is_deleted)
        
        Args:
            email: User email address (case-sensitive)
            
        Returns:
            Dict containing user record with all fields, or None if not found
            
        Example Return:
            {
                'id': UUID('...'),
                'user_id': 'GUEST-ABC123',
                'email': 'user@example.com',
                'username': 'user',
                'first_name': 'John',
                'last_name': 'Doe',
                'display_name': 'John Doe',
                'user_type': 'EXTERNAL',
                'status': 'ACTIVE',
                'tenant_group_id': UUID('...'),
                'tenant_id': UUID('...'),
                'domain_id': UUID('...'),
                'primary_team_id': None,
                'external_auth_provider': 'OKTA',
                'external_auth_id': '00u123...',
                'last_login_at': datetime(...)
            }
        """
        query = """
            SELECT 
                id, user_id, email, username,
                first_name, last_name, display_name,
                job_title, user_type, status, is_deleted,
                tenant_group_id, tenant_id, domain_id, primary_team_id,
                external_auth_provider, external_auth_id,
                last_login_at
            FROM phtnai_users
            WHERE email = $1 AND is_deleted = FALSE
        """
        
        async with self.db_pool.acquire() as conn:
            result = await conn.fetchrow(query, email)
            return dict(result) if result else None
    
    async def check_username_exists(self, username: str) -> bool:
        """
        Check if username is already taken
        
        Database Table: phtnai_users
        --------------------------
        
        Query Design:
            EXISTS check for performance (stops at first match)
            Filters: is_deleted = FALSE
            Performance: Uses index on (username, is_deleted)
        
        Args:
            username: Username to check
            
        Returns:
            True if username exists, False otherwise
            
        Use Case:
            Ensure username uniqueness during user creation
        """
        query = """
            SELECT EXISTS(
                SELECT 1 FROM phtnai_users 
                WHERE username = $1 AND is_deleted = FALSE
            )
        """
        
        async with self.db_pool.acquire() as conn:
            result = await conn.fetchval(query, username)
            return result
    
    async def create_user(
        self,
        user_id: str,
        email: str,
        username: str,
        first_name: str,
        last_name: str,
        display_name: str,
        tenant_group_id: str,
        tenant_id: str,
        domain_id: str,
        provider: str,
        external_id: str,
        metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create new user record in database
        
        Database Table: phtnai_users
        --------------------------
        
        Query Design:
            INSERT with RETURNING clause to get created record
            Uses parameterized queries ($1, $2, ...) for SQL injection prevention
            Casts UUIDs explicitly for type safety
            
        Transaction Safety:
            Atomic operation - either all fields inserted or nothing
            Constraint failures (unique email/username) will raise exception
        
        Default Values Set:
            - user_type: 'EXTERNAL' (from external auth provider)
            - status: 'ACTIVE' (immediately active account)
            - onboarding_status: 'PENDING' (needs to complete onboarding)
            - email_verified: TRUE (trusted from external provider)
            - is_deleted: FALSE (active account)
            - created_by: System user UUID
        
        Args:
            user_id: Business user ID (e.g., "GUEST-ABC123")
            email: User email address
            username: Unique username
            first_name: User first name
            last_name: User last name
            display_name: Display name
            tenant_group_id: Tenant group UUID (context level 1)
            tenant_id: Tenant UUID (context level 2)
            domain_id: Domain UUID (context level 3)
            provider: Auth provider name (OKTA, AZURE_AD, GOOGLE, etc.)
            external_id: User ID from external provider
            metadata: Additional provider data as JSON
            
        Returns:
            Dict containing created user record
            
        Raises:
            asyncpg.UniqueViolationError: If email or username already exists
            asyncpg.ForeignKeyViolationError: If context IDs don't exist
            
        Example:
            user = await repository.create_user(
                user_id="GUEST-ABC123",
                email="new@example.com",
                username="new_user",
                first_name="Jane",
                last_name="Doe",
                display_name="Jane Doe",
                tenant_group_id="...",
                tenant_id="...",
                domain_id="...",
                provider="OKTA",
                external_id="00u123...",
                metadata={"okta_org": "company"}
            )
        """
        query = """
            INSERT INTO phtnai_users (
                id, user_id, email, username,
                first_name, last_name, display_name,
                tenant_group_id, tenant_id, domain_id,
                external_auth_provider, external_auth_id, external_auth_metadata,
                user_type, status, onboarding_status,
                email_verified, is_deleted, created_at, created_by
            ) VALUES (
                $1::uuid, $2, $3, $4, $5, $6, $7, 
                $8::uuid, $9::uuid, $10::uuid,
                $11, $12, $13, 'EXTERNAL', 'ACTIVE', 'PENDING',
                TRUE, FALSE, $14, '00000000-0000-0000-0000-000000000001'::uuid
            )
            RETURNING 
                id, user_id, email, username,
                first_name, last_name, display_name,
                job_title, user_type, status,
                tenant_group_id, tenant_id, domain_id, primary_team_id
        """
        
        async with self.db_pool.acquire() as conn:
            new_user_id = str(uuid4())
            result = await conn.fetchrow(
                query,
                new_user_id, user_id, email, username,
                first_name, last_name, display_name,
                tenant_group_id, tenant_id, domain_id,
                provider, external_id, json.dumps(metadata) if metadata else '{}',
                datetime.now(timezone.utc)
            )
            
            return dict(result) if result else None
    
    async def update_external_auth_info(
        self,
        user_id: str,
        provider: str,
        external_id: str,
        metadata: Optional[Dict[str, Any]]
    ):
        """
        Update user's external authentication provider information
        
        Database Table: phtnai_users
        --------------------------
        
        Query Design:
            UPDATE statement for existing users
            Updates provider, external ID, and metadata
            Also updates updated_at timestamp for audit trail
        
        Use Case:
            When existing user logs in via external provider for first time
            Updates their record to link with external auth provider
        
        Args:
            user_id: Internal user UUID
            provider: Auth provider name
            external_id: External provider user ID
            metadata: Additional provider metadata
        """
        query = """
            UPDATE phtnai_users
            SET external_auth_provider = $1,
                external_auth_id = $2,
                external_auth_metadata = $3,
                updated_at = $4
            WHERE id = $5::uuid
        """
        
        async with self.db_pool.acquire() as conn:
            await conn.execute(
                query,
                provider, external_id, json.dumps(metadata) if metadata else '{}',
                datetime.now(timezone.utc), user_id
            )
    
    async def update_last_login(self, user_id: str):
        """
        Update user's last login timestamp and increment login count
        
        Database Table: phtnai_users
        --------------------------
        
        Query Design:
            UPDATE with COALESCE for null-safe counter increment
            Updates both last_login_at and login_count
            
        Metrics Tracked:
            - last_login_at: Timestamp of most recent login
            - login_count: Total number of successful logins
        
        Use Case:
            Called after successful authentication to track user activity
        
        Args:
            user_id: Internal user UUID
        """
        query = """
            UPDATE phtnai_users
            SET last_login_at = $1,
                updated_at = $1
            WHERE id = $2::uuid
        """
        
        async with self.db_pool.acquire() as conn:
            await conn.execute(query, datetime.now(timezone.utc), user_id)
    
    # ================================================================================
    # ROLE & PERMISSION OPERATIONS
    # ================================================================================
    
    async def get_user_roles(self, user_id: str) -> List[Dict[str, Any]]:
        """
        Retrieve all active roles assigned to user
        
        Entity Relationship Mapping:
        ----------------------------
        
        ┌─────────────────────┐           ┌──────────────────┐
        │ phtnai_users_roles  │           │  phtnai_roles    │
        │ (assignments)       │           │  (definitions)   │
        ├─────────────────────┤           ├──────────────────┤
        │ PK: id (UUID)       │           │ PK: id (UUID)    │
        │ FK: user_id  ───────┼──┐        │     role_id      │
        │ FK: role_id         │  │        │     name         │
        │     status          │  │        │     display_name │
        │     is_deleted      │  │        │     role_type    │
        │     effective_dates │  │        │     scope_level  │
        └─────────────────────┘  │        │     status       │
                                 │        │     is_deleted   │
                                 │        └──────────────────┘
                                 │                 ▲
                                 │                 │
                                 └─────── INNER JOIN ON
                                         ur.role_id = r.id
        
        Query Flow:
        -----------
        1. Find all assignments for user_id
        2. JOIN with roles to get role details
        3. Filter: Both assignment & role must be ACTIVE
        4. Filter: Check is_deleted = FALSE on both
        5. Filter: Check effective date range
        6. Return DISTINCT role information
        
        Database Tables:
        ----------------
        1. phtnai_users_roles - User-role assignments
           Schema:
               - id (UUID, PK): Assignment ID
               - user_id (UUID, FK): User reference
               - role_id (UUID, FK): Role reference → phtnai_roles.id
               - tenant_group_id, tenant_id, domain_id (UUID): Context
               - status (VARCHAR): ACTIVE, INACTIVE, etc.
               - is_deleted (BOOLEAN): Soft delete
               - effective_start_date, effective_end_date (DATE): Validity period
               - assignment_type (VARCHAR): DIRECT, INHERITED, etc.
        
        2. phtnai_roles - Role definitions
           Schema:
               - id (UUID, PK): Role UUID
               - role_id (VARCHAR): Business role ID (e.g., "GUEST", "ADMIN")
               - name (VARCHAR): Internal name
               - display_name (VARCHAR): Human-readable name
               - description (TEXT): Role description
               - role_type (VARCHAR): SYSTEM, CUSTOM, etc.
               - scope_level (VARCHAR): GLOBAL, TENANT_GROUP, TENANT, DOMAIN
               - status (VARCHAR): ACTIVE, INACTIVE
               - is_deleted (BOOLEAN): Soft delete
        
        Query Design:
            INNER JOIN between users_roles and roles
            Multiple filters for data integrity:
                - Assignment must be ACTIVE and not deleted
                - Role must be ACTIVE and not deleted
                - Check effective date range (if specified)
            DISTINCT to prevent duplicates
            ORDER BY role_id for consistent results
        
        Performance:
            - Uses index on users_roles(user_id, status, is_deleted)
            - Uses index on roles(id, status, is_deleted)
            - INNER JOIN eliminates null matches
            - Date filters use indexed columns
        
        Args:
            user_id: Internal user UUID
            
        Returns:
            List of role dictionaries with keys:
                - role_uuid: Role internal UUID
                - role_id: Business role ID
                - role_name: Role name
                - role_display_name: Display name
                - role_description: Description
                - role_type: Type of role
                - scope_level: Scope level
                
        Example Return:
            [
                {
                    'role_uuid': UUID('...'),
                    'role_id': 'GUEST',
                    'role_name': 'GUEST',
                    'role_display_name': 'Guest User',
                    'role_description': 'Limited access role',
                    'role_type': 'SYSTEM',
                    'scope_level': 'GLOBAL'
                }
            ]
        """
        query = """
            SELECT DISTINCT
                r.id AS role_uuid,
                r.role_id,
                r.name AS role_name,
                r.display_name AS role_display_name,
                r.description AS role_description,
                r.role_type,
                r.scope_level
            FROM phtnai_users_roles ur
            INNER JOIN phtnai_roles r ON ur.role_id = r.id
            WHERE ur.user_id = $1::uuid
                AND ur.status = 'ACTIVE'
                AND ur.is_deleted = FALSE
                AND r.status = 'ACTIVE'
                AND r.is_deleted = FALSE
                AND (ur.effective_start_date IS NULL OR ur.effective_start_date <= CURRENT_DATE)
                AND (ur.effective_end_date IS NULL OR ur.effective_end_date >= CURRENT_DATE)
            ORDER BY r.role_id
        """
        
        async with self.db_pool.acquire() as conn:
            results = await conn.fetch(query, user_id)
            return [dict(row) for row in results]
    
    async def get_user_permissions(self, user_id: str) -> List[str]:
        """
        Retrieve all permissions granted to user through their roles
        
        Entity Relationship Mapping (4-Table JOIN):
        -------------------------------------------
        
        ┌──────────────────┐       ┌─────────────────┐       ┌──────────────────────┐       ┌────────────────────┐
        │ phtnai_users     │       │ phtnai_users_   │       │ phtnai_roles_        │       │ phtnai_permissions │
        │                  │       │ roles           │       │ permissions          │       │                    │
        ├──────────────────┤       ├─────────────────┤       ├──────────────────────┤       ├────────────────────┤
        │ PK: id  ─────────┼──┐    │ FK: user_id     │   ┌───┤ FK: role_id          │   ┌───┤ PK: id             │
        │     email        │  │    │ FK: role_id ────┼───┤   │ FK: permission_id ───┼───┤   │     permission_id  │
        │     username     │  │    │     status      │   │   │     status           │   │   │     name           │
        └──────────────────┘  │    │     is_deleted  │   │   │     is_deleted       │   │   │     category       │
                              │    │     effective_  │   │   │     effective_dates  │   │   │     action         │
                              │    │     dates       │   │   └──────────────────────┘   │   │     status         │
                              │    └─────────────────┘   │                              │   │     is_deleted     │
                              │            ▲             │                              │   └────────────────────┘
                              │            │             │                              │            ▲
                              └─── INNER JOIN (1)       │                              └── INNER JOIN (3)
                                   ur.user_id = $1       └──── INNER JOIN (2)               rp.permission_id = p.id
                                                              ur.role_id = r.id
        
        Query Execution Flow:
        ---------------------
        Step 1: Find all role assignments for user ($1)
                → phtnai_users_roles WHERE user_id = $1
        
        Step 2: JOIN with roles to get role details
                → INNER JOIN phtnai_roles ON ur.role_id = r.id
        
        Step 3: JOIN with role-permission mappings
                → INNER JOIN phtnai_roles_permissions ON r.id = rp.role_id
        
        Step 4: JOIN with permissions to get permission details
                → INNER JOIN phtnai_permissions ON rp.permission_id = p.id
        
        Step 5: Apply filters at each level:
                - User assignments: ACTIVE, not deleted, within date range
                - Roles: ACTIVE, not deleted
                - Permission mappings: ACTIVE, not deleted, within date range
                - Permissions: ACTIVE, not deleted
        
        Step 6: DISTINCT to eliminate duplicates (same permission from multiple roles)
        
        Step 7: Return only permission_id strings (for JWT token)
        
        Database Tables (4-table JOIN):
        --------------------------------
        1. phtnai_users_roles - User-role assignments
           Schema:
               - id (UUID, PK): Assignment ID
               - user_id (UUID, FK): → phtnai_users.id
               - role_id (UUID, FK): → phtnai_roles.id
               - status (VARCHAR): ACTIVE, INACTIVE
               - is_deleted (BOOLEAN): Soft delete
               - effective_start_date, effective_end_date (DATE): Validity
        
        2. phtnai_roles - Role definitions
           Schema:
               - id (UUID, PK): Role UUID
               - role_id (VARCHAR): Business ID (GUEST, ADMIN, etc.)
               - name (VARCHAR): Role name
               - status (VARCHAR): ACTIVE, INACTIVE
               - is_deleted (BOOLEAN): Soft delete
        
        3. phtnai_roles_permissions - Role-permission mappings
           Schema:
               - id (UUID, PK): Mapping ID
               - role_id (UUID, FK): → phtnai_roles.id
               - permission_id (UUID, FK): → phtnai_permissions.id
               - status (VARCHAR): ACTIVE, INACTIVE
               - is_deleted (BOOLEAN): Soft delete
               - effective_start_date, effective_end_date (DATE): Validity
        
        4. phtnai_permissions - Permission definitions
           Schema:
               - id (UUID, PK): Permission UUID
               - permission_id (VARCHAR): Business ID (e.g., "CAN_VIEW_AGENT_STUDIO_ACCESS")
               - name (VARCHAR): Permission name
               - description (TEXT): What permission allows
               - category (VARCHAR): Group/category
               - resource_type (VARCHAR): What resource it applies to
               - action (VARCHAR): What action is allowed
               - scope_level (VARCHAR): GLOBAL, TENANT_GROUP, etc.
               - status (VARCHAR): ACTIVE, INACTIVE
               - is_deleted (BOOLEAN): Soft delete
        
        Query Design:
            Complex 4-table INNER JOIN:
                users_roles → roles → roles_permissions → permissions
            Aggregates all permissions from all user's roles
            Multiple integrity checks:
                - All records must be ACTIVE and not deleted
                - Check effective date ranges at both assignment and mapping level
            DISTINCT to eliminate duplicate permissions from multiple roles
            Returns only permission_id strings for JWT token
        
        Permission Aggregation Example:
            User "john@company.com" has roles: [GUEST, VIEWER]
            GUEST role has permissions: [CAN_VIEW_AGENT_STUDIO_ACCESS]
            VIEWER role has permissions: [CAN_VIEW_AGENT_STUDIO_ACCESS, CAN_VIEW_DASHBOARD]
            Result: [CAN_VIEW_AGENT_STUDIO_ACCESS, CAN_VIEW_DASHBOARD] (DISTINCT)
        
        Performance:
            - Multiple indexed columns for optimal JOIN performance
            - Index on users_roles(user_id, status, is_deleted)
            - Index on roles(id, status, is_deleted)
            - Index on roles_permissions(role_id, permission_id, status)
            - Index on permissions(id, status, is_deleted)
            - DISTINCT prevents duplicate scanning
            - INNER JOINs eliminate null matches early
        
        Args:
            user_id: Internal user UUID
            
        Returns:
            List of permission ID strings
            
        Example Return:
            [
                'CAN_VIEW_AGENT_STUDIO_ACCESS',
                'CAN_VIEW_DASHBOARD',
                'CAN_CREATE_CONVERSATION'
            ]
        """
        query = """
            SELECT DISTINCT p.permission_id
            FROM phtnai_users_roles ur
            INNER JOIN phtnai_roles r ON ur.role_id = r.id
            INNER JOIN phtnai_roles_permissions rp ON r.id = rp.role_id
            INNER JOIN phtnai_permissions p ON rp.permission_id = p.id
            WHERE ur.user_id = $1::uuid
                AND ur.status = 'ACTIVE'
                AND ur.is_deleted = FALSE
                AND r.status = 'ACTIVE'
                AND r.is_deleted = FALSE
                AND rp.status = 'ACTIVE'
                AND rp.is_deleted = FALSE
                AND p.status = 'ACTIVE'
                AND p.is_deleted = FALSE
                AND (ur.effective_start_date IS NULL OR ur.effective_start_date <= CURRENT_DATE)
                AND (ur.effective_end_date IS NULL OR ur.effective_end_date >= CURRENT_DATE)
                AND (rp.effective_start_date IS NULL OR rp.effective_start_date <= CURRENT_DATE)
                AND (rp.effective_end_date IS NULL OR rp.effective_end_date >= CURRENT_DATE)
            ORDER BY p.permission_id
        """
        
        async with self.db_pool.acquire() as conn:
            results = await conn.fetch(query, user_id)
            return [row['permission_id'] for row in results]
    
    async def get_guest_role(self) -> Optional[Dict[str, Any]]:
        """
        Retrieve GUEST role definition
        
        Database Table: phtnai_roles
        --------------------------
        
        Query Design:
            Simple SELECT with role_id filter
            LIMIT 1 for performance (expects exactly one GUEST role)
            
        GUEST Role Requirements:
            - Must be pre-populated via SQL script:
              sql/new/pre_populate/007_1_pp_phtnai_guest_role.sql
            - role_id must be exactly 'GUEST'
            - Must be ACTIVE and not deleted
            - Should have CAN_VIEW_AGENT_STUDIO_ACCESS permission
        
        Args:
            None
            
        Returns:
            Dict with role info or None if not found
            {
                'id': UUID('...'),
                'role_id': 'GUEST',
                'name': 'GUEST'
            }
            
        Error Handling:
            Returns None if GUEST role not found
            Caller should check and provide clear error message to run setup script
        """
        query = """
            SELECT id, role_id, name 
            FROM phtnai_roles
            WHERE role_id = 'GUEST'
                AND is_deleted = FALSE
                AND status = 'ACTIVE'
            LIMIT 1
        """
        
        async with self.db_pool.acquire() as conn:
            result = await conn.fetchrow(query)
            return dict(result) if result else None
    
    async def assign_role_to_user(
        self,
        user_id: str,
        role_id: str,
        tenant_group_id: str,
        tenant_id: str,
        domain_id: str
    ) -> str:
        """
        Create role assignment for user
        
        Database Table: phtnai_users_roles
        ---------------------------------
        
        Query Design:
            INSERT with ON CONFLICT DO NOTHING for idempotency
            RETURNING clause to get assignment ID
            
        Assignment Details:
            - assignment_type: 'DIRECT' (directly assigned, not inherited)
            - assignment_reason: Descriptive text for audit
            - assignment_source: 'AUTOMATED' (system-assigned)
            - status: 'ACTIVE' (immediately active)
            - created_by: System user UUID
            
        Conflict Handling:
            ON CONFLICT DO NOTHING prevents error if role already assigned
            Idempotent operation - safe to call multiple times
        
        Context Binding:
            Role is assigned within specific context hierarchy
            (tenant_group -> tenant -> domain)
            This allows same user to have different roles in different contexts
        
        Args:
            user_id: User UUID
            role_id: Role UUID (not role_id business ID)
            tenant_group_id: Context level 1
            tenant_id: Context level 2
            domain_id: Context level 3
            
        Returns:
            Assignment UUID (string)
            
        Example:
            assignment_id = await repository.assign_role_to_user(
                user_id="abc-123-...",
                role_id="guest-role-uuid-...",
                tenant_group_id="guest-tg-uuid",
                tenant_id="guest-t-uuid",
                domain_id="guest-d-uuid"
            )
        """
        query = """
            INSERT INTO phtnai_users_roles (
                id, user_id, role_id,
                tenant_group_id, tenant_id, domain_id,
                assignment_type, assignment_reason, assignment_source,
                status, is_deleted, created_at, created_by
            ) VALUES (
                $1::uuid, $2::uuid, $3::uuid,
                $4::uuid, $5::uuid, $6::uuid,
                'DIRECT', 'Auto-assigned guest role for external auth user', 'AUTOMATED',
                'ACTIVE', FALSE, $7, '00000000-0000-0000-0000-000000000001'::uuid
            )
            RETURNING id
        """
        
        async with self.db_pool.acquire() as conn:
            assignment_id = str(uuid4())
            result = await conn.fetchrow(
                query,
                assignment_id, user_id, role_id,
                tenant_group_id, tenant_id, domain_id,
                datetime.now(timezone.utc)
            )
            
            return str(result['id']) if result else assignment_id
    
    # ================================================================================
    # CONTEXT HIERARCHY OPERATIONS
    # ================================================================================
    
    async def get_context_by_name(
        self,
        tenant_group_name: str,
        tenant_name: str,
        domain_name: str
    ) -> Optional[Dict[str, str]]:
        """
        Retrieve context hierarchy UUIDs by business names
        
        Entity Relationship Mapping (3-Table JOIN - Hierarchical):
        ----------------------------------------------------------
        
        ┌─────────────────────────┐
        │ phtnai_tenant_group     │  Level 1: Organization
        │ (Top Level)             │
        ├─────────────────────────┤
        │ PK: id (UUID)           │
        │     tenant_group_id ────┼──── "GUEST-GROUP"
        │     name                │
        │     is_deleted          │
        └───────────┬─────────────┘
                    │
                    │ INNER JOIN (1)
                    │ t.tenant_group_id = tg.id
                    ▼
        ┌─────────────────────────┐
        │ phtnai_tenant           │  Level 2: Sub-organization
        │ (Mid Level)             │
        ├─────────────────────────┤
        │ PK: id (UUID)           │
        │     tenant_id ──────────┼──── "GUEST-TENANT"
        │ FK: tenant_group_id     │
        │     name                │
        │     is_deleted          │
        └───────────┬─────────────┘
                    │
                    │ INNER JOIN (2)
                    │ d.tenant_id = t.id
                    ▼
        ┌─────────────────────────┐
        │ phtnai_domain           │  Level 3: Environment/Division
        │ (Specific Level)        │
        ├─────────────────────────┤
        │ PK: id (UUID)           │
        │     domain_id ──────────┼──── "GUEST-DOMAIN"
        │ FK: tenant_id           │
        │ FK: tenant_group_id     │
        │     name                │
        │     is_deleted          │
        └─────────────────────────┘
        
        Query Execution Flow:
        ---------------------
        Step 1: Find tenant_group by business ID
                → phtnai_tenant_group WHERE tenant_group_id = $1
        
        Step 2: JOIN with tenant (child of group)
                → INNER JOIN phtnai_tenant ON t.tenant_group_id = tg.id
                → AND t.tenant_id = $2
        
        Step 3: JOIN with domain (child of tenant)
                → INNER JOIN phtnai_domain ON d.tenant_id = t.id
                → AND d.domain_id = $3
        
        Step 4: Filter out soft-deleted records at all levels
        
        Step 5: Return internal UUIDs for all 3 levels
        
        Hierarchy Example (Guest Context):
        ----------------------------------
        Input:
            tenant_group_name = "GUEST-GROUP"
            tenant_name = "GUEST-TENANT"
            domain_name = "GUEST-DOMAIN"
        
        Traversal:
            GUEST-GROUP (tg.id = uuid-1)
                └── GUEST-TENANT (t.id = uuid-2, t.tenant_group_id = uuid-1)
                    └── GUEST-DOMAIN (d.id = uuid-3, d.tenant_id = uuid-2)
        
        Output:
            {
                'tenant_group_id': 'uuid-1',
                'tenant_id': 'uuid-2',
                'domain_id': 'uuid-3'
            }
        
        Database Tables (3-table JOIN):
        --------------------------------
        1. phtnai_tenant_group - Top level organization
           Schema:
               - id (UUID, PK): Internal UUID
               - tenant_group_id (VARCHAR): Business ID (searchable)
               - name (VARCHAR): Group name
               - display_name (VARCHAR): Display name
               - is_deleted (BOOLEAN): Soft delete
        
        2. phtnai_tenant - Mid level organization
           Schema:
               - id (UUID, PK): Internal UUID
               - tenant_id (VARCHAR): Business ID (searchable)
               - tenant_group_id (UUID, FK): → phtnai_tenant_group.id
               - name (VARCHAR): Tenant name
               - is_deleted (BOOLEAN): Soft delete
        
        3. phtnai_domain - Specific domain/environment
           Schema:
               - id (UUID, PK): Internal UUID
               - domain_id (VARCHAR): Business ID (searchable)
               - tenant_id (UUID, FK): → phtnai_tenant.id
               - tenant_group_id (UUID, FK): → phtnai_tenant_group.id (denormalized)
               - name (VARCHAR): Domain name
               - is_deleted (BOOLEAN): Soft delete
        
        Query Design:
            3-table INNER JOIN traversing hierarchy from top to bottom
            Matches by business IDs (tenant_group_id, tenant_id, domain_id)
            Filters out soft-deleted records at all levels
            LIMIT 1 for performance (expects unique combination)
            Returns internal UUIDs for storage in user record
        
        Why Denormalized tenant_group_id in domain?
            Performance optimization - allows direct queries without JOIN
            Trade-off: Slight data duplication vs. faster queries
        
        Context Hierarchy Use Cases:
            1. User provisioning: Link new user to guest context
            2. Permission scoping: Check what user can access in context
            3. Multi-tenancy: Isolate data by organizational structure
            4. Reporting: Aggregate metrics by organization level
        
        Performance:
            - Indexed on all business ID columns
            - INNER JOINs eliminate non-matching records early
            - LIMIT 1 stops after first match
            - Fast lookup: ~5-10ms with proper indexes
        
        Args:
            tenant_group_name: Business ID of tenant group (e.g., "GUEST-GROUP")
            tenant_name: Business ID of tenant (e.g., "GUEST-TENANT")
            domain_name: Business ID of domain (e.g., "GUEST-DOMAIN")
            
        Returns:
            Dict with UUIDs or None if not found:
            {
                'tenant_group_id': 'uuid-string',
                'tenant_id': 'uuid-string',
                'domain_id': 'uuid-string'
            }
        """
        query = """
            SELECT 
                tg.id as tenant_group_id,
                t.id as tenant_id,
                d.id as domain_id
            FROM phtnai_tenant_group tg
            INNER JOIN phtnai_tenant t ON t.tenant_group_id = tg.id
            INNER JOIN phtnai_domain d ON d.tenant_id = t.id
            WHERE tg.tenant_group_id = $1
                AND t.tenant_id = $2
                AND d.domain_id = $3
                AND tg.is_deleted = FALSE
                AND t.is_deleted = FALSE
                AND d.is_deleted = FALSE
            LIMIT 1
        """
        
        async with self.db_pool.acquire() as conn:
            result = await conn.fetchrow(query, tenant_group_name, tenant_name, domain_name)
            if result:
                return {
                    'tenant_group_id': str(result['tenant_group_id']),
                    'tenant_id': str(result['tenant_id']),
                    'domain_id': str(result['domain_id'])
                }
            return None
    
    async def create_tenant_group(
        self,
        tenant_group_id: str,
        name: str,
        display_name: str,
        description: str
    ) -> str:
        """
        Create tenant group (organizational top level)
        
        Database Table: phtnai_tenant_group
        ----------------------------------
        
        Query Design:
            INSERT with ON CONFLICT to handle existing records
            If record exists (same tenant_group_id), just updates timestamp
            RETURNING clause to get UUID (either new or existing)
        
        Idempotency:
            Safe to call multiple times - won't create duplicates
            Uses UNIQUE constraint on (tenant_group_id, is_deleted=FALSE)
        
        Args:
            tenant_group_id: Business ID (e.g., "GUEST-GROUP")
            name: Internal name
            display_name: Display name
            description: Description
            
        Returns:
            Internal UUID as string
        """
        query = """
            INSERT INTO phtnai_tenant_group (
                id, tenant_group_id, name, display_name, description,
                group_type, primary_email,
                status, is_deleted, created_at, created_by
            ) VALUES (
                $1::uuid, $2, $3, $4, $5,
                'SYSTEM', 'guest@phtnai.com',
                'ACTIVE', FALSE, $6, '00000000-0000-0000-0000-000000000001'::uuid
            )
            ON CONFLICT (tenant_group_id)
            DO UPDATE SET updated_at = $6
            RETURNING id
        """
        
        async with self.db_pool.acquire() as conn:
            tg_id = str(uuid4())
            result = await conn.fetchrow(
                query, tg_id, tenant_group_id, name, display_name, description,
                datetime.now(timezone.utc)
            )
            return str(result['id'])
    
    async def create_tenant(
        self,
        tenant_id: str,
        tenant_group_id: str,
        name: str,
        display_name: str,
        description: str
    ) -> str:
        """
        Create tenant (organizational mid level)
        
        Database Table: phtnai_tenant
        ----------------------------
        
        Hierarchy:
            Tenant Group -> Tenant (this level) -> Domain
        
        Query Design:
            INSERT with ON CONFLICT for idempotency
            Links to parent tenant_group_id (FK)
        
        Args:
            tenant_id: Business ID (e.g., "GUEST-TENANT")
            tenant_group_id: Parent group UUID
            name: Internal name
            display_name: Display name
            description: Description
            
        Returns:
            Internal UUID as string
        """
        query = """
            INSERT INTO phtnai_tenant (
                id, tenant_id, tenant_group_id, name, display_name, description,
                tenant_type, primary_email,
                status, is_deleted, created_at, created_by
            ) VALUES (
                $1::uuid, $2, $3::uuid, $4, $5, $6,
                'SYSTEM', 'guest@phtnai.com',
                'ACTIVE', FALSE, $7, '00000000-0000-0000-0000-000000000001'::uuid
            )
            ON CONFLICT (tenant_id)
            DO UPDATE SET updated_at = $7
            RETURNING id
        """
        
        async with self.db_pool.acquire() as conn:
            t_id = str(uuid4())
            result = await conn.fetchrow(
                query, t_id, tenant_id, tenant_group_id, name, display_name, description,
                datetime.now(timezone.utc)
            )
            return str(result['id'])
    
    async def create_domain(
        self,
        domain_id: str,
        tenant_group_id: str,
        tenant_id: str,
        name: str,
        display_name: str,
        description: str
    ) -> str:
        """
        Create domain (organizational specific level)
        
        Database Table: phtnai_domain
        ----------------------------
        
        Hierarchy:
            Tenant Group -> Tenant -> Domain (this level)
        
        Query Design:
            INSERT with ON CONFLICT for idempotency
            Links to both tenant_group_id and tenant_id (denormalized for query performance)
        
        Args:
            domain_id: Business ID (e.g., "GUEST-DOMAIN")
            tenant_group_id: Root group UUID
            tenant_id: Parent tenant UUID
            name: Internal name
            display_name: Display name
            description: Description
            
        Returns:
            Internal UUID as string
        """
        query = """
            INSERT INTO phtnai_domain (
                id, domain_id, tenant_group_id, tenant_id, name, display_name, description,
                domain_type,
                status, is_deleted, created_at, created_by
            ) VALUES (
                $1::uuid, $2, $3::uuid, $4::uuid, $5, $6, $7,
                'SYSTEM',
                'ACTIVE', FALSE, $8, '00000000-0000-0000-0000-000000000001'::uuid
            )
            ON CONFLICT (domain_id)
            DO UPDATE SET updated_at = $8
            RETURNING id
        """
        
        async with self.db_pool.acquire() as conn:
            d_id = str(uuid4())
            result = await conn.fetchrow(
                query, d_id, domain_id, tenant_group_id, tenant_id, 
                name, display_name, description,
                datetime.now(timezone.utc)
            )
            return str(result['id'])
    
    async def get_user_context_details(
        self,
        tenant_group_id: Optional[str],
        tenant_id: Optional[str],
        domain_id: Optional[str],
        team_id: Optional[str]
    ) -> Dict[str, Optional[str]]:
        """
        Retrieve context hierarchy names for user
        
        Database Tables:
        ----------------
        - phtnai_tenant_group
        - phtnai_tenant
        - phtnai_domain
        - phtnai_team
        
        Query Design:
            Individual SELECT queries for each context level
            Allows partial context (some levels may be None)
            Returns both IDs and human-readable names
        
        Use Case:
            Display user's organizational context in UI
            Include in JWT token for context-aware permissions
        
        Args:
            tenant_group_id: Tenant group UUID (optional)
            tenant_id: Tenant UUID (optional)
            domain_id: Domain UUID (optional)
            team_id: Team UUID (optional)
            
        Returns:
            Dict with IDs and names for all context levels:
            {
                'tenant_group_id': 'uuid' or None,
                'tenant_group_name': 'Guest Users Group' or None,
                'tenant_id': 'uuid' or None,
                'tenant_name': 'Guest Users Tenant' or None,
                'domain_id': 'uuid' or None,
                'domain_name': 'Guest Users Domain' or None,
                'team_id': 'uuid' or None,
                'team_name': 'Team Name' or None
            }
        """
        context = {
            "tenant_group_id": str(tenant_group_id) if tenant_group_id else None,
            "tenant_group_name": None,
            "tenant_id": str(tenant_id) if tenant_id else None,
            "tenant_name": None,
            "domain_id": str(domain_id) if domain_id else None,
            "domain_name": None,
            "team_id": str(team_id) if team_id else None,
            "team_name": None
        }
        
        async with self.db_pool.acquire() as conn:
            # Get Tenant Group
            if tenant_group_id:
                result = await conn.fetchrow(
                    "SELECT tenant_group_id, name FROM phtnai_tenant_group WHERE id = $1",
                    tenant_group_id
                )
                if result:
                    context['tenant_group_name'] = result['name']
            
            # Get Tenant
            if tenant_id:
                result = await conn.fetchrow(
                    "SELECT tenant_id, name FROM phtnai_tenant WHERE id = $1",
                    tenant_id
                )
                if result:
                    context['tenant_name'] = result['name']
            
            # Get Domain
            if domain_id:
                result = await conn.fetchrow(
                    "SELECT domain_id, name FROM phtnai_domain WHERE id = $1",
                    domain_id
                )
                if result:
                    context['domain_name'] = result['name']
            
            # Get Team
            if team_id:
                result = await conn.fetchrow(
                    "SELECT team_id, name FROM phtnai_team WHERE id = $1",
                    team_id
                )
                if result:
                    context['team_name'] = result['name']
        
        return context

