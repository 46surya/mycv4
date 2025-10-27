# 🚀 PHTN AI Platform - API Documentation

**Version:** 2.0.0  
**Last Updated:** October 26, 2025  
**Base URL:** `http://localhost:8000/api/v1`

---

## 📋 Quick Navigation

- [Authentication](#authentication)
- [1. Tenant Groups (Platform Admin)](#1-tenant-groups-platform-admin)
- [2. Tenants (Organization Admin)](#2-tenants-organization-admin)
- [3. Domains (Tenant Admin)](#3-domains-tenant-admin)
- [4. Teams (Domain Admin)](#4-teams-domain-admin)
- [5. Users (Team Admin)](#5-users-team-admin)
- [6. Projects (Workspace)](#6-projects-workspace)
- [7. AI Agents (Workspace)](#7-ai-agents-workspace)
- [8. Roles Management](#8-roles-management)
- [Error Codes](#error-codes)

---

## 🔐 Authentication

### Login

**Endpoint:** `POST /auth/login`

**Request:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin@company.com",
    "password": "SecurePassword123!"
  }'
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400,
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "admin@company.com",
    "first_name": "John",
    "last_name": "Doe",
    "status": "ACTIVE",
    "tenant_group_id": "00000000-0000-0000-0000-000000000001",
    "tenant_id": "bccfaee0-0aa7-4af7-876c-76a79325e89f",
    "roles": [
      {
        "role_id": "TENANT-ADMIN",
        "role_name": "Tenant Administrator"
      }
    ]
  }
}
```

**Error (401 Unauthorized):**
```json
{
  "detail": "Invalid credentials"
}
```

---

## 1. Tenant Groups (Platform Admin)

**Permission Required:** `CAN_MANAGE_TENANT_GROUP`

### 1.1 List All Tenant Groups

**GET** `/platform/tenant-groups/`

```bash
curl -X GET http://localhost:8000/api/v1/platform/tenant-groups/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": "00000000-0000-0000-0000-000000000001",
      "tenant_group_id": "citi-group",
      "name": "Citigroup",
      "description": "Global financial services corporation",
      "primary_email": "admin@citigroup.com",
      "primary_phone": "+1-212-559-1000",
      "subscription_tier": "ENTERPRISE",
      "max_tenants": 50,
      "max_users_per_tenant": 10000,
      "status": "ACTIVE",
      "created_at": "2025-01-01T00:00:00Z",
      "updated_at": "2025-01-15T10:30:00Z",
      "is_deleted": false
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 50
}
```

### 1.2 Create Tenant Group

**POST** `/platform/tenant-groups/`

```bash
curl -X POST http://localhost:8000/api/v1/platform/tenant-groups/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_group_id": "acme-corp",
    "name": "ACME Corporation",
    "description": "Leading technology company",
    "primary_email": "admin@acme.com",
    "primary_phone": "+1-555-0100",
    "subscription_tier": "ENTERPRISE",
    "max_tenants": 20,
    "max_users_per_tenant": 5000
  }'
```

**Response (201 Created):**
```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "tenant_group_id": "acme-corp",
  "name": "ACME Corporation",
  "description": "Leading technology company",
  "primary_email": "admin@acme.com",
  "primary_phone": "+1-555-0100",
  "subscription_tier": "ENTERPRISE",
  "max_tenants": 20,
  "max_users_per_tenant": 5000,
  "status": "ACTIVE",
  "created_at": "2025-10-26T10:30:00Z",
  "updated_at": "2025-10-26T10:30:00Z",
  "is_deleted": false
}
```

**Validation Error (422):**
```json
{
  "detail": [
    {
      "loc": ["body", "tenant_group_id"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### 1.3 Get Tenant Group by ID

**GET** `/platform/tenant-groups/{id}`

```bash
curl -X GET http://localhost:8000/api/v1/platform/tenant-groups/a1b2c3d4-e5f6-7890-abcd-ef1234567890 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (200 OK):** Same as create response

**Error (404 Not Found):**
```json
{
  "detail": "Tenant group not found"
}
```

### 1.4 Update Tenant Group

**PUT** `/platform/tenant-groups/{id}`

```bash
curl -X PUT http://localhost:8000/api/v1/platform/tenant-groups/a1b2c3d4-e5f6-7890-abcd-ef1234567890 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "ACME Corporation Inc.",
    "max_tenants": 30
  }'
```

**Response (200 OK):** Updated tenant group object

### 1.5 Delete Tenant Group (Soft Delete)

**DELETE** `/platform/tenant-groups/{id}`

```bash
curl -X DELETE http://localhost:8000/api/v1/platform/tenant-groups/a1b2c3d4-e5f6-7890-abcd-ef1234567890 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (204 No Content)**

---

## 2. Tenants (Organization Admin)

**Permission Required:** `CAN_MANAGE_TENANTS`

### 2.1 List Tenants by Group

**GET** `/organization/tenants/by-group/{tenant_group_id}`

```bash
# With pagination
curl -X GET "http://localhost:8000/api/v1/organization/tenants/by-group/00000000-0000-0000-0000-000000000001?limit=100&offset=0" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Query Parameters:**
- `limit` (optional): Number of items per page (default: 100)
- `offset` (optional): Number of items to skip (default: 0)

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": "bccfaee0-0aa7-4af7-876c-76a79325e89f",
      "tenant_id": "uspb",
      "tenant_group_id": "00000000-0000-0000-0000-000000000001",
      "name": "US Personal Banking",
      "description": "Consumer banking division",
      "primary_email": "uspb@citigroup.com",
      "max_domains": 50,
      "max_users": 5000,
      "status": "ACTIVE",
      "created_at": "2025-01-05T00:00:00Z",
      "updated_at": "2025-02-10T14:20:00Z",
      "is_deleted": false
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 100
}
```

### 2.2 Create Tenant

**POST** `/organization/tenants/`

```bash
curl -X POST http://localhost:8000/api/v1/organization/tenants/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "wealth-management",
    "tenant_group_id": "00000000-0000-0000-0000-000000000001",
    "name": "Wealth Management Division",
    "description": "Private banking and wealth management",
    "primary_email": "wealth@citigroup.com",
    "max_domains": 20,
    "max_users": 2000
  }'
```

**Response (201 Created):** Same structure as list response

**Business Rules:**
- `tenant_id` must be unique within tenant group
- `tenant_group_id` must exist and be active
- Cannot exceed parent tenant group's `max_tenants` limit

### 2.3 Get Tenant by ID

**GET** `/organization/tenants/{id}`

```bash
curl -X GET http://localhost:8000/api/v1/organization/tenants/bccfaee0-0aa7-4af7-876c-76a79325e89f \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 2.4 Update Tenant

**PUT** `/organization/tenants/{id}`

```bash
curl -X PUT http://localhost:8000/api/v1/organization/tenants/bccfaee0-0aa7-4af7-876c-76a79325e89f \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "US Personal Banking - Updated",
    "max_domains": 75
  }'
```

### 2.5 Delete Tenant

**DELETE** `/organization/tenants/{id}`

```bash
curl -X DELETE http://localhost:8000/api/v1/organization/tenants/bccfaee0-0aa7-4af7-876c-76a79325e89f \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (204 No Content)**

---

## 3. Domains (Tenant Admin)

**Permission Required:** `CAN_MANAGE_DOMAINS`

### 3.1 List Domains by Tenant

**GET** `/tenant/domains/by-tenant/{tenant_id}`

```bash
curl -X GET http://localhost:8000/api/v1/tenant/domains/by-tenant/bccfaee0-0aa7-4af7-876c-76a79325e89f \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": "245b5109-f34f-4692-92d5-2d43b08dde09",
      "domain_id": "product",
      "tenant_group_id": "00000000-0000-0000-0000-000000000001",
      "tenant_id": "bccfaee0-0aa7-4af7-876c-76a79325e89f",
      "parent_domain_id": null,
      "name": "Product",
      "description": "Product management and development",
      "domain_type": "BUSINESS",
      "category": "CORE_OPERATIONS",
      "domain_level": 1,
      "domain_path": "/Product",
      "business_owner_email": "product.lead@company.com",
      "max_teams": 50,
      "lifecycle_stage": "ACTIVE",
      "status": "ACTIVE",
      "created_at": "2025-01-10T00:00:00Z",
      "updated_at": "2025-03-15T09:45:00Z",
      "is_deleted": false
    }
  ],
  "total": 4
}
```

### 3.2 Create Domain

**POST** `/tenant/domains/`

```bash
curl -X POST http://localhost:8000/api/v1/tenant/domains/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "domain_id": "engineering",
    "tenant_group_id": "00000000-0000-0000-0000-000000000001",
    "tenant_id": "bccfaee0-0aa7-4af7-876c-76a79325e89f",
    "parent_domain_id": null,
    "name": "Engineering",
    "description": "Technology and engineering division",
    "domain_type": "TECHNICAL",
    "category": "CORE_OPERATIONS",
    "business_owner_email": "cto@company.com",
    "max_teams": 100
  }'
```

**Response (201 Created):** Same structure as list response

**Business Rules:**
- `domain_id` must be unique within tenant
- If `parent_domain_id` is provided, parent must exist and be active
- Cannot exceed parent tenant's `max_domains` limit

### 3.3 Get Domain by ID

**GET** `/tenant/domains/{id}`

```bash
curl -X GET http://localhost:8000/api/v1/tenant/domains/245b5109-f34f-4692-92d5-2d43b08dde09 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 3.4 Update Domain

**PUT** `/tenant/domains/{id}`

```bash
curl -X PUT http://localhost:8000/api/v1/tenant/domains/245b5109-f34f-4692-92d5-2d43b08dde09 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Engineering - Updated",
    "max_teams": 150
  }'
```

### 3.5 Delete Domain

**DELETE** `/tenant/domains/{id}`

```bash
curl -X DELETE http://localhost:8000/api/v1/tenant/domains/245b5109-f34f-4692-92d5-2d43b08dde09 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 4. Teams (Domain Admin)

**Permission Required:** `CAN_MANAGE_TEAMS`

### 4.1 List Teams by Domain

**GET** `/domain/teams/by-domain/{domain_id}`

```bash
curl -X GET http://localhost:8000/api/v1/domain/teams/by-domain/245b5109-f34f-4692-92d5-2d43b08dde09 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
      "team_id": "backend-engineering",
      "tenant_group_id": "00000000-0000-0000-0000-000000000001",
      "tenant_id": "bccfaee0-0aa7-4af7-876c-76a79325e89f",
      "domain_id": "245b5109-f34f-4692-92d5-2d43b08dde09",
      "parent_team_id": null,
      "name": "Backend Engineering",
      "description": "API and backend services development",
      "team_type": "ENGINEERING",
      "team_lead_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "max_members": 50,
      "status": "ACTIVE",
      "created_at": "2025-01-15T00:00:00Z",
      "updated_at": "2025-04-20T11:30:00Z",
      "is_deleted": false
    }
  ],
  "total": 3
}
```

### 4.2 Create Team

**POST** `/domain/teams/`

```bash
curl -X POST http://localhost:8000/api/v1/domain/teams/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "team_id": "frontend-engineering",
    "tenant_group_id": "00000000-0000-0000-0000-000000000001",
    "tenant_id": "bccfaee0-0aa7-4af7-876c-76a79325e89f",
    "domain_id": "245b5109-f34f-4692-92d5-2d43b08dde09",
    "parent_team_id": null,
    "name": "Frontend Engineering",
    "description": "UI/UX and frontend development",
    "team_type": "ENGINEERING",
    "max_members": 30
  }'
```

**Response (201 Created):** Same structure as list response

### 4.3 Get Team by ID

**GET** `/domain/teams/{id}`

```bash
curl -X GET http://localhost:8000/api/v1/domain/teams/6ba7b810-9dad-11d1-80b4-00c04fd430c8 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 4.4 Update Team

**PUT** `/domain/teams/{id}`

```bash
curl -X PUT http://localhost:8000/api/v1/domain/teams/6ba7b810-9dad-11d1-80b4-00c04fd430c8 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Backend Engineering - Core",
    "max_members": 75
  }'
```

### 4.5 Delete Team

**DELETE** `/domain/teams/{id}`

```bash
curl -X DELETE http://localhost:8000/api/v1/domain/teams/6ba7b810-9dad-11d1-80b4-00c04fd430c8 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 5. Users (Team Admin)

**Permission Required:** `CAN_MANAGE_USERS`

### 5.1 List Users by Team

**GET** `/team/users/by-team/{team_id}`

```bash
curl -X GET http://localhost:8000/api/v1/team/users/by-team/6ba7b810-9dad-11d1-80b4-00c04fd430c8 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "username": "john.doe@company.com",
      "email": "john.doe@company.com",
      "first_name": "John",
      "last_name": "Doe",
      "phone_number": "+1-555-0123",
      "avatar_url": "https://cdn.company.com/avatars/john.jpg",
      "tenant_group_id": "00000000-0000-0000-0000-000000000001",
      "tenant_id": "bccfaee0-0aa7-4af7-876c-76a79325e89f",
      "domain_id": "245b5109-f34f-4692-92d5-2d43b08dde09",
      "primary_team_id": "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
      "timezone": "America/New_York",
      "language_preference": "en",
      "status": "ACTIVE",
      "is_email_verified": true,
      "email_verified_at": "2025-01-20T10:00:00Z",
      "last_login_at": "2025-10-26T08:30:00Z",
      "created_at": "2025-01-20T09:00:00Z",
      "updated_at": "2025-10-26T08:30:00Z",
      "is_deleted": false,
      "roles": [
        {
          "role_id": "DEVELOPER",
          "role_name": "Developer",
          "scope_level": "TEAM"
        }
      ]
    }
  ],
  "total": 15
}
```

### 5.2 Create User

**POST** `/team/users/`

```bash
curl -X POST http://localhost:8000/api/v1/team/users/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "jane.smith@company.com",
    "email": "jane.smith@company.com",
    "password": "SecurePassword123!",
    "first_name": "Jane",
    "last_name": "Smith",
    "phone_number": "+1-555-0456",
    "tenant_group_id": "00000000-0000-0000-0000-000000000001",
    "tenant_id": "bccfaee0-0aa7-4af7-876c-76a79325e89f",
    "domain_id": "245b5109-f34f-4692-92d5-2d43b08dde09",
    "primary_team_id": "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
    "timezone": "America/Los_Angeles",
    "language_preference": "en"
  }'
```

**Response (201 Created):** User object (without password)

**Password Requirements:**
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one number
- At least one special character

### 5.3 Get User by ID

**GET** `/team/users/{id}`

```bash
curl -X GET http://localhost:8000/api/v1/team/users/a1b2c3d4-e5f6-7890-abcd-ef1234567890 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 5.4 Update User

**PUT** `/team/users/{id}`

```bash
curl -X PUT http://localhost:8000/api/v1/team/users/a1b2c3d4-e5f6-7890-abcd-ef1234567890 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe-Smith",
    "phone_number": "+1-555-9999"
  }'
```

### 5.5 Delete User

**DELETE** `/team/users/{id}`

```bash
curl -X DELETE http://localhost:8000/api/v1/team/users/a1b2c3d4-e5f6-7890-abcd-ef1234567890 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 6. Projects (Workspace)

**Permission Required:** `CAN_MANAGE_PROJECTS`

### 6.1 List User Projects

**GET** `/workspace/projects/by-user/{user_id}`

```bash
curl -X GET http://localhost:8000/api/v1/workspace/projects/by-user/a1b2c3d4-e5f6-7890-abcd-ef1234567890 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (200 OK):**
```json
{
  "items": [
    {
      "project_id": "b1c2d3e4-f5g6-7890-hijk-lm1234567890",
      "project_name": "Customer Portal Redesign",
      "description": "Modernize customer-facing portal with new UI/UX",
      "project_type": "DEVELOPMENT",
      "status": "IN_PROGRESS",
      "priority": "HIGH",
      "owner_user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "team_id": "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
      "start_date": "2025-09-01",
      "target_end_date": "2025-12-31",
      "actual_end_date": null,
      "budget_allocated": 500000.00,
      "budget_spent": 125000.00,
      "progress_percentage": 35.5,
      "created_at": "2025-09-01T00:00:00Z",
      "updated_at": "2025-10-26T14:00:00Z",
      "is_deleted": false
    }
  ],
  "total": 3
}
```

### 6.2 Create Project

**POST** `/workspace/projects/`

```bash
curl -X POST http://localhost:8000/api/v1/workspace/projects/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "project_name": "AI Agent Platform v2",
    "description": "Next generation AI agent management platform",
    "project_type": "DEVELOPMENT",
    "priority": "CRITICAL",
    "owner_user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "team_id": "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
    "start_date": "2025-11-01",
    "target_end_date": "2026-06-30",
    "budget_allocated": 1000000.00
  }'
```

**Response (201 Created):** Project object

### 6.3 Get Project by ID

**GET** `/workspace/projects/{id}`

```bash
curl -X GET http://localhost:8000/api/v1/workspace/projects/b1c2d3e4-f5g6-7890-hijk-lm1234567890 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 6.4 Update Project

**PUT** `/workspace/projects/{id}`

```bash
curl -X PUT http://localhost:8000/api/v1/workspace/projects/b1c2d3e4-f5g6-7890-hijk-lm1234567890 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "IN_PROGRESS",
    "progress_percentage": 45.0,
    "budget_spent": 150000.00
  }'
```

### 6.5 Delete Project

**DELETE** `/workspace/projects/{id}`

```bash
curl -X DELETE http://localhost:8000/api/v1/workspace/projects/b1c2d3e4-f5g6-7890-hijk-lm1234567890 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 7. AI Agents (Workspace)

**Permission Required:** `CAN_MANAGE_AGENTS`

### 7.1 List Project Agents

**GET** `/workspace/agents/by-project/{project_id}`

```bash
curl -X GET http://localhost:8000/api/v1/workspace/agents/by-project/b1c2d3e4-f5g6-7890-hijk-lm1234567890 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (200 OK):**
```json
{
  "items": [
    {
      "agent_id": "c1d2e3f4-g5h6-7890-ijkl-mn1234567890",
      "agent_name": "Customer Support Bot",
      "description": "24/7 automated customer support agent",
      "agent_type": "CONVERSATIONAL",
      "status": "ACTIVE",
      "deployment_status": "DEPLOYED",
      "project_id": "b1c2d3e4-f5g6-7890-hijk-lm1234567890",
      "owner_user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "configuration": {
        "model": "gpt-4",
        "temperature": 0.7,
        "max_tokens": 2000
      },
      "performance_metrics": {
        "total_interactions": 15420,
        "success_rate": 94.5,
        "average_response_time": 2.3
      },
      "created_at": "2025-09-15T00:00:00Z",
      "updated_at": "2025-10-26T16:45:00Z",
      "last_deployed_at": "2025-10-20T10:00:00Z",
      "is_deleted": false
    }
  ],
  "total": 5
}
```

### 7.2 Create AI Agent

**POST** `/workspace/agents/`

```bash
curl -X POST http://localhost:8000/api/v1/workspace/agents/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_name": "Sales Lead Qualifier",
    "description": "Automatically qualifies and routes sales leads",
    "agent_type": "ANALYTICAL",
    "project_id": "b1c2d3e4-f5g6-7890-hijk-lm1234567890",
    "owner_user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "configuration": {
      "model": "gpt-4",
      "temperature": 0.3,
      "max_tokens": 1000,
      "system_prompt": "You are a sales lead qualification assistant..."
    }
  }'
```

**Response (201 Created):** AI Agent object

### 7.3 Get AI Agent by ID

**GET** `/workspace/agents/{id}`

```bash
curl -X GET http://localhost:8000/api/v1/workspace/agents/c1d2e3f4-g5h6-7890-ijkl-mn1234567890 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 7.4 Update AI Agent

**PUT** `/workspace/agents/{id}`

```bash
curl -X PUT http://localhost:8000/api/v1/workspace/agents/c1d2e3f4-g5h6-7890-ijkl-mn1234567890 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "ACTIVE",
    "deployment_status": "DEPLOYED",
    "configuration": {
      "model": "gpt-4",
      "temperature": 0.8,
      "max_tokens": 2500
    }
  }'
```

### 7.5 Delete AI Agent

**DELETE** `/workspace/agents/{id}`

```bash
curl -X DELETE http://localhost:8000/api/v1/workspace/agents/c1d2e3f4-g5h6-7890-ijkl-mn1234567890 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 8. Roles Management

**Permission Required:** `CAN_MANAGE_ROLES` or `CAN_VIEW_ROLES`

### 8.1 List All Roles

**GET** `/roles/`

```bash
# Basic list
curl -X GET http://localhost:8000/api/v1/roles/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# With pagination and filters
curl -X GET "http://localhost:8000/api/v1/roles/?page=1&page_size=20&role_type=SYSTEM&scope_level=PLATFORM" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Query Parameters:**
- `page` (optional): Page number (default: 1)
- `page_size` (optional): Items per page (default: 100)
- `role_type` (optional): Filter by type (SYSTEM, CUSTOM)
- `scope_level` (optional): Filter by scope (PLATFORM, TENANT_GROUP, TENANT, DOMAIN, TEAM)

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "role_id": "PLATFORM-SUPER-ADMIN",
      "role_name": "Platform Super Administrator",
      "description": "Full platform administration with all permissions",
      "scope_level": "PLATFORM",
      "is_system_role": true,
      "is_active": true,
      "hierarchy_level": 1,
      "created_at": "2025-01-01T00:00:00Z",
      "updated_at": "2025-01-01T00:00:00Z"
    },
    {
      "id": "b2c3d4e5-f6g7-8901-bcde-fg2345678901",
      "role_id": "TENANT-ADMIN",
      "role_name": "Tenant Administrator",
      "description": "Manages all resources within a tenant",
      "scope_level": "TENANT",
      "is_system_role": true,
      "is_active": true,
      "hierarchy_level": 3,
      "created_at": "2025-01-01T00:00:00Z",
      "updated_at": "2025-01-01T00:00:00Z"
    }
  ],
  "total": 13,
  "page": 1,
  "page_size": 100,
  "total_pages": 1
}
```

### 8.2 List Roles by Tenant Group

**GET** `/roles/by-tenant-group/{tenant_group_id}`

```bash
curl -X GET http://localhost:8000/api/v1/roles/by-tenant-group/00000000-0000-0000-0000-000000000001 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (200 OK):** Same structure as list all roles

### 8.3 List Roles by Tenant

**GET** `/roles/by-tenant/{tenant_id}`

```bash
curl -X GET http://localhost:8000/api/v1/roles/by-tenant/bccfaee0-0aa7-4af7-876c-76a79325e89f \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (200 OK):** Same structure as list all roles

### 8.4 Get Role by ID

**GET** `/roles/{role_id}`

```bash
curl -X GET http://localhost:8000/api/v1/roles/a1b2c3d4-e5f6-7890-abcd-ef1234567890 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (200 OK):**
```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "role_id": "PLATFORM-SUPER-ADMIN",
  "role_name": "Platform Super Administrator",
  "description": "Full platform administration with all permissions",
  "scope_level": "PLATFORM",
  "is_system_role": true,
  "is_active": true,
  "hierarchy_level": 1,
  "created_at": "2025-01-01T00:00:00Z",
  "updated_at": "2025-01-01T00:00:00Z"
}
```

### 8.5 Create Role

**POST** `/roles/`

```bash
curl -X POST http://localhost:8000/api/v1/roles/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "role_id": "CUSTOM-MANAGER",
    "role_name": "Custom Manager Role",
    "description": "Custom role for department managers",
    "scope_level": "DOMAIN",
    "hierarchy_level": 4
  }'
```

**Response (201 Created):**
```json
{
  "id": "c3d4e5f6-g7h8-9012-cdef-gh3456789012",
  "role_id": "CUSTOM-MANAGER",
  "role_name": "Custom Manager Role",
  "description": "Custom role for department managers",
  "scope_level": "DOMAIN",
  "is_system_role": false,
  "is_active": true,
  "hierarchy_level": 4,
  "created_at": "2025-10-26T20:00:00Z",
  "updated_at": "2025-10-26T20:00:00Z"
}
```

**Business Rules:**
- `role_id` must be unique
- Only users with `CAN_MANAGE_ROLES` permission can create roles
- System roles (`is_system_role=true`) are predefined and cannot be created

### 8.6 Update Role

**PUT** `/roles/{role_id}`

```bash
curl -X PUT http://localhost:8000/api/v1/roles/c3d4e5f6-g7h8-9012-cdef-gh3456789012 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "role_name": "Custom Manager Role - Updated",
    "description": "Updated description for custom manager role"
  }'
```

**Response (200 OK):** Updated role object

**Business Rules:**
- System roles cannot be updated
- Only metadata (name, description) can be updated
- Permissions are managed separately

### 8.7 Delete Role

**DELETE** `/roles/{role_id}`

```bash
curl -X DELETE http://localhost:8000/api/v1/roles/c3d4e5f6-g7h8-9012-cdef-gh3456789012 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response (204 No Content)**

**Business Rules:**
- System roles cannot be deleted
- Roles assigned to users cannot be deleted (unassign first)
- This is a soft delete (can be recovered)

---

## Error Codes

### HTTP Status Codes

| Code | Meaning | When It Happens |
|------|---------|-----------------|
| 200 | OK | Successful GET/PUT request |
| 201 | Created | Successful POST request |
| 204 | No Content | Successful DELETE request |
| 400 | Bad Request | Invalid request data |
| 401 | Unauthorized | Invalid or missing token |
| 403 | Forbidden | Missing required permission |
| 404 | Not Found | Resource doesn't exist |
| 409 | Conflict | Duplicate resource |
| 422 | Validation Error | Request validation failed |
| 500 | Internal Server Error | Server error |

### Standard Error Response

All errors follow this format:

```json
{
  "detail": "Error message here"
}
```

### Validation Error Format (422)

```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    },
    {
      "loc": ["body", "password"],
      "msg": "ensure this value has at least 8 characters",
      "type": "value_error.any_str.min_length"
    }
  ]
}
```

---

## Complete Example: User Onboarding Flow

### Step 1: Login as Platform Admin

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "superadmin@phtn.ai",
    "password": "SuperAdmin@2024"
  }'
```

Save the `access_token` from response.

### Step 2: Create Tenant Group

```bash
curl -X POST http://localhost:8000/api/v1/platform/tenant-groups/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_group_id": "new-company",
    "name": "New Company Inc",
    "primary_email": "admin@newcompany.com",
    "subscription_tier": "ENTERPRISE",
    "max_tenants": 10
  }'
```

Save the `id` from response as `TENANT_GROUP_ID`.

### Step 3: Create Tenant

```bash
curl -X POST http://localhost:8000/api/v1/organization/tenants/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "main-division",
    "tenant_group_id": "TENANT_GROUP_ID",
    "name": "Main Division",
    "primary_email": "admin@newcompany.com",
    "max_domains": 20
  }'
```

Save the `id` from response as `TENANT_ID`.

### Step 4: Create Domain

```bash
curl -X POST http://localhost:8000/api/v1/tenant/domains/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "domain_id": "engineering",
    "tenant_group_id": "TENANT_GROUP_ID",
    "tenant_id": "TENANT_ID",
    "name": "Engineering",
    "domain_type": "TECHNICAL",
    "max_teams": 50
  }'
```

Save the `id` from response as `DOMAIN_ID`.

### Step 5: Create Team

```bash
curl -X POST http://localhost:8000/api/v1/domain/teams/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "team_id": "backend",
    "tenant_group_id": "TENANT_GROUP_ID",
    "tenant_id": "TENANT_ID",
    "domain_id": "DOMAIN_ID",
    "name": "Backend Team",
    "team_type": "ENGINEERING",
    "max_members": 30
  }'
```

Save the `id` from response as `TEAM_ID`.

### Step 6: Create User

```bash
curl -X POST http://localhost:8000/api/v1/team/users/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "developer@newcompany.com",
    "email": "developer@newcompany.com",
    "password": "DevPassword123!",
    "first_name": "John",
    "last_name": "Developer",
    "tenant_group_id": "TENANT_GROUP_ID",
    "tenant_id": "TENANT_ID",
    "domain_id": "DOMAIN_ID",
    "primary_team_id": "TEAM_ID"
  }'
```

### Step 7: Test New User Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "developer@newcompany.com",
    "password": "DevPassword123!"
  }'
```

---

## Quick Reference

### Base URL
```
http://localhost:8000/api/v1
```

### Common Headers
```
Authorization: Bearer {access_token}
Content-Type: application/json
```

### Entity Hierarchy
```
Platform
  └─ Tenant Group (Organization)
      └─ Tenant (Division)
          └─ Domain (Department)
              └─ Team (Unit)
                  └─ User (Individual)
                      └─ Project (Workspace)
                          └─ AI Agent (Specification)
```

### Test Credentials
```
Email: superadmin@phtn.ai
Password: SuperAdmin@2024
```

---

**Document Version:** 2.0.0  
**Last Updated:** October 26, 2025  
**Maintained By:** PHTN AI Platform Team  
**For Questions:** Contact backend-team@phtn.ai
