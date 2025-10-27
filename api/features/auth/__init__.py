"""
PHTN Agent Management Platform - Authentication Feature
Multi-tenant JWT authentication with role-based claims

Complete authentication module with:
- User login with email/password
- JWT token generation and validation
- Role-based access control (RBAC)
- Hierarchical tenant context
- Password management
"""

# Authentication routes
from .routes import router as auth_router

# Authentication models
from .models import (
    ClientCredentials,
    UserCredentials, 
    AuthRequest,
    TokenResponse,
    TokenValidationResponse,
    UserInfo
)

# Authentication schemas
from .schemas import (
    LoginRequest,
    LoginResponse,
    UserProfileInfo,
    UserContextInfo,
    UserRoleInfo,
    ExternalAuthRequest,
    PasswordChangeRequest,
    ErrorResponse
)

# Authentication service
from .service import AuthenticationService
from .auth_orchestrator import ExternalAuthOrchestrator

# Domain services (new refactored architecture)
from .data_repository import ExternalAuthRepository
from .guest_context_service import ContextManagementService
from .user_creation_service import UserProvisioningService
from .guest_role_service import RoleAssignmentService

# Authentication dependencies
from .dependencies import get_current_user, require_permission, require_tenant_access

# JWT utilities
from .jwt_utils import create_jwt_token, verify_jwt_token

# Database utilities
from .database import get_db_connection, get_db_pool, init_db_pool, close_db_pool

__all__ = [
    # Router
    "auth_router",
    
    # Models (legacy)
    "ClientCredentials",
    "UserCredentials",
    "AuthRequest", 
    "TokenResponse",
    "TokenValidationResponse",
    "UserInfo",
    
    # Schemas (new)
    "LoginRequest",
    "LoginResponse",
    "UserProfileInfo",
    "UserContextInfo",
    "UserRoleInfo",
    "ExternalAuthRequest",
    "PasswordChangeRequest",
    "ErrorResponse",
    
    # Service
    "AuthenticationService",
    "ExternalAuthOrchestrator",
    
    # Domain services (refactored)
    "ExternalAuthRepository",
    "ContextManagementService",
    "UserProvisioningService",
    "RoleAssignmentService",
    
    # Dependencies
    "get_current_user",
    "require_permission",
    "require_tenant_access",
    
    # JWT
    "create_jwt_token",
    "verify_jwt_token",
    
    # Database
    "get_db_connection",
    "get_db_pool",
    "init_db_pool",
    "close_db_pool"
]
