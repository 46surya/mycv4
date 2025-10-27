# 🔐 Permission Hierarchy in RBAC

## Overview

This document explains how the permission hierarchy system works in the PHTN AI Platform RBAC implementation. The hierarchy ensures that users with higher-level permissions automatically have access to lower-level operations without needing explicit permissions.

## The Problem

### Before the Fix

Previously, when a super admin or domain admin had `CAN_MANAGE_TEAMS` permission, they would get **"Insufficient permissions"** errors when trying to access endpoints that required `CAN_VIEW_TEAMS` or `CAN_EDIT_TEAMS`.

```python
# Example: Domain Admin trying to list teams
# User has: CAN_MANAGE_TEAMS
# Endpoint requires: CAN_VIEW_TEAMS
# Result: ❌ 403 Forbidden - Insufficient permissions

@router.get("/teams/")
async def list_teams(
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_TEAMS"))
):
    # Domain admin with MANAGE permission was denied!
    pass
```

This was problematic because:
- **Super admins** with all MANAGE permissions couldn't VIEW or EDIT
- **Domain admins** with MANAGE_TEAMS couldn't list teams (which requires VIEW)
- Users had to be granted redundant permissions (MANAGE + EDIT + VIEW)

## The Solution

### Permission Hierarchy Model

The platform now implements a **three-level permission hierarchy**:

```
┌─────────────────────────────────────────────────┐
│                                                 │
│    CAN_MANAGE_TEAMS                            │
│    (Highest Level)                             │
│    ├── Create teams                            │
│    ├── Delete teams                            │
│    ├── Full lifecycle control                  │
│    └── IMPLIES ↓                               │
│                                                 │
├─────────────────────────────────────────────────┤
│                                                 │
│    CAN_EDIT_TEAMS                              │
│    (Middle Level)                              │
│    ├── Update team properties                  │
│    ├── Modify team settings                    │
│    ├── Configure team members                  │
│    └── IMPLIES ↓                               │
│                                                 │
├─────────────────────────────────────────────────┤
│                                                 │
│    CAN_VIEW_TEAMS                              │
│    (Lowest Level)                              │
│    ├── List teams                              │
│    ├── View team details                       │
│    └── Read-only access                        │
│                                                 │
└─────────────────────────────────────────────────┘
```

### Hierarchy Rules

1. **MANAGE implies EDIT and VIEW**
   - If you have `CAN_MANAGE_TEAMS`, you automatically have `CAN_EDIT_TEAMS` and `CAN_VIEW_TEAMS`
   
2. **EDIT implies VIEW**
   - If you have `CAN_EDIT_TEAMS`, you automatically have `CAN_VIEW_TEAMS`
   
3. **VIEW is standalone**
   - If you only have `CAN_VIEW_TEAMS`, you can ONLY view (no edit or manage)

4. **No upward implication**
   - Having `CAN_VIEW_TEAMS` does NOT grant `CAN_EDIT_TEAMS`
   - Having `CAN_EDIT_TEAMS` does NOT grant `CAN_MANAGE_TEAMS`

## Implementation

### Updated `require_permission` Function

```python
def require_permission(permission: str):
    """
    Decorator to require specific permission for endpoint access.
    Handles permission hierarchies where MANAGE implies EDIT and VIEW.
    """
    def permission_checker(current_user: UserInfo = Depends(get_current_user)):
        # Get all user permissions from all roles
        user_permissions = []
        for role in current_user.roles:
            user_permissions.extend(role.get('permissions', []))
        
        # 1. Direct permission check
        if permission in user_permissions:
            return current_user
        
        # 2. Check for higher-level permissions that imply the required one
        if permission.startswith('CAN_VIEW_'):
            resource = permission.replace('CAN_VIEW_', '')
            edit_permission = f'CAN_EDIT_{resource}'
            manage_permission = f'CAN_MANAGE_{resource}'
            
            if edit_permission in user_permissions or manage_permission in user_permissions:
                return current_user  # ✅ Granted via hierarchy
        
        elif permission.startswith('CAN_EDIT_'):
            resource = permission.replace('CAN_EDIT_', '')
            manage_permission = f'CAN_MANAGE_{resource}'
            
            if manage_permission in user_permissions:
                return current_user  # ✅ Granted via hierarchy
        
        # 3. Permission denied
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Insufficient permissions. Required: {permission}"
        )
    
    return permission_checker
```

## Usage Examples

### Example 1: Super Admin Accessing Teams

```python
# Super Admin User
{
    "email": "superadmin@phtn.ai",
    "roles": [{
        "role_id": "PLATFORM-SUPER-ADMIN",
        "permissions": [
            "CAN_MANAGE_TENANT_GROUP",
            "CAN_MANAGE_TENANT",
            "CAN_MANAGE_DOMAINS",
            "CAN_MANAGE_TEAMS",  # ← Only MANAGE, no explicit VIEW/EDIT
            "CAN_MANAGE_AGENTS"
        ]
    }]
}

# Endpoint: List Teams (requires CAN_VIEW_TEAMS)
@router.get("/teams/")
async def list_teams(
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_TEAMS"))
):
    # ✅ SUCCESS!
    # Super admin has CAN_MANAGE_TEAMS
    # which implies CAN_VIEW_TEAMS via hierarchy
    pass
```

### Example 2: Domain Admin Editing Teams

```python
# Domain Admin User
{
    "email": "eng.admin@phtn.ai",
    "roles": [{
        "role_id": "DOMAIN-ADMIN",
        "permissions": [
            "CAN_VIEW_DOMAINS",
            "CAN_EDIT_DOMAINS",
            "CAN_MANAGE_DOMAINS",
            "CAN_MANAGE_TEAMS",  # ← Only MANAGE
            "CAN_VIEW_USERS"
        ]
    }]
}

# Endpoint: Update Team (requires CAN_EDIT_TEAMS)
@router.put("/teams/{team_id}")
async def update_team(
    team_id: UUID,
    data: TeamUpdate,
    current_user: UserInfo = Depends(require_permission("CAN_EDIT_TEAMS"))
):
    # ✅ SUCCESS!
    # Domain admin has CAN_MANAGE_TEAMS
    # which implies CAN_EDIT_TEAMS via hierarchy
    pass
```

### Example 3: Team Viewer (View Only)

```python
# Team Viewer User
{
    "email": "viewer@phtn.ai",
    "roles": [{
        "role_id": "TEAM-VIEWER",
        "permissions": [
            "CAN_VIEW_TEAMS"  # ← Only VIEW
        ]
    }]
}

# Endpoint: List Teams (requires CAN_VIEW_TEAMS)
@router.get("/teams/")
async def list_teams(
    current_user: UserInfo = Depends(require_permission("CAN_VIEW_TEAMS"))
):
    # ✅ SUCCESS!
    # User has exact permission
    pass

# Endpoint: Update Team (requires CAN_EDIT_TEAMS)
@router.put("/teams/{team_id}")
async def update_team(
    team_id: UUID,
    data: TeamUpdate,
    current_user: UserInfo = Depends(require_permission("CAN_EDIT_TEAMS"))
):
    # ❌ FAIL!
    # 403 Forbidden: Insufficient permissions
    # VIEW does not imply EDIT (no upward implication)
    pass
```

## Permission Matrix

This hierarchy applies to all resource types in the system:

| Resource Type | VIEW Permission | EDIT Permission | MANAGE Permission |
|--------------|----------------|-----------------|-------------------|
| **Tenant Groups** | `CAN_VIEW_TENANT_GROUP` | `CAN_EDIT_TENANT_GROUP` | `CAN_MANAGE_TENANT_GROUP` |
| **Tenants** | `CAN_VIEW_TENANT` | `CAN_EDIT_TENANT` | `CAN_MANAGE_TENANT` |
| **Domains** | `CAN_VIEW_DOMAINS` | `CAN_EDIT_DOMAINS` | `CAN_MANAGE_DOMAINS` |
| **Teams** | `CAN_VIEW_TEAMS` | `CAN_EDIT_TEAMS` | `CAN_MANAGE_TEAMS` |
| **Users** | `CAN_VIEW_USER` | `CAN_EDIT_USER` | `CAN_MANAGE_USER` |
| **Projects** | `CAN_VIEW_PROJECT` | `CAN_EDIT_PROJECT` | `CAN_MANAGE_PROJECT` |
| **Agents** | `CAN_VIEW_AGENTS` | `CAN_EDIT_AGENTS` | `CAN_MANAGE_AGENTS` |
| **Agent Deployment** | `CAN_VIEW_AGENTS_DEPLOYMENT` | `CAN_EDIT_AGENTS_DEPLOYMENT` | `CAN_MANAGE_AGENTS_DEPLOYMENT` |
| **Agent Sandbox** | `CAN_VIEW_AGENTS_SANDBOX` | `CAN_EDIT_AGENTS_SANDBOX` | `CAN_MANAGE_AGENTS_SANDBOX` |
| **Agent Orchestration** | `CAN_VIEW_AGENT_ORCHESTRATION` | `CAN_EDIT_AGENT_ORCHESTRATION` | `CAN_MANAGE_AGENT_ORCHESTRATION` |
| **FinOps** | `CAN_VIEW_FINOPS` | `CAN_EDIT_FINOPS` | `CAN_MANAGE_FINOPS` |
| **TechOps** | `CAN_VIEW_TECHOPS` | `CAN_EDIT_TECHOPS` | `CAN_MANAGE_TECHOPS` |
| **AIOps** | `CAN_VIEW_AIOPS` | `CAN_EDIT_AIOPS` | `CAN_MANAGE_AIOPS` |
| **Dashboard** | `CAN_VIEW_DASHBOARD` | `CAN_EDIT_DASHBOARD` | `CAN_MANAGE_DASHBOARD` |
| **Audit Trails** | `CAN_VIEW_AUDIT_TRAILS` | `CAN_EDIT_AUDIT_TRAILS` | `CAN_MANAGE_AUDIT_TRAILS` |

### Hierarchy Application

For **every** resource type above:
- **MANAGE** → automatically grants **EDIT** + **VIEW**
- **EDIT** → automatically grants **VIEW**
- **VIEW** → only **VIEW** (no escalation)

## Benefits

### 1. Simplified Permission Management

**Before:**
```sql
-- Had to assign all three permissions explicitly
INSERT INTO phtnai_roles_permissions (role_id, permission_id)
VALUES 
  ('DOMAIN-ADMIN', 'CAN_VIEW_TEAMS'),
  ('DOMAIN-ADMIN', 'CAN_EDIT_TEAMS'),
  ('DOMAIN-ADMIN', 'CAN_MANAGE_TEAMS');
```

**After:**
```sql
-- Only assign the highest permission needed
INSERT INTO phtnai_roles_permissions (role_id, permission_id)
VALUES 
  ('DOMAIN-ADMIN', 'CAN_MANAGE_TEAMS');
-- CAN_VIEW_TEAMS and CAN_EDIT_TEAMS are implied!
```

### 2. Intuitive Access Control

Users with higher privileges automatically have lower-level access, which matches real-world expectations:
- A manager can do everything their team members can do
- An admin can perform all operations, including viewing and editing
- Viewers are restricted to read-only access

### 3. Reduced Permission Errors

Super admins and high-level administrators no longer get spurious "Insufficient permissions" errors when accessing basic read operations.

### 4. Backward Compatible

Existing roles with explicit VIEW/EDIT/MANAGE permissions continue to work unchanged. The hierarchy only adds implicit permissions, it doesn't remove explicit ones.

## Testing

Comprehensive unit tests are in `tests/test_permission_hierarchy.py`:

```bash
# Run permission hierarchy tests
pytest tests/test_permission_hierarchy.py -v
```

Key test scenarios:
- ✅ Direct permission match
- ✅ MANAGE implies VIEW
- ✅ MANAGE implies EDIT
- ✅ EDIT implies VIEW
- ✅ VIEW cannot escalate to EDIT
- ✅ VIEW cannot escalate to MANAGE
- ✅ EDIT cannot escalate to MANAGE
- ✅ Super admin scenario (MANAGE works for all operations)
- ✅ Multi-role permission aggregation
- ✅ Hierarchy works across all resource types

## Database Schema

The permission hierarchy is documented in the database schema:

```sql
-- From sql/new/pre_populate/008_pp_phtnai_permissions.sql
('CAN_MANAGE_TEAMS', 
 'Can Manage Teams', 
 'Permission to fully manage teams including creation, deletion, and member management',
 ...
 'COMPREHENSIVE',  -- audit_coverage
 '["CAN_VIEW_TEAMS", "CAN_EDIT_TEAMS"]',  -- implied_permissions ← KEY!
 ...
);
```

The `implied_permissions` field in the database tracks which permissions are implied by each permission, providing documentation and future automation opportunities.

## Migration Notes

No database migration required! This is a **code-only change** that improves the logic in `api/features/auth/dependencies.py`.

Existing data remains unchanged:
- ✅ All user-role assignments work as before
- ✅ All role-permission mappings work as before
- ✅ No permission grants need to be added or removed

## Best Practices

### For API Developers

1. **Always use the lowest permission level needed:**
   ```python
   # ✅ Good - use VIEW for read operations
   @router.get("/teams/")
   async def list_teams(
       current_user: UserInfo = Depends(require_permission("CAN_VIEW_TEAMS"))
   ):
       pass
   
   # ❌ Bad - don't require MANAGE for read operations
   @router.get("/teams/")
   async def list_teams(
       current_user: UserInfo = Depends(require_permission("CAN_MANAGE_TEAMS"))
   ):
       pass
   ```

2. **Use EDIT for update operations:**
   ```python
   @router.put("/teams/{team_id}")
   async def update_team(
       current_user: UserInfo = Depends(require_permission("CAN_EDIT_TEAMS"))
   ):
       pass
   ```

3. **Use MANAGE only for create/delete operations:**
   ```python
   @router.post("/teams/")
   async def create_team(
       current_user: UserInfo = Depends(require_permission("CAN_MANAGE_TEAMS"))
   ):
       pass
   
   @router.delete("/teams/{team_id}")
   async def delete_team(
       current_user: UserInfo = Depends(require_permission("CAN_MANAGE_TEAMS"))
   ):
       pass
   ```

### For Role Designers

1. **Assign the highest permission users need:**
   - If users need full control, assign MANAGE (they get EDIT and VIEW automatically)
   - If users only need to modify, assign EDIT (they get VIEW automatically)
   - If users only need to read, assign VIEW

2. **Don't over-assign permissions:**
   ```python
   # ❌ Bad - redundant permissions
   role_permissions = [
       "CAN_VIEW_TEAMS",
       "CAN_EDIT_TEAMS",
       "CAN_MANAGE_TEAMS"  # This alone is sufficient!
   ]
   
   # ✅ Good - minimal permission set
   role_permissions = [
       "CAN_MANAGE_TEAMS"  # Implies EDIT and VIEW
   ]
   ```

## Troubleshooting

### Issue: User still gets "Insufficient permissions"

**Checklist:**
1. ✅ Verify user has the permission or a higher-level equivalent
2. ✅ Check permission format (must be `CAN_VIEW_X`, `CAN_EDIT_X`, or `CAN_MANAGE_X`)
3. ✅ Ensure role is ACTIVE in `phtnai_users_roles`
4. ✅ Ensure permission is ACTIVE in `phtnai_roles_permissions`
5. ✅ Check JWT token contains the permissions

### Issue: Hierarchy not working for custom permissions

The hierarchy only works for the standard three-level pattern:
- `CAN_VIEW_*` (lowest)
- `CAN_EDIT_*` (middle)
- `CAN_MANAGE_*` (highest)

Custom permissions outside this pattern won't benefit from hierarchy logic.

## Future Enhancements

Potential improvements:
1. **Database-driven hierarchy**: Read hierarchy from `implied_permissions` field
2. **Custom hierarchy levels**: Support more than three levels
3. **Permission inheritance visualization**: Show implied permissions in admin UI
4. **Audit logging**: Track when hierarchy rules grant access

---

**Document Version**: 1.0  
**Last Updated**: 2024-10-22  
**Related Files**:
- `api/features/auth/dependencies.py` - Implementation
- `tests/test_permission_hierarchy.py` - Unit tests
- `COMPLETE_RBAC_DOCUMENTATION.md` - Overall RBAC documentation

**Issue Reference**: User reported "invalid permission" errors for super admins with MANAGE permissions trying to access endpoints requiring VIEW permissions.

**Status**: ✅ **RESOLVED** - Hierarchy logic implemented and tested

