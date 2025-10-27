"""
Authentication schemas for login, token, and user management
"""

from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, EmailStr, validator, model_validator


class LoginRequest(BaseModel):
    """User login request with email and password"""
    email: EmailStr = Field(..., description="User email address", example="superadmin@phtn.ai")
    password: str = Field(..., min_length=6, description="User password", example="SuperAdmin@2024")
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "superadmin@phtn.ai",
                "password": "SuperAdmin@2024"
            }
        }


class UserRoleInfo(BaseModel):
    """User role information"""
    role_id: str = Field(..., description="Role ID")
    role_name: str = Field(..., description="Role name")
    
    class Config:
        json_schema_extra = {
            "example": {
                "role_id": "PHTN-PLATFORM-ADMIN",
                "role_name": "PHTN Platform Admin"
            }
        }


class UserContextInfo(BaseModel):
    """User hierarchical context information"""
    tenant_group_id: Optional[str] = Field(None, description="Tenant Group ID")
    tenant_group_name: Optional[str] = Field(None, description="Tenant Group Name")
    tenant_id: Optional[str] = Field(None, description="Tenant ID")
    tenant_name: Optional[str] = Field(None, description="Tenant Name")
    domain_id: Optional[str] = Field(None, description="Domain ID")
    domain_name: Optional[str] = Field(None, description="Domain Name")
    team_id: Optional[str] = Field(None, description="Team ID")
    team_name: Optional[str] = Field(None, description="Team Name")
    
    class Config:
        json_schema_extra = {
            "example": {
                "tenant_group_id": "00000000-0000-0000-0000-000000000001",
                "tenant_group_name": "PHTN GROUP",
                "tenant_id": "00000000-0000-0000-0000-000000000002",
                "tenant_name": "PHTN",
                "domain_id": "00000000-0000-0000-0000-000000000003",
                "domain_name": "Product",
                "team_id": "00000000-0000-0000-0000-000000000004",
                "team_name": "IT"
            }
        }


class UserProfileInfo(BaseModel):
    """User profile information"""
    user_id: str = Field(..., description="User ID")
    user_unique_id: str = Field(..., description="User unique identifier")
    username: str = Field(..., description="Username")
    email: str = Field(..., description="Email address")
    first_name: str = Field(..., description="First name")
    last_name: str = Field(..., description="Last name")
    display_name: str = Field(..., description="Display name")
    job_title: Optional[str] = Field(None, description="Job title")
    user_type: str = Field(..., description="User type")
    status: str = Field(..., description="User status")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "00000000-0000-0000-0000-000000000005",
                "user_unique_id": "PHTN-SUPERADMIN-001",
                "username": "superadmin",
                "email": "superadmin@phtn.ai",
                "first_name": "PHTN",
                "last_name": "Platform",
                "display_name": "PHTN Platform Admin",
                "job_title": "Platform Administrator",
                "user_type": "SUPER_ADMIN",
                "status": "ACTIVE"
            }
        }


class LoginResponse(BaseModel):
    """Successful login response with token and user information"""
    access_token: str = Field(..., description="JWT access token")
    session_id: str = Field(..., description="Session ID for tracking")
    message: str = Field(..., description="Login status message")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiry in seconds")
    
    # User information
    user: UserProfileInfo = Field(..., description="User profile information")
    context: UserContextInfo = Field(..., description="User hierarchical context")
    roles: List[UserRoleInfo] = Field(..., description="User roles")
    
    # Metadata
    permissions_count: int = Field(..., description="Total number of permissions")
    roles_count: int = Field(..., description="Total number of roles")
    login_timestamp: datetime = Field(default_factory=datetime.utcnow, description="Login timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "session_ID": "a1b2c3d4-e5f6-4g7h-8i9j-0k1l2m3n4o5p",
                "message": "Login successful",
                "token_type": "bearer",
                "expires_in": 3600,
                "user": {
                    "user_id": "00000000-0000-0000-0000-000000000005",
                    "user_unique_id": "PHTN-SUPERADMIN-001",
                    "username": "superadmin",
                    "email": "superadmin@phtn.ai",
                    "first_name": "PHTN",
                    "last_name": "Platform",
                    "display_name": "PHTN Platform Admin",
                    "job_title": "Platform Administrator",
                    "user_type": "SUPER_ADMIN",
                    "status": "ACTIVE"
                },
                "context": {
                    "tenant_group_id": "00000000-0000-0000-0000-000000000001",
                    "tenant_group_name": "PHTN GROUP",
                    "tenant_id": "00000000-0000-0000-0000-000000000002",
                    "tenant_name": "PHTN"
                },
                "roles": [
                    {
                        "role_id": "PHTN-PLATFORM-ADMIN",
                        "role_name": "PHTN Platform Admin"
                    }
                ],
                "permissions_count": 61,
                "roles_count": 1,
                "login_timestamp": "2024-10-17T00:00:00Z"
            }
        }


class TokenRefreshRequest(BaseModel):
    """Token refresh request"""
    refresh_token: str = Field(..., description="Refresh token")


class LogoutRequest(BaseModel):
    """Logout request"""
    token: str = Field(..., description="JWT token to invalidate")


class PasswordChangeRequest(BaseModel):
    """Password change request"""
    old_password: str = Field(..., min_length=6, description="Current password")
    new_password: str = Field(..., min_length=8, description="New password")
    
    @validator('new_password')
    def validate_password_strength(cls, v):
        """Validate password strength"""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v


class ErrorResponse(BaseModel):
    """Error response"""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "AUTHENTICATION_FAILED",
                "message": "Invalid email or password",
                "details": None,
                "timestamp": "2024-10-17T00:00:00Z"
            }
        }


class MFASetupRequest(BaseModel):
    """MFA setup request"""
    mfa_method: str = Field(..., description="MFA method (TOTP, SMS, EMAIL)")


class MFAVerifyRequest(BaseModel):
    """MFA verification request"""
    email: str = Field(..., description="User email")
    mfa_code: str = Field(..., description="MFA verification code")
    temporary_token: str = Field(..., description="Temporary token from initial login")


class ExternalAuthRequest(BaseModel):
    """External authentication request (Okta, Azure AD, Google, etc.)"""
    email: EmailStr = Field(..., description="User email from external provider", example="user@company.com")
    provider: str = Field(..., description="Authentication provider (OKTA, AZURE_AD, GOOGLE, INTRA, etc.)", example="OKTA")
    external_id: str = Field(..., description="User ID from external provider", example="00u1234567890abcdef")
    id_token: Optional[str] = Field(None, description="ID token from external provider (for verification)")
    first_name: Optional[str] = Field(None, description="User first name from provider", example="John")
    last_name: Optional[str] = Field(None, description="User last name from provider", example="Doe")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata from provider")
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "john.doe@company.com",
                "provider": "OKTA",
                "external_id": "00u1234567890abcdef",
                "id_token": "eyJraWQiOiJxMnJ...",
                "first_name": "John",
                "last_name": "Doe",
                "metadata": {
                    "department": "Engineering",
                    "manager": "jane.smith@company.com"
                }
            }
        }

