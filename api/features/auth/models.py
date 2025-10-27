"""
Authentication models for PHTN Agent Management Platform
"""

from typing import Optional, Dict, Any, List
from datetime import datetime
from pydantic import BaseModel, Field, EmailStr, model_validator


class ClientCredentials(BaseModel):
    client_id: str = Field(..., description="Client application ID")
    client_secret: str = Field(..., description="Client application secret")


class UserCredentials(BaseModel):
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., description="User password")


class AuthRequest(BaseModel):
    client_credentials: ClientCredentials
    user_credentials: UserCredentials
    scopes: List[str] = Field(default=["read", "write"], description="Requested scopes")


class TokenResponse(BaseModel):
    access_token: str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiry in seconds")
    scope: str = Field(..., description="Granted scopes")


class TokenValidationResponse(BaseModel):
    valid: bool = Field(..., description="Token validation status")
    user_id: Optional[str] = Field(None, description="User ID from token")
    tenant_id: Optional[str] = Field(None, description="Tenant ID from token")
    email: Optional[str] = Field(None, description="User email from token")
    name: Optional[str] = Field(None, description="User name from token")
    roles: Optional[List[Dict[str, Any]]] = Field(None, description="User roles and permissions")
    expires_at: Optional[datetime] = Field(None, description="Token expiration time")


class UserInfo(BaseModel):
    id: str
    email: str
    name: str
    userType: str
    tenantId: Optional[str] = None
    tenantName: Optional[str] = None
    domainId: Optional[str] = None
    domainName: Optional[str] = None
    teamId: Optional[str] = None
    teamName: Optional[str] = None
    roles: List[Dict[str, Any]]

class NewLoginRequest(BaseModel):
    """User login request with username/email and password"""
    email: Optional[EmailStr] = Field(None, description="User email address", example="superadmin@phtn.ai")
    password: str = Field(..., min_length=6, description="User password", example="SuperAdmin@2024")
    
    @model_validator(mode='after')
    def check_username_or_email(self):
        """Ensure either userName or email is provided"""
        if not self.email:
            raise ValueError('Either userName or email must be provided')
        return self
    
    class Config:
        json_schema_extra = {
            "example": {
                    "email": "superadmin@phtn.ai",
                    "password": "SuperAdmin@2024"
            }
        }