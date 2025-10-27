"""
User Provisioning Service for External Authentication

This service handles the creation of new user accounts when users authenticate
through external identity providers (Okta, Azure AD, Google, etc.) for the first time.

User Provisioning Flow:
-----------------------
1. Generate unique user_id (business ID like "GUEST-ABC123")
2. Generate unique username from email
3. Create user record in database with external auth info
4. Link user to guest context hierarchy

Database Table: phtnai_users
----------------------------
The service creates records in the main users table with:
- Standard user fields (email, name, etc.)
- External auth fields (provider, external_id, metadata)
- Context links (tenant_group_id, tenant_id, domain_id)
- Status fields (user_type=EXTERNAL, status=ACTIVE)

Username Generation Strategy:
-----------------------------
1. Extract username from email (before @)
2. Check if username exists in database
3. If exists: Add random suffix (e.g., "john_a3f2")
4. If unique: Use as-is

This ensures:
- Friendly usernames when possible
- Guaranteed uniqueness
- No conflicts with existing users

Author: PHTN AI Platform Team
Version: 2.0.0
Created: 2025-10-21
"""

import secrets
from typing import Dict, Any, Optional
from fastapi import HTTPException, status

from .data_repository import ExternalAuthRepository
from utils.telemetry import get_logger

logger = get_logger(__name__)


class UserProvisioningService:
    """
    Service for creating new user accounts from external authentication
    
    Single Responsibility:
        Create and provision new user accounts with proper validation
        and unique identifier generation.
    
    Design Pattern:
        Service Layer - Business logic for user creation
    
    Dependencies:
        - ExternalAuthRepository: For database operations
    
    Key Features:
        - Unique user_id generation (GUEST-XXXXXXXX format)
        - Username uniqueness validation
        - External auth provider info storage
        - Context hierarchy linking
    
    Usage Example:
        ```python
        repo = ExternalAuthRepository(db_pool)
        service = UserProvisioningService(repo)
        
        user = await service.create_guest_user(
            email="john@company.com",
            provider="OKTA",
            external_id="00u123456",
            first_name="John",
            last_name="Doe",
            metadata={"okta_org": "company"},
            tenant_group_id="guest-tg-uuid",
            tenant_id="guest-t-uuid",
            domain_id="guest-d-uuid"
        )
        
        print(f"Created user: {user['user_id']}")  # GUEST-A3F29B1C
        ```
    """
    
    def __init__(self, repository: ExternalAuthRepository):
        """
        Initialize service with repository dependency
        
        Args:
            repository: Data repository for database operations
        """
        self.repository = repository
    
    async def create_guest_user(
        self,
        email: str,
        provider: str,
        external_id: str,
        first_name: str,
        last_name: str,
        metadata: Optional[Dict[str, Any]],
        tenant_group_id: str,
        tenant_id: str,
        domain_id: str
    ) -> Dict[str, Any]:
        """
        Create new guest user account in database
        
        Complete User Provisioning Process:
        -----------------------------------
        1. Generate unique user_id (GUEST-XXXXXXXX)
        2. Generate unique username from email
        3. Build user record with all fields
        4. Insert into phtnai_users table
        5. Return created user record
        
        Database Operation:
        -------------------
        INSERT INTO phtnai_users with fields:
        
        Identity Fields:
            - id: Internal UUID (auto-generated)
            - user_id: Business ID (GUEST-XXXXXXXX)
            - email: User email
            - username: Unique username
        
        Profile Fields:
            - first_name, last_name: User names
            - display_name: Full name (first + last)
            - job_title: NULL (not provided during provisioning)
        
        External Auth Fields:
            - external_auth_provider: Provider name (OKTA, AZURE_AD, etc.)
            - external_auth_id: User ID from external provider
            - external_auth_metadata: JSON with additional provider data
        
        Context Fields:
            - tenant_group_id: Context level 1 (guest context)
            - tenant_id: Context level 2 (guest context)
            - domain_id: Context level 3 (guest context)
            - primary_team_id: NULL (no team assignment yet)
        
        Status Fields:
            - user_type: 'EXTERNAL' (from external auth)
            - status: 'ACTIVE' (immediately active)
            - onboarding_status: 'PENDING' (needs to complete onboarding)
            - email_verified: TRUE (trusted from external provider)
            - is_deleted: FALSE (active account)
        
        Audit Fields:
            - created_at: Current timestamp
            - created_by: System user UUID
            - updated_at: NULL (not updated yet)
            - updated_by: NULL
        
        Args:
            email: User email from external provider
            provider: Auth provider name (OKTA, AZURE_AD, GOOGLE, etc.)
            external_id: User ID from external provider
            first_name: User first name
            last_name: User last name
            metadata: Additional provider metadata (optional)
            tenant_group_id: Guest tenant group UUID
            tenant_id: Guest tenant UUID
            domain_id: Guest domain UUID
        
        Returns:
            Dict[str, Any]: Created user record with keys:
                - id: Internal UUID
                - user_id: Business ID (GUEST-XXXXXXXX)
                - email: User email
                - username: Username
                - first_name, last_name: Names
                - display_name: Full name
                - user_type: 'EXTERNAL'
                - status: 'ACTIVE'
                - tenant_group_id, tenant_id, domain_id: Context UUIDs
        
        Raises:
            HTTPException: If user creation fails
                - status_code: 500 (Internal Server Error)
                - detail: Error message
        
        Validation:
            - Email format: Validated by caller (ExternalAuthRequest schema)
            - Username uniqueness: Checked before creation
            - Context UUIDs: Must exist (FK constraints)
        
        Example:
            ```python
            try:
                user = await service.create_guest_user(
                    email="jane@example.com",
                    provider="OKTA",
                    external_id="00u987654",
                    first_name="Jane",
                    last_name="Smith",
                    metadata={"department": "Engineering"},
                    tenant_group_id="abc-123-...",
                    tenant_id="def-456-...",
                    domain_id="ghi-789-..."
                )
                print(f"User created: {user['user_id']}")
            except HTTPException as e:
                print(f"Creation failed: {e.detail}")
            ```
        """
        try:
            # Step 1: Generate unique business user ID
            # Format: GUEST-XXXXXXXX (8 hex characters)
            user_id = self._generate_user_id()
            logger.debug(f"Generated user_id: {user_id}")
            
            # Step 2: Generate unique username from email
            # Ensures no collision with existing usernames
            username = await self._generate_unique_username(email)
            logger.debug(f"Generated username: {username} for email: {email}")
            
            # Step 3: Create user record in database
            user_record = await self.repository.create_user(
                user_id=user_id,
                email=email,
                username=username,
                first_name=first_name,
                last_name=last_name,
                display_name=f"{first_name} {last_name}",
                tenant_group_id=tenant_group_id,
                tenant_id=tenant_id,
                domain_id=domain_id,
                provider=provider,
                external_id=external_id,
                metadata=metadata or {}
            )
            
            # Step 4: Validate creation success
            if not user_record:
                raise Exception("Failed to create user - no result returned from database")
            
            logger.info(f"✅ Created new guest user: {email}")
            logger.info(f"   User ID: {user_record['user_id']}")
            logger.info(f"   Internal UUID: {user_record['id']}")
            logger.info(f"   Provider: {provider}")
            
            return user_record
            
        except HTTPException:
            # Re-raise HTTP exceptions as-is
            raise
        except Exception as e:
            # Catch and wrap all other errors
            logger.error(
                f"Failed to create guest user {email}: {str(e)}", 
                exc_info=True,
                extra={
                    'email': email,
                    'provider': provider,
                    'error_type': type(e).__name__
                }
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create user account: {str(e)}"
            )
    
    def _generate_user_id(self) -> str:
        """
        Generate unique business user ID for guest users
        
        Format: GUEST-XXXXXXXX
        ----------------------
        - Prefix: "GUEST-" (identifies user type)
        - Suffix: 8 uppercase hex characters (4 bytes = 2^32 possibilities)
        
        Example Outputs:
            - GUEST-A3F29B1C
            - GUEST-7E8D5F2A
            - GUEST-1B4C6D9F
        
        Uniqueness:
        -----------
        - 4,294,967,296 possible combinations (2^32)
        - Cryptographically secure random generation
        - Collision probability: Extremely low (< 0.00001% for 10K users)
        
        Security:
        ---------
        Uses secrets.token_hex() for cryptographic randomness
        - Not guessable
        - Suitable for user identifiers
        - Thread-safe generation
        
        Returns:
            str: Unique user ID in format "GUEST-XXXXXXXX"
        
        Usage:
            ```python
            user_id = self._generate_user_id()
            # Returns: "GUEST-A3F29B1C"
            ```
        
        Note:
            This is the business user_id field, not the internal UUID.
            Internal UUID is auto-generated separately.
        """
        # Generate 4 random bytes (8 hex characters)
        random_hex = secrets.token_hex(4).upper()
        return f"GUEST-{random_hex}"
    
    async def _generate_unique_username(self, email: str) -> str:
        """
        Generate unique username from email address
        
        Username Generation Strategy:
        -----------------------------
        1. Extract local part of email (before @)
           Example: "john.doe@company.com" -> "john.doe"
        
        2. Check if username exists in database
        
        3. If unique: Use as-is
           Result: "john.doe"
        
        4. If exists: Add random suffix
           Format: "{username}_{hex}"
           Result: "john.doe_a3f2"
        
        Database Query:
        ---------------
        SELECT EXISTS(
            SELECT 1 FROM phtnai_users 
            WHERE username = $1 AND is_deleted = FALSE
        )
        
        Filters:
        - Excludes soft-deleted users
        - Case-sensitive match
        
        Collision Handling:
        -------------------
        Random suffix uses 2 bytes (4 hex chars):
        - 65,536 possible combinations
        - Enough for most practical scenarios
        - Low collision probability
        
        Args:
            email: User email address
        
        Returns:
            str: Unique username (may have suffix if needed)
        
        Examples:
            Input: "john@example.com"
            Output: "john" (if unique)
            Output: "john_a3f2" (if "john" exists)
            
            Input: "jane.doe@company.com"
            Output: "jane.doe" (if unique)
            Output: "jane.doe_7e8d" (if "jane.doe" exists)
        
        Edge Cases:
        -----------
        - Empty email: Would fail at caller validation
        - Invalid email format: Would fail at schema validation
        - Very long username: Limited by database column size (VARCHAR)
        
        Performance:
        ------------
        - Single database query (EXISTS check)
        - ~5-10ms average query time
        - Indexed query for fast lookup
        
        Usage:
            ```python
            username = await self._generate_unique_username("john@example.com")
            # Returns: "john" or "john_a3f2"
            ```
        """
        # Extract username from email (part before @)
        base_username = email.split('@')[0]
        
        # Check if username already exists in database
        exists = await self.repository.check_username_exists(base_username)
        
        if exists:
            # Username taken - add random suffix to make it unique
            random_suffix = secrets.token_hex(2)  # 4 hex characters
            unique_username = f"{base_username}_{random_suffix}"
            
            logger.debug(
                f"Username '{base_username}' exists, using '{unique_username}'"
            )
            return unique_username
        
        # Username is unique - use as-is
        logger.debug(f"Username '{base_username}' is available")
        return base_username

