# Chapter 22: The 8-Level Hierarchical System

**Chapter Goal:** Master PHTN's 8-level multi-tenant hierarchy - the foundation of the platform.

**Time to Complete:** 1-2 weeks  
**Hands-On Projects:** 5  
**Exercises:** 15  

---

## Table of Contents
22.1 Hierarchy Overview  
22.2 Level 1: Platform  
22.3 Level 2: Tenant Group  
22.4 Level 3: Tenant  
22.5 Level 4: Domain  
22.6 Level 5: Team  
22.7 Level 6: User  
22.8 Level 7: Project  
22.9 Level 8: AI Agent  
22.10 Context Propagation  
22.11 Permission Inheritance  
22.12 Hands-On Projects  
22.13 Key Takeaways  

---

## 22.1 Hierarchy Overview

### The 8 Levels

```
Platform (1)
  └─ Tenant Group (2)
      └─ Tenant (3)
          └─ Domain (4)
              └─ Team (5)
                  └─ User (6)
                      └─ Project (7)
                          └─ AI Agent (8)
```

### Real-World Example

```
Platform: PHTN AI Platform
  └─ Tenant Group: Enterprise Corp
      └─ Tenant: North America Division
          └─ Domain: Engineering
              └─ Team: ML Team
                  └─ User: John Doe
                      └─ Project: Customer Chatbot
                          └─ AI Agent: Support Agent v2
```

### Why 8 Levels?

**Problem:** Different organizations need different levels of isolation

**Solution:** Flexible hierarchy that supports:
- **Enterprise:** Full 8 levels
- **SMB:** Skip some levels (Platform → Tenant → User → Project → Agent)
- **Individual:** Minimal (Platform → User → Project → Agent)

---

## 22.2 Level 1: Platform

### Platform Definition

**Platform** = The entire PHTN system

```python
class Platform(Base):
    __tablename__ = "platforms"
    
    platform_id = Column(String, primary_key=True)
    name = Column(String)  # "PHTN AI Platform"
    created_at = Column(DateTime)
    
    # Settings
    max_tenant_groups = Column(Integer)
    features_enabled = Column(JSON)
    
    # Relationships
    tenant_groups = relationship("TenantGroup", back_populates="platform")
```

**Characteristics:**
- Only one platform instance
- Platform-level admins (SuperAdmin)
- Global settings and features
- All tenant groups belong to platform

---

## 22.3 Level 2: Tenant Group

### Tenant Group Definition

**Tenant Group** = Collection of related tenants (e.g., enterprise organization)

```python
class TenantGroup(Base):
    __tablename__ = "tenant_groups"
    
    tenant_group_id = Column(String, primary_key=True)
    platform_id = Column(String, ForeignKey("platforms.platform_id"))
    name = Column(String)  # "Enterprise Corp"
    
    # Billing
    subscription_tier = Column(String)  # "enterprise", "pro", "free"
    billing_email = Column(String)
    
    # Limits
    max_tenants = Column(Integer)
    max_users = Column(Integer)
    
    # Relationships
    platform = relationship("Platform", back_populates="tenant_groups")
    tenants = relationship("Tenant", back_populates="tenant_group")
```

**Use Cases:**
- **Enterprise customers** with multiple divisions
- **Resellers** managing multiple clients
- **Organizations** with subsidiaries

**Example:**
```
Tenant Group: Acme Corporation
  ├─ Tenant: Acme North America
  ├─ Tenant: Acme Europe
  └─ Tenant: Acme Asia Pacific
```

---

## 22.4 Level 3: Tenant

### Tenant Definition

**Tenant** = Primary isolation boundary (complete data separation)

```python
class Tenant(Base):
    __tablename__ = "tenants"
    
    tenant_id = Column(String, primary_key=True)
    tenant_group_id = Column(String, ForeignKey("tenant_groups.tenant_group_id"))
    name = Column(String)  # "North America Division"
    
    # Isolation
    database_schema = Column(String)  # Optional: separate schema
    encryption_key_id = Column(String)  # Data encryption
    
    # Configuration
    settings = Column(JSON)
    timezone = Column(String)
    locale = Column(String)
    
    # Relationships
    tenant_group = relationship("TenantGroup", back_populates="tenants")
    domains = relationship("Domain", back_populates="tenant")
```

**Key Principle:** All queries filtered by `tenant_id`

```python
# Every query includes tenant filter
users = db.query(User).filter(User.tenant_id == current_tenant_id).all()
```

---

## 22.5 Level 4: Domain

### Domain Definition

**Domain** = Functional area within tenant (Engineering, Sales, etc.)

```python
class Domain(Base):
    __tablename__ = "domains"
    
    domain_id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    name = Column(String)  # "Engineering"
    description = Column(String)
    
    # Configuration
    settings = Column(JSON)
    
    # Relationships
    tenant = relationship("Tenant", back_populates="domains")
    teams = relationship("Team", back_populates="domain")
```

**Example Domains:**
```
Tenant: North America Division
  ├─ Domain: Engineering
  ├─ Domain: Sales
  ├─ Domain: Marketing
  └─ Domain: Operations
```

**Why Domains?**
- Different departments have different needs
- Separate budgets and resources
- Different permission models

---

## 22.6 Level 5: Team

### Team Definition

**Team** = Group of users working together

```python
class Team(Base):
    __tablename__ = "teams"
    
    team_id = Column(String, primary_key=True)
    domain_id = Column(String, ForeignKey("domains.domain_id"))
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    name = Column(String)  # "ML Team"
    
    # Team settings
    settings = Column(JSON)
    
    # Relationships
    domain = relationship("Domain", back_populates="teams")
    tenant = relationship("Tenant")
    members = relationship("TeamMember", back_populates="team")
```

**Team Membership:**
```python
class TeamMember(Base):
    __tablename__ = "team_members"
    
    user_id = Column(String, ForeignKey("users.user_id"), primary_key=True)
    team_id = Column(String, ForeignKey("teams.team_id"), primary_key=True)
    role = Column(String)  # "member", "lead", "viewer"
    joined_at = Column(DateTime)
    
    # Relationships
    user = relationship("User", back_populates="team_memberships")
    team = relationship("Team", back_populates="members")
```

**Example:**
```
Domain: Engineering
  ├─ Team: Backend Team
  ├─ Team: Frontend Team
  ├─ Team: ML Team
  └─ Team: DevOps Team
```

---

## 22.7 Level 6: User

### User Definition

**User** = Individual person using the platform

```python
class User(Base):
    __tablename__ = "users"
    
    user_id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    email = Column(String, unique=True)
    password_hash = Column(String)
    
    # Profile
    first_name = Column(String)
    last_name = Column(String)
    avatar_url = Column(String)
    
    # Status
    is_active = Column(Boolean, default=True)
    email_verified = Column(Boolean, default=False)
    
    # Relationships
    tenant = relationship("Tenant")
    team_memberships = relationship("TeamMember", back_populates="user")
    projects = relationship("Project", back_populates="owner")
    role_assignments = relationship("UserRole", back_populates="user")
```

**User Context:**
```python
class UserContext:
    """Complete user context in hierarchy"""
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.user = get_user(user_id)
        self.tenant_id = self.user.tenant_id
        self.tenant = get_tenant(self.tenant_id)
        self.tenant_group_id = self.tenant.tenant_group_id
        self.teams = get_user_teams(user_id)
        self.domains = [team.domain for team in self.teams]
        self.roles = get_user_roles(user_id)
        self.permissions = get_user_permissions(user_id)
```

---

## 22.8 Level 7: Project

### Project Definition

**Project** = User's workspace for AI agents

```python
class Project(Base):
    __tablename__ = "projects"
    
    project_id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.user_id"))
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    team_id = Column(String, ForeignKey("teams.team_id"), nullable=True)
    
    name = Column(String)  # "Customer Chatbot"
    description = Column(String)
    
    # Visibility
    is_public = Column(Boolean, default=False)
    is_team_shared = Column(Boolean, default=False)
    
    # Relationships
    owner = relationship("User", back_populates="projects")
    agents = relationship("Agent", back_populates="project")
```

**Project Sharing:**
```python
class ProjectShare(Base):
    __tablename__ = "project_shares"
    
    project_id = Column(String, ForeignKey("projects.project_id"), primary_key=True)
    user_id = Column(String, ForeignKey("users.user_id"), primary_key=True)
    permission = Column(String)  # "view", "edit", "admin"
    shared_at = Column(DateTime)
```

---

## 22.9 Level 8: AI Agent

### Agent Definition

**AI Agent** = Executable AI workflow/application

```python
class Agent(Base):
    __tablename__ = "agents"
    
    agent_id = Column(String, primary_key=True)
    project_id = Column(String, ForeignKey("projects.project_id"))
    user_id = Column(String, ForeignKey("users.user_id"))
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    
    name = Column(String)  # "Support Agent v2"
    description = Column(String)
    
    # Agent configuration
    agent_type = Column(String)  # "langflow", "custom", "template"
    configuration = Column(JSON)
    langflow_id = Column(String, nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True)
    version = Column(String)
    
    # Relationships
    project = relationship("Project", back_populates="agents")
    executions = relationship("AgentExecution", back_populates="agent")
```

**Agent Execution:**
```python
class AgentExecution(Base):
    __tablename__ = "agent_executions"
    
    execution_id = Column(String, primary_key=True)
    agent_id = Column(String, ForeignKey("agents.agent_id"))
    user_id = Column(String, ForeignKey("users.user_id"))
    
    # Input/Output
    input_data = Column(JSON)
    output_data = Column(JSON)
    
    # Execution details
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    status = Column(String)  # "running", "completed", "failed"
    error = Column(String, nullable=True)
```

---

## 22.10 Context Propagation

### Complete Context

```python
from dataclasses import dataclass
from typing import Optional, List

@dataclass
class HierarchyContext:
    """Complete hierarchy context for a request"""
    
    # Level 1: Platform
    platform_id: str = "platform-1"
    
    # Level 2: Tenant Group
    tenant_group_id: str
    tenant_group_name: str
    
    # Level 3: Tenant
    tenant_id: str
    tenant_name: str
    
    # Level 4: Domain (optional)
    domain_id: Optional[str] = None
    domain_name: Optional[str] = None
    
    # Level 5: Team (optional)
    team_id: Optional[str] = None
    team_name: Optional[str] = None
    
    # Level 6: User
    user_id: str
    user_email: str
    
    # Level 7: Project (if applicable)
    project_id: Optional[str] = None
    
    # Level 8: Agent (if applicable)
    agent_id: Optional[str] = None
    
    # Authorization
    roles: List[str]
    permissions: List[str]
```

### Context Middleware

```python
from contextvars import ContextVar

# Context variable
hierarchy_context_var: ContextVar[HierarchyContext] = ContextVar("hierarchy_context")

@app.middleware("http")
async def hierarchy_context_middleware(request: Request, call_next):
    """Extract and set hierarchy context"""
    
    # Get user from JWT token
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    payload = verify_token(token)
    
    # Build hierarchy context
    user = await get_user(payload["sub"])
    
    context = HierarchyContext(
        platform_id="platform-1",
        tenant_group_id=payload["tenant_group_id"],
        tenant_group_name=payload.get("tenant_group_name"),
        tenant_id=payload["tenant_id"],
        tenant_name=payload.get("tenant_name"),
        domain_id=payload.get("domain_id"),
        domain_name=payload.get("domain_name"),
        team_id=payload.get("team_id"),
        team_name=payload.get("team_name"),
        user_id=payload["sub"],
        user_email=payload["email"],
        roles=payload["roles"],
        permissions=payload["permissions"]
    )
    
    # Set context
    hierarchy_context_var.set(context)
    request.state.hierarchy_context = context
    
    response = await call_next(request)
    return response
```

### Using Context in Services

```python
def get_current_context() -> HierarchyContext:
    """Get current hierarchy context"""
    return hierarchy_context_var.get()

class ProjectService:
    """Service using hierarchy context"""
    
    async def get_user_projects(self, db: AsyncSession) -> List[Project]:
        """Get projects for current user (with tenant isolation)"""
        context = get_current_context()
        
        result = await db.execute(
            select(Project).where(
                Project.tenant_id == context.tenant_id,  # Tenant isolation
                Project.user_id == context.user_id
            )
        )
        
        return result.scalars().all()
    
    async def create_project(
        self,
        db: AsyncSession,
        name: str,
        team_id: Optional[str] = None
    ) -> Project:
        """Create project in current context"""
        context = get_current_context()
        
        project = Project(
            project_id=str(uuid.uuid4()),
            user_id=context.user_id,
            tenant_id=context.tenant_id,
            team_id=team_id or context.team_id,
            name=name
        )
        
        db.add(project)
        await db.commit()
        await db.refresh(project)
        
        return project
```

---

## 22.11 Permission Inheritance

### Hierarchy-Based Permissions

```
Platform Admin (Level 1)
  → Can access everything
  
Tenant Group Admin (Level 2)
  → Can access all tenants in group
  
Tenant Admin (Level 3)
  → Can access all domains in tenant
  
Domain Admin (Level 4)
  → Can access all teams in domain
  
Team Lead (Level 5)
  → Can access all team projects
  
User (Level 6)
  → Can access own projects
```

### Permission Checking

```python
class PermissionChecker:
    """Check permissions across hierarchy"""
    
    def __init__(self, context: HierarchyContext):
        self.context = context
    
    def can_access_tenant(self, tenant_id: str) -> bool:
        """Check if user can access tenant"""
        
        # Platform admin: all tenants
        if "platform_admin" in self.context.roles:
            return True
        
        # Tenant group admin: all tenants in group
        if "tenant_group_admin" in self.context.roles:
            tenant = get_tenant(tenant_id)
            return tenant.tenant_group_id == self.context.tenant_group_id
        
        # Tenant admin/user: only their tenant
        return tenant_id == self.context.tenant_id
    
    def can_access_project(self, project_id: str) -> bool:
        """Check if user can access project"""
        project = get_project(project_id)
        
        # Tenant isolation check
        if project.tenant_id != self.context.tenant_id:
            return False
        
        # Platform admin: all projects
        if "platform_admin" in self.context.roles:
            return True
        
        # Tenant admin: all projects in tenant
        if "tenant_admin" in self.context.roles:
            return True
        
        # Project owner
        if project.user_id == self.context.user_id:
            return True
        
        # Team member (if team project)
        if project.team_id and project.team_id == self.context.team_id:
            return True
        
        # Shared with user
        if is_project_shared_with_user(project_id, self.context.user_id):
            return True
        
        return False
```

---

## 22.12 Hands-On Projects

### Project 22.1: Build Hierarchy
Implement complete 8-level hierarchy schema.

### Project 22.2: Context System
Build context propagation middleware.

### Project 22.3: Permission Checker
Implement hierarchy-based permissions.

### Project 22.4: Multi-Tenant Queries
Add tenant isolation to all queries.

### Project 22.5: Admin Dashboard
Build hierarchy management UI.

---

## 22.13 Key Takeaways

✅ **8 levels: Platform → Tenant Group → Tenant → Domain → Team → User → Project → Agent**  
✅ **Tenant = Primary isolation boundary**  
✅ **Context propagation via middleware**  
✅ **All queries filtered by tenant_id**  
✅ **Permission inheritance down hierarchy**  
✅ **Flexible: Skip levels for simpler setups**  
✅ **JWT contains hierarchy context**  
✅ **PHTN uses complete 8-level system**  

---

## What's Next?

In **Chapter 23: LangFlow Integration**, you'll learn:
- What is LangFlow
- PHTN-LangFlow communication
- WebSocket integration
- Agent execution flows
- Real-time updates

**Continue to:** `book/chapters/23_langflow_integration.md`

---

**End of Chapter 22**

Total Pages: ~50
