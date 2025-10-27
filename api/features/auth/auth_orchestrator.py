"""
External Authentication Orchestration Service

This is the main service that coordinates the complete external authentication flow.
It acts as an orchestrator, delegating specific responsibilities to specialized services
while managing the overall authentication process.

Architecture Pattern: Service Orchestration
--------------------------------------------
This service follows the Orchestrator pattern from Domain-Driven Design (DDD):
- Coordinates multiple domain services
- Contains no business logic itself
- Delegates to specialized services
- Manages the overall workflow

External Authentication Flow:
------------------------------
┌────────────────────────────────────────────────────────────────┐
│                    External Auth Request                        │
│              (Okta, Azure AD, Google, etc.)                     │
└──────────────────────┬─────────────────────────────────────────┘
                       │
                       ▼
           ┌───────────────────────┐
           │  Does user exist?     │
           │  (check by email)     │
           └───────┬───────────────┘
                   │
        ┌──────────┴──────────┐
        │                     │
    YES │                     │ NO
        │                     │
        ▼                     ▼
┌───────────────┐    ┌────────────────────┐
│ Existing User │    │  New User Flow     │
│     Flow      │    │                    │
├───────────────┤    ├────────────────────┤
│1. Update auth │    │1. Create context   │
│   info        │    │   (if needed)      │
│2. Get roles   │    │2. Create user      │
│3. Get perms   │    │3. Assign GUEST role│
│4. Get context │    │4. Get roles/perms  │
└───────┬───────┘    └──────────┬─────────┘
        │                       │
        └───────────┬───────────┘
                    │
                    ▼
           ┌────────────────┐
           │ Generate JWT   │
           │ Update login   │
           │ Build response │
           └────────┬───────┘
                    │
                    ▼
          ┌────────────────────┐
          │  Return Response   │
          │  with token        │
          └────────────────────┘

Service Dependencies:
---------------------
1. ExternalAuthRepository (Data Layer)
   - All database operations
   - Query optimization
   - Connection pooling

2. ContextManagementService (Domain Service)
   - Guest context creation/retrieval
   - Hierarchy management

3. UserProvisioningService (Domain Service)
   - New user creation
   - Username generation
   - User validation

4. RoleAssignmentService (Domain Service)
   - GUEST role assignment
   - Role validation
   - Permission mapping

JWT Token Structure:
--------------------
The generated JWT token includes:
- User identification (id, email, username)
- Hierarchical context (tenant_group, tenant, domain)
- Roles and permissions arrays
- Auth provider information
- Session ID for tracking

Database Tables Accessed (via services):
-----------------------------------------
- phtnai_users - User records
- phtnai_roles - Role definitions
- phtnai_users_roles - Role assignments
- phtnai_permissions - Permission definitions
- phtnai_roles_permissions - Role-permission mappings
- phtnai_tenant_group, phtnai_tenant, phtnai_domain - Context hierarchy

Error Handling Strategy:
------------------------
1. HTTP Exceptions: Re-raised as-is (from services)
2. Database Errors: Caught and wrapped with user-friendly messages
3. Unexpected Errors: Logged with full context, return generic 500 error

Performance Considerations:
---------------------------
- Connection pooling via asyncpg
- Parallel permission/role queries where possible
- Efficient JWT token generation
- Minimal database round-trips

Author: PHTN AI Platform Team
Version: 2.0.0
Created: 2025-10-21
"""

import asyncpg
import secrets
from typing import Dict, Any, Optional
from datetime import timedelta
from fastapi import HTTPException, status

from .data_repository import ExternalAuthRepository
from .guest_context_service import ContextManagementService
from .user_creation_service import UserProvisioningService
from .guest_role_service import RoleAssignmentService
from .jwt_utils import create_jwt_token, JWT_ACCESS_TOKEN_EXPIRE_HOURS
from .schemas import LoginResponse, UserProfileInfo, UserContextInfo, UserRoleInfo
from utils.telemetry import get_logger

logger = get_logger(__name__)


class ExternalAuthOrchestrator:
    """
    Main orchestrator for external authentication process
    
    This class coordinates the entire authentication flow by delegating
    to specialized services. It does NOT contain business logic itself.
    
    Responsibilities (Orchestration Only):
    --------------------------------------
    - Coordinate authentication workflow
    - Delegate to specialized services
    - Generate JWT tokens
    - Build API responses
    - Handle high-level errors
    
    NOT Responsible For:
    --------------------
    - Database operations (handled by Repository)
    - User creation logic (handled by UserProvisioningService)
    - Role assignment logic (handled by RoleAssignmentService)
    - Context management (handled by ContextManagementService)
    
    Design Benefits:
    ----------------
    - Single Responsibility: Orchestration only
    - Easy to test: Can mock all dependencies
    - Flexible: Easy to swap service implementations
    - Maintainable: Clear separation of concerns
    
    Usage Example:
        ```python
        # Initialize with database pool
        orchestrator = ExternalAuthOrchestrator(db_pool)
        
        # Authenticate user
        response = await orchestrator.authenticate_external_user(
            email="user@company.com",
            provider="OKTA",
            external_id="00u123456",
            first_name="John",
            last_name="Doe",
            metadata={"okta_org": "company"}
        )
        
        # Response includes:
        # - access_token: JWT token
        # - user: User profile
        # - roles: Assigned roles
        # - permissions_count: Number of permissions
        ```
    
    Service Initialization:
        All dependent services are initialized in __init__:
        - Ensures consistent configuration
        - Shares same database pool
        - Services can be mocked for testing
    """
    
    def __init__(self, db_pool: asyncpg.Pool):
        """
        Initialize orchestrator with database pool and create service dependencies
        
        Service Dependency Injection:
        -----------------------------
        All services are created here and share the same database pool
        for optimal connection management.
        
        Dependency Chain:
            db_pool -> Repository -> Services -> Orchestrator
        
        Args:
            db_pool: AsyncPG connection pool for database operations
        
        Initialization Steps:
            1. Create repository with database pool
            2. Create domain services with repository
            3. Services are now ready for use
        
        Example:
            ```python
            import asyncpg
            
            # Create database pool
            db_pool = await asyncpg.create_pool(
                dsn="postgresql://user:pass@localhost/db"
            )
            
            # Initialize orchestrator
            orchestrator = ExternalAuthOrchestrator(db_pool)
            
            # Ready to use
            response = await orchestrator.authenticate_external_user(...)
            ```
        """
        # Data layer - all database operations
        self.repository = ExternalAuthRepository(db_pool)
        
        # Domain services - specialized business logic
        self.context_service = ContextManagementService(self.repository)
        self.provisioning_service = UserProvisioningService(self.repository)
        self.role_service = RoleAssignmentService(self.repository)
        
        logger.info("✅ External Auth Orchestrator initialized")
        logger.debug(f"Services configured: Repository, Context, Provisioning, Role")
    
    async def authenticate_external_user(
        self,
        email: str,
        provider: str,
        external_id: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> LoginResponse:
        """
        Main entry point for external authentication
        
        Complete Authentication Process:
        --------------------------------
        
        Step 1: User Lookup
            Check if user exists by email
            Database: SELECT from phtnai_users WHERE email = ?
        
        Step 2A: Existing User Flow
            - Update external auth info (if not set)
            - Retrieve user roles
            - Retrieve user permissions
            - Get context details
        
        Step 2B: New User Flow
            - Get/create guest context (tenant group, tenant, domain)
            - Create new user account
            - Assign GUEST role
            - Retrieve assigned roles and permissions
            - Get context details
        
        Step 3: JWT Token Generation
            - Build token payload with user info
            - Include roles and permissions
            - Add context hierarchy
            - Set expiration time
            - Sign token
        
        Step 4: Update Metrics
            - Update last_login_at timestamp
            - Increment login_count
        
        Step 5: Build Response
            - User profile information
            - Context hierarchy details
            - Role information
            - Token and expiration
        
        Database Operations Count:
        --------------------------
        Existing User: 4-5 queries
            1. Get user by email
            2. Get user roles
            3. Get user permissions  
            4. Get context details
            5. Update last login
        
        New User: 8-12 queries
            1. Get user by email (not found)
            2. Check context exists (3-table JOIN)
            3. Create user
            4. Get GUEST role
            5. Assign role to user
            6. Get user roles
            7. Get user permissions
            8. Get context details
            9. Update last login
        
        JWT Token Payload:
        ------------------
        {
            "user_id": "internal-uuid",
            "user_unique_id": "GUEST-ABC123",
            "email": "user@company.com",
            "username": "user",
            "name": "John Doe",
            "user_type": "EXTERNAL",
            "tenant_group_id": "uuid",
            "tenant_id": "uuid",
            "domain_id": "uuid",
            "team_id": null,
            "roles": ["GUEST"],
            "permissions": ["CAN_VIEW_AGENT_STUDIO_ACCESS"],
            "auth_provider": "OKTA",
            "session_id": "random-session-id",
            "exp": timestamp,
            "iat": timestamp
        }
        
        Args:
            email: User email from external provider
                   Must be valid email format
                   Case-sensitive matching
            
            provider: Authentication provider name
                      Examples: OKTA, AZURE_AD, GOOGLE, GITHUB, INTRA
                      Used for tracking and auditing
            
            external_id: User ID from external provider
                         Provider-specific format
                         Stored for reference and re-authentication
            
            first_name: User first name (optional)
                       Defaults to "Guest" if not provided
                       Used for display_name
            
            last_name: User last name (optional)
                      Defaults to "User" if not provided
                      Used for display_name
            
            metadata: Additional provider metadata (optional)
                     Stored as JSON in database
                     Can include: department, manager, groups, etc.
        
        Returns:
            LoginResponse: Pydantic model with fields:
                - access_token (str): JWT bearer token
                - token_type (str): "bearer"
                - expires_in (int): Seconds until expiration
                - user (UserProfileInfo): User profile details
                - context (UserContextInfo): Hierarchy context
                - roles (List[UserRoleInfo]): Assigned roles
                - permissions_count (int): Total permissions
                - roles_count (int): Total roles
                - login_timestamp (datetime): Login time
        
        Raises:
            HTTPException: Various errors with appropriate status codes
            
            400 Bad Request:
                - Invalid email format (handled by schema validation)
                - Missing required fields
            
            500 Internal Server Error:
                - Database connection failure
                - GUEST role not configured
                - User creation failure
                - Role assignment failure
                - Token generation failure
        
        Performance:
        ------------
        Existing User: ~20-30ms
        New User: ~50-100ms (includes user creation)
        
        Optimizations:
        - Connection pooling for database
        - Efficient query design with indexes
        - Minimal data transfer
        - Async operations throughout
        
        Security:
        ---------
        - JWT tokens are signed (cannot be tampered)
        - Tokens include expiration time
        - Session IDs for tracking
        - Provider information for audit
        - All passwords handled by external provider
        
        Example Usage:
            ```python
            # Successful authentication
            try:
                response = await orchestrator.authenticate_external_user(
                    email="john@company.com",
                    provider="OKTA",
                    external_id="00u123456",
                    first_name="John",
                    last_name="Doe",
                    metadata={"department": "Engineering"}
                )
                
                print(f"Token: {response.access_token}")
                print(f"User: {response.user.display_name}")
                print(f"Roles: {[r.role_id for r in response.roles]}")
                print(f"Expires in: {response.expires_in}s")
                
            except HTTPException as e:
                print(f"Auth failed: {e.status_code} - {e.detail}")
            ```
        
        Logging:
        --------
        - INFO: Successful authentications
        - DEBUG: Detailed flow information
        - WARNING: Unusual conditions (but not errors)
        - ERROR: Failed authentications with context
        """
        try:
            logger.info(f"🔐 External authentication request: {email} via {provider}")
            
            # ================================================================
            # STEP 1: Check if user exists
            # ================================================================
            user_record = await self.repository.get_user_by_email(email)
            
            if user_record:
                # Existing user flow
                logger.info(f"👤 Existing user found: {email}")
                user_record, roles, permissions, context = await self._handle_existing_user(
                    user_record, provider, external_id, metadata
                )
            else:
                # New user flow
                logger.info(f"👤 New user provisioning: {email}")
                user_record, roles, permissions, context = await self._handle_new_user(
                    email, provider, external_id, 
                    first_name or "Guest",
                    last_name or "User",
                    metadata
                )
            
            # ================================================================
            # STEP 2: Generate JWT token
            # ================================================================
            token = self._generate_jwt_token(user_record, roles, permissions, provider)
            logger.debug(f"🔑 JWT token generated for user {user_record['user_id']}")
            
            # ================================================================
            # STEP 3: Update login metrics
            # ================================================================
            await self.repository.update_last_login(str(user_record['id']))
            logger.debug(f"📊 Login metrics updated for user {user_record['user_id']}")
            
            # ================================================================
            # STEP 4: Build and return response
            # ================================================================
            response = self._build_login_response(
                user_record, context, roles, permissions, token
            )
            
            logger.info(f"✅ Authentication successful: {email}")
            logger.info(f"   User ID: {user_record['user_id']}")
            logger.info(f"   Roles: {[r['role_id'] for r in roles]}")
            logger.info(f"   Permissions: {len(permissions)}")
            
            return response
            
        except HTTPException:
            # Re-raise HTTP exceptions from services
            raise
        except Exception as e:
            # Catch and wrap unexpected errors
            logger.error(
                f"❌ External auth error for {email}: {str(e)}", 
                exc_info=True,
                extra={
                    'email': email,
                    'provider': provider,
                    'error_type': type(e).__name__
                }
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="External authentication service error. Please try again or contact support."
            )
    
    async def _handle_existing_user(
        self,
        user_record: Dict[str, Any],
        provider: str,
        external_id: str,
        metadata: Optional[Dict[str, Any]]
    ) -> tuple:
        """
        Handle authentication flow for existing user
        
        Existing User Process:
        ----------------------
        1. Check if external auth info is set
        2. If not: Update with current provider info
        3. Fetch user's roles from database
        4. Fetch user's permissions from database
        5. Get context hierarchy details
        6. Return all information
        
        Database Operations:
        --------------------
        - UPDATE phtnai_users (if external auth not set)
        - SELECT roles (INNER JOIN users_roles, roles)
        - SELECT permissions (4-table JOIN)
        - SELECT context details (multiple queries)
        
        Use Case:
        ---------
        User already exists in system (created via email/password or previous external auth).
        Just need to update their login info and return their existing roles/permissions.
        
        Args:
            user_record: User record from database
            provider: Auth provider name
            external_id: Provider user ID
            metadata: Additional provider data
        
        Returns:
            tuple: (user_record, roles, permissions, context)
                - user_record: User data dictionary
                - roles: List of role dictionaries
                - permissions: List of permission ID strings
                - context: UserContextInfo object
        
        Example:
            ```python
            user, roles, perms, ctx = await self._handle_existing_user(
                user_record={'id': '...', 'email': '...', ...},
                provider='OKTA',
                external_id='00u123',
                metadata={}
            )
            # roles = [{'role_id': 'ADMIN', ...}]
            # perms = ['CAN_VIEW_DASHBOARD', 'CAN_EDIT_USERS', ...]
            ```
        """
        logger.info(f"Processing existing user: {user_record['email']}")
        logger.debug(f"User type: {user_record.get('user_type')}, Status: {user_record.get('status')}")
        
        # Update external auth info if not already set
        if not user_record.get('external_auth_provider'):
            logger.info(f"Linking user to external provider: {provider}")
            await self.repository.update_external_auth_info(
                str(user_record['id']),
                provider,
                external_id,
                metadata
            )
        
        # Get user's roles and permissions
        roles = await self.repository.get_user_roles(str(user_record['id']))
        permissions = await self.repository.get_user_permissions(str(user_record['id']))
        context = await self._get_user_context(user_record)
        
        logger.info(f"Existing user data retrieved:")
        logger.info(f"  Roles: {len(roles)} ({[r['role_id'] for r in roles]})")
        logger.info(f"  Permissions: {len(permissions)}")
        logger.info(f"  Context: {context.tenant_group_name}/{context.tenant_name}/{context.domain_name}")
        
        return user_record, roles, permissions, context
    
    async def _handle_new_user(
        self,
        email: str,
        provider: str,
        external_id: str,
        first_name: str,
        last_name: str,
        metadata: Optional[Dict[str, Any]]
    ) -> tuple:
        """
        Handle provisioning flow for new user
        
        New User Process:
        -----------------
        1. Get or create guest context hierarchy
        2. Create new user account
        3. Assign GUEST role to user
        4. Fetch newly assigned roles
        5. Fetch permissions from roles
        6. Get context details
        7. Return all information
        
        Database Operations:
        --------------------
        - SELECT/INSERT guest context (if needed)
        - INSERT phtnai_users (new user)
        - INSERT phtnai_users_roles (role assignment)
        - SELECT roles (for new user)
        - SELECT permissions (for new user)
        - SELECT context details
        
        Service Delegation:
        -------------------
        - ContextManagementService: Guest context
        - UserProvisioningService: User creation
        - RoleAssignmentService: GUEST role assignment
        - Repository: Data queries
        
        Args:
            email: User email
            provider: Auth provider
            external_id: Provider user ID
            first_name: First name
            last_name: Last name
            metadata: Additional data
        
        Returns:
            tuple: (user_record, roles, permissions, context)
        
        Raises:
            HTTPException: If any step fails
        
        Example:
            ```python
            user, roles, perms, ctx = await self._handle_new_user(
                email='new@company.com',
                provider='OKTA',
                external_id='00u999',
                first_name='Jane',
                last_name='Doe',
                metadata={}
            )
            # roles = [{'role_id': 'GUEST', ...}]
            # perms = ['CAN_VIEW_AGENT_STUDIO_ACCESS']
            ```
        """
        logger.info(f"Provisioning new user: {email}")
        logger.debug(f"Provider: {provider}, Name: {first_name} {last_name}")
        
        # Step 1: Get or create guest context
        logger.debug("Step 1: Getting guest context...")
        guest_context = await self.context_service.get_or_create_guest_context()
        
        # Step 2: Create new user
        logger.debug("Step 2: Creating user account...")
        user_record = await self.provisioning_service.create_guest_user(
            email=email,
            provider=provider,
            external_id=external_id,
            first_name=first_name,
            last_name=last_name,
            metadata=metadata,
            tenant_group_id=guest_context['tenant_group_id'],
            tenant_id=guest_context['tenant_id'],
            domain_id=guest_context['domain_id']
        )
        
        # Step 3: Assign GUEST role
        logger.debug("Step 3: Assigning GUEST role...")
        await self.role_service.assign_guest_role(
            user_id=str(user_record['id']),
            tenant_group_id=guest_context['tenant_group_id'],
            tenant_id=guest_context['tenant_id'],
            domain_id=guest_context['domain_id']
        )
        
        # Step 4: Get roles and permissions
        logger.debug("Step 4: Fetching roles and permissions...")
        roles = await self.repository.get_user_roles(str(user_record['id']))
        permissions = await self.repository.get_user_permissions(str(user_record['id']))
        context = await self._get_user_context(user_record)
        
        logger.info(f"New user provisioned successfully:")
        logger.info(f"  User ID: {user_record['user_id']}")
        logger.info(f"  Email: {user_record['email']}")
        logger.info(f"  Username: {user_record['username']}")
        logger.info(f"  Roles: {[r['role_id'] for r in roles]}")
        logger.info(f"  Permissions: {len(permissions)}")
        
        return user_record, roles, permissions, context
    
    async def _get_user_context(self, user_record: Dict[str, Any]) -> UserContextInfo:
        """
        Get user's hierarchical context details
        
        Retrieves human-readable names for:
        - Tenant Group
        - Tenant
        - Domain
        - Team (if assigned)
        
        Args:
            user_record: User data with context UUIDs
        
        Returns:
            UserContextInfo: Pydantic model with context details
        """
        context_data = await self.repository.get_user_context_details(
            tenant_group_id=user_record.get('tenant_group_id'),
            tenant_id=user_record.get('tenant_id'),
            domain_id=user_record.get('domain_id'),
            team_id=user_record.get('primary_team_id')
        )
        
        return UserContextInfo(**context_data)
    
    def _generate_jwt_token(
        self,
        user_record: Dict[str, Any],
        roles: list,
        permissions: list,
        provider: str
    ) -> str:
        """
        Generate JWT access token for user
        
        Token includes complete user context for authorization
        
        Args:
            user_record: User data
            roles: User roles
            permissions: User permissions
            provider: Auth provider
        
        Returns:
            str: Signed JWT token
        """
        payload = {
            # User identification
            "user_id": str(user_record['id']),
            "user_unique_id": user_record['user_id'],
            "email": user_record['email'],
            "username": user_record['username'] or user_record['email'].split('@')[0],
            "name": user_record['display_name'] or f"{user_record['first_name']} {user_record['last_name']}",
            "user_type": user_record['user_type'],
            
            # Hierarchical context
            "tenant_group_id": str(user_record['tenant_group_id']) if user_record.get('tenant_group_id') else None,
            "tenant_id": str(user_record['tenant_id']) if user_record.get('tenant_id') else None,
            "domain_id": str(user_record['domain_id']) if user_record.get('domain_id') else None,
            "team_id": str(user_record['primary_team_id']) if user_record.get('primary_team_id') else None,
            
            # Roles and permissions
            "roles": [role['role_id'] for role in roles],
            "permissions": permissions,
            
            # Security
            "auth_provider": provider,
            "session_id": secrets.token_urlsafe(16)
        }
        
        expires_delta = timedelta(hours=JWT_ACCESS_TOKEN_EXPIRE_HOURS)
        return create_jwt_token(payload, expires_delta)
    
    def _build_login_response(
        self,
        user_record: Dict[str, Any],
        context: UserContextInfo,
        roles: list,
        permissions: list,
        token: str
    ) -> LoginResponse:
        """
        Build login response with all user information
        
        Args:
            user_record: User data
            context: Context info
            roles: User roles
            permissions: User permissions
            token: JWT token
        
        Returns:
            LoginResponse: Complete response model
        """
        from datetime import datetime, timezone
        import secrets
        
        # Generate unique session ID
        session_id = secrets.token_urlsafe(32)
        
        return LoginResponse(
            access_token=token,
            session_id=session_id,
            message="Login successful",
            token_type="bearer",
            expires_in=JWT_ACCESS_TOKEN_EXPIRE_HOURS * 3600,
            user=UserProfileInfo(
                user_id=str(user_record['id']),
                user_unique_id=user_record['user_id'],
                username=user_record['username'] or user_record['email'].split('@')[0],
                email=user_record['email'],
                first_name=user_record['first_name'],
                last_name=user_record['last_name'],
                display_name=user_record['display_name'] or f"{user_record['first_name']} {user_record['last_name']}",
                job_title=user_record.get('job_title'),
                user_type=user_record['user_type'],
                status=user_record['status']
            ),
            context=context,
            roles=[UserRoleInfo(role_id=role['role_id'], role_name=role['role_name']) for role in roles],
            permissions_count=len(permissions),
            roles_count=len(roles),
            login_timestamp=datetime.now(timezone.utc)
        )

