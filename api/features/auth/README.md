# Authentication Module

**Version:** 2.0  
**Last Updated:** October 26, 2024  
**Status:** ✅ Production Ready

---

## Quick Links

- **📖 [Complete Implementation Guide](docs/LOGIN_IMPLEMENTATION_GUIDE.md)** - Comprehensive documentation
- **🔌 [API Endpoints Reference](docs/API_ENDPOINTS.md)** - Quick API reference
- **🏗️ [Module Architecture](docs/AUTH_MODULE_README.md)** - Technical architecture details
- **🔐 [Permission Hierarchy](docs/PERMISSION_HIERARCHY.md)** - RBAC permission system

---

## Overview

Enterprise-grade authentication and authorization system for the PHTN AI Platform featuring:

- ✅ **Secure Login** - Email/password authentication with bcrypt
- ✅ **External Authentication** - Okta, Azure AD, Google with auto-provisioning
- ✅ **JWT Tokens** - Stateless authentication with 24-hour expiration
- ✅ **Multi-Tenant** - Hierarchical context (Tenant Group → Tenant → Domain → Team)
- ✅ **RBAC** - Role-Based Access Control with optimized permissions
- ✅ **Security** - Rate limiting, account lockout, audit logging
- ✅ **Session Management** - Track and manage user sessions

---

## Quick Start

### Standard Login (Email/Password)

```bash
curl -X POST "http://localhost:8000/api/v1/auth/user-login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "superadmin@phtn.ai",
    "password": "SuperAdmin@2024"
  }'
```

### External Login (Okta/Azure AD/Google)

```bash
curl -X POST "http://localhost:8000/api/v1/auth/external-login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@company.com",
    "provider": "OKTA",
    "external_id": "00u123456",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

**Note:** New external users are automatically:
- Created in **GUEST** context
- Assigned **GUEST** role
- Given **view-only** Agent Studio access

### Use Token

```bash
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

---

## Module Structure

```
api/features/auth/
├── routes.py               # API endpoints
├── response_models.py      # Response schemas
├── schemas.py              # Request schemas
├── security.py             # Security functions
├── rate_limiter.py         # Rate limiting
├── jwt_utils.py            # JWT utilities
├── dependencies.py         # Auth guards
├── database.py             # DB connections
└── docs/                   # Documentation
    ├── LOGIN_IMPLEMENTATION_GUIDE.md    # Complete guide
    ├── API_ENDPOINTS.md                 # API reference
    ├── AUTH_MODULE_README.md            # Architecture
    └── PERMISSION_HIERARCHY.md          # RBAC details
```

---

## Key Features

### 1. Secure Authentication
- Bcrypt password hashing (cost factor 12)
- Generic error messages (prevent user enumeration)
- Password verification using industry standards

### 2. Rate Limiting
- **Email-based:** 5 attempts per 15 minutes
- **IP-based:** 10 attempts per 15 minutes
- Automatic cleanup of expired entries

### 3. Account Lockout
- Lock after 5 failed attempts
- 15-minute lock duration
- Automatic unlock after expiration

### 4. Audit Logging
- Track all login attempts (success/failure)
- Client IP and User-Agent logging
- Session tracking for forensics

### 5. Session Management
- Unique session ID per login
- Session storage for logout support
- Track active sessions per user

### 6. Multi-Tenant Context
- Tenant Group (Level 1)
- Tenant (Level 2)
- Domain (Level 3)
- Team (Level 4)

### 7. RBAC with Permission Optimization
- Direct role assignments
- Group-inherited roles
- Permission hierarchy: MANAGE > EDIT > VIEW

---

## API Endpoints

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/api/v1/auth/user-login` | POST | No | Standard login with email/password |
| `/api/v1/auth/external-login` | POST | No | External auth (Okta/Azure/Google) |
| `/api/v1/auth/me` | GET | Yes | Get current user info |
| `/api/v1/auth/permissions` | GET | Yes | Get user permissions |
| `/api/v1/auth/validate` | POST | Yes | Validate JWT token |

---

## Response Structure

```json
{
  "session_id": "uuid",
  "message": "Login successful",
  "access_token": "jwt_token",
  "token_type": "bearer",
  "expires_in": 86400,
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "name": "User Name",
    "user_type": "STANDARD_USER",
    "tenant_group_id": "uuid",
    "tenant_id": "uuid",
    "domain_id": "uuid",
    "team_id": "uuid",
    "tenant_group": "Group Name",
    "tenant": "Tenant Name",
    "domain": "Domain Name",
    "team": "Team Name",
    "roles": ["ROLE-ID"],
    "permissions": ["CAN_VIEW_RESOURCE"],
    "total_roles": 1,
    "total_permissions": 10
  }
}
```

---

## Security Features

| Feature | Status | Description |
|---------|--------|-------------|
| Password Hashing | ✅ | Bcrypt with cost factor 12 |
| Rate Limiting | ✅ | Email (5/15min) + IP (10/15min) |
| Account Lockout | ✅ | 5 failed attempts = 15min lock |
| Audit Logging | ✅ | All attempts tracked |
| Session Management | ✅ | Session tracking and invalidation |
| Generic Errors | ✅ | Prevents user enumeration |
| JWT Signing | ✅ | HS256 algorithm |

---

## Database Tables

### Core Tables
- `phtnai_users` - User accounts and profiles
- `phtnai_roles` - Role definitions
- `phtnai_permissions` - Permission definitions
- `phtnai_users_roles` - User role assignments
- `phtnai_roles_permissions` - Role permission mappings

### Security Tables
- `phtnai_login_attempts` - Audit log
- `phtnai_user_sessions` - Session tracking

### Hierarchy Tables
- `phtnai_tenant_group` - Tenant groups
- `phtnai_tenant` - Tenants
- `phtnai_domain` - Domains
- `phtnai_team` - Teams

---

## Development Users

| Email | Password | Role |
|-------|----------|------|
| `superadmin@phtn.ai` | `SuperAdmin@2024` | Platform Admin |
| `tg.admin@phtn.ai` | `TgAdmin@123` | Tenant Group Admin |
| `tenant.admin@phtn.ai` | `TenantAdmin@123` | Tenant Admin |
| `eng.admin@phtn.ai` | `EngAdmin@123` | Domain Admin |
| `john.developer@phtn.ai` | `BackendDev@123` | Backend Developer |

---

## Testing

### Manual Test
```bash
# Test login
./test_login.sh

# Or using curl
curl -X POST "http://localhost:8000/api/v1/auth/user-login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "superadmin@phtn.ai",
    "password": "SuperAdmin@2024"
  }' | jq
```

### Automated Tests
```bash
# Run integration tests
pytest tests/auth/

# Run with coverage
pytest tests/auth/ --cov=api/features/auth
```

---

## Configuration

### Environment Variables

```bash
# JWT Configuration
JWT_SECRET_KEY=your_secret_key_here
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_HOURS=24

# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=phtnai_platform_db
DB_USER=postgres
DB_PASSWORD=root
```

---

## Using in Your Code

### Require Authentication

```python
from fastapi import Depends
from api.features.auth import get_current_user, UserInfo

@router.get("/protected")
async def protected_route(current_user: UserInfo = Depends(get_current_user)):
    return {"message": f"Hello {current_user.name}"}
```

### Require Permission

```python
from api.features.auth import require_permission

@router.post("/users")
async def create_user(
    current_user = Depends(require_permission("CAN_CREATE_USER"))
):
    return {"message": "User created"}
```

---

## 📖 Documentation

**Complete Guide:** [AUTHENTICATION_COMPLETE_GUIDE.md](docs/AUTHENTICATION_COMPLETE_GUIDE.md) ⭐ **START HERE**

This comprehensive guide includes everything you need:
- ✅ Internal authentication (email/password)
- ✅ External authentication (Okta/Azure AD/Google/SAML)
- ✅ API reference with examples
- ✅ Database schema and setup
- ✅ Security best practices
- ✅ RBAC and permissions
- ✅ Testing and troubleshooting
- ✅ Deployment checklist

**Quick Links:**
- 📖 [Part 1: Overview & Getting Started](docs/AUTHENTICATION_COMPLETE_GUIDE.md#part-1-overview--getting-started)
- 🔐 [Part 2: Internal Authentication](docs/AUTHENTICATION_COMPLETE_GUIDE.md#part-2-internal-authentication)
- 🌐 [Part 3: External Authentication (SSO)](docs/AUTHENTICATION_COMPLETE_GUIDE.md#part-3-external-authentication)
- 🔒 [Part 4: Authorization & Permissions](docs/AUTHENTICATION_COMPLETE_GUIDE.md#part-4-authorization--permissions)
- 📡 [Part 5: API Reference](docs/AUTHENTICATION_COMPLETE_GUIDE.md#part-5-api-reference)
- 🗄️ [Part 6: Database & Configuration](docs/AUTHENTICATION_COMPLETE_GUIDE.md#part-6-database--configuration)
- 🛡️ [Part 7: Security & Best Practices](docs/AUTHENTICATION_COMPLETE_GUIDE.md#part-7-security--best-practices)
- 🧪 [Part 8: Testing & Deployment](docs/AUTHENTICATION_COMPLETE_GUIDE.md#part-8-testing--deployment)

**Additional Resources:**
- [API Endpoints Quick Reference](docs/API_ENDPOINTS.md)
- [Permission Hierarchy Details](docs/PERMISSION_HIERARCHY.md)
- [Diagrams & Visual Guides](docs/DIAGRAMS_GUIDE.md)

---

## External Authentication

The platform supports external identity providers for seamless SSO integration:

### Supported Providers
- ✅ **Okta** - Enterprise identity management
- ✅ **Azure AD** - Microsoft identity platform
- ✅ **Google** - Google Workspace integration
- ✅ **SAML** - Generic SAML 2.0 providers
- ✅ **Microsoft** - Microsoft authentication

### Auto-Provisioning Flow

1. **User attempts external login** with email and provider credentials
2. **System checks** if user exists in database
3. **If user exists:**
   - Returns existing user with their assigned roles and permissions
   - Updates last login timestamp
4. **If user doesn't exist:**
   - Creates user in **GUEST** context
   - Assigns **GUEST** role automatically
   - Grants **CAN_VIEW_AGENT_STUDIO_ACCESS** permission (view-only)
   - Generates JWT token with guest permissions

### Guest Context Hierarchy

```
Guest Users Group (Tenant Group)
└── Guest Users Tenant (Tenant)
    └── Guest Users Domain (Domain)
```

### Example Request

```json
POST /api/v1/auth/external-login

{
  "email": "john.doe@company.com",
  "provider": "OKTA",
  "external_id": "00u1234567890abcdef",
  "first_name": "John",
  "last_name": "Doe",
  "metadata": {
    "department": "Engineering",
    "location": "US"
  }
}
```

### Example Response

**Both endpoints return the SAME response structure:**

```json
{
  "session_id": "uuid",
  "message": "Login successful",
  "access_token": "jwt_token",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "user_id": "GUEST-ABC123",
    "email": "john.doe@company.com",
    "username": "john_doe_xyz",
    "first_name": "John",
    "last_name": "Doe",
    "user_type": "EXTERNAL",
    "tenant_group": "Guest Users Group",
    "tenant": "Guest Users Tenant",
    "domain": "Guest Users Domain",
    "roles": ["GUEST"],
    "permissions": ["CAN_VIEW_AGENT_STUDIO_ACCESS"],
    "total_roles": 1,
    "total_permissions": 1
  }
}
```

### Security Features

- **Automatic User Creation**: No manual user setup required
- **Isolated Guest Context**: Guest users separated from production data
- **Limited Permissions**: View-only access by default
- **Provider Validation**: Only approved providers accepted
- **Email Verification**: Email uniqueness enforced
- **Audit Logging**: All external auth attempts logged

### Database Setup

External authentication requires guest context and role setup:

```bash
# Run guest context and role setup
psql -U postgres -d phtnai_platform_db -f sql/new/pre_populate/001_1_pp_phtnai_guest_context.sql
psql -U postgres -d phtnai_platform_db -f sql/new/pre_populate/007_1_pp_phtnai_guest_role.sql
psql -U postgres -d phtnai_platform_db -f sql/new/pre_populate/008_1_pp_phtnai_guest_permission.sql
```

See [AUTHENTICATION_COMPLETE_GUIDE.md](docs/AUTHENTICATION_COMPLETE_GUIDE.md#part-3-external-authentication) for detailed setup instructions.

---

## Support

For questions or issues:
1. Check the [AUTHENTICATION_COMPLETE_GUIDE.md](docs/AUTHENTICATION_COMPLETE_GUIDE.md)
2. Review Swagger UI: `http://localhost:8000/api/docs`
3. Check audit logs in `phtnai_login_attempts` table
4. Contact development team

---

## License

Copyright © 2024 PHTN AI Platform. All rights reserved.

