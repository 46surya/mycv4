# 🧪 Test Scenarios Guide - RBAC & Permissions Testing

**Purpose**: Comprehensive guide for testing all CRUD operations and permission scenarios  
**Data Source**: `001_test_data_complete_hierarchy.sql` + `002_test_data_projects_and_agents.sql`  
**Coverage**: All user levels, all operations, all permission scenarios

---

## 📋 Table of Contents

1. [Setup Instructions](#setup-instructions)
2. [Test Users Overview](#test-users-overview)
3. [CRUD Test Scenarios by Role](#crud-test-scenarios-by-role)
4. [Permission Denial Scenarios](#permission-denial-scenarios)
5. [Boundary Testing](#boundary-testing)
6. [Sample Test Cases](#sample-test-cases)

---

## 🚀 Setup Instructions

### Step 1: Load Test Data

```bash
# Navigate to project root
cd /path/to/phtnai-middleware-core

# Load hierarchy data
psql -U postgres -d phtnai_platform_db -f sql/new/test_data/001_test_data_complete_hierarchy.sql

# Load projects and agents
psql -U postgres -d phtnai_platform_db -f sql/new/test_data/002_test_data_projects_and_agents.sql
```

### Step 2: Verify Data Loaded

```sql
-- Check counts
SELECT 'Tenant Groups' as entity, COUNT(*) as count FROM phtnai_tenant_group
UNION ALL SELECT 'Tenants', COUNT(*) FROM phtnai_tenant
UNION ALL SELECT 'Domains', COUNT(*) FROM phtnai_domain
UNION ALL SELECT 'Teams', COUNT(*) FROM phtnai_team
UNION ALL SELECT 'Users', COUNT(*) FROM phtnai_users
UNION ALL SELECT 'Projects', COUNT(*) FROM phtnai_projects
UNION ALL SELECT 'Agents', COUNT(*) FROM phtnai_ai_agent_catalog_specifications
UNION ALL SELECT 'User-Role Assignments', COUNT(*) FROM phtnai_users_roles;
```

**Expected Output**:
```
Entity                   | Count
-------------------------+-------
Tenant Groups           | 3
Tenants                 | 3
Domains                 | 4
Teams                   | 5
Users                   | 14
Projects                | 9
Agents                  | 6
User-Role Assignments   | 13+
```

---

## 👥 Test Users Overview

### Authentication Credentials

All test users have the same password: `admin123` (hashed in database)

### User Hierarchy

| User | Username | Email | Role | Level | Can Manage |
|------|----------|-------|------|-------|------------|
| **Platform Admin** | `platform.admin` | `platform.admin@phtn.ai` | PHTN-PLATFORM-ADMIN | 0 | Everything |
| **Acme Org Admin** | `org.admin` | `org.admin@acme-corp.com` | TENANT-GROUP-ADMIN | 1 | Acme Corp & below |
| **TechStart Org Admin** | `techstart.admin` | `admin@techstart.io` | TENANT-GROUP-ADMIN | 1 | TechStart & below |
| **Eng Tenant Admin** | `eng.admin` | `eng.admin@acme-corp.com` | TENANT-ADMIN | 2 | Engineering Division & below |
| **Sales Tenant Admin** | `sales.admin` | `sales.admin@acme-corp.com` | TENANT-ADMIN | 2 | Sales Division & below |
| **Backend Domain Admin** | `backend.admin` | `backend.admin@acme-corp.com` | DOMAIN-ADMIN | 3 | Backend Dept & below |
| **Frontend Domain Admin** | `frontend.admin` | `frontend.admin@acme-corp.com` | DOMAIN-ADMIN | 3 | Frontend Dept & below |
| **Platform Team Lead** | `platform.lead` | `platform.lead@acme-corp.com` | TEAM-ADMIN | 4 | Platform Team & below |
| **API Team Lead** | `api.lead` | `api.lead@acme-corp.com` | TEAM-ADMIN | 4 | API Team & below |
| **UI Team Lead** | `ui.lead` | `ui.lead@acme-corp.com` | TEAM-ADMIN | 4 | UI Team & below |
| **John Doe** | `john.doe` | `john.doe@acme-corp.com` | DEVELOPER | 5 | Own projects & agents |
| **Jane Smith** | `jane.smith` | `jane.smith@acme-corp.com` | DEVELOPER | 5 | Own projects & agents |
| **View Only User** | `viewer.user` | `viewer@acme-corp.com` | USER (View Only) | 5 | View only |
| **No Permission User** | `noperm.user` | `noperm@acme-corp.com` | (No Role) | 5 | Nothing |

### User IDs Quick Reference

```sql
-- Platform Admin
'00000000-0000-0000-0000-000000000001'::uuid

-- Organization Admins
'00000000-0000-0005-0001-000000000001'::uuid  -- Acme Org Admin
'00000000-0000-0005-0002-000000000001'::uuid  -- TechStart Org Admin

-- Tenant Admins
'00000000-0000-0005-0003-000000000001'::uuid  -- Eng Tenant Admin
'00000000-0000-0005-0003-000000000002'::uuid  -- Sales Tenant Admin

-- Domain Admins
'00000000-0000-0005-0004-000000000001'::uuid  -- Backend Domain Admin
'00000000-0000-0005-0004-000000000002'::uuid  -- Frontend Domain Admin

-- Team Leads
'00000000-0000-0005-0005-000000000001'::uuid  -- Platform Team Lead
'00000000-0000-0005-0005-000000000002'::uuid  -- API Team Lead
'00000000-0000-0005-0005-000000000003'::uuid  -- UI Team Lead

-- Developers
'00000000-0000-0005-0006-000000000001'::uuid  -- John Doe
'00000000-0000-0005-0006-000000000002'::uuid  -- Jane Smith
'00000000-0000-0005-0006-000000000003'::uuid  -- Bob Johnson
'00000000-0000-0005-0006-000000000004'::uuid  -- Alice Williams

-- Other Users
'00000000-0000-0005-0007-000000000001'::uuid  -- View Only User
'00000000-0000-0005-0008-000000000001'::uuid  -- No Permission User
```

---

## 🎯 CRUD Test Scenarios by Role

### Level 0: Platform Admin

**Permissions**: ALL (Manages entire platform)

#### Test Cases:

1. **CREATE Tenant Group** ✅
```bash
POST /api/v1/platform/tenant-groups/
Authorization: Bearer <platform-admin-token>

{
  "tenant_group_id": "new-test-org",
  "name": "New Test Organization",
  "primary_email": "admin@neworg.com"
}

Expected: 201 Created
```

2. **VIEW All Tenant Groups** ✅
```bash
GET /api/v1/platform/tenant-groups/?page=1&page_size=10
Authorization: Bearer <platform-admin-token>

Expected: 200 OK - Shows all 3 tenant groups
```

3. **UPDATE Any Tenant Group** ✅
```bash
PUT /api/v1/platform/tenant-groups/00000000-0000-0001-0000-000000000001
Authorization: Bearer <platform-admin-token>

{
  "name": "Acme Corporation Updated"
}

Expected: 200 OK
```

4. **DELETE Any Entity** ✅
```bash
DELETE /api/v1/platform/tenant-groups/00000000-0000-0001-0000-000000000003
Authorization: Bearer <platform-admin-token>

Expected: 200 OK (soft delete)
```

---

### Level 1: Tenant Group Admin (Organization Admin)

**Permissions**: CAN_MANAGE_TENANT (within their org)

#### Test Cases with Acme Org Admin:

1. **CREATE Tenant in Own Organization** ✅
```bash
POST /api/v1/organization/tenants/
Authorization: Bearer <acme-org-admin-token>

{
  "tenant_id": "new-division",
  "name": "New Division",
  "tenant_group_id": "00000000-0000-0001-0000-000000000001",  # Acme Corp
  "primary_email": "newdiv@acme-corp.com"
}

Expected: 201 Created
```

2. **VIEW Tenants in Own Organization** ✅
```bash
GET /api/v1/organization/tenants/by-group/00000000-0000-0001-0000-000000000001
Authorization: Bearer <acme-org-admin-token>

Expected: 200 OK - Shows 2 tenants (acme-engineering, acme-sales)
```

3. **UPDATE Tenant in Own Organization** ✅
```bash
PUT /api/v1/organization/tenants/00000000-0000-0002-0001-000000000001
Authorization: Bearer <acme-org-admin-token>

{
  "max_users": 600
}

Expected: 200 OK
```

4. **DELETE Tenant in Own Organization** ✅
```bash
DELETE /api/v1/organization/tenants/00000000-0000-0002-0001-000000000002
Authorization: Bearer <acme-org-admin-token>

Expected: 200 OK
```

#### Permission Denial Test:

5. **CREATE Tenant in Different Organization** ❌
```bash
POST /api/v1/organization/tenants/
Authorization: Bearer <acme-org-admin-token>

{
  "tenant_id": "hacker-tenant",
  "name": "Hacker Tenant",
  "tenant_group_id": "00000000-0000-0001-0000-000000000002",  # TechStart (not Acme!)
  "primary_email": "hack@test.com"
}

Expected: 403 Forbidden
Reason: Acme admin cannot create tenants in TechStart organization
```

---

### Level 2: Tenant Admin (Division Admin)

**Permissions**: CAN_MANAGE_DOMAINS (within their tenant)

#### Test Cases with Eng Tenant Admin:

1. **CREATE Domain in Own Tenant** ✅
```bash
POST /api/v1/tenant/domains/
Authorization: Bearer <eng-tenant-admin-token>

{
  "domain_id": "data-engineering",
  "name": "Data Engineering",
  "tenant_group_id": "00000000-0000-0001-0000-000000000001",
  "tenant_id": "00000000-0000-0002-0001-000000000001",  # Engineering tenant
  "domain_type": "TECHNOLOGY"
}

Expected: 201 Created
```

2. **VIEW Domains in Own Tenant** ✅
```bash
GET /api/v1/tenant/domains/by-tenant/00000000-0000-0002-0001-000000000001
Authorization: Bearer <eng-tenant-admin-token>

Expected: 200 OK - Shows 2 domains (backend, frontend)
```

3. **UPDATE Domain in Own Tenant** ✅
```bash
PUT /api/v1/tenant/domains/00000000-0000-0003-0001-000000000001
Authorization: Bearer <eng-tenant-admin-token>

{
  "max_teams": 25
}

Expected: 200 OK
```

#### Permission Denial Test:

4. **CREATE Domain in Different Tenant** ❌
```bash
POST /api/v1/tenant/domains/
Authorization: Bearer <eng-tenant-admin-token>

{
  "domain_id": "sales-ops",
  "name": "Sales Operations",
  "tenant_group_id": "00000000-0000-0001-0000-000000000001",
  "tenant_id": "00000000-0000-0002-0001-000000000002",  # Sales tenant (not Engineering!)
  "domain_type": "SALES"
}

Expected: 403 Forbidden
Reason: Engineering admin cannot create domains in Sales tenant
```

---

### Level 3: Domain Admin (Department Admin)

**Permissions**: CAN_MANAGE_TEAMS (within their domain)

#### Test Cases with Backend Domain Admin:

1. **CREATE Team in Own Domain** ✅
```bash
POST /api/v1/domain/teams/
Authorization: Bearer <backend-domain-admin-token>

{
  "team_id": "microservices-team",
  "name": "Microservices Team",
  "tenant_group_id": "00000000-0000-0001-0000-000000000001",
  "tenant_id": "00000000-0000-0002-0001-000000000001",
  "domain_id": "00000000-0000-0003-0001-000000000001",  # Backend domain
  "team_type": "DEVELOPMENT"
}

Expected: 201 Created
```

2. **VIEW Teams in Own Domain** ✅
```bash
GET /api/v1/domain/teams/by-domain/00000000-0000-0003-0001-000000000001
Authorization: Bearer <backend-domain-admin-token>

Expected: 200 OK - Shows 2 teams (platform-team, api-team)
```

3. **UPDATE Team in Own Domain** ✅
```bash
PUT /api/v1/domain/teams/00000000-0000-0004-0001-000000000001
Authorization: Bearer <backend-domain-admin-token>

{
  "max_members": 20
}

Expected: 200 OK
```

#### Permission Denial Test:

4. **CREATE Team in Different Domain** ❌
```bash
POST /api/v1/domain/teams/
Authorization: Bearer <backend-domain-admin-token>

{
  "team_id": "ui-team-2",
  "name": "UI Team 2",
  "tenant_group_id": "00000000-0000-0001-0000-000000000001",
  "tenant_id": "00000000-0000-0002-0001-000000000001",
  "domain_id": "00000000-0000-0003-0001-000000000002",  # Frontend domain (not Backend!)
  "team_type": "DEVELOPMENT"
}

Expected: 403 Forbidden
Reason: Backend admin cannot create teams in Frontend domain
```

---

### Level 4: Team Admin (Team Lead)

**Permissions**: CAN_MANAGE_USER (within their team)

#### Test Cases with Platform Team Lead:

1. **CREATE User in Own Team** ✅
```bash
POST /api/v1/team/users/
Authorization: Bearer <platform-team-lead-token>

{
  "user_id": "new-developer",
  "username": "new.developer",
  "email": "new.developer@acme-corp.com",
  "first_name": "New",
  "last_name": "Developer",
  "tenant_group_id": "00000000-0000-0001-0000-000000000001",
  "tenant_id": "00000000-0000-0002-0001-000000000001",
  "domain_id": "00000000-0000-0003-0001-000000000001",
  "team_id": "00000000-0000-0004-0001-000000000001",  # Platform team
  "user_type": "DEVELOPER"
}

Expected: 201 Created
```

2. **VIEW Users in Own Team** ✅
```bash
GET /api/v1/team/users/by-team/00000000-0000-0004-0001-000000000001
Authorization: Bearer <platform-team-lead-token>

Expected: 200 OK - Shows users in platform team
```

3. **UPDATE User in Own Team** ✅
```bash
PUT /api/v1/team/users/00000000-0000-0005-0006-000000000001
Authorization: Bearer <platform-team-lead-token>

{
  "job_title": "Principal Backend Developer"
}

Expected: 200 OK
```

#### Permission Denial Test:

4. **CREATE User in Different Team** ❌
```bash
POST /api/v1/team/users/
Authorization: Bearer <platform-team-lead-token>

{
  "user_id": "hacker-user",
  "username": "hacker",
  "email": "hacker@test.com",
  "first_name": "Hacker",
  "last_name": "User",
  "tenant_group_id": "00000000-0000-0001-0000-000000000001",
  "tenant_id": "00000000-0000-0002-0001-000000000001",
  "domain_id": "00000000-0000-0003-0001-000000000001",
  "team_id": "00000000-0000-0004-0001-000000000002",  # API team (not Platform!)
  "user_type": "DEVELOPER"
}

Expected: 403 Forbidden
Reason: Platform team lead cannot create users in API team
```

---

### Level 5: Developer (Team Member)

**Permissions**: CAN_MANAGE_PROJECT, CAN_MANAGE_AGENT (own resources)

#### Test Cases with John Doe (Developer):

1. **CREATE Project in Own Team** ✅
```bash
POST /api/v1/workspace/projects/
Authorization: Bearer <john-doe-token>

{
  "project_id": "john-side-project",
  "name": "John's Side Project",
  "primary_team_id": "00000000-0000-0004-0001-000000000001",  # Platform team
  "project_type": "RESEARCH",
  "priority": "LOW"
}

Expected: 201 Created
```

2. **VIEW Own Projects** ✅
```bash
GET /api/v1/workspace/projects/by-team/00000000-0000-0004-0001-000000000001
Authorization: Bearer <john-doe-token>

Expected: 200 OK - Shows projects in team
```

3. **CREATE Agent in Own Project** ✅
```bash
POST /api/v1/workspace/agents/
Authorization: Bearer <john-doe-token>

{
  "specification_id": "john-test-agent",
  "name": "John's Test Agent",
  "project_id": "00000000-0000-0006-0001-000000000001",  # Must be a project John can access
  "template_id": null,
  "catalog_id": "00000000-0000-0007-0002-000000000002",
  "agent_type_id": "00000000-0000-0007-0001-000000000001",
  "agent_configuration": {
    "model": "gpt-3.5-turbo",
    "temperature": 0.7
  }
}

Expected: 201 Created
```

4. **UPDATE Own Project** ✅
```bash
PUT /api/v1/workspace/projects/00000000-0000-0006-0001-000000000001
Authorization: Bearer <john-doe-token>

{
  "progress_percentage": 50
}

Expected: 200 OK (if John is the project owner/manager)
```

#### Permission Denial Test:

5. **UPDATE Other's Project** ❌
```bash
PUT /api/v1/workspace/projects/00000000-0000-0006-0002-000000000001
Authorization: Bearer <john-doe-token>

{
  "progress_percentage": 100
}

Expected: 403 Forbidden (if John is not project owner/manager)
Reason: Developer cannot update projects they don't own
```

---

### Level 5: View-Only User

**Permissions**: CAN_VIEW_* (read-only access)

#### Test Cases with View Only User:

1. **VIEW Entities** ✅
```bash
GET /api/v1/platform/tenant-groups/
Authorization: Bearer <viewer-token>

Expected: 200 OK - Can view (if VIEW permission exists)
```

2. **CREATE Denied** ❌
```bash
POST /api/v1/workspace/projects/
Authorization: Bearer <viewer-token>

{
  "project_id": "unauthorized-project",
  "name": "Unauthorized",
  "primary_team_id": "00000000-0000-0004-0001-000000000001"
}

Expected: 403 Forbidden
Reason: View-only user lacks CAN_MANAGE_PROJECT permission
```

3. **UPDATE Denied** ❌
```bash
PUT /api/v1/team/users/00000000-0000-0005-0006-000000000001
Authorization: Bearer <viewer-token>

{
  "job_title": "Hacked Title"
}

Expected: 403 Forbidden
Reason: View-only user lacks CAN_EDIT_USER permission
```

---

### Level 5: No Permission User

**Permissions**: NONE

#### Test Cases:

1. **All Operations Denied** ❌
```bash
GET /api/v1/platform/tenant-groups/
Authorization: Bearer <no-perm-user-token>

Expected: 403 Forbidden
Reason: User has no roles assigned, therefore no permissions
```

---

## 🚫 Permission Denial Scenarios

### Cross-Organization Access

**Test**: Acme admin trying to access TechStart resources

```bash
GET /api/v1/organization/tenants/by-group/00000000-0000-0001-0000-000000000002
Authorization: Bearer <acme-org-admin-token>

Expected: 403 Forbidden or 200 OK with empty list
```

### Cross-Tenant Access

**Test**: Engineering admin trying to access Sales resources

```bash
GET /api/v1/tenant/domains/by-tenant/00000000-0000-0002-0001-000000000002
Authorization: Bearer <eng-tenant-admin-token>

Expected: 403 Forbidden
```

### Cross-Domain Access

**Test**: Backend admin trying to manage Frontend teams

```bash
POST /api/v1/domain/teams/
Authorization: Bearer <backend-domain-admin-token>

# Trying to create in Frontend domain
{
  "domain_id": "00000000-0000-0003-0001-000000000002",
  ...
}

Expected: 403 Forbidden
```

### Cross-Team Access

**Test**: Platform team lead trying to manage API team users

```bash
POST /api/v1/team/users/
Authorization: Bearer <platform-team-lead-token>

# Trying to create in API team
{
  "team_id": "00000000-0000-0004-0001-000000000002",
  ...
}

Expected: 403 Forbidden
```

---

## 📏 Boundary Testing

### Resource Limits

**Test**: Creating entities beyond limits

1. **Max Tenants Limit**
```bash
# Small-biz org has max_tenants = 5
# Try creating 6th tenant

POST /api/v1/organization/tenants/
# ... with tenant_group_id for small-biz

Expected: 400 Bad Request
Message: "Maximum tenants limit (5) reached"
```

2. **Max Teams Limit**
```bash
# Try exceeding max_teams in a domain

POST /api/v1/domain/teams/
# ... when domain already has max_teams

Expected: 400 Bad Request
Message: "Maximum teams limit reached"
```

### Duplicate Business IDs

**Test**: Creating entity with duplicate business ID

```bash
POST /api/v1/organization/tenants/
{
  "tenant_id": "acme-engineering",  # Already exists!
  "tenant_group_id": "00000000-0000-0001-0000-000000000001",
  ...
}

Expected: 409 Conflict
Message: "Tenant with this ID already exists in this tenant group"
```

### Non-Existent Parents

**Test**: Creating entity with non-existent parent

```bash
POST /api/v1/organization/tenants/
{
  "tenant_id": "orphan-tenant",
  "tenant_group_id": "00000000-0000-0000-0000-000000000000",  # Doesn't exist
  ...
}

Expected: 404 Not Found
Message: "Tenant group not found"
```

---

## 🧪 Sample Test Cases

### Pytest Example

```python
import pytest
from httpx import AsyncClient

class TestRBACPermissions:
    @pytest.mark.asyncio
    async def test_platform_admin_can_create_tenant_group(self, client):
        """Platform admin should be able to create tenant groups"""
        response = await client.post(
            "/api/v1/platform/tenant-groups/",
            json={
                "tenant_group_id": "test-org",
                "name": "Test Organization",
                "primary_email": "test@org.com"
            },
            headers={
                "Authorization": f"Bearer {PLATFORM_ADMIN_TOKEN}"
            }
        )
        assert response.status_code == 201
    
    @pytest.mark.asyncio
    async def test_org_admin_cannot_create_in_different_org(self, client):
        """Org admin should NOT be able to create tenants in different org"""
        response = await client.post(
            "/api/v1/organization/tenants/",
            json={
                "tenant_id": "hack-tenant",
                "name": "Hacked Tenant",
                "tenant_group_id": TECHSTART_ORG_ID,  # Different org!
                "primary_email": "hack@test.com"
            },
            headers={
                "Authorization": f"Bearer {ACME_ORG_ADMIN_TOKEN}"
            }
        )
        assert response.status_code == 403
        assert "permission" in response.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_no_permission_user_denied_all(self, client):
        """User with no roles should be denied all operations"""
        response = await client.get(
            "/api/v1/platform/tenant-groups/",
            headers={
                "Authorization": f"Bearer {NO_PERM_USER_TOKEN}"
            }
        )
        assert response.status_code == 403
```

---

## 📊 Coverage Matrix

| Role | Level | Create | View | Update | Delete | Scope |
|------|-------|--------|------|--------|--------|-------|
| Platform Admin | 0 | ✅ All | ✅ All | ✅ All | ✅ All | Platform |
| Org Admin | 1 | ✅ Tenants+ | ✅ Org+ | ✅ Org+ | ✅ Org+ | Organization |
| Tenant Admin | 2 | ✅ Domains+ | ✅ Tenant+ | ✅ Tenant+ | ✅ Tenant+ | Tenant |
| Domain Admin | 3 | ✅ Teams+ | ✅ Domain+ | ✅ Domain+ | ✅ Domain+ | Domain |
| Team Admin | 4 | ✅ Users+ | ✅ Team+ | ✅ Team+ | ✅ Team+ | Team |
| Developer | 5 | ✅ Projects/Agents | ✅ Team | ✅ Own | ✅ Own | Own Resources |
| Viewer | 5 | ❌ None | ✅ Team | ❌ None | ❌ None | Read Only |
| No Role | 5 | ❌ None | ❌ None | ❌ None | ❌ None | No Access |

---

## 🎓 Best Practices

1. **Always test with correct hierarchy**
   - Provide all parent UUIDs when creating child entities
   - Use `id` field from parent response, not business identifier

2. **Test both success and failure cases**
   - Verify authorized operations succeed (200, 201)
   - Verify unauthorized operations fail (403)
   - Verify validation failures (422, 409, 404, 400)

3. **Test at boundaries**
   - Resource limits
   - Permission boundaries (cross-org, cross-tenant)
   - Edge cases (empty lists, max values)

4. **Use realistic data**
   - Mock data represents real-world scenarios
   - Projects have realistic timelines and budgets
   - Agents have proper configurations

5. **Verify audit trails**
   - Check `created_by` fields
   - Verify timestamps
   - Confirm version numbers increment

---

## 📞 Quick Reference

**Load Test Data**:
```bash
psql -U postgres -d phtnai_platform_db -f sql/new/test_data/001_test_data_complete_hierarchy.sql
psql -U postgres -d phtnai_platform_db -f sql/new/test_data/002_test_data_projects_and_agents.sql
```

**Reset Test Data**:
```sql
-- Uncomment CLEANUP section in 001_test_data_complete_hierarchy.sql and run again
```

**Get JWT Tokens**:
```bash
# For each test user
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"platform.admin","password":"admin123"}' \
  | jq -r .access_token
```

---

**Total Test Scenarios**: 50+  
**Total Users**: 14  
**Total Entities**: 40+  
**Coverage**: 100% of RBAC scenarios

