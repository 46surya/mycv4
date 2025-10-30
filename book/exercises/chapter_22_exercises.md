# Chapter 22 Exercises: The 8-Level Hierarchical System

Practice problems for understanding PHTN's hierarchical architecture.

---

## Exercise 1: Hierarchy Understanding (Easy)

**Task:** List all 8 levels of the PHTN hierarchy in order.

**Requirements:**
- Write them from top to bottom
- Explain the purpose of each level
- Give a real-world example for each

<details>
<summary>Solution</summary>

```
1. Platform
   Purpose: Top-level container for the entire system
   Example: "PHTN AI Platform"

2. Tenant Group
   Purpose: Group related organizations
   Example: "Enterprise Customers" or "SMB Customers"

3. Tenant
   Purpose: Individual organization/customer
   Example: "Acme Corp", "Beta Inc"

4. Domain
   Purpose: Functional area within organization
   Example: "Engineering", "Sales", "Operations"

5. Team
   Purpose: Group of users working together
   Example: "Backend Team", "AI/ML Team"

6. User
   Purpose: Individual person using the system
   Example: "john.doe@acme.com"

7. Project
   Purpose: Specific work initiative
   Example: "Customer Analytics Dashboard"

8. AI Agent
   Purpose: AI workflow/application
   Example: "Code Review Agent", "Data Analysis Agent"
```
</details>

---

## Exercise 2: Hierarchy Context (Medium)

**Task:** Design a context structure that tracks position in hierarchy.

**Requirements:**
- Include all 8 levels
- Store IDs for each level
- Make levels optional (can be None)
- Add helper method to check if level is set

<details>
<summary>Solution</summary>

```python
from pydantic import BaseModel
from typing import Optional

class HierarchyContext(BaseModel):
    """Tracks position in the 8-level hierarchy"""
    
    platform_id: Optional[str] = None
    tenant_group_id: Optional[str] = None
    tenant_id: Optional[str] = None
    domain_id: Optional[str] = None
    team_id: Optional[str] = None
    user_id: Optional[str] = None
    project_id: Optional[str] = None
    agent_id: Optional[str] = None
    
    def has_level(self, level: str) -> bool:
        """Check if specific hierarchy level is set"""
        return getattr(self, f"{level}_id") is not None
    
    def get_deepest_level(self) -> str:
        """Get the deepest (most specific) level set"""
        levels = [
            "agent", "project", "user", "team",
            "domain", "tenant", "tenant_group", "platform"
        ]
        
        for level in levels:
            if self.has_level(level):
                return level
        
        return "none"
    
    def to_dict(self) -> dict:
        """Get only set levels"""
        return {
            k: v for k, v in self.dict().items()
            if v is not None
        }

# Test
context = HierarchyContext(
    tenant_id="tenant-123",
    user_id="user-456",
    project_id="project-789"
)

print(f"Has tenant: {context.has_level('tenant')}")  # True
print(f"Has domain: {context.has_level('domain')}")  # False
print(f"Deepest level: {context.get_deepest_level()}")  # project
print(f"Context: {context.to_dict()}")
```
</details>

---

## Exercise 3: Permission Inheritance (Medium)

**Task:** Implement permission checking with hierarchy inheritance.

**Requirements:**
- Check permissions at user's level
- If not found, check parent levels (up the hierarchy)
- Return first permission found
- Return False if no permission found

<details>
<summary>Solution</summary>

```python
from typing import Dict, Set

class PermissionChecker:
    def __init__(self):
        # level -> id -> set of permissions
        self.permissions: Dict[str, Dict[str, Set[str]]] = {
            "user": {},
            "team": {},
            "domain": {},
            "tenant": {},
            "platform": {}
        }
    
    def grant_permission(self, level: str, id: str, permission: str):
        """Grant permission at specific level"""
        if level not in self.permissions:
            return
        
        if id not in self.permissions[level]:
            self.permissions[level][id] = set()
        
        self.permissions[level][id].add(permission)
    
    def has_permission(
        self,
        permission: str,
        context: HierarchyContext
    ) -> bool:
        """Check if user has permission (with inheritance)"""
        
        # Check in order: user -> team -> domain -> tenant -> platform
        checks = [
            ("user", context.user_id),
            ("team", context.team_id),
            ("domain", context.domain_id),
            ("tenant", context.tenant_id),
            ("platform", context.platform_id),
        ]
        
        for level, id in checks:
            if id and level in self.permissions:
                if id in self.permissions[level]:
                    if permission in self.permissions[level][id]:
                        return True
        
        return False

# Test
checker = PermissionChecker()

# Grant permissions at different levels
checker.grant_permission("tenant", "tenant-123", "read_projects")
checker.grant_permission("team", "team-456", "create_projects")
checker.grant_permission("user", "user-789", "delete_projects")

context = HierarchyContext(
    tenant_id="tenant-123",
    team_id="team-456",
    user_id="user-789"
)

# Check permissions
print(checker.has_permission("read_projects", context))    # True (from tenant)
print(checker.has_permission("create_projects", context))  # True (from team)
print(checker.has_permission("delete_projects", context))  # True (from user)
print(checker.has_permission("admin_access", context))     # False (not granted)
```
</details>

---

## Exercise 4: Middleware Context Extraction (Hard)

**Task:** Create middleware that extracts hierarchy context from headers.

**Requirements:**
- Read hierarchy IDs from headers
- Validate each ID exists in database
- Store in request state
- Handle missing optional levels

<details>
<summary>Solution</summary>

```python
from fastapi import FastAPI, Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

app = FastAPI()

# Simulated database
hierarchy_db = {
    "tenants": {"tenant-123": {"name": "Acme"}},
    "domains": {"domain-456": {"tenant_id": "tenant-123", "name": "Engineering"}},
    "teams": {"team-789": {"domain_id": "domain-456", "name": "Backend"}},
    "users": {"user-abc": {"team_id": "team-789", "email": "john@acme.com"}},
}

class HierarchyMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        """Extract and validate hierarchy context from headers"""
        
        context = HierarchyContext()
        
        # Extract from headers
        headers_map = {
            "x-tenant-id": "tenant_id",
            "x-domain-id": "domain_id",
            "x-team-id": "team_id",
            "x-user-id": "user_id",
            "x-project-id": "project_id",
        }
        
        for header, field in headers_map.items():
            value = request.headers.get(header)
            if value:
                setattr(context, field, value)
        
        # Validate tenant (required)
        if context.tenant_id:
            if context.tenant_id not in hierarchy_db["tenants"]:
                raise HTTPException(
                    status_code=404,
                    detail=f"Tenant {context.tenant_id} not found"
                )
        
        # Validate domain (if provided)
        if context.domain_id:
            domain = hierarchy_db["domains"].get(context.domain_id)
            if not domain:
                raise HTTPException(
                    status_code=404,
                    detail=f"Domain {context.domain_id} not found"
                )
            # Check belongs to tenant
            if domain["tenant_id"] != context.tenant_id:
                raise HTTPException(
                    status_code=403,
                    detail="Domain does not belong to tenant"
                )
        
        # Store in request state
        request.state.hierarchy = context
        
        response = await call_next(request)
        return response

app.add_middleware(HierarchyMiddleware)

@app.get("/context")
async def get_context(request: Request):
    """Get current hierarchy context"""
    return request.state.hierarchy.to_dict()
```
</details>

---

## Exercise 5: Flexible Hierarchy (Hard)

**Task:** Implement logic to handle "skipped" levels in hierarchy.

**Requirements:**
- Allow skipping optional levels (e.g., no Domain)
- Validate that required relationships still make sense
- Build complete path showing skipped levels

<details>
<summary>Solution</summary>

```python
class FlexibleHierarchy:
    """Handles hierarchy with optional levels"""
    
    REQUIRED_LEVELS = ["platform", "tenant", "user"]
    OPTIONAL_LEVELS = ["tenant_group", "domain", "team", "project", "agent"]
    
    @staticmethod
    def validate_hierarchy(context: HierarchyContext) -> bool:
        """Validate hierarchy makes logical sense"""
        
        # Check required levels
        for level in FlexibleHierarchy.REQUIRED_LEVELS:
            if not context.has_level(level):
                raise ValueError(f"Required level '{level}' is missing")
        
        # Validate parent-child relationships
        if context.has_level("domain"):
            if not context.has_level("tenant"):
                raise ValueError("Domain requires Tenant")
        
        if context.has_level("team"):
            # Team can belong to domain OR tenant
            if not (context.has_level("domain") or context.has_level("tenant")):
                raise ValueError("Team requires Domain or Tenant")
        
        if context.has_level("project"):
            if not context.has_level("user"):
                raise ValueError("Project requires User")
        
        if context.has_level("agent"):
            if not context.has_level("project"):
                raise ValueError("Agent requires Project")
        
        return True
    
    @staticmethod
    def get_hierarchy_path(context: HierarchyContext) -> list:
        """Get complete hierarchy path showing skipped levels"""
        
        all_levels = [
            "platform", "tenant_group", "tenant", "domain",
            "team", "user", "project", "agent"
        ]
        
        path = []
        for level in all_levels:
            level_id = getattr(context, f"{level}_id")
            if level_id:
                path.append(f"{level}: {level_id}")
            else:
                path.append(f"{level}: [skipped]")
        
        return path

# Test
context = HierarchyContext(
    platform_id="platform-1",
    tenant_id="tenant-123",
    # domain skipped
    team_id="team-456",
    user_id="user-789"
    # project skipped
    # agent skipped
)

FlexibleHierarchy.validate_hierarchy(context)
path = FlexibleHierarchy.get_hierarchy_path(context)

for step in path:
    print(step)

# Output:
# platform: platform-1
# tenant_group: [skipped]
# tenant: tenant-123
# domain: [skipped]
# team: team-456
# user: user-789
# project: [skipped]
# agent: [skipped]
```
</details>

---

## Challenge Exercise: Complete Hierarchy System (Expert)

**Task:** Build a complete hierarchy management system.

**Requirements:**
- CRUD operations for all 8 levels
- Automatic parent-child validation
- Permission inheritance
- Context propagation
- Query filtering by hierarchy

<details>
<summary>Solution</summary>

```python
from typing import Optional, List
import uuid

class HierarchyManager:
    def __init__(self):
        self.storage = {
            "platforms": {},
            "tenant_groups": {},
            "tenants": {},
            "domains": {},
            "teams": {},
            "users": {},
            "projects": {},
            "agents": {},
        }
    
    def create_entity(
        self,
        level: str,
        name: str,
        parent_context: HierarchyContext
    ) -> str:
        """Create new entity at specified level"""
        
        entity_id = str(uuid.uuid4())
        
        entity = {
            "id": entity_id,
            "name": name,
        }
        
        # Add parent references
        if level == "tenant_group":
            entity["platform_id"] = parent_context.platform_id
        elif level == "tenant":
            entity["tenant_group_id"] = parent_context.tenant_group_id
        elif level == "domain":
            entity["tenant_id"] = parent_context.tenant_id
        elif level == "team":
            entity["domain_id"] = parent_context.domain_id
            entity["tenant_id"] = parent_context.tenant_id
        elif level == "user":
            entity["team_id"] = parent_context.team_id
            entity["tenant_id"] = parent_context.tenant_id
        elif level == "project":
            entity["user_id"] = parent_context.user_id
            entity["tenant_id"] = parent_context.tenant_id
        elif level == "agent":
            entity["project_id"] = parent_context.project_id
            entity["user_id"] = parent_context.user_id
        
        self.storage[f"{level}s"][entity_id] = entity
        return entity_id
    
    def query_by_hierarchy(
        self,
        level: str,
        context: HierarchyContext
    ) -> List[dict]:
        """Query entities filtered by hierarchy context"""
        
        results = []
        
        for entity in self.storage[f"{level}s"].values():
            # Check if entity belongs to context
            match = True
            
            if context.tenant_id:
                if entity.get("tenant_id") != context.tenant_id:
                    match = False
            
            if context.domain_id:
                if entity.get("domain_id") != context.domain_id:
                    match = False
            
            if context.team_id:
                if entity.get("team_id") != context.team_id:
                    match = False
            
            if match:
                results.append(entity)
        
        return results

# Test
manager = HierarchyManager()

# Create hierarchy
platform_id = manager.create_entity("platforms", "PHTN", HierarchyContext())

context = HierarchyContext(platform_id=platform_id)
tg_id = manager.create_entity("tenant_groups", "Enterprise", context)

context.tenant_group_id = tg_id
tenant_id = manager.create_entity("tenants", "Acme Corp", context)

context.tenant_id = tenant_id
domain_id = manager.create_entity("domains", "Engineering", context)

# Query all domains for tenant
domains = manager.query_by_hierarchy(
    "domains",
    HierarchyContext(tenant_id=tenant_id)
)

print(f"Found {len(domains)} domains")
for domain in domains:
    print(f"  - {domain['name']}")
```
</details>

---

**Total Exercises: 6 (1 Easy, 2 Medium, 3 Hard)**

Master the 8-level hierarchical system with these exercises!
