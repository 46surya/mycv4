# PHTN AI Platform - Complete Authentication Guide

**Version:** 2.0  
**Last Updated:** October 26, 2024  
**Status:** ✅ Production Ready

---

## 📋 Table of Contents

### Part 1: Overview & Getting Started
1. [Introduction](#1-introduction)
2. [Quick Start Guide](#2-quick-start-guide)
3. [Authentication Types](#3-authentication-types)

### Part 2: Internal Authentication (Email/Password)
4. [Standard Login Implementation](#4-standard-login-implementation)
5. [Password Security](#5-password-security)
6. [Rate Limiting & Account Lockout](#6-rate-limiting--account-lockout)

### Part 3: External Authentication (SSO)
7. [External Auth Overview](#7-external-auth-overview)
8. [Supported Providers](#8-supported-providers)
9. [Auto-Provisioning Flow](#9-auto-provisioning-flow)
10. [Guest Context & Roles](#10-guest-context--roles)

### Part 4: Authorization & Permissions
11. [Role-Based Access Control (RBAC)](#11-role-based-access-control-rbac)
12. [Permission Hierarchy](#12-permission-hierarchy)
13. [Multi-Tenant Context](#13-multi-tenant-context)

### Part 5: API Reference
14. [API Endpoints](#14-api-endpoints)
15. [Request/Response Examples](#15-requestresponse-examples)

### Part 6: Database & Configuration
16. [Database Schema](#16-database-schema)
17. [Environment Configuration](#17-environment-configuration)
18. [Database Setup Scripts](#18-database-setup-scripts)

### Part 7: Security & Best Practices
19. [Security Features](#19-security-features)
20. [Audit Logging](#20-audit-logging)
21. [Session Management](#21-session-management)

### Part 8: Testing & Deployment
22. [Testing Guide](#22-testing-guide)
23. [Troubleshooting](#23-troubleshooting)
24. [Deployment Checklist](#24-deployment-checklist)

---

## Part 1: Overview & Getting Started

### 1. Introduction

The PHTN AI Platform authentication system provides enterprise-grade security with support for both internal (email/password) and external (SSO) authentication methods.

#### Key Features

| Feature | Status | Description |
|---------|--------|-------------|
| **Email/Password Login** | ✅ Production | Standard credential-based authentication |
| **External SSO** | ✅ Production | Okta, Azure AD, Google, SAML 2.0 |
| **JWT Tokens** | ✅ Production | 24-hour expiration with embedded context |
| **Multi-Tenant** | ✅ Production | Hierarchical context (Group → Tenant → Domain → Team) |
| **RBAC** | ✅ Production | Role-Based Access Control with permission optimization |
| **Rate Limiting** | ✅ Production | Email (5/15min) + IP (10/15min) based |
| **Account Lockout** | ✅ Production | 5 failed attempts = 15min lockout |
| **Audit Logging** | ✅ Production | All authentication attempts tracked |
| **Session Management** | ✅ Production | Track and invalidate sessions |
| **Auto-Provisioning** | ✅ Production | Automatic user creation for external auth |

---

### 2. Quick Start Guide

#### Prerequisites
- Python 3.9+
- PostgreSQL 14+
- Redis (for rate limiting)
- Environment variables configured

#### Installation & Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up database
PGPASSWORD=root psql -U postgres -d phtnai_platform_db -f sql/new/environments/dev_seed.sql

# 3. Configure environment (.env file)
JWT_SECRET_KEY=your_secret_key_here
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_HOURS=24
DATABASE_URL=postgresql://postgres:root@localhost:5432/phtnai_platform_db
REDIS_HOST=localhost
REDIS_PORT=6379

# 4. Start the server
python main.py
```

#### Test Credentials (Development)

| Role | Email | Password |
|------|-------|----------|
| Super Admin | superadmin@phtn.ai | SuperAdmin@2024 |
| Tenant Group Admin | tg.admin@phtn.ai | TgAdmin@123 |
| Tenant Admin | tenant.admin@phtn.ai | TenantAdmin@123 |
| Domain Admin | eng.admin@phtn.ai | EngAdmin@123 |
| Backend Developer | john.developer@phtn.ai | BackendDev@123 |

---

### 3. Authentication Types

#### 3.1 Internal Authentication (Email/Password)

**Endpoint:** `POST /api/v1/auth/user-login`

**Use Case:** Standard login for registered users with email and password

**Features:**
- Bcrypt password hashing (cost factor 12)
- Rate limiting and account lockout
- Session tracking
- Audit logging

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/user-login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "superadmin@phtn.ai",
    "password": "SuperAdmin@2024"
  }'
```

#### 3.2 External Authentication (SSO)

**Endpoint:** `POST /api/v1/auth/external-login`

**Use Case:** Single Sign-On for enterprise identity providers

**Supported Providers:**
- ✅ Okta
- ✅ Azure AD
- ✅ Google Workspace
- ✅ SAML 2.0
- ✅ Microsoft Identity Platform

**Features:**
- Automatic user creation
- Guest role assignment
- View-only permissions by default
- Isolated guest context

**Example:**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/external-login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@company.com",
    "provider": "OKTA",
    "external_id": "00u1234567890abcdef",
    "first_name": "John",
    "last_name": "Doe"
  }'
```

---

## Part 2: Internal Authentication

### 4. Standard Login Implementation

#### 4.1 Authentication Flow

```
User Request (Email + Password)
    ↓
Rate Limit Check (Redis)
    ↓
Account Lockout Check (Database)
    ↓
User Lookup (phtnai_users table)
    ↓
Password Verification (Bcrypt)
    ↓
Retrieve Roles & Permissions
    ↓
Optimize Permissions (Hierarchy)
    ↓
Generate JWT Token
    ↓
Store Session (Database)
    ↓
Log Success (Audit)
    ↓
Return Token + User Data
```

#### 4.2 Database Queries

The login process executes **7 queries** for successful login:

1. **User Lookup** - Get user with hierarchy (1 query with 4 JOINs)
2. **Roles Retrieval** - Get direct + inherited roles (1 UNION query)
3. **Permissions Retrieval** - Get all permissions (1 UNION query)
4. **Account Lockout Check** - Check failed attempts (1 query)
5. **Session Storage** - Store new session (1 INSERT)
6. **Audit Logging** - Log successful login (1 INSERT)
7. **Reset Failed Attempts** - Clear lockout counter (1 UPDATE)

#### 4.3 Response Structure

```json
{
  "session_id": "uuid",
  "message": "Login successful",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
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
    "permissions": ["CAN_VIEW_RESOURCE", "CAN_EDIT_RESOURCE"],
    "total_roles": 1,
    "total_permissions": 10
  }
}
```

---

### 5. Password Security

#### 5.1 Bcrypt Hashing

```python
# Password Storage (During User Creation)
import bcrypt

password = "SuperAdmin@2024"
password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=12))
# Stored in database: password_hash column
```

```python
# Password Verification (During Login)
def verify_password(plain_password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        password_hash.encode('utf-8')
    )
```

#### 5.2 Password Requirements

- Minimum 8 characters
- At least 1 uppercase letter
- At least 1 lowercase letter
- At least 1 digit
- At least 1 special character

#### 5.3 Security Best Practices

- ✅ Never log passwords
- ✅ Use constant-time comparison
- ✅ Store only bcrypt hashes (never plaintext)
- ✅ Use cost factor 12 or higher
- ✅ Generic error messages (prevent user enumeration)

---

### 6. Rate Limiting & Account Lockout

#### 6.1 Rate Limiting Rules

| Type | Limit | Window | Storage |
|------|-------|--------|---------|
| Email-based | 5 attempts | 15 minutes | Redis |
| IP-based | 10 attempts | 15 minutes | Redis |

**Implementation:**
```python
# Redis Keys
email_key = f"rate_limit:email:{email}"
ip_key = f"rate_limit:ip:{client_ip}"

# Check and increment
attempts = redis.incr(key)
if attempts == 1:
    redis.expire(key, 900)  # 15 minutes

if attempts > limit:
    raise HTTPException(429, "Too many attempts")
```

#### 6.2 Account Lockout

**Trigger:** 5 failed login attempts  
**Duration:** 15 minutes  
**Storage:** Database (phtnai_login_attempts table)

**Logic:**
```sql
-- Check if account is locked
SELECT COUNT(*) FROM phtnai_login_attempts
WHERE email = $1 
  AND success = FALSE
  AND attempted_at > NOW() - INTERVAL '30 minutes'
HAVING COUNT(*) >= 5
```

**Automatic Unlock:** After 15 minutes or manual reset

---

## Part 3: External Authentication

### 7. External Auth Overview

External authentication enables seamless integration with enterprise identity providers, allowing users to log in using their corporate credentials without pre-registration.

#### 7.1 Key Benefits

- **No Pre-Registration:** Users created automatically on first login
- **Centralized Identity:** Leverage existing enterprise identity management
- **Secure Isolation:** Guest users in separate context with limited permissions
- **Audit Trail:** All external auth attempts logged
- **Provider Agnostic:** Support for multiple SSO providers

---

### 8. Supported Providers

#### 8.1 Provider Configuration

| Provider | Status | Authentication Method |
|----------|--------|----------------------|
| **Okta** | ✅ Production | SAML 2.0 / OAuth 2.0 |
| **Azure AD** | ✅ Production | OAuth 2.0 / OpenID Connect |
| **Google** | ✅ Production | OAuth 2.0 |
| **Microsoft** | ✅ Production | OAuth 2.0 / OpenID Connect |
| **SAML 2.0** | ✅ Production | Generic SAML providers |

#### 8.2 Provider Validation

```python
VALID_PROVIDERS = ['OKTA', 'AZURE_AD', 'GOOGLE', 'INTRA', 'MICROSOFT', 'SAML']

if auth_request.provider.upper() not in VALID_PROVIDERS:
    raise HTTPException(400, f"Invalid provider. Supported: {', '.join(VALID_PROVIDERS)}")
```

---

### 9. Auto-Provisioning Flow

#### 9.1 New User Creation Workflow

```
External Auth Request
    ↓
Validate Provider
    ↓
Check if User Exists (by email)
    │
    ├─ YES → Use Existing User
    │         ├─ Update last_login
    │         ├─ Get existing roles/permissions
    │         └─ Generate JWT
    │
    └─ NO → Create New User
              ├─ Create in GUEST context
              ├─ Generate unique username
              ├─ Assign GUEST role
              ├─ Grant view-only permission
              ├─ Store external_id
              └─ Generate JWT
    ↓
Return Token + User Data
```

#### 9.2 User Creation Details

**Generated Fields:**
```python
# Username Generation
username = f"{first_name.lower()}_{last_name.lower()}_{random_suffix}"
# Example: john_doe_a1b2c3

# User Unique ID
user_unique_id = f"GUEST-{uuid.uuid4().hex[:8].upper()}"
# Example: GUEST-A1B2C3D4

# Status
status = "ACTIVE"
user_type = "EXTERNAL"
```

---

### 10. Guest Context & Roles

#### 10.1 Guest Hierarchy

```
Guest Users Group (Tenant Group)
├─ ID: GUEST-GROUP
├─ Name: Guest Users Group
└── Guest Users Tenant (Tenant)
    ├─ ID: GUEST-TENANT
    ├─ Name: Guest Users Tenant
    └── Guest Users Domain (Domain)
        ├─ ID: GUEST-DOMAIN
        └─ Name: Guest Users Domain
```

#### 10.2 Guest Role

**Role ID:** `GUEST`  
**Scope:** `GLOBAL`  
**Description:** View-only access for external users

**Assigned Permissions:**
- `CAN_VIEW_AGENT_STUDIO_ACCESS` - View Agent Studio interface only

#### 10.3 Permission Restrictions

Guest users **CANNOT**:
- ❌ Create resources
- ❌ Edit resources
- ❌ Delete resources
- ❌ Manage settings
- ❌ Access production data

Guest users **CAN**:
- ✅ View Agent Studio interface
- ✅ Browse available agents
- ✅ View documentation

---

## Part 4: Authorization & Permissions

### 11. Role-Based Access Control (RBAC)

#### 11.1 Role Assignment Paths

**Path 1: Direct Assignment**
```
User → phtnai_users_roles → Role → Permissions
```

**Path 2: Group Inheritance**
```
User → Group Membership → Group Role → Permissions
(Requires: inherits_group_roles = TRUE)
```

#### 11.2 Role Examples

| Role ID | Name | Permissions Count | Typical Use |
|---------|------|-------------------|-------------|
| PHTN-PLATFORM-ADMIN | Platform Admin | 61 | Full system access |
| TENANT-GROUP-ADMIN | Tenant Group Admin | 45 | Manage tenant group |
| TENANT-ADMIN | Tenant Admin | 35 | Manage single tenant |
| DOMAIN-ADMIN | Domain Admin | 25 | Manage domain |
| BACKEND-DEVELOPER | Backend Developer | 15 | Development tasks |
| GUEST | Guest User | 1 | View-only access |

---

### 12. Permission Hierarchy

#### 12.1 Hierarchy Rules

**Rule:** `MANAGE > EDIT > VIEW`

If a user has `CAN_MANAGE_USER`, they implicitly have:
- `CAN_EDIT_USER`
- `CAN_VIEW_USER`

**Optimization Example:**
```
BEFORE Optimization (Redundant):
- CAN_VIEW_USER
- CAN_EDIT_USER
- CAN_MANAGE_USER

AFTER Optimization:
- CAN_MANAGE_USER (implies the others)
```

#### 12.2 Permission Format

**Structure:** `CAN_{ACTION}_{RESOURCE}`

**Actions:**
- `VIEW` - Read-only access
- `EDIT` - Modify existing
- `CREATE` - Create new
- `DELETE` - Remove existing
- `MANAGE` - Full control (includes all above)

**Examples:**
- `CAN_VIEW_USER`
- `CAN_EDIT_PROJECT`
- `CAN_CREATE_TENANT`
- `CAN_DELETE_DOMAIN`
- `CAN_MANAGE_TENANT_GROUP`

---

### 13. Multi-Tenant Context

#### 13.1 Hierarchy Levels

```
Level 1: Tenant Group
    ↓
Level 2: Tenant
    ↓
Level 3: Domain
    ↓
Level 4: Team
```

#### 13.2 Context in JWT

Every JWT token includes hierarchical context:

```json
{
  "user_id": "uuid",
  "tenant_group_id": "uuid",
  "tenant_id": "uuid",
  "domain_id": "uuid",
  "team_id": "uuid",
  "tenant_group_name": "PHTN GROUP",
  "tenant_name": "PHTN",
  "domain_name": "Product",
  "team_name": "IT"
}
```

#### 13.3 Data Filtering

Use context for automatic data scoping:

```python
@router.get("/projects")
async def get_projects(current_user: UserInfo = Depends(get_current_user)):
    # Automatically filter by user's tenant
    tenant_id = current_user.tenant_id
    projects = await get_projects_by_tenant(tenant_id)
    return projects
```

---

## Part 5: API Reference

### 14. API Endpoints

#### 14.1 Authentication Endpoints

| Endpoint | Method | Auth Required | Description |
|----------|--------|---------------|-------------|
| `/api/v1/auth/user-login` | POST | ❌ No | Standard email/password login |
| `/api/v1/auth/external-login` | POST | ❌ No | External SSO login |
| `/api/v1/auth/me` | GET | ✅ Yes | Get current user info |
| `/api/v1/auth/permissions` | GET | ✅ Yes | Get user permissions |
| `/api/v1/auth/validate` | POST | ✅ Yes | Validate JWT token |
| `/api/v1/auth/logout` | POST | ✅ Yes | Invalidate session |

#### 14.2 Authentication Header

All protected endpoints require JWT token:

```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

### 15. Request/Response Examples

#### 15.1 Standard Login

**Request:**
```bash
POST /api/v1/auth/user-login HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "email": "superadmin@phtn.ai",
  "password": "SuperAdmin@2024"
}
```

**Success Response (200 OK):**
```json
{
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
    "roles": ["PHTN-PLATFORM-ADMIN"],
    "permissions": ["CAN_MANAGE_TENANT_GROUP", "..."],
    "total_roles": 1,
    "total_permissions": 61
  }
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Invalid email or password"
}
```

**Error Response (429 Too Many Requests):**
```json
{
  "detail": "Account temporarily locked due to multiple failed attempts. Please try again later."
}
```

#### 15.2 External Login

**Request:**
```bash
POST /api/v1/auth/external-login HTTP/1.1
Host: localhost:8000
Content-Type: application/json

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

**Success Response (200 OK) - New User:**

**Note:** External login returns the **SAME response structure** as standard login.

```json
{
  "session_id": "a1b2c3d4-e5f6-7g8h-9i0j-k1l2m3n4o5p6",
  "message": "Login successful",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400,
  "user": {
    "id": "GUEST-UUID",
    "email": "john.doe@company.com",
    "name": "John Doe",
    "user_type": "EXTERNAL",
    "tenant_group_id": "guest-group-uuid",
    "tenant_id": "guest-tenant-uuid",
    "domain_id": "guest-domain-uuid",
    "team_id": "",
    "tenant_group": "Guest Users Group",
    "tenant": "Guest Users Tenant",
    "domain": "Guest Users Domain",
    "team": "",
    "roles": ["GUEST"],
    "permissions": ["CAN_VIEW_AGENT_STUDIO_ACCESS"],
    "total_roles": 1,
    "total_permissions": 1
  }
}
```

**Success Response (200 OK) - Existing User:**

If the user already exists, returns their existing roles and permissions (not limited to GUEST):

```json
{
  "session_id": "uuid",
  "message": "Login successful",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400,
  "user": {
    "id": "existing-user-uuid",
    "email": "john.doe@company.com",
    "name": "John Doe",
    "user_type": "STANDARD_USER",
    "tenant_group_id": "...",
    "tenant_id": "...",
    "domain_id": "...",
    "team_id": "...",
    "tenant_group": "...",
    "tenant": "...",
    "domain": "...",
    "team": "...",
    "roles": ["BACKEND-DEVELOPER"],
    "permissions": ["CAN_VIEW_USER", "CAN_EDIT_PROJECT", "..."],
    "total_roles": 1,
    "total_permissions": 15
  }
}
```

#### 15.3 Get Current User

**Request:**
```bash
GET /api/v1/auth/me HTTP/1.1
Host: localhost:8000
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response (200 OK):**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "name": "User Name",
  "user_type": "STANDARD_USER",
  "roles": ["BACKEND-DEVELOPER"],
  "permissions": ["CAN_VIEW_USER", "CAN_EDIT_PROJECT"]
}
```

---

## Part 6: Database & Configuration

### 16. Database Schema

#### 16.1 Core Tables

**phtnai_users**
```sql
CREATE TABLE phtnai_users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_unique_id VARCHAR(50) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash TEXT,  -- NULL for external users
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    user_type VARCHAR(50),
    status VARCHAR(20) DEFAULT 'ACTIVE',
    tenant_group_id UUID,
    tenant_id UUID,
    domain_id UUID,
    primary_team_id UUID,
    external_id VARCHAR(255),  -- For SSO users
    external_provider VARCHAR(50),  -- OKTA, AZURE_AD, etc.
    last_login TIMESTAMP,
    is_deleted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

**phtnai_roles**
```sql
CREATE TABLE phtnai_roles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    role_id VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    scope VARCHAR(50),  -- GLOBAL, TENANT, DOMAIN
    status VARCHAR(20) DEFAULT 'ACTIVE',
    created_at TIMESTAMP DEFAULT NOW()
);
```

**phtnai_permissions**
```sql
CREATE TABLE phtnai_permissions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    permission_id VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    resource_type VARCHAR(100),  -- USER, PROJECT, TENANT, etc.
    action VARCHAR(50),  -- VIEW, EDIT, CREATE, DELETE, MANAGE
    status VARCHAR(20) DEFAULT 'ACTIVE',
    created_at TIMESTAMP DEFAULT NOW()
);
```

**phtnai_login_attempts**
```sql
CREATE TABLE phtnai_login_attempts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) NOT NULL,
    user_id UUID,
    success BOOLEAN NOT NULL,
    failure_reason VARCHAR(255),
    client_ip VARCHAR(50),
    user_agent TEXT,
    session_id UUID,
    attempted_at TIMESTAMP DEFAULT NOW()
);
```

**phtnai_user_sessions**
```sql
CREATE TABLE phtnai_user_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID UNIQUE NOT NULL,
    user_id UUID NOT NULL,
    access_token TEXT NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    client_ip VARCHAR(50),
    user_agent TEXT,
    is_valid BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);
```

#### 16.2 Context Hierarchy Tables

- `phtnai_tenant_group` - Top level organizational unit
- `phtnai_tenant` - Tenant within a group
- `phtnai_domain` - Domain within a tenant
- `phtnai_team` - Team within a domain

#### 16.3 Relationship Tables

- `phtnai_users_roles` - User → Role mappings
- `phtnai_roles_permissions` - Role → Permission mappings
- `phtnai_groups_users` - Group → User memberships
- `phtnai_groups_roles` - Group → Role assignments

---

### 17. Environment Configuration

#### 17.1 Required Environment Variables

Create `.env` file in project root:

```bash
# JWT Configuration
JWT_SECRET_KEY=your_super_secret_key_change_in_production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_HOURS=24

# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=phtnai_platform_db
DB_USER=postgres
DB_PASSWORD=root
DATABASE_URL=postgresql://postgres:root@localhost:5432/phtnai_platform_db

# Redis Configuration (Rate Limiting)
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# Application Settings
APP_ENV=development
LOG_LEVEL=INFO
API_PREFIX=/api/v1

# Security
ENABLE_CORS=true
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
```

#### 17.2 Production Settings

**Critical Changes for Production:**

```bash
# Strong secret key (minimum 32 characters)
JWT_SECRET_KEY=<generate_with: openssl rand -hex 32>

# Shorter token expiration
JWT_ACCESS_TOKEN_EXPIRE_HOURS=8

# Production database
DATABASE_URL=postgresql://user:password@prod-db.example.com:5432/phtnai_prod

# Disable debug
APP_ENV=production
LOG_LEVEL=WARNING

# Strict CORS
ALLOWED_ORIGINS=https://app.example.com
```

---

### 18. Database Setup Scripts

#### 18.1 Complete Setup (Development)

```bash
# Run complete seed script (includes everything)
PGPASSWORD=root psql -U postgres -d phtnai_platform_db \
  -f sql/new/environments/dev_seed.sql
```

This script includes:
- ✅ All table creation (DDL)
- ✅ Core system data
- ✅ Guest context and role setup
- ✅ Hierarchical users with roles
- ✅ Password hashes
- ✅ Performance indexes

#### 18.2 Individual Scripts

```bash
# Guest context only
psql -U postgres -d phtnai_platform_db \
  -f sql/new/pre_populate/001_1_pp_phtnai_guest_context.sql

# Guest role only
psql -U postgres -d phtnai_platform_db \
  -f sql/new/pre_populate/007_1_pp_phtnai_guest_role.sql

# Guest permissions only
psql -U postgres -d phtnai_platform_db \
  -f sql/new/pre_populate/008_1_pp_phtnai_guest_permission.sql
```

#### 18.3 Verification

```sql
-- Verify guest context
SELECT * FROM phtnai_tenant_group WHERE tenant_group_id = 'GUEST-GROUP';
SELECT * FROM phtnai_tenant WHERE tenant_id = 'GUEST-TENANT';
SELECT * FROM phtnai_domain WHERE domain_id = 'GUEST-DOMAIN';

-- Verify guest role
SELECT * FROM phtnai_roles WHERE role_id = 'GUEST';

-- Verify guest permission
SELECT p.* 
FROM phtnai_permissions p
JOIN phtnai_roles_permissions rp ON p.id = rp.permission_id
JOIN phtnai_roles r ON rp.role_id = r.id
WHERE r.role_id = 'GUEST';
```

---

## Part 7: Security & Best Practices

### 19. Security Features

#### 19.1 Security Checklist

| Feature | Implementation | Status |
|---------|----------------|--------|
| **Password Hashing** | Bcrypt (cost 12) | ✅ |
| **Constant-Time Comparison** | bcrypt.checkpw() | ✅ |
| **Rate Limiting** | Redis-based | ✅ |
| **Account Lockout** | DB-tracked | ✅ |
| **Generic Error Messages** | No user enumeration | ✅ |
| **JWT Signing** | HS256 algorithm | ✅ |
| **Token Expiration** | 24 hours | ✅ |
| **Session Tracking** | DB-stored | ✅ |
| **Audit Logging** | All attempts logged | ✅ |
| **HTTPS Enforcement** | Middleware required | ⚠️ |
| **CORS Configuration** | Configurable origins | ✅ |
| **SQL Injection Prevention** | Parameterized queries | ✅ |
| **XSS Prevention** | Input sanitization | ✅ |

#### 19.2 Password Security

**Storage:**
- ✅ Never store plaintext passwords
- ✅ Use bcrypt with cost factor ≥ 12
- ✅ Store only the hash

**Verification:**
- ✅ Use constant-time comparison
- ✅ Never expose password in logs
- ✅ Use generic error messages

**Requirements:**
- Minimum 8 characters
- Mixed case (upper + lower)
- Numbers required
- Special characters required

#### 19.3 JWT Security

**Token Structure:**
```
Header:
{
  "alg": "HS256",
  "typ": "JWT"
}

Payload:
{
  "user_id": "uuid",
  "email": "user@example.com",
  "roles": ["ROLE-ID"],
  "permissions": ["PERMISSION-ID"],
  "iat": 1234567890,
  "exp": 1234654290
}

Signature:
HMACSHA256(
  base64UrlEncode(header) + "." +
  base64UrlEncode(payload),
  JWT_SECRET_KEY
)
```

**Best Practices:**
- ✅ Use strong secret key (32+ characters)
- ✅ Set appropriate expiration
- ✅ Validate signature on every request
- ✅ Check expiration time
- ✅ Transmit only over HTTPS
- ❌ Never share secret key
- ❌ Never expose tokens in logs

---

### 20. Audit Logging

#### 20.1 Login Attempts Table

Every authentication attempt is logged:

```sql
INSERT INTO phtnai_login_attempts (
    email,
    user_id,
    success,
    failure_reason,
    client_ip,
    user_agent,
    session_id,
    attempted_at
) VALUES (
    'user@example.com',
    'uuid-or-null',
    TRUE,  -- or FALSE
    NULL,  -- or 'Invalid password'
    '192.168.1.100',
    'Mozilla/5.0...',
    'session-uuid',
    NOW()
);
```

#### 20.2 Audit Queries

```sql
-- Failed login attempts by email
SELECT email, COUNT(*), MAX(attempted_at)
FROM phtnai_login_attempts
WHERE success = FALSE
  AND attempted_at > NOW() - INTERVAL '24 hours'
GROUP BY email
ORDER BY COUNT(*) DESC;

-- Successful logins by user
SELECT u.email, u.first_name, u.last_name, 
       COUNT(*) as login_count,
       MAX(la.attempted_at) as last_login
FROM phtnai_login_attempts la
JOIN phtnai_users u ON la.user_id = u.id
WHERE la.success = TRUE
  AND la.attempted_at > NOW() - INTERVAL '7 days'
GROUP BY u.id, u.email, u.first_name, u.last_name
ORDER BY login_count DESC;

-- Suspicious activity (multiple IPs for one user)
SELECT user_id, email, COUNT(DISTINCT client_ip) as ip_count
FROM phtnai_login_attempts
WHERE success = TRUE
  AND attempted_at > NOW() - INTERVAL '24 hours'
GROUP BY user_id, email
HAVING COUNT(DISTINCT client_ip) > 3;
```

---

### 21. Session Management

#### 21.1 Session Storage

Every successful login creates a session:

```python
await store_session(
    conn,
    session_id="uuid",
    user_id="user-uuid",
    access_token="jwt-token",
    expires_at=datetime.utcnow() + timedelta(hours=24),
    client_ip="192.168.1.100",
    user_agent="Mozilla/5.0..."
)
```

#### 21.2 Session Validation

```python
# Check if session is valid
session = await conn.fetchrow("""
    SELECT * FROM phtnai_user_sessions
    WHERE session_id = $1
      AND is_valid = TRUE
      AND expires_at > NOW()
""", session_id)

if not session:
    raise HTTPException(401, "Session expired or invalid")
```

#### 21.3 Logout Implementation

```python
@router.post("/logout")
async def logout(
    session_id: str,
    conn = Depends(get_db_connection)
):
    # Invalidate session
    await conn.execute("""
        UPDATE phtnai_user_sessions
        SET is_valid = FALSE
        WHERE session_id = $1
    """, session_id)
    
    return {"message": "Logged out successfully"}
```

---

## Part 8: Testing & Deployment

### 22. Testing Guide

#### 22.1 Manual Testing

**Test Standard Login:**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/user-login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "superadmin@phtn.ai",
    "password": "SuperAdmin@2024"
  }' | jq
```

**Test External Login:**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/external-login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "testuser@example.com",
    "provider": "OKTA",
    "external_id": "00u123",
    "first_name": "Test",
    "last_name": "User"
  }' | jq
```

**Test Protected Endpoint:**
```bash
TOKEN="your-jwt-token"
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer $TOKEN" | jq
```

#### 22.2 Automated Tests

**Run All Tests:**
```bash
# Run all auth tests
pytest tests/auth/ -v

# Run with coverage
pytest tests/auth/ --cov=api.features.auth --cov-report=html

# Run specific test file
pytest tests/auth/test_login.py -v

# Run external auth tests
pytest tests/auth/external_auth/ -v
```

**Test Structure:**
```
tests/
├── auth/
│   ├── test_login.py                    # Standard login tests
│   ├── external_auth/
│   │   ├── test_external_auth.py        # Basic external auth
│   │   ├── test_external_auth_complete.py  # Comprehensive tests
│   │   └── verify_external_auth.py      # Verification script
│   └── test_permission_hierarchy.py     # RBAC tests
```

#### 22.3 Test Checklist

- [ ] Standard login with valid credentials
- [ ] Standard login with invalid password
- [ ] Standard login with non-existent email
- [ ] Rate limiting (6th attempt blocked)
- [ ] Account lockout (5 failed attempts)
- [ ] External login with new user (auto-created)
- [ ] External login with existing user
- [ ] External login with invalid provider
- [ ] JWT token validation
- [ ] Permission checks
- [ ] Session management
- [ ] Logout functionality

---

### 23. Troubleshooting

#### 23.1 Common Issues

**Issue: "Invalid email or password"**
- ✅ Check email is correct (case-sensitive)
- ✅ Verify password meets requirements
- ✅ Check user status is 'ACTIVE'
- ✅ Verify user is not deleted (is_deleted = FALSE)

**Issue: "Account temporarily locked"**
- ✅ Check phtnai_login_attempts table
- ✅ Wait 15 minutes for auto-unlock
- ✅ Or manually reset: `DELETE FROM phtnai_login_attempts WHERE email = 'user@example.com'`

**Issue: "Too many requests"**
- ✅ Wait 15 minutes
- ✅ Or clear Redis: `redis-cli FLUSHDB`

**Issue: External login fails**
- ✅ Check provider is in VALID_PROVIDERS list
- ✅ Verify guest context exists
- ✅ Check guest role is configured
- ✅ Run guest setup scripts

**Issue: JWT token expired**
- ✅ Login again to get new token
- ✅ Check token expiration time
- ✅ Implement token refresh mechanism

#### 23.2 Debug Commands

```sql
-- Check user exists and is active
SELECT id, email, status, is_deleted, last_login
FROM phtnai_users
WHERE email = 'user@example.com';

-- Check failed login attempts
SELECT * FROM phtnai_login_attempts
WHERE email = 'user@example.com'
ORDER BY attempted_at DESC
LIMIT 10;

-- Check user roles
SELECT u.email, r.role_id, r.name
FROM phtnai_users u
JOIN phtnai_users_roles ur ON u.id = ur.user_id
JOIN phtnai_roles r ON ur.role_id = r.id
WHERE u.email = 'user@example.com'
  AND ur.is_deleted = FALSE;

-- Check guest context
SELECT * FROM phtnai_tenant_group WHERE tenant_group_id = 'GUEST-GROUP';
SELECT * FROM phtnai_roles WHERE role_id = 'GUEST';
```

#### 23.3 Log Analysis

```bash
# Check application logs
tail -f logs/app.log | grep -i "login\|auth"

# Check for errors
grep "ERROR" logs/app.log | tail -20

# Check specific user activity
grep "user@example.com" logs/app.log
```

---

### 24. Deployment Checklist

#### 24.1 Pre-Deployment

- [ ] All tests passing
- [ ] Environment variables configured
- [ ] Database migrations applied
- [ ] Guest context and role configured
- [ ] Redis is running
- [ ] SSL/TLS certificates installed
- [ ] CORS origins configured
- [ ] Rate limits configured
- [ ] Logging configured

#### 24.2 Production Configuration

```bash
# Generate strong JWT secret
openssl rand -hex 32

# Update .env for production
JWT_SECRET_KEY=<generated-secret>
JWT_ACCESS_TOKEN_EXPIRE_HOURS=8
APP_ENV=production
LOG_LEVEL=WARNING
ENABLE_CORS=true
ALLOWED_ORIGINS=https://app.example.com
```

#### 24.3 Post-Deployment

- [ ] Verify standard login works
- [ ] Verify external login works
- [ ] Check rate limiting is active
- [ ] Verify audit logs are being created
- [ ] Test token validation
- [ ] Monitor error rates
- [ ] Set up monitoring/alerts

#### 24.4 Monitoring

**Key Metrics to Monitor:**
- Login success rate
- Failed login attempts
- Rate limit hits
- Account lockouts
- Token expiration rate
- External auth success rate
- Response times
- Database connection pool

**Alert Thresholds:**
- Failed login rate > 10% (potential attack)
- Rate limit hits > 100/hour (potential DoS)
- Response time > 1 second (performance issue)
- Database errors > 1% (connection issue)

---

## Appendix

### A. Module Structure

```
api/features/auth/
├── routes.py                      # API endpoints
├── schemas.py                     # Request/response models
├── response_models.py             # Response schemas
├── security.py                    # Security functions
├── jwt_utils.py                   # JWT handling
├── rate_limiter.py                # Rate limiting
├── dependencies.py                # Auth dependencies
├── models.py                      # Data models
├── database.py                    # Database connections
├── service.py                     # Standard auth service
├── auth_orchestrator.py           # External auth orchestrator
├── user_creation_service.py       # User provisioning
├── guest_context_service.py       # Guest context management
├── guest_role_service.py          # Guest role management
├── data_repository.py             # Data access layer
└── docs/                          # Documentation
    └── AUTHENTICATION_COMPLETE_GUIDE.md  # This file
```

### B. Related Documentation

- **Main README:** `api/features/auth/README.md`
- **API Reference:** Swagger UI at `/api/docs`
- **Database Scripts:** `sql/new/`
- **Test Guide:** `tests/auth/README.md`

### C. Support

For questions or issues:
1. Check this guide
2. Review Swagger UI
3. Check audit logs
4. Contact development team

---

**Copyright © 2024 PHTN AI Platform. All rights reserved.**

**Document Version:** 2.0  
**Last Updated:** October 26, 2024  
**Status:** ✅ Production Ready

