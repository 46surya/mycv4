"""
Authentication service layer for login, token management, and user authentication
"""

import hashlib
import secrets
import uuid
import bcrypt
from typing import Dict, Any, Optional, List, Tuple
from datetime import timedelta, datetime, timezone
from fastapi import HTTPException, status
import asyncpg

from .jwt_utils import create_jwt_token, verify_jwt_token, JWT_ACCESS_TOKEN_EXPIRE_HOURS, JWT_REFRESH_TOKEN_EXPIRE_DAYS
from .schemas import (
    LoginRequest, 
    LoginResponse, 
    UserProfileInfo, 
    UserContextInfo,
    UserRoleInfo
)
from utils.telemetry import get_logger

logger = get_logger(__name__)


class AuthenticationService:
    """Authentication service for user login and token management"""
    
    def __init__(self, db_pool: asyncpg.Pool):
        """Initialize authentication service with database pool"""
        self.db_pool = db_pool
    
    async def authenticate_user(self, login_request: LoginRequest) -> LoginResponse:
        """
        Authenticate user with username/email and password.
        
        Args:
            login_request: Login request with username/email and password
            
        Returns:
            LoginResponse with JWT token and user information
            
        Raises:
            HTTPException: If authentication fails
        """
        try:
            # Step 1: Retrieve user from database
            # Support both email and userName
            if login_request.email:
                user_record = await self._get_user_by_email(login_request.email)
                identifier = login_request.email
            elif login_request.userName:
                user_record = await self._get_user_by_username(login_request.userName)
                identifier = login_request.userName
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Either email or userName must be provided"
                )
            
            if not user_record:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid credentials"
                )
            
            # Step 2: Check user status (before password verification to avoid timing attacks)
            if user_record['status'] != 'ACTIVE' or user_record['is_deleted']:
                logger.warning(f"Login attempt for inactive/deleted user: {identifier}")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid credentials"
                )
            
            # Step 3: Verify password
            if not self._verify_password(login_request.password, user_record['password_hash']):
                logger.warning(f"Failed login attempt for user: {identifier}")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid credentials"
                )
            
            # Step 4: Retrieve user roles
            roles = await self._get_user_roles(str(user_record['id']))
            
            # Step 5: Retrieve user permissions (through roles)
            permissions = await self._get_user_permissions(str(user_record['id']))
            
            # Step 6: Retrieve hierarchical context
            context = await self._get_user_context(user_record)
            
            # Step 7: Create JWT payload
            token_payload = self._create_token_payload(user_record, roles, permissions)
            
            # Step 8: Generate JWT token
            access_token_expires = timedelta(hours=JWT_ACCESS_TOKEN_EXPIRE_HOURS)
            access_token = create_jwt_token(token_payload, access_token_expires)
            
            # Step 9: Update last login timestamp
            await self._update_last_login(str(user_record['id']))
            
            # Step 10: Build and return response
            return LoginResponse(
                access_token=access_token,
                session_id=str(uuid.uuid4()),
                message="Login successful",
                token_type="bearer",
                expires_in=int(access_token_expires.total_seconds()),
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
            
        except HTTPException:
            raise
        except Exception as e:
            identifier = login_request.email or login_request.userName or "unknown"
            logger.error(f"Authentication error for user {identifier}: {str(e)}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Authentication service error"
            )
    
    async def _get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Retrieve user by email from database"""
        query = """
            SELECT 
                id, user_id, email, password_hash,
                username, first_name, last_name, display_name,
                job_title, user_type, status, is_deleted,
                tenant_group_id, tenant_id, domain_id, primary_team_id,
                mfa_enabled, last_login_at
            FROM phtnai_users
            WHERE email = $1 AND is_deleted = FALSE
        """
        
        async with self.db_pool.acquire() as conn:
            result = await conn.fetchrow(query, email)
            return dict(result) if result else None
    
    async def _get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """Retrieve user by username from database"""
        query = """
            SELECT 
                id, user_id, email, password_hash,
                username, first_name, last_name, display_name,
                job_title, user_type, status, is_deleted,
                tenant_group_id, tenant_id, domain_id, primary_team_id,
                mfa_enabled, last_login_at
            FROM phtnai_users
            WHERE username = $1 AND is_deleted = FALSE
        """
        
        async with self.db_pool.acquire() as conn:
            result = await conn.fetchrow(query, username)
            return dict(result) if result else None
    
    async def _get_user_roles(self, user_id: str) -> List[Dict[str, Any]]:
        """Retrieve user roles from database"""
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
    
    async def _get_user_permissions(self, user_id: str) -> List[str]:
        """Retrieve all permissions for user (through roles)"""
        query = """
            SELECT DISTINCT
                p.permission_id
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
    
    async def _get_user_context(self, user_record: Dict[str, Any]) -> UserContextInfo:
        """Retrieve user hierarchical context information"""
        context_data = {
            "tenant_group_id": None,
            "tenant_group_name": None,
            "tenant_id": None,
            "tenant_name": None,
            "domain_id": None,
            "domain_name": None,
            "team_id": None,
            "team_name": None
        }
        
        # Get Tenant Group
        if user_record.get('tenant_group_id'):
            query = "SELECT tenant_group_id, name FROM phtnai_tenant_group WHERE id = $1"
            async with self.db_pool.acquire() as conn:
                result = await conn.fetchrow(query, user_record['tenant_group_id'])
                if result:
                    context_data['tenant_group_id'] = str(user_record['tenant_group_id'])
                    context_data['tenant_group_name'] = result['name']
        
        # Get Tenant
        if user_record.get('tenant_id'):
            query = "SELECT tenant_id, name FROM phtnai_tenant WHERE id = $1"
            async with self.db_pool.acquire() as conn:
                result = await conn.fetchrow(query, user_record['tenant_id'])
                if result:
                    context_data['tenant_id'] = str(user_record['tenant_id'])
                    context_data['tenant_name'] = result['name']
        
        # Get Domain
        if user_record.get('domain_id'):
            query = "SELECT domain_id, name FROM phtnai_domain WHERE id = $1"
            async with self.db_pool.acquire() as conn:
                result = await conn.fetchrow(query, user_record['domain_id'])
                if result:
                    context_data['domain_id'] = str(user_record['domain_id'])
                    context_data['domain_name'] = result['name']
        
        # Get Team
        if user_record.get('primary_team_id'):
            query = "SELECT team_id, name FROM phtnai_team WHERE id = $1"
            async with self.db_pool.acquire() as conn:
                result = await conn.fetchrow(query, user_record['primary_team_id'])
                if result:
                    context_data['team_id'] = str(user_record['primary_team_id'])
                    context_data['team_name'] = result['name']
        
        return UserContextInfo(**context_data)
    
    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verify password against stored bcrypt hash.
        
        This is the CORRECT implementation for bcrypt password verification.
        bcrypt.checkpw() internally:
        1. Extracts the salt from the stored hash
        2. Hashes the plain password using the same salt
        3. Compares the result with the stored hash
        
        Args:
            plain_password: Plain text password from user login (e.g., "SuperAdmin@2024")
            hashed_password: Bcrypt hash from database (e.g., "$2b$12$LQv3c1yqBWVHxkd...")
            
        Returns:
            True if password matches, False otherwise
            
        Example:
            plain_password = "SuperAdmin@2024"
            hashed_password = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYpJRjYqUxu"
            result = bcrypt.checkpw(plain_password.encode(), hashed_password.encode())
            # Returns: True (if password matches)
        """
        try:
            # bcrypt.checkpw() takes plain password and hash - DO NOT hash the plain password first
            # The stored hash is ALREADY a bcrypt hash (e.g., $2b$12$...)
            # bcrypt.checkpw() will internally hash the plain password and compare
            return bcrypt.checkpw(
                plain_password.encode('utf-8'),      # Plain text password from user (e.g., "SuperAdmin@2024")
                hashed_password.encode('utf-8')       # Bcrypt hash from database (e.g., "$2b$12$LQv3...")
            )
        except Exception as e:
            logger.error(f"Password verification error: {str(e)}")
            return False
    
    def _hash_password(self, password: str) -> str:
        """
        Hash password using bcrypt.
        
        Args:
            password: Plain text password to hash
            
        Returns:
            Bcrypt hashed password string
        """
        # Generate salt and hash password
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    def _create_token_payload(
        self, 
        user_record: Dict[str, Any], 
        roles: List[Dict[str, Any]], 
        permissions: List[str]
    ) -> Dict[str, Any]:
        """Create JWT token payload with user, roles, and permissions"""
        return {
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
            "session_id": str(uuid.uuid4())
        }
    
    async def _update_last_login(self, user_id: str):
        """Update user's last login timestamp"""
        query = """
            UPDATE phtnai_users
            SET last_login_at = $1,
                updated_at = $1
            WHERE id = $2::uuid
        """
        
        async with self.db_pool.acquire() as conn:
            await conn.execute(query, datetime.now(timezone.utc), user_id)
    
    async def validate_token(self, token: str) -> Dict[str, Any]:
        """
        Validate JWT token and return payload.
        
        Args:
            token: JWT token string
            
        Returns:
            Token payload dictionary
            
        Raises:
            HTTPException: If token is invalid or expired
        """
        try:
            payload = verify_jwt_token(token)
            
            # Additional validation: check if user still exists and is active
            user_id = payload.get('user_id')
            if user_id:
                user = await self._get_user_by_id(user_id)
                if not user or user['status'] != 'ACTIVE':
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="User account is no longer active"
                    )
            
            return payload
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Token validation error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
    
    async def _get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve user by ID from database"""
        query = """
            SELECT id, user_id, email, status, is_deleted
            FROM phtnai_users
            WHERE id = $1::uuid
        """
        
        async with self.db_pool.acquire() as conn:
            result = await conn.fetchrow(query, user_id)
            return dict(result) if result else None
    
    async def change_password(self, user_id: str, old_password: str, new_password: str) -> bool:
        """
        Change user password.
        
        Args:
            user_id: User ID
            old_password: Current password
            new_password: New password
            
        Returns:
            True if password changed successfully
            
        Raises:
            HTTPException: If old password is incorrect
        """
        # Get current user
        user = await self._get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Get full user record with password
        user_record = await self._get_user_by_email(user['email'])
        
        # Verify old password
        if not self._verify_password(old_password, user_record['password_hash']):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Current password is incorrect"
            )
        
        # Hash new password
        new_password_hash = self._hash_password(new_password)
        
        # Update password
        query = """
            UPDATE phtnai_users
            SET password_hash = $1,
                updated_at = $2
            WHERE id = $3::uuid
        """
        
        async with self.db_pool.acquire() as conn:
            await conn.execute(
                query, 
                new_password_hash, 
                datetime.now(timezone.utc), 
                user_id
            )
        
        logger.info(f"Password changed for user: {user_id}")
        return True

