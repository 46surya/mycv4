# Troubleshooting: CAN_VIEW_TENANT Permission Error

## Problem
When accessing `/api/v1/organization/tenants/by-group/{tenant_group_id}`, you're receiving:
```json
{
  "detail": "Insufficient permissions. Required: CAN_VIEW_TENANT"
}
```

## Root Cause
Your authenticated user account doesn't have the `CAN_VIEW_TENANT` permission assigned to their role(s).

## Quick Solution

### Option 1: Login with the Super Admin Account (RECOMMENDED)

The system has a pre-configured super admin account with all permissions:

```bash
curl -X POST http://localhost:3000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "superadmin",
    "password": "Admin@12345"
  }'
```

**Expected Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "email": "superadmin@phtn.ai",
    "username": "superadmin",
    ...
  },
  "roles": [
    {
      "role_id": "PHTN-PLATFORM-ADMIN",
      "role_name": "PHTN Platform Admin"
    }
  ],
  "permissions_count": 61
}
```

Then use the `access_token` in your requests:

```bash
curl -X GET "http://localhost:3000/api/v1/organization/tenants/by-group/00000000-0000-0000-0000-000000000001?page=1&page_size=100" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE"
```

---

### Option 2: Check Your Current User's Permissions

If you want to diagnose which user you're currently logged in as:

1. **Get your token** (you already have this from your login)

2. **Check your user info**:
```bash
curl -X GET http://localhost:3000/api/v1/auth/me \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

3. **Run the diagnostic script**:
```bash
python test_current_user_permissions.py YOUR_TOKEN_HERE
```

This will show you:
- Your user details
- Your assigned roles
- Your permissions
- Whether `CAN_VIEW_TENANT` is present

---

### Option 3: Grant Permission to Your Current User

If you want to keep using your current user account, you need to assign them a role that has `CAN_VIEW_TENANT` permission.

#### Step 1: Find which roles have the permission

```sql
-- Run in psql
SELECT 
    r.role_id,
    r.name as role_name,
    r.role_type,
    p.permission_id
FROM phtnai_roles r
JOIN phtnai_roles_permissions rp ON r.id = rp.role_id
JOIN phtnai_permissions p ON rp.permission_id = p.id
WHERE p.permission_id IN ('CAN_VIEW_TENANT', 'CAN_EDIT_TENANT', 'CAN_MANAGE_TENANT')
  AND rp.status = 'ACTIVE'
  AND r.status = 'ACTIVE'
ORDER BY r.role_id, p.permission_id;
```

**Roles that have CAN_VIEW_TENANT:**
- `PHTN-PLATFORM-ADMIN` - Has ALL permissions
- `TENANT-PLATFORM-ADMIN` - Has tenant-level permissions
- `TENANT-ADMIN` - Has tenant management permissions

#### Step 2: Assign one of these roles to your user

```sql
-- Get your user ID (replace with your email)
SELECT id, email, username FROM phtnai_users WHERE email = 'your-email@example.com';

-- Assign TENANT-ADMIN role to your user
INSERT INTO phtnai_users_roles (
    user_id,
    role_id,
    tenant_group_id,
    tenant_id,
    domain_id,
    assignment_type,
    status,
    created_by
) VALUES (
    'YOUR_USER_ID_HERE'::uuid,
    (SELECT id FROM phtnai_roles WHERE role_id = 'TENANT-ADMIN'),
    '00000000-0000-0000-0000-000000000001'::uuid,  -- PHTN GROUP
    '00000000-0000-0000-0000-000000000002'::uuid,  -- PHTN tenant
    '00000000-0000-0000-0000-000000000003'::uuid,  -- Product domain
    'DIRECT',
    'ACTIVE',
    '00000000-0000-0000-0000-000000000005'::uuid   -- Super admin as creator
);
```

#### Step 3: Re-login to get a new token with updated permissions

After assigning the role, you MUST login again to get a fresh JWT token that includes the new permissions.

---

### Option 4: Verify the Permission Exists in Database

If you're still having issues, check if the permission exists:

```sql
SELECT 
    id,
    permission_id,
    name,
    permission_level,
    status
FROM phtnai_permissions
WHERE permission_id = 'CAN_VIEW_TENANT';
```

Expected result:
```
id: 20000000-0000-0000-0000-000000000004
permission_id: CAN_VIEW_TENANT
name: Can View Tenant
permission_level: VIEW
status: ACTIVE
```

---

## Understanding Permission Hierarchy

The RBAC system has a hierarchical permission structure:

```
CAN_MANAGE_TENANT  (highest)
    ↓ implies
CAN_EDIT_TENANT
    ↓ implies
CAN_VIEW_TENANT  (lowest)
```

This means:
- If you have `CAN_MANAGE_TENANT`, you automatically get `CAN_EDIT_TENANT` and `CAN_VIEW_TENANT`
- If you have `CAN_EDIT_TENANT`, you automatically get `CAN_VIEW_TENANT`
- If you only have `CAN_VIEW_TENANT`, you can only read (no edit or manage)

---

## Common Issues

### Issue 1: Token doesn't include permissions
**Symptom:** JWT token payload doesn't have `permissions` array
**Solution:** Re-login to get a fresh token

### Issue 2: Permission exists but not in token
**Symptom:** Permission is in database but not in JWT
**Solution:** Check if:
- Role is assigned to user AND status='ACTIVE'
- Role-permission mapping exists AND status='ACTIVE'
- Permission itself is status='ACTIVE'

### Issue 3: Using wrong endpoint
**Symptom:** Endpoint not found
**Solution:** The correct endpoint is:
```
GET /api/v1/organization/tenants/by-group/{tenant_group_id}
```
NOT:
```
/api/tenants/by-group/...
```

---

## Testing Your Fix

After applying any solution, test with:

```bash
# Test authentication
curl -X GET http://localhost:3000/api/v1/auth/me \
  -H "Authorization: Bearer YOUR_NEW_TOKEN"

# Test the failing endpoint
curl -X GET "http://localhost:3000/api/v1/organization/tenants/by-group/00000000-0000-0000-0000-000000000001?page=1&page_size=100" \
  -H "Authorization: Bearer YOUR_NEW_TOKEN"
```

**Expected Success Response:**
```json
{
  "headers": [
    {"key": "Tenant", "header": "Tenant"},
    {"key": "Environment", "header": "Environment"},
    ...
  ],
  "data": [...]
}
```

---

## Need More Help?

1. Check server logs for detailed error messages:
   ```bash
   tail -f logs/app.log
   ```

2. Enable debug logging in the permission checker (see `api/features/auth/dependencies.py` line 82-87)

3. Run the diagnostic SQL script: `check_user_permissions.sql`

4. Run the Python diagnostic script: `test_current_user_permissions.py`

---

## Summary

**Quickest Solution:** Login with `superadmin` / `Admin@12345` to get a token with all permissions.

**Long-term Solution:** Assign appropriate role (`TENANT-ADMIN`, `TENANT-PLATFORM-ADMIN`, or `PHTN-PLATFORM-ADMIN`) to your user account.


