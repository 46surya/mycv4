"""
User management endpoints for PHTN Agent Management Platform
Protected user management endpoints with JWT authentication
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field, EmailStr

from api.features.auth.models import UserInfo
from api.features.auth.database import get_db_connection
from api.features.auth.dependencies import get_current_user, require_permission
from utils.telemetry import get_logger

logger = get_logger(__name__)

router = APIRouter(
    prefix="/users",
    tags=["User Management"]
)


# User management models
class User(BaseModel):
    id: str
    email: str
    firstName: str
    lastName: str
    middleInitial: Optional[str]
    type: str
    tenantId: str
    tenantName: str
    domainId: Optional[str]
    domainName: Optional[str]
    teamId: Optional[str]
    teamName: Optional[str]
    active: bool
    activationDate: Optional[str]
    created: str
    roles: List[dict] = []


class UserCreate(BaseModel):
    email: EmailStr
    firstName: str = Field(..., min_length=1, max_length=100)
    lastName: str = Field(..., min_length=1, max_length=100)
    middleInitial: Optional[str] = Field(None, max_length=5)
    type: str = Field(..., description="User type: EMPLOYEE, CONTRACTOR, CONSULTANT, ADMIN")
    domainId: Optional[str] = None
    teamId: Optional[str] = None
    phone: Optional[str] = None


class UserListResponse(BaseModel):
    users: List[User]
    total: int
    page: int
    pageSize: int
    hasMore: bool


@router.get("/", response_model=UserListResponse, operation_id="list_platform_users")
async def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Page size"),
    search: Optional[str] = Query(None, description="Search term for name or email"),
    domain_id: Optional[str] = Query(None, description="Filter by domain"),
    team_id: Optional[str] = Query(None, description="Filter by team"),
    user_type: Optional[str] = Query(None, description="Filter by user type"),
    active_only: bool = Query(True, description="Show only active users"),
    current_user: UserInfo = Depends(require_permission("CAN_MANAGE_PLATFORM"))
):
    """
    Get list of users with filtering and pagination.
    Requires CAN_VIEW_USERS permission.
    """
    conn = await get_db_connection()
    
    try:
        # Build dynamic query based on filters
        where_conditions = ["u.tenantId = $1"]
        params = [current_user.tenantId]
        param_count = 1
        
        if active_only:
            param_count += 1
            where_conditions.append(f"u.active = ${param_count}")
            params.append(True)
        
        if search:
            param_count += 1
            where_conditions.append(f"(u.firstName ILIKE ${param_count} OR u.lastName ILIKE ${param_count} OR u.email ILIKE ${param_count})")
            params.append(f"%{search}%")
        
        if domain_id:
            param_count += 1
            where_conditions.append(f"u.domainId = ${param_count}")
            params.append(domain_id)
        
        if team_id:
            param_count += 1
            where_conditions.append(f"u.teamId = ${param_count}")
            params.append(team_id)
        
        if user_type:
            param_count += 1
            where_conditions.append(f"u.type = ${param_count}")
            params.append(user_type)
        
        where_clause = " AND ".join(where_conditions)
        
        # Count total users
        count_query = f"""
            SELECT COUNT(*) 
            FROM phtnai_users u
            WHERE {where_clause}
        """
        total = await conn.fetchval(count_query, *params)
        
        # Get paginated users
        offset = (page - 1) * page_size
        
        users_query = f"""
            SELECT 
                u.id,
                u.email,
                u.firstname,
                u.lastname,
                u.middleinitial,
                u.type,
                u.tenantid,
                t.name as tenantname,
                u.domainid,
                d.name as domainname,
                u.teamid,
                tm.name as teamname,
                u.active,
                u.activationdate,
                u.created
            FROM phtnai_users u
            JOIN phtnai_tenant t ON u.tenantid = t.id
            LEFT JOIN phtnai_domains d ON u.domainid = d.id
            LEFT JOIN phtnai_teams tm ON u.teamid = tm.id
            WHERE {where_clause}
            ORDER BY u.lastname, u.firstname
            LIMIT ${param_count + 1} OFFSET ${param_count + 2}
        """
        
        params.extend([page_size, offset])
        users_data = await conn.fetch(users_query, *params)
        
        # Convert to User objects
        users = []
        for user_data in users_data:
            # Get user roles (simplified - could be optimized)
            user_roles = await conn.fetch(
                """
                SELECT r.name, r.display_name, 
                       CASE 
                           WHEN ur.tenant_id IS NULL THEN 'PLATFORM'
                           WHEN ur.domain_id IS NULL THEN 'TENANT'
                           WHEN ur.team_id IS NULL THEN 'DOMAIN'
                           ELSE 'TEAM'
                       END as scope
                FROM user_roles ur
                JOIN roles r ON ur.role_id = r.id
                WHERE ur.user_id = $1 AND ur.is_active = true
                """,
                user_data['id']
            )
            
            user = User(
                id=str(user_data['id']),
                email=user_data['email'],
                firstName=user_data['firstname'],
                lastName=user_data['lastname'],
                middleInitial=user_data['middleinitial'],
                type=user_data['type'],
                tenantId=str(user_data['tenantid']),
                tenantName=user_data['tenantname'],
                domainId=str(user_data['domainid']) if user_data['domainid'] else None,
                domainName=user_data['domainname'],
                teamId=str(user_data['teamid']) if user_data['teamid'] else None,
                teamName=user_data['teamname'],
                active=user_data['active'],
                activationDate=user_data['activationdate'].isoformat() if user_data['activationdate'] else None,
                created=user_data['created'].isoformat(),
                roles=[{"name": role['name'], "displayName": role['display_name'], "scope": role['scope']} for role in user_roles]
            )
            users.append(user)
        
        has_more = total > (page * page_size)
        
        logger.info(
            "Users listed",
            tenant_id=current_user.tenantId,
            requested_by=current_user.id,
            total_users=total,
            page=page,
            filters={"search": search, "domain_id": domain_id, "team_id": team_id, "user_type": user_type}
        )
        
        return UserListResponse(
            users=users,
            total=total,
            page=page,
            pageSize=page_size,
            hasMore=has_more
        )
        
    finally:
        await conn.close()


@router.get("/me", response_model=User)
async def get_current_user_info(current_user: UserInfo = Depends(get_current_user)):
    """
    Get current user's detailed information.
    """
    try:
        conn = await get_db_connection()
        
        try:
            # Get detailed user information
            user_data = await conn.fetchrow(
                """
                SELECT 
                    u.id, u.email, u.first_name, u.last_name, u.middle_name, u.user_type,
                    u.tenant_id, t.name as tenant_name,
                    u.domain_id, d.name as domain_name,
                    u.primary_team_id, tm.name as team_name,
                    u.status, u.created_at
                FROM phtnai_users u
                JOIN phtnai_tenant t ON u.tenant_id = t.id
                LEFT JOIN phtnai_domain d ON u.domain_id = d.id
                LEFT JOIN phtnai_team tm ON u.primary_team_id = tm.id
                WHERE u.id = $1 AND u.is_deleted = FALSE
                """,
                current_user.id
            )
            
            if not user_data:
                raise HTTPException(status_code=404, detail="User not found")
            
            return User(
                id=str(user_data['id']),
                email=user_data['email'] or "",
                firstName=user_data['first_name'] or "",
                lastName=user_data['last_name'] or "",
                middleInitial=user_data['middle_name'] or "",
                type=user_data['user_type'] or "EMPLOYEE",
                tenantId=str(user_data['tenant_id']) if user_data['tenant_id'] else "",
                tenantName=user_data['tenant_name'] or "",
                domainId=str(user_data['domain_id']) if user_data['domain_id'] else "",
                domainName=user_data['domain_name'] or "",
                teamId=str(user_data['primary_team_id']) if user_data['primary_team_id'] else "",
                teamName=user_data['team_name'] or "",
                active=user_data['status'] == 'ACTIVE',
                activationDate="",  # Not available in new schema
                created=user_data['created_at'].isoformat() if user_data['created_at'] else "",
                roles=current_user.roles or []
            )
            
        finally:
            await conn.close()
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Get current user failed", error=str(e), user_id=current_user.id if current_user else None)
        raise HTTPException(status_code=500, detail=f"Failed to get user information: {str(e)}")


@router.get("/permissions")
async def get_user_permissions(
    current_user: UserInfo = Depends(get_current_user)
):
    """
    Get current user's permissions.
    Example of a protected endpoint using JWT authentication.
    """
    conn = await get_db_connection()
    
    try:
        # Get user permissions
        permissions = await conn.fetch(
            "SELECT * FROM get_user_permissions($1, $2, $3, $4)",
            current_user.id,
            current_user.tenantId,
            current_user.domainId,
            current_user.teamId
        )
        
        return {
            "user": {
                "id": current_user.id,
                "email": current_user.email,
                "name": current_user.name
            },
            "tenant": {
                "id": current_user.tenantId,
                "name": current_user.tenantName
            },
            "permissions": [
                {
                    "permission": perm['permission_name'],
                    "description": perm['permission_description'],
                    "category": perm['permission_category'],
                    "role": perm['role_name'],
                    "scope": perm['scope_level']
                }
                for perm in permissions
            ]
        }
        
    finally:
        await conn.close()