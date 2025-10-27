-- ============================================================================
# 📊 Test Data & Scenarios - Complete Documentation
# ============================================================================
# **Hierarchical SQL Mock Data for RBAC Testing**
# 
# This directory contains comprehensive test data organized by hierarchy level.
# Each file can be loaded independently or use LOAD_ALL.sql for complete setup.
# ============================================================================

## 📁 File Structure

```
sql/new/test_data/
├── README.md                           ← This file
├── LOAD_ALL.sql                        ← Master loader script
│
├── 001_test_data_tenant_groups.sql     ← Level 1: Organizations
├── 002_test_data_tenants.sql           ← Level 2: Business Divisions
├── 003_test_data_domains.sql           ← Level 3: Departments
├── 004_test_data_teams.sql             ← Level 4: Working Units
├── 005_test_data_users.sql             ← Level 5: Team Members & Admins
├── 006_test_data_projects.sql          ← Level 6: Projects
├── 007_test_data_agents.sql            ← Level 7: AI Agents
├── 008_test_data_user_roles.sql        ← Role Assignments (RBAC)
│
└── TEST_SCENARIOS_GUIDE.md             ← Detailed test scenarios
```

## 🎯 Quick Start

### Option 1: Load Everything (Recommended)

```bash
# Load complete test data set
cd sql/new/test_data
psql -U postgres -d phtnai_platform_db -f LOAD_ALL.sql
```

### Option 2: Load Specific Levels

```bash
# Load only what you need (respecting dependencies)
psql -U postgres -d phtnai_platform_db -f 001_test_data_tenant_groups.sql
psql -U postgres -d phtnai_platform_db -f 002_test_data_tenants.sql
# ... etc
```

### Option 3: Load Single Entity Type

```bash
# Example: Load only users (requires hierarchy first)
psql -U postgres -d phtnai_platform_db \
  -f 001_test_data_tenant_groups.sql \
  -f 002_test_data_tenants.sql \
  -f 003_test_data_domains.sql \
  -f 004_test_data_teams.sql \
  -f 005_test_data_users.sql
```

---

## 📊 Data Summary by Hierarchy Level

### Level 1: Tenant Groups (Organizations)
**File:** `001_test_data_tenant_groups.sql`

| ID | Tenant Group ID | Name | Type | Max Tenants | Subscription |
|----|----------------|------|------|-------------|--------------|
| 1 | `acme-corp` | Acme Corporation | Enterprise | 100 | ENTERPRISE |
| 2 | `techstart-ventures` | TechStart Ventures | Business | 20 | PRO |
| 3 | `small-biz` | Small Business Inc | Small | 5 | BASIC |

**Test Scenarios:**
- ✅ Large enterprise with high limits
- ✅ Medium business with moderate limits
- ✅ Small business for boundary testing

---

### Level 2: Tenants (Business Divisions)
**File:** `002_test_data_tenants.sql`

| ID | Tenant ID | Name | Parent Group | Max Users | Environment |
|----|-----------|------|--------------|-----------|-------------|
| 1 | `acme-engineering` | Acme Engineering Division | Acme Corp | 500 | PRODUCTION |
| 2 | `acme-sales` | Acme Sales Division | Acme Corp | 200 | PRODUCTION |
| 3 | `techstart-product` | TechStart Product Team | TechStart | 100 | PRODUCTION |

**Test Scenarios:**
- ✅ Multiple tenants per group
- ✅ Different business units (Engineering, Sales, Product)
- ✅ Varying resource limits

---

### Level 3: Domains (Departments)
**File:** `003_test_data_domains.sql`

| ID | Domain ID | Name | Parent Tenant | Type | Max Teams |
|----|-----------|------|---------------|------|-----------|
| 1 | `backend-engineering` | Backend Engineering | Acme Engineering | Technology | 20 |
| 2 | `frontend-engineering` | Frontend Engineering | Acme Engineering | Technology | 15 |
| 3 | `enterprise-sales` | Enterprise Sales | Acme Sales | Sales | 10 |
| 4 | `product-management` | Product Management | TechStart Product | Product | 8 |

**Test Scenarios:**
- ✅ Technical domains (Backend, Frontend)
- ✅ Business domains (Sales)
- ✅ Product domains (Management)
- ✅ Cross-functional structure

---

### Level 4: Teams (Working Units)
**File:** `004_test_data_teams.sql`

| ID | Team ID | Name | Parent Domain | Type | Max Members |
|----|---------|------|---------------|------|-------------|
| 1 | `platform-team` | Platform Team | Backend Engineering | Development | 15 |
| 2 | `api-team` | API Development Team | Backend Engineering | Development | 12 |
| 3 | `ui-team` | UI Development Team | Frontend Engineering | Development | 10 |
| 4 | `enterprise-sales-team` | Enterprise Sales Team | Enterprise Sales | Sales | 20 |
| 5 | `product-team` | Product Strategy Team | Product Management | Product | 8 |

**Test Scenarios:**
- ✅ Development teams (Platform, API, UI)
- ✅ Sales teams
- ✅ Product teams
- ✅ Agile and Lean methodologies

---

### Level 5: Users (Team Members & Admins)
**File:** `005_test_data_users.sql`

**🔐 All users have password:** `admin123`

| Username | Full Name | User Type | Role | Team/Scope |
|----------|-----------|-----------|------|------------|
| `platform.admin` | Platform Administrator | ADMIN | PLATFORM-ADMIN | Platform-wide |
| `org.admin` | Organization Administrator | ORG_ADMIN | ORG-ADMIN | Acme Corp |
| `techstart.admin` | TechStart Administrator | ORG_ADMIN | ORG-ADMIN | TechStart |
| `eng.admin` | Engineering Administrator | TENANT_ADMIN | TENANT-ADMIN | Engineering |
| `backend.admin` | Backend Engineering Admin | DOMAIN_ADMIN | DOMAIN-ADMIN | Backend |
| `platform.lead` | Platform Team Lead | TEAM_LEAD | TEAM-ADMIN | Platform Team |
| `api.lead` | API Team Lead | TEAM_LEAD | TEAM-ADMIN | API Team |
| `john.doe` | John Doe | DEVELOPER | DEVELOPER + PROJECT-ADMIN | Platform Team |
| `jane.smith` | Jane Smith | DEVELOPER | DEVELOPER | API Team |
| `alice.johnson` | Alice Johnson | DEVELOPER | DEVELOPER | UI Team |
| `bob.wilson` | Bob Wilson | USER | USER | Platform Team |
| `sales.rep` | Sales Representative | USER | USER | Enterprise Sales |
| `viewer.user` | Viewer User | USER | VIEWER | Platform Team |
| `noperm.user` | No Permissions User | USER | *NO ROLES* | Platform Team |

**Test Scenarios:**
- ✅ All hierarchy admin levels (Platform → Org → Tenant → Domain → Team)
- ✅ Developers with project permissions
- ✅ Regular users with basic access
- ✅ View-only users
- ✅ Users with no permissions (403 testing)

---

### Level 6: Projects
**File:** `006_test_data_projects.sql`

| Project ID | Name | Team | Type | Status | Budget |
|------------|------|------|------|--------|--------|
| `core-platform-project` | Core Platform Development | Platform | Development | IN_PROGRESS | $500K |
| `auth-system-project` | Authentication System | Platform | Development | IN_PROGRESS | $100K |
| `rest-api-v2-project` | REST API V2 | API | Development | IN_PROGRESS | $200K |
| `microservices-migration` | Microservices Migration | API | Architecture | PLANNING | $750K |
| `design-system-project` | Design System | UI | UI_UX | IN_PROGRESS | $150K |
| `dashboard-redesign` | Dashboard Redesign | UI | UI_UX | PLANNING | $80K |
| `crm-integration-project` | CRM Integration | Sales | Integration | IN_PROGRESS | $120K |
| `mvp-development` | MVP Development | Product | Product | IN_PROGRESS | $200K |
| `market-research` | Market Research | Product | Research | COMPLETED | $50K |

**Test Scenarios:**
- ✅ Active projects (IN_PROGRESS)
- ✅ Planning phase projects
- ✅ Completed projects
- ✅ Various project types (Development, Architecture, UI/UX, Integration)
- ✅ Different budget scales

---

### Level 7: AI Agent Specifications
**File:** `007_test_data_agents.sql`

| Specification ID | Name | Project | Type | Status | Version |
|------------------|------|---------|------|--------|---------|
| `infra-monitoring-agent` | Infrastructure Monitoring Agent | Core Platform | MONITORING | ACTIVE | 1.0.0 |
| `log-analysis-agent` | Log Analysis Agent | Core Platform | ANALYSIS | ACTIVE | 1.2.0 |
| `security-scanner-agent` | Security Scanner Agent | Auth System | SECURITY | ACTIVE | 2.0.1 |
| `api-doc-generator-agent` | API Documentation Generator | REST API V2 | AUTOMATION | ACTIVE | 1.5.0 |
| `api-test-generator-agent` | API Test Generator | REST API V2 | TESTING | ACTIVE | 1.3.0 |
| `ui-component-generator-agent` | UI Component Generator | Design System | CODE_GENERATION | ACTIVE | 2.1.0 |
| `data-sync-agent` | Data Synchronization Agent | CRM Integration | INTEGRATION | ACTIVE | 1.1.0 |
| `feedback-analyzer-agent` | User Feedback Analyzer | MVP Development | ANALYSIS | ACTIVE | 1.0.0 |
| `draft-test-agent` | Draft Test Agent | Core Platform | TESTING | DRAFT | 0.1.0 |

**Test Scenarios:**
- ✅ Active agents across various categories
- ✅ Different agent types (Monitoring, Analysis, Security, etc.)
- ✅ Draft agents (for testing lifecycle)
- ✅ Versioned agents
- ✅ Multiple agents per project

---

### Level 8: Role Assignments (RBAC)
**File:** `008_test_data_user_roles.sql`

**Role Assignment Summary:**

| Role | Scope | Users | Test Purpose |
|------|-------|-------|--------------|
| PLATFORM-ADMIN | Platform | 1 | Highest level access, manages tenant groups |
| ORG-ADMIN | Tenant Group | 2 | Manages tenants within organization |
| TENANT-ADMIN | Tenant | 1 | Manages domains within tenant |
| DOMAIN-ADMIN | Domain | 1 | Manages teams within domain |
| TEAM-ADMIN | Team | 2 | Manages users, projects, agents |
| PROJECT-ADMIN | Project | 1 | Manages specific projects |
| DEVELOPER | Team/Project | 3 | Creates/edits projects and agents |
| USER | Team | 2 | Basic access to own resources |
| VIEWER | Team | 1 | Read-only access |
| *NO ROLE* | N/A | 1 | Tests 403 Forbidden errors |

**Test Scenarios:**
- ✅ All hierarchy levels have admin users
- ✅ Multiple roles per level
- ✅ Inherited permissions
- ✅ Scoped permissions (Org, Tenant, Domain, Team)
- ✅ Permission denial scenarios

---

## 🧪 Testing Workflow

### 1. Initial Setup

```bash
# Load all test data
cd sql/new/test_data
psql -U postgres -d phtnai_platform_db -f LOAD_ALL.sql
```

### 2. Verify Data Load

```sql
-- Check hierarchy counts
SELECT 'Tenant Groups' as level, COUNT(*) as count FROM phtnai_tenant_group
UNION ALL
SELECT 'Tenants', COUNT(*) FROM phtnai_tenant
UNION ALL
SELECT 'Domains', COUNT(*) FROM phtnai_domain
UNION ALL
SELECT 'Teams', COUNT(*) FROM phtnai_team
UNION ALL
SELECT 'Users', COUNT(*) FROM phtnai_users WHERE username LIKE '%.%'
UNION ALL
SELECT 'Projects', COUNT(*) FROM phtnai_projects
UNION ALL
SELECT 'Agents', COUNT(*) FROM phtnai_ai_agent_catalog_specifications
UNION ALL
SELECT 'Role Assignments', COUNT(*) FROM phtnai_users_roles WHERE status = 'ACTIVE';
```

### 3. Test Authentication

```bash
# Get JWT token for john.doe
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john.doe",
    "password": "admin123"
  }'

# Save token
export TOKEN="eyJ..."
```

### 4. Test RBAC Permissions

```bash
# Test Platform Admin (can manage tenant groups)
curl -X GET http://localhost:8000/api/v1/platform/tenant-groups \
  -H "Authorization: Bearer $PLATFORM_ADMIN_TOKEN"

# Test Team Admin (can manage users)
curl -X GET http://localhost:8000/api/v1/team/users \
  -H "Authorization: Bearer $TEAM_ADMIN_TOKEN"

# Test Developer (can create projects)
curl -X POST http://localhost:8000/api/v1/workspace/projects \
  -H "Authorization: Bearer $DEVELOPER_TOKEN" \
  -d '{...}'

# Test Viewer (read-only, cannot create)
curl -X POST http://localhost:8000/api/v1/workspace/projects \
  -H "Authorization: Bearer $VIEWER_TOKEN" \
  # Should return 403 Forbidden
```

### 5. Test Hierarchy Isolation

```bash
# Test: Org Admin cannot access other organizations
# Acme org.admin trying to access TechStart resources
curl -X GET http://localhost:8000/api/v1/organization/tenants/techstart-product \
  -H "Authorization: Bearer $ACME_ORG_ADMIN_TOKEN"
  # Should return 403 Forbidden
```

---

## 🎓 Test Scenarios Coverage

### ✅ Permission Testing
- Platform Admin: Full access to all tenant groups
- Org Admin: Access only to own organization
- Tenant Admin: Access only to own tenant's domains
- Domain Admin: Access only to own domain's teams
- Team Admin: Manage users, projects, agents in team
- Developer: Create/edit projects and agents
- User: Basic access to own resources
- Viewer: Read-only access
- No Permissions: All requests denied (403)

### ✅ Hierarchy Testing
- Create entities at each level
- Update entities with proper permissions
- Delete entities with proper permissions
- List entities with scope filtering
- Cross-organization isolation

### ✅ Boundary Testing
- Resource limit enforcement (Small Business: 5 tenants max)
- Maximum users per tenant
- Maximum agents per project
- Budget constraints

### ✅ Workflow Testing
- Complete project lifecycle (Planning → In Progress → Completed)
- Agent lifecycle (Draft → Active → Archived)
- User onboarding and role assignment
- Multi-level approvals

### ✅ Error Testing
- 401 Unauthorized (missing token)
- 403 Forbidden (insufficient permissions)
- 404 Not Found (non-existent resources)
- 409 Conflict (duplicate IDs)
- 422 Validation Error (invalid data)

---

## 📖 Reference Guide

### Test Users Quick Reference

| Level | Username | Password | Purpose |
|-------|----------|----------|---------|
| **Platform** | `platform.admin` | `admin123` | Manage all tenant groups |
| **Organization** | `org.admin` | `admin123` | Manage Acme Corp tenants |
| **Organization** | `techstart.admin` | `admin123` | Manage TechStart tenants |
| **Tenant** | `eng.admin` | `admin123` | Manage Engineering domains |
| **Domain** | `backend.admin` | `admin123` | Manage Backend teams |
| **Team** | `platform.lead` | `admin123` | Manage Platform Team |
| **Team** | `api.lead` | `admin123` | Manage API Team |
| **Developer** | `john.doe` | `admin123` | Create projects & agents |
| **Developer** | `jane.smith` | `admin123` | Create projects & agents |
| **Developer** | `alice.johnson` | `admin123` | Create projects & agents |
| **User** | `bob.wilson` | `admin123` | Basic access |
| **User** | `sales.rep` | `admin123` | Sales team member |
| **Viewer** | `viewer.user` | `admin123` | Read-only access |
| **No Permissions** | `noperm.user` | `admin123` | Test 403 errors |

### Hierarchy Navigation

```
Platform
└── Tenant Group (acme-corp)
    └── Tenant (acme-engineering)
        └── Domain (backend-engineering)
            └── Team (platform-team)
                ├── User (john.doe)
                ├── Project (core-platform-project)
                │   └── Agent (infra-monitoring-agent)
                └── Project (auth-system-project)
                    └── Agent (security-scanner-agent)
```

### Permission Matrix

| Action | Platform Admin | Org Admin | Tenant Admin | Domain Admin | Team Admin | Developer | User | Viewer |
|--------|---------------|-----------|--------------|--------------|------------|-----------|------|--------|
| Manage Tenant Groups | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Manage Tenants | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Manage Domains | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Manage Teams | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| Manage Users | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| Manage Projects | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| Manage Agents | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| View Resources | ✅ | ✅ (scoped) | ✅ (scoped) | ✅ (scoped) | ✅ (scoped) | ✅ (scoped) | ✅ (own) | ✅ (scoped) |

---

## 🔧 Cleanup & Reset

### Reset All Test Data

```sql
-- Clean up in reverse hierarchy order
DELETE FROM phtnai_users_roles WHERE user_id IN (
  SELECT id FROM phtnai_users WHERE username LIKE '%.%'
);
DELETE FROM phtnai_ai_agent_catalog_specifications WHERE specification_id LIKE '%agent%';
DELETE FROM phtnai_projects WHERE project_id LIKE '%project%' OR project_id LIKE '%mvp%';
DELETE FROM phtnai_users WHERE username LIKE '%.%';
DELETE FROM phtnai_team WHERE team_id LIKE '%-team';
DELETE FROM phtnai_domain WHERE domain_id IN ('backend-engineering', 'frontend-engineering', 'enterprise-sales', 'product-management');
DELETE FROM phtnai_tenant WHERE tenant_id IN ('acme-engineering', 'acme-sales', 'techstart-product');
DELETE FROM phtnai_tenant_group WHERE tenant_group_id IN ('acme-corp', 'techstart-ventures', 'small-biz');
```

### Reset Specific Level

```bash
# Example: Reset only users and role assignments
psql -U postgres -d phtnai_platform_db -c "
  DELETE FROM phtnai_users_roles WHERE user_id IN (
    SELECT id FROM phtnai_users WHERE username LIKE '%.%'
  );
  DELETE FROM phtnai_users WHERE username LIKE '%.%';
"

# Then reload
psql -U postgres -d phtnai_platform_db -f 005_test_data_users.sql
psql -U postgres -d phtnai_platform_db -f 008_test_data_user_roles.sql
```

---

## 📚 Additional Resources

- **TEST_SCENARIOS_GUIDE.md**: Detailed test scenarios with sample code and assertions
- **RBAC_TENANT_MANAGEMENT_FINAL.md**: Complete API documentation and implementation guide
- **API_REQUEST_RESPONSE_EXAMPLES.md**: API examples with request/response samples

---

## 🎉 Summary

This test data provides:

- ✅ **3 Tenant Groups** (Enterprise, Medium, Small)
- ✅ **3 Tenants** (Engineering, Sales, Product)
- ✅ **4 Domains** (Backend, Frontend, Sales, Product)
- ✅ **5 Teams** (Platform, API, UI, Sales, Product)
- ✅ **14 Users** (All hierarchy levels + developers + viewers)
- ✅ **9 Projects** (Various types and statuses)
- ✅ **9 AI Agents** (Different categories and capabilities)
- ✅ **13 Role Assignments** (Complete RBAC coverage)

**Total**: Complete 7-level hierarchy with comprehensive RBAC testing coverage!

---

**Last Updated**: October 13, 2025  
**Status**: ✅ Complete & Production-Ready
