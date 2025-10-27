"""
Authentication dependencies for protected routes
"""

import hashlib
from typing import Dict, Any
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from .models import UserInfo
from .database import get_db_connection, get_db_pool
from .jwt_utils import verify_jwt_token
from utils.telemetry import get_logger

logger = get_logger(__name__)
security = HTTPBearer()

# Re-export get_db_pool for convenience
__all__ = ['get_current_user', 'require_permission', 'require_tenant_access', 'get_db_pool']


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> UserInfo:
    """
    Dependency to get current authenticated user from JWT token.
    Use this to protect routes that require authentication.
    """
    token = credentials.credentials
    
    try:
        # Decode and verify token (simplified - no database validation for now)
        payload = verify_jwt_token(token)
        
        # Convert role strings to dictionary format expected by UserInfo model
        roles_from_token = payload.get('roles', [])
        roles_formatted = []
        for role_id in roles_from_token:
            if isinstance(role_id, str):
                roles_formatted.append({
                    "role_id": role_id,
                    "name": role_id.replace('-', ' ').title(),
                    "permissions": payload.get('permissions', [])
                })
            else:
                roles_formatted.append(role_id)  # Already in correct format
        
        return UserInfo(
            id=payload.get('user_id'),
            email=payload.get('email'),
            name=payload.get('name'),
            userType=payload.get('user_type', 'EMPLOYEE'),
            tenantId=payload.get('tenant_id', ''),
            tenantName=payload.get('tenant_name', ''),
            domainId=payload.get('domain_id'),
            domainName=payload.get('domain_name'),
            teamId=payload.get('team_id'),
            teamName=payload.get('team_name'),
            roles=roles_formatted
        )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error("User authentication failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed"
        )


def require_permission(permission: str):
    """
    Decorator to require specific permission for endpoint access.
    Handles permission hierarchies where MANAGE implies EDIT and VIEW.
    """
    def permission_checker(current_user: UserInfo = Depends(get_current_user)):
        # Check if user has the required permission
        user_permissions = []
        for role in current_user.roles:
            user_permissions.extend(role.get('permissions', []))
        
        # Debug logging
        logger.info(
            f"Permission check for user {current_user.email}",
            required_permission=permission,
            user_permissions=user_permissions,
            roles=current_user.roles
        )
        
        # Direct permission check
        if permission in user_permissions:
            logger.info(f"Permission granted via direct match: {permission}")
            return current_user
        
        # Check for higher-level permissions that imply the required one
        # Permission hierarchy: MANAGE > EDIT > VIEW
        # If user has MANAGE, they implicitly have EDIT and VIEW
        # If user has EDIT, they implicitly have VIEW
        
        if permission.startswith('CAN_VIEW_'):
            # For VIEW permissions, check if user has corresponding EDIT or MANAGE
            resource = permission.replace('CAN_VIEW_', '')
            edit_permission = f'CAN_EDIT_{resource}'
            manage_permission = f'CAN_MANAGE_{resource}'
            
            if edit_permission in user_permissions or manage_permission in user_permissions:
                logger.info(f"Permission granted via hierarchy: {permission} (via {edit_permission} or {manage_permission})")
                return current_user
        
        elif permission.startswith('CAN_EDIT_'):
            # For EDIT permissions, check if user has corresponding MANAGE
            resource = permission.replace('CAN_EDIT_', '')
            manage_permission = f'CAN_MANAGE_{resource}'
            
            if manage_permission in user_permissions:
                logger.info(f"Permission granted via hierarchy: {permission} (via {manage_permission})")
                return current_user
        
        # Permission denied
        logger.warning(
            f"Permission denied for user {current_user.email}",
            required_permission=permission,
            user_has=user_permissions
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Insufficient permissions. Required: {permission}"
        )
    
    return permission_checker


def require_tenant_access(tenant_id: str):
    """
    Decorator to ensure user has access to specific tenant.
    """
    def tenant_checker(current_user: UserInfo = Depends(get_current_user)):
        if current_user.tenantId != tenant_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied for this tenant"
            )
        
        return current_user
    
    return tenant_checker

