"""
Login Response Models

Pydantic models for login API responses with proper structure.
"""

from typing import List
from pydantic import BaseModel, Field


class UserContextResponse(BaseModel):
    """User context information in response."""
    tenant_group: str = Field(..., description="Tenant group name")
    tenant: str = Field(..., description="Tenant name")
    domain: str = Field(..., description="Domain name")
    team: str = Field(..., description="Team name")
    
    class Config:
        json_schema_extra = {
            "example": {
                "tenant_group": "PHTN GROUP",
                "tenant": "PHTN",
                "domain": "Product",
                "team": "IT"
            }
        }


class UserDataResponse(BaseModel):
    """User data in login response."""
    id: str = Field(..., description="User UUID")
    email: str = Field(..., description="User email address")
    name: str = Field(..., description="User full name")
    user_type: str = Field(..., description="User type")
    tenant_group_id: str = Field(..., description="Tenant group UUID")
    tenant_id: str = Field(..., description="Tenant UUID")
    domain_id: str = Field(..., description="Domain UUID")
    team_id: str = Field(..., description="Team UUID")
    tenant_group: str = Field(..., description="Tenant group name")
    tenant: str = Field(..., description="Tenant name")
    domain: str = Field(..., description="Domain name")
    team: str = Field(..., description="Team name")
    roles: List[str] = Field(..., description="User role IDs")
    permissions: List[str] = Field(..., description="User permission IDs")
    total_roles: int = Field(..., description="Total number of roles")
    total_permissions: int = Field(..., description="Total number of permissions")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "00000000-0000-0000-0000-000000000005",
                "email": "superadmin@phtn.ai",
                "name": "PHTN Platform Admin",
                "user_type": "SUPER_ADMIN",
                "tenant_group_id": "00000000-0000-0000-0000-000000000001",
                "tenant_id": "00000000-0000-0000-0000-000000000002",
                "domain_id": "00000000-0000-0000-0000-000000000003",
                "team_id": "00000000-0000-0000-0000-000000000004",
                "tenant_group": "PHTN GROUP",
                "tenant": "PHTN",
                "domain": "Product",
                "team": "IT",
                "roles": ["PHTN-PLATFORM-ADMIN"],
                "permissions": [
                    "CAN_MANAGE_TENANT_GROUP",
                    "CAN_MANAGE_TENANT",
                    "CAN_MANAGE_DOMAIN"
                ],
                "total_roles": 1,
                "total_permissions": 61
            }
        }


class LoginSuccessResponse(BaseModel):
    """Login successful response with JWT token and user data."""
    session_id: str = Field(..., description="Unique session ID")
    message: str = Field(..., description="Success message")
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration in seconds")
    user: UserDataResponse = Field(..., description="User information")
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "a1b2c3d4-e5f6-7g8h-9i0j-k1l2m3n4o5p6",
                "message": "Login successful",
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "expires_in": 86400,
                "user": {
                    "id": "00000000-0000-0000-0000-000000000005",
                    "email": "superadmin@phtn.ai",
                    "name": "PHTN Platform Admin",
                    "user_type": "SUPER_ADMIN",
                    "tenant_group_id": "00000000-0000-0000-0000-000000000001",
                    "tenant_id": "00000000-0000-0000-0000-000000000002",
                    "domain_id": "00000000-0000-0000-0000-000000000003",
                    "team_id": "00000000-0000-0000-0000-000000000004",
                    "tenant_group": "PHTN GROUP",
                    "tenant": "PHTN",
                    "domain": "Product",
                    "team": "IT",
                    "roles": ["PHTN-PLATFORM-ADMIN"],
                    "permissions": [
                        "CAN_MANAGE_TENANT_GROUP",
                        "CAN_MANAGE_TENANT",
                        "CAN_MANAGE_DOMAIN"
                    ],
                    "total_roles": 1,
                    "total_permissions": 61
                }
            }
        }

