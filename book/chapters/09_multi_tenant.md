# Chapter 9: Multi-Tenant Architecture - Building SaaS Applications

**Chapter Goal:** Master multi-tenant architecture - the foundation of PHTN's 8-level hierarchy.

**Time to Complete:** 2 weeks  
**Hands-On Projects:** 6  
**Exercises:** 20  

---

## Table of Contents
9.1 What is Multi-Tenancy?  
9.2 Multi-Tenant Strategies  
9.3 Database Isolation Approaches  
9.4 Tenant Context Management  
9.5 Tenant-Aware Queries  
9.6 Tenant Middleware  
9.7 Cross-Tenant Operations  
9.8 PHTN's Multi-Tenant Model  
9.9 Hands-On Projects  
9.10 Key Takeaways  

---

## 9.1 What is Multi-Tenancy?

### The Apartment Building Analogy

**Single-Tenant (Traditional):**
```
Company A → Their own building
Company B → Their own building
Company C → Their own building
```
Each company has completely separate infrastructure.

**Multi-Tenant (SaaS):**
```
Apartment Building:
  Floor 1 → Company A
  Floor 2 → Company B
  Floor 3 → Company C
```
Multiple companies share the same infrastructure but are isolated.

### Real-World Examples

**Slack:**
```
workspace1.slack.com → Company A
workspace2.slack.com → Company B
workspace3.slack.com → Company C
```
All use same Slack infrastructure, but data is isolated.

**Salesforce:**
```
CompanyA's Salesforce → Tenant ID: 001
CompanyB's Salesforce → Tenant ID: 002
```
Same database, different tenant IDs isolate data.

### Benefits of Multi-Tenancy

**✅ Cost Efficiency:**
- Shared infrastructure
- Reduced hosting costs
- Better resource utilization

**✅ Easier Maintenance:**
- Single codebase
- One deployment
- Centralized updates

**✅ Scalability:**
- Add new tenants easily
- Shared resources scale better

**❌ Challenges:**
- Data isolation complexity
- Performance (noisy neighbors)
- Customization per tenant
- Security risks (data leakage)

---

## 9.2 Multi-Tenant Strategies

### Strategy 1: Separate Databases

**Each tenant gets own database**

```
Tenant A → database_tenant_a
Tenant B → database_tenant_b
Tenant C → database_tenant_c
```

**Pros:**
- ✅ Perfect isolation
- ✅ Easy backups per tenant
- ✅ Can customize schema
- ✅ Performance isolation

**Cons:**
- ❌ High cost (many databases)
- ❌ Complex management
- ❌ Cross-tenant queries difficult

### Strategy 2: Shared Database, Separate Schemas

**One database, schema per tenant**

```
database:
  schema_tenant_a → tables
  schema_tenant_b → tables
  schema_tenant_c → tables
```

**Pros:**
- ✅ Good isolation
- ✅ Moderate cost
- ✅ Easier than separate DBs

**Cons:**
- ❌ PostgreSQL schema limitations
- ❌ Still complex

### Strategy 3: Shared Database, Shared Schema (Most Common)

**One database, tenant_id column everywhere**

```sql
CREATE TABLE users (
    user_id UUID PRIMARY KEY,
    tenant_id UUID NOT NULL,  ← Tenant identifier
    email VARCHAR(255),
    name VARCHAR(100)
);

CREATE INDEX idx_users_tenant ON users(tenant_id);
```

**Pros:**
- ✅ Cost-effective
- ✅ Simple management
- ✅ Easy cross-tenant queries
- ✅ PHTN uses this!

**Cons:**
- ❌ Must always filter by tenant_id
- ❌ Risk of data leakage
- ❌ All tenants share resources

---

## 9.3 Database Isolation Approaches

### Shared Schema with Tenant ID

**Database Schema:**

```python
from sqlalchemy import Column, String, ForeignKey, Index
from sqlalchemy.orm import relationship

class Tenant(Base):
    __tablename__ = "tenants"
    
    tenant_id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    subdomain = Column(String, unique=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class User(Base):
    __tablename__ = "users"
    
    user_id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"), nullable=False)
    email = Column(String, nullable=False)
    name = Column(String, nullable=False)
    
    # Relationship
    tenant = relationship("Tenant")
    
    # Composite unique constraint
    __table_args__ = (
        Index('idx_users_tenant', 'tenant_id'),
        UniqueConstraint('tenant_id', 'email', name='uq_tenant_email'),
    )

class Post(Base):
    __tablename__ = "posts"
    
    post_id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"), nullable=False)
    user_id = Column(String, ForeignKey("users.user_id"), nullable=False)
    title = Column(String, nullable=False)
    content = Column(String)
    
    # Relationships
    tenant = relationship("Tenant")
    author = relationship("User")
    
    __table_args__ = (
        Index('idx_posts_tenant', 'tenant_id'),
    )
```

**Key Patterns:**

1. **Every table has tenant_id**
2. **Index on tenant_id for performance**
3. **Foreign keys include tenant_id check**
4. **Unique constraints are tenant-scoped**

---

## 9.4 Tenant Context Management

### Tenant Middleware

```python
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

class TenantMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Extract tenant from subdomain
        host = request.headers.get("host", "")
        subdomain = host.split(".")[0]
        
        # Or from header
        tenant_id = request.headers.get("X-Tenant-ID")
        
        # Or from path
        # /tenants/{tenant_id}/users
        
        if not tenant_id:
            # Get tenant from subdomain
            tenant = await get_tenant_by_subdomain(subdomain)
            if not tenant:
                return JSONResponse(
                    status_code=404,
                    content={"error": "Tenant not found"}
                )
            tenant_id = tenant.tenant_id
        
        # Store in request state
        request.state.tenant_id = tenant_id
        
        # Process request
        response = await call_next(request)
        
        return response

app.add_middleware(TenantMiddleware)
```

### Tenant Dependency

```python
from fastapi import Depends, Request

def get_tenant_id(request: Request) -> str:
    """Get current tenant ID from request"""
    if not hasattr(request.state, 'tenant_id'):
        raise HTTPException(
            status_code=400,
            detail="Tenant context not found"
        )
    return request.state.tenant_id

# Use in endpoints
@app.get("/users")
async def list_users(
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db)
):
    # All queries automatically scoped to tenant
    users = db.query(User).filter(
        User.tenant_id == tenant_id
    ).all()
    return users
```

---

## 9.5 Tenant-Aware Queries

### Manual Filtering

```python
@app.get("/posts")
async def list_posts(
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db)
):
    # Always filter by tenant_id
    posts = db.query(Post).filter(
        Post.tenant_id == tenant_id
    ).all()
    return posts

@app.get("/posts/{post_id}")
async def get_post(
    post_id: str,
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db)
):
    post = db.query(Post).filter(
        Post.tenant_id == tenant_id,  # ← Always include!
        Post.post_id == post_id
    ).first()
    
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    return post
```

### Tenant-Scoped Session (Advanced)

```python
from sqlalchemy.orm import Session
from sqlalchemy import event

class TenantSession(Session):
    """Session that automatically filters by tenant"""
    
    def __init__(self, tenant_id: str, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.tenant_id = tenant_id
        
        # Add filter to all queries
        @event.listens_for(Session, "after_attach")
        def receive_after_attach(session, instance):
            if hasattr(instance, 'tenant_id'):
                instance.tenant_id = tenant_id

# Create tenant-scoped session
def get_tenant_db(tenant_id: str = Depends(get_tenant_id)):
    db = TenantSession(tenant_id, bind=engine)
    try:
        yield db
    finally:
        db.close()

# Use in endpoints - tenant_id automatically applied
@app.get("/posts")
async def list_posts(db: TenantSession = Depends(get_tenant_db)):
    # tenant_id filter automatically applied!
    posts = db.query(Post).all()
    return posts
```

---

## 9.6 Tenant Middleware

### Complete Tenant Context System

```python
from fastapi import FastAPI, Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
import re

app = FastAPI()

class TenantContext:
    """Store current tenant context"""
    def __init__(self, tenant_id: str, tenant_name: str):
        self.tenant_id = tenant_id
        self.tenant_name = tenant_name

class TenantMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip for public endpoints
        if request.url.path in ["/health", "/docs", "/openapi.json"]:
            return await call_next(request)
        
        tenant_context = await self.get_tenant_context(request)
        
        if not tenant_context:
            return JSONResponse(
                status_code=400,
                content={"error": "Tenant identification required"}
            )
        
        # Store in request
        request.state.tenant = tenant_context
        
        # Process request
        response = await call_next(request)
        
        # Add tenant to response headers (for debugging)
        response.headers["X-Tenant-ID"] = tenant_context.tenant_id
        
        return response
    
    async def get_tenant_context(self, request: Request) -> TenantContext:
        """Extract tenant from request"""
        
        # Method 1: Subdomain (company.myapp.com)
        host = request.headers.get("host", "")
        subdomain_match = re.match(r'^([^.]+)\.myapp\.com$', host)
        if subdomain_match:
            subdomain = subdomain_match.group(1)
            tenant = await get_tenant_by_subdomain(subdomain)
            if tenant:
                return TenantContext(tenant.tenant_id, tenant.name)
        
        # Method 2: Header
        tenant_id = request.headers.get("X-Tenant-ID")
        if tenant_id:
            tenant = await get_tenant_by_id(tenant_id)
            if tenant:
                return TenantContext(tenant.tenant_id, tenant.name)
        
        # Method 3: Path parameter (/tenants/{tenant_id}/...)
        path_match = re.match(r'^/tenants/([^/]+)/', request.url.path)
        if path_match:
            tenant_id = path_match.group(1)
            tenant = await get_tenant_by_id(tenant_id)
            if tenant:
                return TenantContext(tenant.tenant_id, tenant.name)
        
        # Method 4: JWT token
        auth_header = request.headers.get("Authorization")
        if auth_header:
            token = auth_header.replace("Bearer ", "")
            try:
                payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
                tenant_id = payload.get("tenant_id")
                if tenant_id:
                    tenant = await get_tenant_by_id(tenant_id)
                    if tenant:
                        return TenantContext(tenant.tenant_id, tenant.name)
            except:
                pass
        
        return None

app.add_middleware(TenantMiddleware)

# Helper dependency
def get_tenant(request: Request) -> TenantContext:
    if not hasattr(request.state, 'tenant'):
        raise HTTPException(status_code=400, detail="Tenant context missing")
    return request.state.tenant
```

---

## 9.7 Cross-Tenant Operations

### Platform Admin Endpoints

```python
from fastapi import Depends

def require_platform_admin(current_user: User = Depends(get_current_user)):
    """Require platform-level admin access"""
    if "platform_admin" not in current_user.roles:
        raise HTTPException(
            status_code=403,
            detail="Platform admin access required"
        )
    return current_user

@app.get("/admin/tenants")
async def list_all_tenants(
    _: User = Depends(require_platform_admin),
    db: Session = Depends(get_db)
):
    """Platform admin can see all tenants"""
    tenants = db.query(Tenant).all()
    return tenants

@app.get("/admin/users")
async def list_all_users(
    _: User = Depends(require_platform_admin),
    db: Session = Depends(get_db)
):
    """Platform admin can see users across all tenants"""
    users = db.query(User).all()  # No tenant filter!
    return users
```

### Tenant Switching

```python
@app.post("/switch-tenant/{tenant_id}")
async def switch_tenant(
    tenant_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Allow user to switch between their tenants"""
    
    # Check if user has access to this tenant
    has_access = db.query(User).filter(
        User.user_id == current_user.user_id,
        User.tenant_id == tenant_id
    ).first()
    
    if not has_access:
        raise HTTPException(
            status_code=403,
            detail="No access to this tenant"
        )
    
    # Create new token with new tenant_id
    token = create_jwt_token({
        "user_id": current_user.user_id,
        "tenant_id": tenant_id
    })
    
    return {"access_token": token}
```

---

## 9.8 PHTN's Multi-Tenant Model

### The 8-Level Hierarchy

```
Level 1: Platform
   ↓
Level 2: Tenant Group
   ↓
Level 3: Tenant
   ↓
Level 4: Domain
   ↓
Level 5: Team
   ↓
Level 6: User
   ↓
Level 7: Project
   ↓
Level 8: AI Agent
```

### PHTN Database Schema

```python
class Platform(Base):
    """Level 1: Platform"""
    __tablename__ = "platforms"
    platform_id = Column(String, primary_key=True)
    name = Column(String)

class TenantGroup(Base):
    """Level 2: Tenant Group"""
    __tablename__ = "tenant_groups"
    tenant_group_id = Column(String, primary_key=True)
    platform_id = Column(String, ForeignKey("platforms.platform_id"))
    name = Column(String)

class Tenant(Base):
    """Level 3: Tenant (Organization)"""
    __tablename__ = "tenants"
    tenant_id = Column(String, primary_key=True)
    tenant_group_id = Column(String, ForeignKey("tenant_groups.tenant_group_id"))
    name = Column(String)
    subdomain = Column(String, unique=True)

class Domain(Base):
    """Level 4: Domain (Department)"""
    __tablename__ = "domains"
    domain_id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    name = Column(String)  # e.g., "Engineering", "Sales"

class Team(Base):
    """Level 5: Team"""
    __tablename__ = "teams"
    team_id = Column(String, primary_key=True)
    domain_id = Column(String, ForeignKey("domains.domain_id"))
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    name = Column(String)

class User(Base):
    """Level 6: User"""
    __tablename__ = "users"
    user_id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    email = Column(String)
    name = Column(String)

class Project(Base):
    """Level 7: Project"""
    __tablename__ = "projects"
    project_id = Column(String, primary_key=True)
    team_id = Column(String, ForeignKey("teams.team_id"))
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    name = Column(String)

class AIAgent(Base):
    """Level 8: AI Agent"""
    __tablename__ = "ai_agents"
    agent_id = Column(String, primary_key=True)
    project_id = Column(String, ForeignKey("projects.project_id"))
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    name = Column(String)
```

### PHTN Query Patterns

```python
# Get all teams in a tenant
@app.get("/tenants/{tenant_id}/teams")
async def list_tenant_teams(
    tenant_id: str,
    db: Session = Depends(get_db)
):
    teams = db.query(Team).filter(
        Team.tenant_id == tenant_id
    ).all()
    return teams

# Get team with full hierarchy
@app.get("/teams/{team_id}/hierarchy")
async def get_team_hierarchy(
    team_id: str,
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db)
):
    team = db.query(Team).filter(
        Team.team_id == team_id,
        Team.tenant_id == tenant_id
    ).first()
    
    if not team:
        raise HTTPException(status_code=404)
    
    # Load full hierarchy
    domain = db.query(Domain).filter(Domain.domain_id == team.domain_id).first()
    tenant = db.query(Tenant).filter(Tenant.tenant_id == domain.tenant_id).first()
    tenant_group = db.query(TenantGroup).filter(TenantGroup.tenant_group_id == tenant.tenant_group_id).first()
    
    return {
        "team": team,
        "domain": domain,
        "tenant": tenant,
        "tenant_group": tenant_group
    }
```

---

## 9.9 Hands-On Projects

### Project 9.1: Multi-Tenant Blog
Build blog platform where each organization has isolated posts/users.

### Project 9.2: SaaS Task Manager
Organizations → Teams → Projects → Tasks with full isolation.

### Project 9.3: Multi-Tenant E-Commerce
Separate storefronts per tenant, shared payment processing.

### Project 9.4: Tenant Analytics Dashboard
Track usage metrics per tenant with cross-tenant comparisons.

### Project 9.5: PHTN Hierarchy Simulator
Build simplified 4-level version of PHTN's hierarchy.

### Project 9.6: Tenant Onboarding System
Registration → Tenant creation → Admin setup → User invites.

---

## 9.10 Key Takeaways

✅ **Multi-tenancy = Multiple customers, shared infrastructure**  
✅ **Shared schema with tenant_id is most common**  
✅ **Always filter queries by tenant_id**  
✅ **Use middleware to extract tenant context**  
✅ **Index tenant_id columns for performance**  
✅ **PHTN uses 8-level hierarchical multi-tenancy**  
✅ **Tenant isolation is critical for security**  
✅ **Platform admins can cross tenant boundaries**  

---

## What's Next?

In **Chapter 10: RBAC Implementation**, you'll learn:
- Production RBAC implementation
- Permission checking at scale
- Role hierarchies in code
- Caching strategies for permissions
- PHTN's complete RBAC system

**Continue to:** `book/chapters/10_rbac_implementation.md`

---

**End of Chapter 9**

Total Pages: ~50
