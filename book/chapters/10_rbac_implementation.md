# Chapter 10: RBAC Implementation - Production Permission Systems

**Chapter Goal:** Build production-grade RBAC systems like PHTN's 61-permission model.

**Time to Complete:** 2 weeks  
**Hands-On Projects:** 5  
**Exercises:** 18  

---

## Table of Contents
10.1 Production RBAC Architecture  
10.2 Database Design for RBAC  
10.3 Permission Checking at Scale  
10.4 Role Hierarchies  
10.5 Caching Strategies  
10.6 Context-Aware Permissions  
10.7 Audit Logging  
10.8 PHTN's Complete RBAC  
10.9 Hands-On Projects  
10.10 Key Takeaways  

---

## 10.1 Production RBAC Architecture

### Components

```
┌─────────────────────────────────────────┐
│          HTTP Request                   │
│  DELETE /users/123                      │
│  Authorization: Bearer <JWT>            │
└──────────────┬──────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│   1. Authentication Middleware          │
│      → Verify JWT                        │
│      → Extract user_id                   │
└──────────────┬───────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│   2. Get User Permissions (Cached)      │
│      → Query user roles                  │
│      → Get role permissions              │
│      → Return: ["users:delete", ...]     │
└──────────────┬───────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│   3. Permission Check                    │
│      → Required: "users:delete"          │
│      → Has: ["users:delete", ...]        │
│      → Result: ALLOW / DENY              │
└──────────────┬───────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────┐
│   4. Resource-Level Check (Optional)     │
│      → Can user delete THIS user?        │
│      → Context checks (ownership, etc)   │
└──────────────┬───────────────────────────┘
               │
               ▼
         Execute or Deny
```

---

## 10.2 Database Design for RBAC

### Complete Schema

```python
from sqlalchemy import Column, String, ForeignKey, Table, Boolean, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

# Junction Tables
user_roles = Table(
    'user_roles',
    Base.metadata,
    Column('user_id', String, ForeignKey('users.user_id'), primary_key=True),
    Column('role_id', String, ForeignKey('roles.role_id'), primary_key=True),
    Column('granted_at', DateTime, default=datetime.utcnow),
    Column('granted_by', String)  # Who assigned this role
)

role_permissions = Table(
    'role_permissions',
    Base.metadata,
    Column('role_id', String, ForeignKey('roles.role_id'), primary_key=True),
    Column('permission_id', String, ForeignKey('permissions.permission_id'), primary_key=True)
)

# Models
class User(Base):
    __tablename__ = "users"
    
    user_id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    email = Column(String, unique=True)
    name = Column(String)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    roles = relationship("Role", secondary=user_roles, back_populates="users")
    tenant = relationship("Tenant")

class Role(Base):
    __tablename__ = "roles"
    
    role_id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))  # Tenant-specific roles
    code = Column(String, unique=True)  # e.g., "admin", "editor"
    name = Column(String)
    description = Column(String)
    is_system_role = Column(Boolean, default=False)  # Can't be deleted
    
    # Hierarchy
    parent_role_id = Column(String, ForeignKey("roles.role_id"), nullable=True)
    parent = relationship("Role", remote_side=[role_id])
    
    # Relationships
    users = relationship("User", secondary=user_roles, back_populates="roles")
    permissions = relationship("Permission", secondary=role_permissions, back_populates="roles")

class Permission(Base):
    __tablename__ = "permissions"
    
    permission_id = Column(String, primary_key=True)
    code = Column(String, unique=True)  # e.g., "users:create"
    resource = Column(String)  # e.g., "users"
    action = Column(String)  # e.g., "create"
    description = Column(String)
    
    # Relationships
    roles = relationship("Role", secondary=role_permissions, back_populates="permissions")
```

### Seed Default Permissions

```python
def seed_permissions():
    """Seed all system permissions"""
    permissions = [
        # User permissions
        ("users:create", "users", "create", "Create users"),
        ("users:read", "users", "read", "Read user data"),
        ("users:update", "users", "update", "Update users"),
        ("users:delete", "users", "delete", "Delete users"),
        
        # Post permissions
        ("posts:create", "posts", "create", "Create posts"),
        ("posts:read", "posts", "read", "Read posts"),
        ("posts:update", "posts", "update", "Update posts"),
        ("posts:delete", "posts", "delete", "Delete posts"),
        
        # Admin permissions
        ("admin:access", "admin", "access", "Access admin panel"),
        ("admin:settings", "admin", "settings", "Modify system settings"),
        
        # PHTN-specific
        ("tenant:manage", "tenant", "manage", "Manage tenant settings"),
        ("team:manage", "team", "manage", "Manage teams"),
        ("project:create", "project", "create", "Create projects"),
        ("agent:execute", "agent", "execute", "Execute AI agents"),
    ]
    
    for code, resource, action, description in permissions:
        permission = Permission(
            permission_id=str(uuid4()),
            code=code,
            resource=resource,
            action=action,
            description=description
        )
        db.add(permission)
    
    db.commit()
```

### Seed Default Roles

```python
def seed_roles():
    """Seed system roles"""
    # Get permissions
    all_permissions = db.query(Permission).all()
    user_read_perm = db.query(Permission).filter(Permission.code == "users:read").first()
    user_all_perms = db.query(Permission).filter(Permission.resource == "users").all()
    
    # Super Admin - all permissions
    super_admin = Role(
        role_id=str(uuid4()),
        code="superadmin",
        name="Super Administrator",
        description="Full system access",
        is_system_role=True,
        permissions=all_permissions
    )
    
    # Admin
    admin = Role(
        role_id=str(uuid4()),
        code="admin",
        name="Administrator",
        description="Administrative access",
        is_system_role=True,
        permissions=[p for p in all_permissions if p.code not in ["admin:settings"]]
    )
    
    # Editor
    editor = Role(
        role_id=str(uuid4()),
        code="editor",
        name="Editor",
        description="Can create and edit content",
        is_system_role=True,
        permissions=[
            p for p in all_permissions
            if p.resource in ["posts", "users"] and p.action in ["create", "read", "update"]
        ]
    )
    
    # Viewer
    viewer = Role(
        role_id=str(uuid4()),
        code="viewer",
        name="Viewer",
        description="Read-only access",
        is_system_role=True,
        permissions=[p for p in all_permissions if p.action == "read"]
    )
    
    db.add_all([super_admin, admin, editor, viewer])
    db.commit()
```

---

## 10.3 Permission Checking at Scale

### Permission Service

```python
from typing import List, Set
from functools import lru_cache

class PermissionService:
    """High-performance permission checking"""
    
    @staticmethod
    def get_user_permissions(db: Session, user_id: str) -> Set[str]:
        """Get all permissions for user (with caching)"""
        # Query user roles and their permissions
        result = db.query(Permission.code).join(
            role_permissions
        ).join(
            Role
        ).join(
            user_roles
        ).filter(
            user_roles.c.user_id == user_id
        ).all()
        
        return set(p[0] for p in result)
    
    @staticmethod
    @lru_cache(maxsize=1000)
    def has_permission(user_id: str, required_permission: str, db: Session) -> bool:
        """Check if user has specific permission (cached)"""
        permissions = PermissionService.get_user_permissions(db, user_id)
        
        # Exact match
        if required_permission in permissions:
            return True
        
        # Wildcard check (e.g., "users:*" includes "users:create")
        resource, action = required_permission.split(":")
        wildcard = f"{resource}:*"
        if wildcard in permissions:
            return True
        
        return False
    
    @staticmethod
    def has_any_permission(
        user_id: str,
        required_permissions: List[str],
        db: Session
    ) -> bool:
        """Check if user has ANY of the permissions"""
        permissions = PermissionService.get_user_permissions(db, user_id)
        return any(p in permissions for p in required_permissions)
    
    @staticmethod
    def has_all_permissions(
        user_id: str,
        required_permissions: List[str],
        db: Session
    ) -> bool:
        """Check if user has ALL permissions"""
        permissions = PermissionService.get_user_permissions(db, user_id)
        return all(p in permissions for p in required_permissions)
```

### FastAPI Dependency

```python
from fastapi import Depends, HTTPException

def require_permission(permission_code: str):
    """Dependency factory for permission checking"""
    def permission_checker(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        if not PermissionService.has_permission(
            current_user.user_id,
            permission_code,
            db
        ):
            raise HTTPException(
                status_code=403,
                detail=f"Permission '{permission_code}' required"
            )
        return current_user
    return permission_checker

# Use in endpoints
@app.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    _: User = Depends(require_permission("users:delete")),
    db: Session = Depends(get_db)
):
    db.query(User).filter(User.user_id == user_id).delete()
    db.commit()
    return {"message": "User deleted"}
```

---

## 10.4 Role Hierarchies

### Hierarchical Roles

```python
class RoleHierarchy:
    """Manage role inheritance"""
    
    HIERARCHY = {
        "superadmin": {
            "level": 1,
            "inherits_from": []
        },
        "admin": {
            "level": 2,
            "inherits_from": ["editor", "viewer"]
        },
        "editor": {
            "level": 3,
            "inherits_from": ["viewer"]
        },
        "viewer": {
            "level": 4,
            "inherits_from": []
        }
    }
    
    @classmethod
    def get_inherited_roles(cls, role_code: str) -> List[str]:
        """Get all roles this role inherits from"""
        role = cls.HIERARCHY.get(role_code, {})
        inherited = role.get("inherits_from", [])
        
        # Recursively get inherited roles
        all_inherited = inherited[:]
        for inherited_role in inherited:
            all_inherited.extend(
                cls.get_inherited_roles(inherited_role)
            )
        
        return list(set(all_inherited))
    
    @classmethod
    def get_effective_permissions(
        cls,
        user_roles: List[str],
        db: Session
    ) -> Set[str]:
        """Get all permissions including inherited"""
        all_roles = user_roles[:]
        
        # Add inherited roles
        for role_code in user_roles:
            all_roles.extend(cls.get_inherited_roles(role_code))
        
        all_roles = list(set(all_roles))
        
        # Get permissions for all roles
        permissions = set()
        for role_code in all_roles:
            role = db.query(Role).filter(Role.code == role_code).first()
            if role:
                permissions.update(p.code for p in role.permissions)
        
        return permissions
```

---

## 10.5 Caching Strategies

### Redis Cache

```python
import redis
import json
from typing import Set

redis_client = redis.Redis(host='localhost', port=6379, db=0)

class CachedPermissionService:
    """Permission service with Redis caching"""
    
    CACHE_TTL = 3600  # 1 hour
    
    @staticmethod
    def get_user_permissions(user_id: str, db: Session) -> Set[str]:
        """Get permissions with caching"""
        # Try cache first
        cache_key = f"permissions:{user_id}"
        cached = redis_client.get(cache_key)
        
        if cached:
            return set(json.loads(cached))
        
        # Query database
        permissions = PermissionService.get_user_permissions(db, user_id)
        
        # Cache for 1 hour
        redis_client.setex(
            cache_key,
            CachedPermissionService.CACHE_TTL,
            json.dumps(list(permissions))
        )
        
        return permissions
    
    @staticmethod
    def invalidate_user_permissions(user_id: str):
        """Invalidate cache when permissions change"""
        cache_key = f"permissions:{user_id}"
        redis_client.delete(cache_key)

# Use in role assignment
@app.post("/users/{user_id}/roles/{role_id}")
async def assign_role(
    user_id: str,
    role_id: str,
    db: Session = Depends(get_db)
):
    # Assign role
    user = db.query(User).filter(User.user_id == user_id).first()
    role = db.query(Role).filter(Role.role_id == role_id).first()
    user.roles.append(role)
    db.commit()
    
    # Invalidate cache
    CachedPermissionService.invalidate_user_permissions(user_id)
    
    return {"message": "Role assigned"}
```

---

## 10.6 Context-Aware Permissions

### Resource Ownership

```python
def can_edit_post(user_id: str, post_id: str, db: Session) -> bool:
    """Check if user can edit specific post"""
    post = db.query(Post).filter(Post.post_id == post_id).first()
    
    if not post:
        return False
    
    # Owner can always edit
    if post.author_id == user_id:
        return True
    
    # Check permission
    if PermissionService.has_permission(user_id, "posts:update", db):
        return True
    
    return False

@app.put("/posts/{post_id}")
async def update_post(
    post_id: str,
    update_data: PostUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not can_edit_post(current_user.user_id, post_id, db):
        raise HTTPException(status_code=403, detail="Cannot edit this post")
    
    # Update post
    post = db.query(Post).filter(Post.post_id == post_id).first()
    for key, value in update_data.dict(exclude_unset=True).items():
        setattr(post, key, value)
    db.commit()
    
    return post
```

---

## 10.7 Audit Logging

### Audit Log Model

```python
class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    log_id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    user_id = Column(String, ForeignKey("users.user_id"))
    action = Column(String)  # e.g., "user.created", "role.assigned"
    resource_type = Column(String)  # e.g., "user", "post"
    resource_id = Column(String)
    details = Column(JSON)  # Additional context
    ip_address = Column(String)
    user_agent = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

def log_audit_event(
    tenant_id: str,
    user_id: str,
    action: str,
    resource_type: str,
    resource_id: str,
    details: dict,
    request: Request,
    db: Session
):
    """Log audit event"""
    log = AuditLog(
        log_id=str(uuid4()),
        tenant_id=tenant_id,
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details,
        ip_address=request.client.host,
        user_agent=request.headers.get("user-agent")
    )
    db.add(log)
    db.commit()

# Use in endpoints
@app.post("/users/{user_id}/roles/{role_id}")
async def assign_role(
    user_id: str,
    role_id: str,
    request: Request,
    current_user: User = Depends(get_current_user),
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db)
):
    # Assign role
    user = db.query(User).filter(User.user_id == user_id).first()
    role = db.query(Role).filter(Role.role_id == role_id).first()
    user.roles.append(role)
    db.commit()
    
    # Log action
    log_audit_event(
        tenant_id=tenant_id,
        user_id=current_user.user_id,
        action="role.assigned",
        resource_type="user",
        resource_id=user_id,
        details={"role_id": role_id, "role_code": role.code},
        request=request,
        db=db
    )
    
    return {"message": "Role assigned"}
```

---

## 10.8 PHTN's Complete RBAC

### PHTN's 13 Roles

```python
PHTN_ROLES = {
    # Platform Level
    "platform_admin": {
        "level": 1,
        "permissions": ["*"]  # All 61 permissions
    },
    
    # Tenant Group Level
    "tenant_group_admin": {
        "level": 2,
        "permissions": [
            "tenant_group:*",
            "tenant:*",
            "domain:*",
            "team:*",
            "user:*",
            "project:*",
            "agent:*"
        ]
    },
    
    # Tenant Level
    "tenant_admin": {
        "level": 3,
        "permissions": [
            "tenant:*",
            "domain:*",
            "team:*",
            "user:*",
            "project:*",
            "agent:*"
        ]
    },
    
    # Domain Level
    "domain_admin": {
        "level": 4,
        "permissions": [
            "domain:*",
            "team:*",
            "user:read",
            "project:*",
            "agent:*"
        ]
    },
    
    # Team Level
    "team_lead": {
        "level": 5,
        "permissions": [
            "team:manage",
            "team:view",
            "project:*",
            "agent:*",
            "user:read"
        ]
    },
    
    # Specialist Roles
    "architect": {
        "level": 5,
        "permissions": [
            "project:design",
            "project:review",
            "project:read",
            "agent:configure",
            "agent:read"
        ]
    },
    
    "developer": {
        "level": 6,
        "permissions": [
            "project:create",
            "project:update",
            "project:read",
            "agent:create",
            "agent:update",
            "agent:execute"
        ]
    },
    
    "operator": {
        "level": 6,
        "permissions": [
            "agent:execute",
            "agent:read",
            "project:read"
        ]
    },
    
    # User Roles
    "power_user": {
        "level": 7,
        "permissions": [
            "project:create",
            "agent:create",
            "agent:execute"
        ]
    },
    
    "user": {
        "level": 8,
        "permissions": [
            "agent:execute",
            "project:read"
        ]
    },
    
    # Read-Only
    "viewer": {
        "level": 9,
        "permissions": [
            "project:read",
            "agent:read"
        ]
    }
}
```

---

## 10.9 Hands-On Projects

### Project 10.1: Complete RBAC System
Build full RBAC with roles, permissions, hierarchies.

### Project 10.2: Permission Management UI
Admin panel to assign roles, view permissions.

### Project 10.3: Audit Log Viewer
Dashboard to view and search audit logs.

### Project 10.4: Multi-Tenant RBAC
Combine RBAC with multi-tenancy (tenant-scoped roles).

### Project 10.5: PHTN RBAC Clone
Implement simplified version of PHTN's 61-permission system.

---

## 10.10 Key Takeaways

✅ **Use junction tables for many-to-many relationships**  
✅ **Cache permissions for performance (Redis)**  
✅ **Invalidate cache when permissions change**  
✅ **Support role hierarchies for inheritance**  
✅ **Combine global and resource-level permissions**  
✅ **Log all permission-related changes (audit)**  
✅ **Use dependency injection for clean permission checks**  
✅ **PHTN has 61 permissions across 13 roles**  

---

## What's Next?

In **Chapter 11: Repository Pattern**, you'll learn:
- Data access layer separation
- Repository interfaces
- Query encapsulation
- Testing with repositories
- PHTN's repository structure

**Continue to:** `book/chapters/11_repository_pattern.md`

---

**End of Chapter 10**

Total Pages: ~50
