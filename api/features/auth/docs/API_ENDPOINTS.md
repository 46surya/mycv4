# Authentication API Endpoints

## 🎯 Available Endpoints

Only **3 essential endpoints** for authentication and authorization:

---

## 1. 🔐 **POST** `/api/v1/auth/login`

**Authenticate user and get JWT token**

### Request:
```json
{
  "email": "superadmin@phtn.ai",
  "password": "SuperAdmin@2024",
  "remember_me": false
}
```

### Response (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "user_id": "00000000-0000-0000-0000-000000000005",
    "email": "superadmin@phtn.ai",
    "display_name": "PHTN Platform Admin",
    "user_type": "SUPER_ADMIN",
    "status": "ACTIVE"
  },
  "context": {
    "tenant_id": "00000000-0000-0000-0000-000000000002",
    "tenant_name": "PHTN",
    "domain_id": "00000000-0000-0000-0000-000000000003",
    "domain_name": "Product"
  },
  "roles": [
    {
      "role_id": "PHTN-PLATFORM-ADMIN",
      "role_name": "PHTN Platform Admin"
    }
  ],
  "permissions_count": 61,
  "roles_count": 1
}
```

### cURL Example:
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "superadmin@phtn.ai",
    "password": "SuperAdmin@2024"
  }' | jq
```

---

## 2. 👤 **GET** `/api/v1/auth/me`

**Get current authenticated user information**

### Request:
```bash
Authorization: Bearer <jwt_token>
```

### Response (200 OK):
```json
{
  "id": "00000000-0000-0000-0000-000000000005",
  "email": "superadmin@phtn.ai",
  "name": "PHTN Platform Admin",
  "userType": "SUPER_ADMIN",
  "tenantId": "00000000-0000-0000-0000-000000000002",
  "tenantName": "PHTN",
  "domainId": "00000000-0000-0000-0000-000000000003",
  "domainName": "Product",
  "teamId": "00000000-0000-0000-0000-000000000004",
  "teamName": "IT",
  "roles": [
    {
      "role_id": "PHTN-PLATFORM-ADMIN",
      "name": "PHTN Platform Admin",
      "permissions": ["USER-CAN-VIEW", "USER-CAN-EDIT", ...]
    }
  ]
}
```

### cURL Example:
```bash
# Save token from login
TOKEN=$(curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "superadmin@phtn.ai", "password": "SuperAdmin@2024"}' \
  | jq -r '.access_token')

# Get current user
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer $TOKEN" | jq
```

---

## 3. 🔑 **GET** `/api/v1/auth/permissions`

**Get all permissions for current authenticated user**

### Request:
```bash
Authorization: Bearer <jwt_token>
```

### Response (200 OK):
```json
{
  "user_id": "00000000-0000-0000-0000-000000000005",
  "email": "superadmin@phtn.ai",
  "name": "PHTN Platform Admin",
  "permissions": [
    "AI-AGENT-CAN-CREATE",
    "AI-AGENT-CAN-DELETE",
    "AI-AGENT-CAN-EDIT",
    "AI-AGENT-CAN-MANAGE",
    "AI-AGENT-CAN-VIEW",
    "DOMAIN-CAN-CREATE",
    "DOMAIN-CAN-DELETE",
    "DOMAIN-CAN-EDIT",
    "DOMAIN-CAN-MANAGE",
    "DOMAIN-CAN-VIEW",
    ...
  ],
  "permissions_count": 61,
  "roles": [
    {
      "role_id": "PHTN-PLATFORM-ADMIN",
      "role_name": "PHTN Platform Admin",
      "permissions": ["USER-CAN-VIEW", "USER-CAN-EDIT", ...]
    }
  ],
  "roles_count": 1
}
```

### cURL Example:
```bash
curl -X GET "http://localhost:8000/api/v1/auth/permissions" \
  -H "Authorization: Bearer $TOKEN" | jq
```

---

## 🧪 Testing All Endpoints

### Using Python Test Script:
```bash
cd api/features/auth
python3 test_login.py
```

### Using cURL (Complete Flow):
```bash
# 1. Login and save token
TOKEN=$(curl -s -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "superadmin@phtn.ai", "password": "SuperAdmin@2024"}' \
  | jq -r '.access_token')

echo "Token: ${TOKEN:0:50}..."

# 2. Get current user
echo -e "\n=== Current User ==="
curl -s -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer $TOKEN" | jq

# 3. Get permissions
echo -e "\n=== My Permissions ==="
curl -s -X GET "http://localhost:8000/api/v1/auth/permissions" \
  -H "Authorization: Bearer $TOKEN" | jq
```

---

## 🔒 Using in Your Code

### FastAPI Route Protection:

#### Require Authentication:
```python
from fastapi import Depends
from api.features.auth import get_current_user, UserInfo

@router.get("/protected-resource")
async def get_resource(current_user: UserInfo = Depends(get_current_user)):
    return {"message": f"Hello {current_user.name}"}
```

#### Require Specific Permission:
```python
from api.features.auth import require_permission, UserInfo

@router.post("/create-project")
async def create_project(
    current_user: UserInfo = Depends(require_permission("PROJECT-CAN-CREATE"))
):
    return {"message": "Project created"}
```

#### Check Multiple Permissions:
```python
from fastapi import HTTPException, status

@router.put("/update-user/{user_id}")
async def update_user(
    user_id: str,
    current_user: UserInfo = Depends(get_current_user)
):
    # Get all user permissions
    permissions = []
    for role in current_user.roles:
        permissions.extend(role.get('permissions', []))
    
    # Check if user has edit permission
    if "USER-CAN-EDIT" not in permissions:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    # Proceed with update
    return {"message": "User updated"}
```

---

## 📝 Test Users

| Email | Password | Role |
|-------|----------|------|
| `superadmin@phtn.ai` | `SuperAdmin@2024` | Platform Admin |
| `tg.admin@phtn.ai` | `TgAdmin@123` | Tenant Group Admin |
| `tenant.admin@phtn.ai` | `TenantAdmin@123` | Tenant Admin |
| `eng.admin@phtn.ai` | `EngAdmin@123` | Domain Admin |
| `backend.lead@phtn.ai` | `BackendLead@123` | Team Lead |

*(See COMPLETE_RBAC_DOCUMENTATION.md for full list)*

---

## 🌐 Interactive Testing

### Swagger UI:
Open: `http://localhost:8000/api/docs`

1. Navigate to "Authentication" section
2. Try `/auth/login` first
3. Copy the `access_token` from response
4. Click "Authorize" button (🔒 icon at top)
5. Enter: `Bearer <your_token>`
6. Now test `/auth/me` and `/auth/permissions`

### ReDoc:
Open: `http://localhost:8000/api/redoc`

---

## 🎯 Quick Reference

| Endpoint | Method | Auth Required | Purpose |
|----------|--------|---------------|---------|
| `/api/v1/auth/login` | POST | ❌ No | Login and get token |
| `/api/v1/auth/me` | GET | ✅ Yes | Get current user |
| `/api/v1/auth/permissions` | GET | ✅ Yes | Get my permissions |

---

## 🔑 JWT Token Structure

The JWT token contains:
- **User Info:** id, email, name, type
- **Context:** tenant_group_id, tenant_id, domain_id, team_id
- **Roles:** Array of role_ids
- **Permissions:** Array of permission_ids
- **Expiry:** Default 1 hour (3600 seconds)

---

## 🛡️ Error Responses

### 401 Unauthorized
```json
{
  "error": "AUTHENTICATION_FAILED",
  "message": "Invalid email or password",
  "timestamp": "2024-10-17T00:00:00Z"
}
```

### 403 Forbidden
```json
{
  "error": "INSUFFICIENT_PERMISSIONS",
  "message": "User does not have required permission",
  "timestamp": "2024-10-17T00:00:00Z"
}
```

---

**Last Updated:** October 17, 2024  
**Status:** ✅ Production Ready

