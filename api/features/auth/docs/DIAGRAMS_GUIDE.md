# External Authentication - Diagrams Guide 📊

## Overview

This guide explains the three comprehensive Draw.io diagrams created for the External Authentication implementation. These diagrams are designed for presentation in Azure Teams and can be imported into Draw.io (diagrams.net) for viewing and editing.

---

## 📁 Available Diagrams

### 1. **External Authentication Workflow** 
**File:** `diagrams/External_Auth_Workflow.drawio`

**Purpose:** Visual representation of the complete authentication flow from user login to JWT response.

**Key Components:**
- 🎭 **External User (Actor)**: Represents users logging in via Okta, Azure AD, or Google
- 🚪 **API Gateway**: Entry point receiving authentication requests
- 🎯 **Orchestrator**: Main coordinator delegating responsibilities
- 💎 **Decision Diamond**: User exists check
- ✅ **Existing User Flow** (Green): Path for returning users
- 🆕 **New User Flow** (Red): Path for first-time users with guest provisioning
- 🔐 **JWT Generation**: Token creation step
- 📤 **Response**: Final authentication response

**Flow Steps:**
1. User sends auth request (email, provider, external_id)
2. API delegates to Orchestrator
3. Orchestrator checks if user exists in database
4. **If YES** → Update auth info → Get roles → Get permissions → Get context
5. **If NO** → Create context → Create user → Assign GUEST role → Get roles/permissions → Get context
6. Generate JWT token
7. Return response with token, user info, roles, and permissions
8. Client receives success response

**Best For:** 
- Understanding the end-to-end authentication process
- Explaining to stakeholders how external login works
- Training new developers on the system flow

---

### 2. **Implementation Architecture**
**File:** `diagrams/External_Auth_Architecture.drawio`

**Purpose:** Detailed technical architecture showing code organization and layer separation following SOLID principles.

**Architecture Layers:**

#### 🟡 **Layer 1: API Layer (FastAPI)**
- `routes.py` - Endpoint definitions and request validation
- `schemas.py` - Pydantic models (ExternalAuthRequest, LoginResponse)
- `jwt_utils.py` - Token generation and verification

#### 🟣 **Layer 2: Orchestration Layer**
- `auth_orchestrator.py` - Main coordinator (ExternalAuthOrchestrator)
  - `authenticate_external_user()` - Main entry point
  - `_handle_existing_user()` - Existing user logic
  - `_handle_new_user()` - New user provisioning
  - `_generate_jwt_token()` - Token creation
  - `_build_login_response()` - Response construction

#### 🔵 **Layer 3: Service Layer (Domain Services)**
- `guest_context_service.py` - ContextManagementService
  - Manages tenant group/tenant/domain hierarchy
- `user_creation_service.py` - UserProvisioningService
  - Creates new users with unique usernames
- `guest_role_service.py` - RoleAssignmentService
  - Assigns GUEST role to new users

#### 🔴 **Layer 4: Data Layer (Repository Pattern)**
- `data_repository.py` - ExternalAuthRepository
  - **User Operations**: get_user_by_email, create_user, update_external_auth_info
  - **Role Operations**: get_user_roles, get_user_permissions, assign_role_to_user
  - **Context Operations**: get_context_by_name, create_tenant_group, create_tenant, create_domain

#### 🟢 **Layer 5: Database Layer (PostgreSQL)**
- 9 core tables: users, roles, permissions, users_roles, roles_permissions, tenant_group, tenant, domain, team

**Key Features Highlighted:**
- ✅ Multi-Provider Support (Okta, Azure AD, Google)
- ✅ Automatic User Provisioning
- ✅ GUEST Role Assignment
- ✅ JWT Token Generation
- ✅ RBAC Integration
- ✅ Clean Architecture (SOLID)

**Best For:**
- Code review presentations
- Architecture discussions
- Understanding code organization
- Explaining the single responsibility principle implementation

---

### 3. **Database Schema & Relationships (ER Diagram)**
**File:** `diagrams/External_Auth_Database_Schema.drawio`

**Purpose:** Complete entity-relationship diagram showing all database tables and their relationships.

**Database Tables:**

#### 🔵 **User & Authentication (Blue)**
**phtnai_users**
- Primary Key: `id` (VARCHAR 50)
- Unique Fields: `email`, `username`
- Foreign Keys: `tenant_group_id`, `tenant_id`, `domain_id`, `team_id`
- Auth Fields: `auth_provider`, `external_id`
- Timestamps: `created_at`, `updated_at`, `last_login_at`

#### 🟡 **Roles (Yellow)**
**phtnai_roles**
- Primary Key: `id` (SERIAL)
- Fields: `role_name`, `description`, `is_system_role`
- Special Role: **GUEST** (for new external users)

#### 🔴 **Permissions (Red)**
**phtnai_permissions**
- Primary Key: `id` (SERIAL)
- Fields: `permission_id`, `permission_name`, `description`
- Guest Permission: **CAN_VIEW_AGENT_STUDIO_ACCESS**

#### 🟣 **Junction Tables (Purple)**
**phtnai_users_roles** (Many-to-Many: Users ↔ Roles)
- Links users to their assigned roles

**phtnai_roles_permissions** (Many-to-Many: Roles ↔ Permissions)
- Links roles to their granted permissions

#### 🟢 **Context Hierarchy (Green)**
**phtnai_tenant_group** → **phtnai_tenant** → **phtnai_domain** → **phtnai_team**
- Hierarchical structure for multi-tenant organization
- Guest context: "guest" tenant group → "guest" tenant → "guest" domain

**Relationships:**
- Users ↔ Users_Roles: **1:N**
- Roles ↔ Users_Roles: **1:N**
- Roles ↔ Roles_Permissions: **1:N**
- Permissions ↔ Roles_Permissions: **1:N**
- Users → Tenant Group: **N:1**
- Tenant Group → Tenant: **1:N**
- Tenant → Domain: **1:N**
- Domain → Team: **1:N**

**Best For:**
- Database design discussions
- Understanding data relationships
- SQL query optimization
- Explaining RBAC implementation

---

## 🚀 How to Use These Diagrams

### **Importing into Draw.io**

1. **Open Draw.io:**
   - Go to https://app.diagrams.net/
   - Or use the Draw.io desktop application

2. **Import Diagram:**
   - Click `File` → `Open from` → `Device`
   - Navigate to `diagrams/` folder
   - Select the `.drawio` file you want to open

3. **View/Edit:**
   - Use zoom controls to navigate
   - Click on elements to see details
   - Edit text, colors, or layout as needed

### **Presenting in Azure Teams**

**Option 1: Share as Image (Recommended)**
1. Open the diagram in Draw.io
2. Click `File` → `Export as` → `PNG` or `SVG`
3. Choose high resolution (300 DPI for PNG)
4. Upload the image to Azure Teams chat or channel

**Option 2: Share as Interactive File**
1. Upload the `.drawio` file directly to Teams
2. Team members can download and open in Draw.io
3. Allows for interactive exploration

**Option 3: Embed in PowerPoint**
1. Export diagrams as PNG/SVG (high resolution)
2. Insert into PowerPoint slides
3. Add annotations or speaker notes
4. Present via Teams screen sharing

**Option 4: Live Collaboration**
1. Open Draw.io in browser
2. Click `Share` → `Link`
3. Share the link in Teams chat
4. Team can view in real-time

### **Exporting to Different Formats**

Draw.io supports multiple export formats:
- **PNG**: Best for presentations and documentation
- **SVG**: Best for scalable web graphics
- **PDF**: Best for printing and formal documents
- **JPEG**: Compressed format for email
- **XML**: Source format for version control

**Export Steps:**
1. `File` → `Export as` → Choose format
2. Set quality/resolution settings
3. Click `Export`
4. Save to desired location

---

## 📋 Diagram Usage Scenarios

### **For Stakeholders**
- Use **Workflow Diagram** to explain how external authentication works
- Highlight security measures (JWT, RBAC)
- Show user experience flow (existing vs new users)

### **For Developers**
- Use **Architecture Diagram** for onboarding new team members
- Reference during code reviews
- Guide for implementing similar features

### **For Database Administrators**
- Use **Database Schema** for understanding table relationships
- Reference for query optimization
- Guide for database migrations

### **For Security Audits**
- Show complete authentication flow (Workflow)
- Demonstrate RBAC implementation (Architecture + Database)
- Explain guest user provisioning and permissions

### **For Documentation**
- Export as PNG and embed in README files
- Include in API documentation
- Add to technical specifications

---

## 🎨 Customization Tips

### **Changing Colors**
1. Select an element
2. Click on fill color icon in toolbar
3. Choose from palette or enter hex code

### **Adding Annotations**
1. Use text boxes to add notes
2. Use callout shapes for important points
3. Use numbering for step-by-step explanations

### **Adjusting Layout**
1. Use `Arrange` menu for alignment
2. Use grid snapping for precision
3. Group related elements together

### **Adding Your Branding**
1. Add company logo in corner
2. Use company color scheme
3. Add footer with project name and date

---

## 📚 Related Documentation

For complete implementation details, refer to:
- **[COMPLETE_GUIDE.md](./COMPLETE_GUIDE.md)** - Comprehensive implementation guide
- **[TESTING_GUIDE.md](../../../tests/TESTING_GUIDE.md)** - Testing instructions
- **[SQL Scripts](../../../sql/new/pre_populate/007_1_pp_phtnai_guest_role.sql)** - Database setup

---

## 🆘 Troubleshooting

### **Diagram Won't Open**
- Ensure you're using Draw.io (not other diagram tools)
- Check file is not corrupted
- Try opening in browser version of Draw.io

### **Elements Overlap**
- Use zoom controls to see details
- Rearrange layout using drag and drop
- Use `Arrange` → `Layout` → `Auto Layout`

### **Export Quality Poor**
- Increase DPI for PNG exports (300+ recommended)
- Use SVG for scalable quality
- Ensure zoom is at 100% before exporting

### **Can't Edit Diagrams**
- Verify you have edit permissions
- Check file is not read-only
- Save a copy to your local machine

---

## 📞 Support

For questions or issues:
1. Check the [COMPLETE_GUIDE.md](./COMPLETE_GUIDE.md) for implementation details
2. Review the code files referenced in diagrams
3. Contact the development team

---

## 📝 Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2025-10-21 | Initial diagram creation |

---

**Created for:** External Authentication Implementation  
**Location:** `api/features/auth/`  
**Format:** Draw.io XML  
**Last Updated:** October 21, 2025

