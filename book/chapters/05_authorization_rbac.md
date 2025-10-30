# Chapter 5: Authorization & RBAC - Permission Systems

**Chapter Goal:** Master Role-Based Access Control - the foundation of PHTN's multi-tenant security model.

**Time to Complete:** 1-2 weeks  
**Hands-On Projects:** 7  
**Exercises:** 20  

---

## Table of Contents
5.1 Authorization Fundamentals  
5.2 Permission Models  
5.3 RBAC (Role-Based Access Control)  
5.4 Hierarchical Roles  
5.5 Context-Aware Authorization  
5.6 Implementing RBAC in FastAPI  
5.7 PHTN's Permission System  
5.8 Hands-On Projects  
5.9 Key Takeaways  

---

## 5.1 Authorization Fundamentals

### The Four Questions

```
1. WHO is making the request? (Authentication)
2. WHAT do they want to do? (Action/Operation)
3. ON WHAT resource? (Resource/Object)
4. Are they ALLOWED? (Authorization Decision)
```

### Authorization Models

**1. Access Control Lists (ACL)**
```
File1: {
  "john": ["read", "write"],
  "jane": ["read"]
}
```

**2. Role-Based Access Control (RBAC)** ← **PHTN uses this**
```
Roles: {
  "admin": ["create_user", "delete_user", "edit_user"],
  "user": ["edit_own_profile"]
}

Users: {
  "john": ["admin"],
  "jane": ["user"]
}
```

**3. Attribute-Based Access Control (ABAC)**
```
Rule: Allow if (
  user.department == resource.department AND
  user.level >= 5 AND
  time.hour >= 9 AND time.hour <= 17
)
```

---

## 5.2 Permission Models

### Permissions as Strings

```python
# Format: RESOURCE:ACTION
permissions = [
    "users:create",
    "users:read",
    "users:update",
    "users:delete",
    "posts:create",
    "posts:read",
    "posts:update",
    "posts:delete",
    "admin:access"
]
```

### Permission Checking

```python
def has_permission(user: dict, required_permission: str) -> bool:
    """Check if user has specific permission"""
    user_permissions = get_user_permissions(user)
    return required_permission in user_permissions

# Usage
if has_permission(current_user, "users:delete"):
    delete_user(user_id)
else:
    raise HTTPException(status_code=403, detail="Permission denied")
```

---

## 5.3 RBAC (Role-Based Access Control)

### Core Concepts

```
User → assigned to → Role → has → Permissions
```

**Example:**
```
John → Admin Role → [users:*, posts:*, settings:*]
Jane → Editor Role → [posts:create, posts:update, posts:read]
Bob → Viewer Role → [posts:read]
```

### RBAC Database Schema

```python
from sqlalchemy import Table, Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

# Users table
class User(Base):
    __tablename__ = "users"
    user_id = Column(String, primary_key=True)
    email = Column(String, unique=True)
    # Relationship to roles
    roles = relationship("Role", secondary="user_roles")

# Roles table
class Role(Base):
    __tablename__ = "roles"
    role_id = Column(String, primary_key=True)
    name = Column(String, unique=True)
    description = Column(String)
    # Relationship to permissions
    permissions = relationship("Permission", secondary="role_permissions")

# Permissions table
class Permission(Base):
    __tablename__ = "permissions"
    permission_id = Column(String, primary_key=True)
    code = Column(String, unique=True)  # e.g., "users:delete"
    description = Column(String)

# Junction tables
user_roles = Table('user_roles', Base.metadata,
    Column('user_id', String, ForeignKey('users.user_id')),
    Column('role_id', String, ForeignKey('roles.role_id'))
)

role_permissions = Table('role_permissions', Base.metadata,
    Column('role_id', String, ForeignKey('roles.role_id')),
    Column('permission_id', String, ForeignKey('permissions.permission_id'))
)
```

### Complete RBAC Implementation

```python
from fastapi import FastAPI, Depends, HTTPException
from typing import List

app = FastAPI()

# ========== RBAC DATA ==========

PERMISSIONS = {
    "users:create": "Create users",
    "users:read": "Read users",
    "users:update": "Update users",
    "users:delete": "Delete users",
    "posts:create": "Create posts",
    "posts:read": "Read posts",
    "posts:update": "Update posts",
    "posts:delete": "Delete posts",
    "admin:access": "Access admin panel"
}

ROLES = {
    "superadmin": {
        "name": "Super Administrator",
        "permissions": list(PERMISSIONS.keys())  # All permissions
    },
    "admin": {
        "name": "Administrator",
        "permissions": [
            "users:create", "users:read", "users:update",
            "posts:create", "posts:read", "posts:update", "posts:delete"
        ]
    },
    "editor": {
        "name": "Editor",
        "permissions": [
            "posts:create", "posts:read", "posts:update",
            "users:read"
        ]
    },
    "viewer": {
        "name": "Viewer",
        "permissions": ["posts:read", "users:read"]
    }
}

# User assignments
USER_ROLES = {
    "john@example.com": ["superadmin"],
    "jane@example.com": ["admin"],
    "bob@example.com": ["editor"],
    "alice@example.com": ["viewer"]
}

# ========== PERMISSION HELPERS ==========

def get_user_permissions(user_email: str) -> List[str]:
    """Get all permissions for a user"""
    user_roles = USER_ROLES.get(user_email, [])
    permissions = set()
    
    for role_id in user_roles:
        role = ROLES.get(role_id, {})
        permissions.update(role.get("permissions", []))
    
    return list(permissions)

def has_permission(user_email: str, required_permission: str) -> bool:
    """Check if user has specific permission"""
    user_permissions = get_user_permissions(user_email)
    return required_permission in user_permissions

def require_permission(required_permission: str):
    """Dependency to require specific permission"""
    def permission_checker(current_user: dict = Depends(get_current_user)):
        if not has_permission(current_user['email'], required_permission):
            raise HTTPException(
                status_code=403,
                detail=f"Permission '{required_permission}' required"
            )
        return current_user
    return permission_checker

# ========== PROTECTED ENDPOINTS ==========

@app.post("/users", dependencies=[Depends(require_permission("users:create"))])
def create_user(user_data: dict):
    """Only users with users:create permission can call this"""
    return {"message": "User created"}

@app.delete("/users/{user_id}")
def delete_user(
    user_id: str,
    current_user: dict = Depends(require_permission("users:delete"))
):
    """Only users with users:delete permission can call this"""
    return {"message": f"User {user_id} deleted"}

@app.get("/admin")
def admin_panel(current_user: dict = Depends(require_permission("admin:access"))):
    """Admin-only endpoint"""
    return {"message": "Welcome to admin panel"}

# ========== CHECK PERMISSIONS ENDPOINT ==========

@app.get("/me/permissions")
def my_permissions(current_user: dict = Depends(get_current_user)):
    """Get current user's permissions"""
    return {
        "user": current_user['email'],
        "roles": USER_ROLES.get(current_user['email'], []),
        "permissions": get_user_permissions(current_user['email'])
    }
```

---

## 5.4 Hierarchical Roles

### PHTN's 8-Level Hierarchy

```
Platform (Level 1)
   ↓
Tenant Group (Level 2)
   ↓
Tenant (Level 3)
   ↓
Domain (Level 4)
   ↓
Team (Level 5)
   ↓
User (Level 6)
   ↓
Project (Level 7)
   ↓
AI Agent (Level 8)
```

### Permission Inheritance

```python
class HierarchicalRBAC:
    """
    Hierarchical RBAC where higher levels can access lower levels
    """
    
    HIERARCHY = {
        "platform_admin": 1,      # Can access everything
        "tenant_group_admin": 2,  # Can access tenant_group and below
        "tenant_admin": 3,        # Can access tenant and below
        "domain_admin": 4,        # Can access domain and below
        "team_lead": 5,           # Can access team and below
        "user": 6,                # Can access own resources
    }
    
    def can_access(self, user_role: str, resource_level: int) -> bool:
        """Check if role can access resource at level"""
        user_level = self.HIERARCHY.get(user_role, 99)
        return user_level <= resource_level

# Usage
rbac = HierarchicalRBAC()

# Platform admin (level 1) can access team resource (level 5)
rbac.can_access("platform_admin", 5)  # True

# User (level 6) cannot access tenant resource (level 3)
rbac.can_access("user", 3)  # False
```

### PHTN's Multi-Tenant Permissions

```python
from typing import Optional

def check_tenant_access(
    user_id: str,
    tenant_id: str,
    required_permission: str
) -> bool:
    """
    Check if user has permission within specific tenant context
    """
    # Get user's roles in this tenant
    user_tenant_roles = get_user_tenant_roles(user_id, tenant_id)
    
    # Get permissions for these roles
    permissions = set()
    for role in user_tenant_roles:
        permissions.update(get_role_permissions(role))
    
    return required_permission in permissions

# Dependency for tenant-scoped endpoints
def require_tenant_permission(required_permission: str):
    def checker(
        tenant_id: str,
        current_user: dict = Depends(get_current_user)
    ):
        if not check_tenant_access(
            current_user['user_id'],
            tenant_id,
            required_permission
        ):
            raise HTTPException(
                status_code=403,
                detail=f"Permission denied in tenant {tenant_id}"
            )
        return current_user
    return checker

# Usage
@app.get("/tenants/{tenant_id}/users")
def list_tenant_users(
    tenant_id: str,
    current_user: dict = Depends(require_tenant_permission("tenant:users:read"))
):
    """List users in specific tenant - requires permission in that tenant"""
    return get_users_in_tenant(tenant_id)
```

---

## 5.5 Context-Aware Authorization

### Resource-Level Permissions

```python
def can_edit_post(user_id: str, post_id: str) -> bool:
    """
    Check if user can edit specific post
    
    Rules:
    1. User is the post author
    2. User is an admin
    3. User is a moderator in post's category
    """
    post = get_post(post_id)
    user = get_user(user_id)
    
    # Check if owner
    if post.author_id == user_id:
        return True
    
    # Check if admin
    if "admin" in user.roles:
        return True
    
    # Check if moderator of category
    if post.category_id in user.moderated_categories:
        return True
    
    return False

# In endpoint
@app.put("/posts/{post_id}")
def update_post(
    post_id: str,
    update_data: dict,
    current_user: dict = Depends(get_current_user)
):
    if not can_edit_post(current_user['user_id'], post_id):
        raise HTTPException(status_code=403, detail="Cannot edit this post")
    
    # Update post
    return update_post_data(post_id, update_data)
```

### Time-Based Permissions

```python
from datetime import datetime, time

def check_business_hours() -> bool:
    """Check if current time is during business hours"""
    now = datetime.now().time()
    start = time(9, 0)   # 9:00 AM
    end = time(17, 0)    # 5:00 PM
    
    return start <= now <= end

def require_business_hours():
    """Dependency to enforce business hours"""
    def checker(current_user: dict = Depends(get_current_user)):
        if not check_business_hours():
            raise HTTPException(
                status_code=403,
                detail="This operation is only allowed during business hours (9 AM - 5 PM)"
            )
        return current_user
    return checker

# Usage
@app.post("/financial/transactions")
def create_transaction(
    data: dict,
    current_user: dict = Depends(require_business_hours())
):
    """Can only create transactions during business hours"""
    return create_financial_transaction(data)
```

---

## 5.6 Implementing RBAC in FastAPI

### Complete Permission System

```python
from enum import Enum
from typing import List, Set
from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

# ========== PERMISSION DEFINITIONS ==========

class Permission(str, Enum):
    # User permissions
    USER_CREATE = "user:create"
    USER_READ = "user:read"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"
    
    # Post permissions
    POST_CREATE = "post:create"
    POST_READ = "post:read"
    POST_UPDATE = "post:update"
    POST_DELETE = "post:delete"
    
    # Admin permissions
    ADMIN_ACCESS = "admin:access"
    ADMIN_SETTINGS = "admin:settings"

# ========== ROLE DEFINITIONS ==========

class RolePermissions(BaseModel):
    role_id: str
    name: str
    permissions: List[Permission]

ROLE_DEFINITIONS = {
    "superadmin": RolePermissions(
        role_id="superadmin",
        name="Super Administrator",
        permissions=[p for p in Permission]  # All permissions
    ),
    "admin": RolePermissions(
        role_id="admin",
        name="Administrator",
        permissions=[
            Permission.USER_CREATE,
            Permission.USER_READ,
            Permission.USER_UPDATE,
            Permission.POST_CREATE,
            Permission.POST_READ,
            Permission.POST_UPDATE,
            Permission.POST_DELETE,
            Permission.ADMIN_ACCESS
        ]
    ),
    "editor": RolePermissions(
        role_id="editor",
        name="Editor",
        permissions=[
            Permission.POST_CREATE,
            Permission.POST_READ,
            Permission.POST_UPDATE,
            Permission.USER_READ
        ]
    ),
    "viewer": RolePermissions(
        role_id="viewer",
        name="Viewer",
        permissions=[
            Permission.POST_READ,
            Permission.USER_READ
        ]
    )
}

# ========== PERMISSION SERVICE ==========

class PermissionService:
    """Service for checking permissions"""
    
    @staticmethod
    def get_role_permissions(role_id: str) -> Set[Permission]:
        """Get all permissions for a role"""
        role = ROLE_DEFINITIONS.get(role_id)
        if not role:
            return set()
        return set(role.permissions)
    
    @staticmethod
    def get_user_permissions(user_roles: List[str]) -> Set[Permission]:
        """Get all permissions for user's roles"""
        permissions = set()
        for role_id in user_roles:
            permissions.update(
                PermissionService.get_role_permissions(role_id)
            )
        return permissions
    
    @staticmethod
    def has_permission(
        user_roles: List[str],
        required_permission: Permission
    ) -> bool:
        """Check if user has specific permission"""
        user_permissions = PermissionService.get_user_permissions(user_roles)
        return required_permission in user_permissions
    
    @staticmethod
    def has_any_permission(
        user_roles: List[str],
        required_permissions: List[Permission]
    ) -> bool:
        """Check if user has ANY of the required permissions"""
        user_permissions = PermissionService.get_user_permissions(user_roles)
        return any(perm in user_permissions for perm in required_permissions)
    
    @staticmethod
    def has_all_permissions(
        user_roles: List[str],
        required_permissions: List[Permission]
    ) -> bool:
        """Check if user has ALL required permissions"""
        user_permissions = PermissionService.get_user_permissions(user_roles)
        return all(perm in user_permissions for perm in required_permissions)

# ========== PERMISSION DEPENDENCIES ==========

class PermissionChecker:
    """Dependency for permission checking"""
    
    def __init__(self, required_permission: Permission):
        self.required_permission = required_permission
    
    def __call__(self, current_user: dict = Depends(get_current_user)):
        user_roles = current_user.get('roles', [])
        
        if not PermissionService.has_permission(
            user_roles,
            self.required_permission
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{self.required_permission}' required"
            )
        
        return current_user

def require_permission(permission: Permission):
    """Shortcut to create permission checker"""
    return Depends(PermissionChecker(permission))

# ========== ENDPOINTS ==========

@app.post("/users")
def create_user(
    user_data: dict,
    _: dict = require_permission(Permission.USER_CREATE)
):
    """Create user - requires USER_CREATE permission"""
    return {"message": "User created"}

@app.delete("/users/{user_id}")
def delete_user(
    user_id: str,
    _: dict = require_permission(Permission.USER_DELETE)
):
    """Delete user - requires USER_DELETE permission"""
    return {"message": f"User {user_id} deleted"}

@app.get("/admin/dashboard")
def admin_dashboard(
    _: dict = require_permission(Permission.ADMIN_ACCESS)
):
    """Admin dashboard - requires ADMIN_ACCESS permission"""
    return {"message": "Admin dashboard"}

@app.get("/me/permissions")
def get_my_permissions(current_user: dict = Depends(get_current_user)):
    """Get current user's permissions"""
    user_roles = current_user.get('roles', [])
    permissions = PermissionService.get_user_permissions(user_roles)
    
    return {
        "user_id": current_user['user_id'],
        "roles": user_roles,
        "permissions": [p.value for p in permissions]
    }
```

---

## 5.7 PHTN's Permission System

### PHTN's 61 Permissions

PHTN middleware has **61 distinct permissions** across **13 roles**.

**Example permissions:**
```python
# Platform level
"platform:manage_tenant_groups"
"platform:view_analytics"
"platform:manage_billing"

# Tenant level
"tenant:manage_domains"
"tenant:manage_users"
"tenant:view_audit_logs"

# Domain level
"domain:manage_teams"
"domain:manage_resources"

# Team level
"team:manage_members"
"team:manage_projects"

# Project level
"project:create_agents"
"project:deploy_agents"
"project:view_metrics"

# Agent level
"agent:execute"
"agent:configure"
"agent:view_logs"
```

### PHTN's Role Hierarchy

```python
PHTN_ROLES = {
    # Platform Level (Level 1)
    "platform_admin": {
        "level": 1,
        "permissions": ["*"]  # All permissions
    },
    
    # Tenant Group Level (Level 2)
    "tenant_group_admin": {
        "level": 2,
        "permissions": ["tenant_group:*", "tenant:*", "domain:*", ...]
    },
    
    # Tenant Level (Level 3)
    "tenant_admin": {
        "level": 3,
        "permissions": ["tenant:*", "domain:*", "team:*", ...]
    },
    
    # Domain Level (Level 4)
    "domain_admin": {
        "level": 4,
        "permissions": ["domain:*", "team:*", "user:*", ...]
    },
    
    # Team Level (Level 5)
    "team_lead": {
        "level": 5,
        "permissions": ["team:*", "project:*"]
    },
    
    # Specialist roles
    "architect": {
        "level": 5,
        "permissions": ["project:design", "project:review", ...]
    },
    "developer": {
        "level": 6,
        "permissions": ["project:create", "agent:create", ...]
    }
}
```

---

## 5.8 Hands-On Projects

### Project 5.1: Multi-Role Blog API
Build a blog with:
- Admin: Full control
- Editor: Manage posts
- Author: Own posts only
- Viewer: Read only

### Project 5.2: Team Management System
- Team owners can manage team
- Members can view team
- Guests can see public info

### Project 5.3: Multi-Tenant SaaS
- Org admins manage org
- Users have org-scoped permissions
- Cross-org isolation

### Project 5.4: Document Collaboration
- Owner: Full access
- Editor: Edit
- Commenter: Comment
- Viewer: Read

### Project 5.5: PHTN Permission Simulator
Simulate PHTN's 8-level hierarchy with 61 permissions

---

## 5.9 Key Takeaways

✅ **Authorization = What you can do**  
✅ **RBAC = Users → Roles → Permissions**  
✅ **Permissions should be granular and specific**  
✅ **Check permissions on every protected operation**  
✅ **Return 403 for authorization failures**  
✅ **PHTN uses hierarchical RBAC (8 levels, 61 permissions)**  
✅ **Context matters (tenant, resource, time)**  
✅ **Separate concerns: Authentication first, then Authorization**  

---

## What's Next?

In **Chapter 6: SQL Deep Dive**, you'll learn:
- Advanced SQL queries
- JOINs and relationships
- Database design principles
- Transactions and ACID
- Query optimization
- PostgreSQL-specific features
- PHTN's database schema

**Continue to:** `book/chapters/06_sql_deep_dive.md`

---

**End of Chapter 5**

Total Pages: ~50
