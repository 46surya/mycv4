# 🔐 PHTN AI Platform - Test Credentials

**Version:** 1.0.0  
**Last Updated:** October 26, 2025  
**Status:** **ACTIVE** - Ready for Testing  
**Environment:** Development/Testing Only

---

## 📋 Quick Navigation

- [Super Admin](#super-admin)
- [Tenant Group Admin](#tenant-group-admin)
- [Tenant Admin](#tenant-admin)
- [Domain Admins](#domain-admins)
- [Team Leads](#team-leads)
- [Developers & Engineers](#developers--engineers)
- [Other Roles](#other-roles)
- [Role Summary Table](#role-summary-table)
- [Testing Guide](#testing-guide)

---

## 🔑 Test Credentials by Role

### Super Admin

**Platform-Level Administrator** (Highest Permission Level)

| Field | Value |
|-------|-------|
| **Email/Username** | `superadmin@phtn.ai` |
| **Password** | `SuperAdmin@2024` |
| **Role** | Platform Super Administrator |
| **Scope** | PLATFORM (Level 1) |
| **Permissions** | Full platform access - All permissions |
| **Use Case** | Testing platform-wide operations, creating tenant groups |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "superadmin@phtn.ai",
    "password": "SuperAdmin@2024"
  }'
```

---

### Tenant Group Admin

**Organization-Level Administrator**

| Field | Value |
|-------|-------|
| **Email/Username** | `tg.admin@phtn.ai` |
| **Password** | `TgAdmin@2024` |
| **Role** | Tenant Platform Administrator |
| **Scope** | TENANT_GROUP (Level 2) |
| **Full Name** | Thomas Group |
| **Job Title** | Tenant Group Administrator |
| **Employee ID** | EMP-TG-001 |
| **Permissions** | Manage all tenants within the group |
| **Use Case** | Testing tenant group operations, creating tenants |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "tg.admin@phtn.ai",
    "password": "TgAdmin@2024"
  }'
```

---

### Tenant Admin

**Division-Level Administrator**

| Field | Value |
|-------|-------|
| **Email/Username** | `tenant.admin@phtn.ai` |
| **Password** | `TenantAdmin@2024` |
| **Role** | Tenant Administrator |
| **Scope** | TENANT (Level 3) |
| **Full Name** | Teresa Nguyen |
| **Job Title** | Tenant Administrator |
| **Employee ID** | EMP-T-001 |
| **Permissions** | Manage all resources within the tenant |
| **Use Case** | Testing tenant operations, creating domains |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "tenant.admin@phtn.ai",
    "password": "TenantAdmin@2024"
  }'
```

---

## Domain Admins

**Department-Level Administrators**

### 1. Engineering Domain Admin

| Field | Value |
|-------|-------|
| **Email/Username** | `eng.admin@phtn.ai` |
| **Password** | `EngAdmin@2024` |
| **Role** | Domain Administrator |
| **Scope** | DOMAIN (Level 4) - Engineering |
| **Full Name** | Emma Johnson |
| **Job Title** | VP Engineering |
| **Employee ID** | EMP-ENG-001 |
| **Team** | Backend Engineering |
| **Permissions** | Manage all Engineering domain resources |
| **Use Case** | Testing domain operations, creating teams in Engineering |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "eng.admin@phtn.ai",
    "password": "EngAdmin@2024"
  }'
```

---

### 2. Sales Domain Admin

| Field | Value |
|-------|-------|
| **Email/Username** | `sales.admin@phtn.ai` |
| **Password** | `SalesAdmin@2024` |
| **Role** | Domain Administrator |
| **Scope** | DOMAIN (Level 4) - Sales |
| **Full Name** | Sarah Martinez |
| **Job Title** | VP Sales |
| **Employee ID** | EMP-SALES-001 |
| **Team** | Enterprise Sales |
| **Permissions** | Manage all Sales domain resources |
| **Use Case** | Testing domain operations, creating teams in Sales |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "sales.admin@phtn.ai",
    "password": "SalesAdmin@2024"
  }'
```

---

### 3. Finance Domain Admin

| Field | Value |
|-------|-------|
| **Email/Username** | `fin.admin@phtn.ai` |
| **Password** | `FinAdmin@2024` |
| **Role** | Domain Administrator + FinOps Account Admin |
| **Scope** | DOMAIN (Level 4) - Finance |
| **Full Name** | Frank Chen |
| **Job Title** | VP Finance & CFO |
| **Employee ID** | EMP-FIN-001 |
| **Team** | Accounting |
| **Permissions** | Manage Finance domain + Financial operations & cost management |
| **Use Case** | Testing finance domain operations, FinOps features |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "fin.admin@phtn.ai",
    "password": "FinAdmin@2024"
  }'
```

---

## Team Leads

**Team-Level Administrators**

### 1. Backend Team Lead

| Field | Value |
|-------|-------|
| **Email/Username** | `backend.lead@phtn.ai` |
| **Password** | `BackendLead@2024` |
| **Role** | Team Administrator |
| **Scope** | TEAM (Level 5) - Backend Engineering |
| **Full Name** | Brian Kumar |
| **Job Title** | Backend Team Lead |
| **Employee ID** | EMP-BACK-001 |
| **Team** | Backend Engineering |
| **Domain** | Engineering |
| **Permissions** | Manage Backend team members and projects |
| **Use Case** | Testing team operations, adding team members |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "backend.lead@phtn.ai",
    "password": "BackendLead@2024"
  }'
```

---

### 2. Frontend Team Lead

| Field | Value |
|-------|-------|
| **Email/Username** | `frontend.lead@phtn.ai` |
| **Password** | `FrontendLead@2024` |
| **Role** | Team Administrator |
| **Scope** | TEAM (Level 5) - Frontend Engineering |
| **Full Name** | Fiona Williams |
| **Job Title** | Frontend Team Lead |
| **Employee ID** | EMP-FRONT-001 |
| **Team** | Frontend Engineering |
| **Domain** | Engineering |
| **Permissions** | Manage Frontend team members and projects |
| **Use Case** | Testing team operations, frontend-specific features |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "frontend.lead@phtn.ai",
    "password": "FrontendLead@2024"
  }'
```

---

### 3. AI/ML Team Lead

| Field | Value |
|-------|-------|
| **Email/Username** | `aiml.lead@phtn.ai` |
| **Password** | `AimlLead@2024` |
| **Role** | Team Administrator + Agent Architect |
| **Scope** | TEAM (Level 5) - AI/ML Engineering |
| **Full Name** | Alice Zhang |
| **Job Title** | AI/ML Team Lead & Chief AI Architect |
| **Employee ID** | EMP-AIML-001 |
| **Team** | AI/ML Engineering |
| **Domain** | Engineering |
| **Permissions** | Manage AI/ML team + Design and architect AI agents |
| **Use Case** | Testing AI agent features, AI/ML specific operations |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "aiml.lead@phtn.ai",
    "password": "AimlLead@2024"
  }'
```

---

## Developers & Engineers

**Individual Contributors**

### 1. Backend Developer (Senior)

| Field | Value |
|-------|-------|
| **Email/Username** | `john.developer@phtn.ai` |
| **Password** | `JohnDev@2024` |
| **Role** | Agent Builder |
| **Scope** | TEAM (Backend Engineering) |
| **Full Name** | John Smith |
| **Job Title** | Senior Backend Developer |
| **Employee ID** | EMP-BACK-002 |
| **Team** | Backend Engineering |
| **Permissions** | Build and manage AI agents, develop backend services |
| **Use Case** | Testing developer workflows, agent building |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john.developer@phtn.ai",
    "password": "JohnDev@2024"
  }'
```

---

### 2. Backend Developer & Project Manager

| Field | Value |
|-------|-------|
| **Email/Username** | `jane.developer@phtn.ai` |
| **Password** | `JaneDev@2024` |
| **Role** | Project Administrator + Agent Builder |
| **Scope** | TEAM (Backend Engineering) |
| **Full Name** | Jane Doe |
| **Job Title** | Backend Developer & Project Manager |
| **Employee ID** | EMP-BACK-003 |
| **Team** | Backend Engineering |
| **Permissions** | Manage projects + Build AI agents |
| **Use Case** | Testing project management features, multi-role scenarios |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "jane.developer@phtn.ai",
    "password": "JaneDev@2024"
  }'
```

---

### 3. Frontend Developer (Senior)

| Field | Value |
|-------|-------|
| **Email/Username** | `mike.frontend@phtn.ai` |
| **Password** | `MikeFrontend@2024` |
| **Role** | Agent Builder |
| **Scope** | TEAM (Frontend Engineering) |
| **Full Name** | Mike Wilson |
| **Job Title** | Senior Frontend Developer |
| **Employee ID** | EMP-FRONT-002 |
| **Team** | Frontend Engineering |
| **Permissions** | Build AI agents, develop frontend applications |
| **Use Case** | Testing frontend integration, UI-based agent features |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "mike.frontend@phtn.ai",
    "password": "MikeFrontend@2024"
  }'
```

---

### 4. DevOps Engineer (Senior)

| Field | Value |
|-------|-------|
| **Email/Username** | `david.devops@phtn.ai` |
| **Password** | `DavidDevOps@2024` |
| **Role** | TechOps Observer Admin + AIOps Admin |
| **Scope** | TEAM (DevOps Engineering) |
| **Full Name** | David Garcia |
| **Job Title** | Senior DevOps Engineer |
| **Employee ID** | EMP-DEVOPS-001 |
| **Team** | DevOps Engineering |
| **Permissions** | Monitor tech operations + Manage AI operations infrastructure |
| **Use Case** | Testing observability features, infrastructure monitoring |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "david.devops@phtn.ai",
    "password": "DavidDevOps@2024"
  }'
```

---

### 5. AI/ML Engineer (Senior)

| Field | Value |
|-------|-------|
| **Email/Username** | `sophia.aiml@phtn.ai` |
| **Password** | `SophiaAiml@2024` |
| **Role** | Agent Architect + Agent Builder |
| **Scope** | TEAM (AI/ML Engineering) |
| **Full Name** | Sophia Lee |
| **Job Title** | Senior AI/ML Engineer |
| **Employee ID** | EMP-AIML-002 |
| **Team** | AI/ML Engineering |
| **Permissions** | Design AI architecture + Build AI agents |
| **Use Case** | Testing advanced AI features, agent architecture |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "sophia.aiml@phtn.ai",
    "password": "SophiaAiml@2024"
  }'
```

---

## Other Roles

### 1. Product Owner

| Field | Value |
|-------|-------|
| **Email/Username** | `rachel.product@phtn.ai` |
| **Password** | `RachelProduct@2024` |
| **Role** | Product Owner + Project Administrator |
| **Scope** | TEAM (Backend Engineering) |
| **Full Name** | Rachel Brown |
| **Job Title** | Product Owner |
| **Employee ID** | EMP-PROD-001 |
| **Team** | Backend Engineering |
| **Permissions** | Manage product features + Manage projects |
| **Use Case** | Testing product management features, requirements tracking |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "rachel.product@phtn.ai",
    "password": "RachelProduct@2024"
  }'
```

---

### 2. Compliance Officer

| Field | Value |
|-------|-------|
| **Email/Username** | `chris.compliance@phtn.ai` |
| **Password** | `ChrisCompliance@2024` |
| **Role** | Compliance Officer |
| **Scope** | TENANT (Organization-wide) |
| **Full Name** | Chris Thompson |
| **Job Title** | Chief Compliance Officer |
| **Employee ID** | EMP-COMP-001 |
| **Permissions** | View and audit all compliance-related data |
| **Use Case** | Testing compliance features, audit trails, reporting |

**Test Login:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "chris.compliance@phtn.ai",
    "password": "ChrisCompliance@2024"
  }'
```

---

## 📊 Role Summary Table

| # | Email | Password | Role(s) | Level | Department |
|---|-------|----------|---------|-------|------------|
| 1 | superadmin@phtn.ai | SuperAdmin@2024 | Platform Super Admin | 1 | Platform |
| 2 | tg.admin@phtn.ai | TgAdmin@2024 | Tenant Platform Admin | 2 | Organization |
| 3 | tenant.admin@phtn.ai | TenantAdmin@2024 | Tenant Admin | 3 | Division |
| 4 | eng.admin@phtn.ai | EngAdmin@2024 | Domain Admin | 4 | Engineering |
| 5 | sales.admin@phtn.ai | SalesAdmin@2024 | Domain Admin | 4 | Sales |
| 6 | fin.admin@phtn.ai | FinAdmin@2024 | Domain Admin + FinOps | 4 | Finance |
| 7 | backend.lead@phtn.ai | BackendLead@2024 | Team Admin | 5 | Backend |
| 8 | frontend.lead@phtn.ai | FrontendLead@2024 | Team Admin | 5 | Frontend |
| 9 | aiml.lead@phtn.ai | AimlLead@2024 | Team Admin + Agent Architect | 5 | AI/ML |
| 10 | john.developer@phtn.ai | JohnDev@2024 | Agent Builder | 5 | Backend |
| 11 | jane.developer@phtn.ai | JaneDev@2024 | Project Admin + Agent Builder | 5 | Backend |
| 12 | mike.frontend@phtn.ai | MikeFrontend@2024 | Agent Builder | 5 | Frontend |
| 13 | david.devops@phtn.ai | DavidDevOps@2024 | TechOps + AIOps Admin | 5 | DevOps |
| 14 | sophia.aiml@phtn.ai | SophiaAiml@2024 | Agent Architect + Builder | 5 | AI/ML |
| 15 | rachel.product@phtn.ai | RachelProduct@2024 | Product Owner + Project Admin | 5 | Product |
| 16 | chris.compliance@phtn.ai | ChrisCompliance@2024 | Compliance Officer | 3 | Compliance |

---

## 🧪 Testing Guide

### Quick Test All Users Script

Save as `test_all_logins.sh`:

```bash
#!/bin/bash

BASE_URL="http://localhost:8000/api/v1"

declare -A USERS=(
  ["superadmin@phtn.ai"]="SuperAdmin@2024"
  ["tg.admin@phtn.ai"]="TgAdmin@2024"
  ["tenant.admin@phtn.ai"]="TenantAdmin@2024"
  ["eng.admin@phtn.ai"]="EngAdmin@2024"
  ["sales.admin@phtn.ai"]="SalesAdmin@2024"
  ["fin.admin@phtn.ai"]="FinAdmin@2024"
  ["backend.lead@phtn.ai"]="BackendLead@2024"
  ["frontend.lead@phtn.ai"]="FrontendLead@2024"
  ["aiml.lead@phtn.ai"]="AimlLead@2024"
  ["john.developer@phtn.ai"]="JohnDev@2024"
  ["jane.developer@phtn.ai"]="JaneDev@2024"
  ["mike.frontend@phtn.ai"]="MikeFrontend@2024"
  ["david.devops@phtn.ai"]="DavidDevOps@2024"
  ["sophia.aiml@phtn.ai"]="SophiaAiml@2024"
  ["rachel.product@phtn.ai"]="RachelProduct@2024"
  ["chris.compliance@phtn.ai"]="ChrisCompliance@2024"
)

echo "🧪 Testing All User Logins..."
echo "=============================="
echo ""

for email in "${!USERS[@]}"; do
  password="${USERS[$email]}"
  
  echo "Testing: $email"
  
  response=$(curl -s -X POST "$BASE_URL/auth/login" \
    -H "Content-Type: application/json" \
    -d "{\"username\":\"$email\",\"password\":\"$password\"}")
  
  if echo "$response" | grep -q "access_token"; then
    echo "  ✅ SUCCESS"
  else
    echo "  ❌ FAILED"
    echo "  Response: $response"
  fi
  
  echo ""
done

echo "=============================="
echo "✅ Test Complete"
```

Make it executable:
```bash
chmod +x test_all_logins.sh
./test_all_logins.sh
```

---

### Test Specific User with Token Extraction

```bash
#!/bin/bash

# Login and extract token
RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john.developer@phtn.ai",
    "password": "JohnDev@2024"
  }')

# Extract token
TOKEN=$(echo $RESPONSE | jq -r '.access_token')

# Test authenticated endpoint
curl -X GET http://localhost:8000/api/v1/workspace/projects/by-user/USER_ID \
  -H "Authorization: Bearer $TOKEN"
```

---

### Permission Testing Matrix

Test what each role can/cannot do:

| Action | Super Admin | Tenant Admin | Domain Admin | Team Lead | Developer |
|--------|-------------|--------------|--------------|-----------|-----------|
| Create Tenant Group | ✅ | ❌ | ❌ | ❌ | ❌ |
| Create Tenant | ✅ | ✅ | ❌ | ❌ | ❌ |
| Create Domain | ✅ | ✅ | ✅ | ❌ | ❌ |
| Create Team | ✅ | ✅ | ✅ | ✅ | ❌ |
| Create User | ✅ | ✅ | ✅ | ✅ | ❌ |
| Create Project | ✅ | ✅ | ✅ | ✅ | ✅* |
| Create AI Agent | ✅ | ✅ | ✅ | ✅ | ✅ |
| View All Tenants | ✅ | ✅ | ❌ | ❌ | ❌ |
| Manage Roles | ✅ | ✅ | Limited | Limited | ❌ |

*Depends on specific permissions

---

## 🔒 Security Notes

1. **⚠️ NEVER USE THESE CREDENTIALS IN PRODUCTION**
2. All passwords follow the pattern: `{FirstName}{Role}@2024`
3. Password hashes in database use bcrypt with cost factor 12
4. All accounts are set to `ACTIVE` status by default
5. Email addresses use `@phtn.ai` domain for testing

---

## 🎯 Common Testing Scenarios

### Scenario 1: Complete Onboarding Flow
1. Login as `superadmin@phtn.ai`
2. Create tenant group
3. Login as `tg.admin@phtn.ai`
4. Create tenant
5. Login as `tenant.admin@phtn.ai`
6. Create domain
7. Login as domain admin
8. Create team
9. Login as team lead
10. Add team members

### Scenario 2: AI Agent Lifecycle
1. Login as `aiml.lead@phtn.ai` (Agent Architect)
2. Design agent architecture
3. Login as `john.developer@phtn.ai` (Agent Builder)
4. Build agent
5. Login as `david.devops@phtn.ai` (AIOps)
6. Deploy and monitor agent

### Scenario 3: Cross-Department Collaboration
1. Login as `eng.admin@phtn.ai`
2. Create engineering project
3. Login as `sales.admin@phtn.ai`
4. Create sales project
5. Test cross-domain data access (should fail)

---

## 📞 Support

**For Questions:**
- Backend Team: backend-team@phtn.ai
- Frontend Team: frontend-team@phtn.ai
- DevOps Team: devops@phtn.ai

**Documentation:**
- API Documentation: `API_DOCUMENTATION_FOR_FRONTEND.md`
- Complete Guide: `TENANT_MANAGEMENT_COMPLETE_DOCUMENTATION.md`
- Index: `README.md`

---

**Document Version:** 1.0.0  
**Last Updated:** October 26, 2025  
**Maintained By:** PHTN AI Platform Team  
**Status:** Active - Ready for Testing

