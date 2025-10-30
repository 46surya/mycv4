# Multi-Tenant Application Starter

Demonstrates tenant isolation with middleware and automatic tenant scoping.

## Key Features

- ✅ Tenant creation
- ✅ Automatic tenant context from headers
- ✅ Tenant isolation in all queries
- ✅ Context variables for tenant tracking

## Setup

```bash
pip install fastapi uvicorn sqlalchemy pydantic
```

## Run

```bash
uvicorn main:app --reload
```

## Usage

### 1. Create Tenants

```bash
# Create Tenant A
curl -X POST "http://localhost:8000/tenants" \
  -H "Content-Type: application/json" \
  -d '{"name": "Acme Corp"}'

# Response: {"tenant_id": "abc-123", "name": "Acme Corp"}

# Create Tenant B
curl -X POST "http://localhost:8000/tenants" \
  -H "Content-Type: application/json" \
  -d '{"name": "Beta Inc"}'

# Response: {"tenant_id": "def-456", "name": "Beta Inc"}
```

### 2. Create Projects (Tenant-Scoped)

```bash
# Create project for Tenant A
curl -X POST "http://localhost:8000/projects" \
  -H "Content-Type: application/json" \
  -H "X-Tenant-ID: abc-123" \
  -d '{"name": "Project Alpha"}'

# Create another project for Tenant A
curl -X POST "http://localhost:8000/projects" \
  -H "Content-Type: application/json" \
  -H "X-Tenant-ID: abc-123" \
  -d '{"name": "Project Beta"}'

# Create project for Tenant B
curl -X POST "http://localhost:8000/projects" \
  -H "Content-Type: application/json" \
  -H "X-Tenant-ID: def-456" \
  -d '{"name": "Project Gamma"}'
```

### 3. List Projects (Isolated by Tenant)

```bash
# List projects for Tenant A (sees only 2 projects)
curl "http://localhost:8000/projects" \
  -H "X-Tenant-ID: abc-123"

# List projects for Tenant B (sees only 1 project)
curl "http://localhost:8000/projects" \
  -H "X-Tenant-ID: def-456"
```

## Key Concepts Demonstrated

### 1. Tenant Middleware
```python
@app.middleware("http")
async def tenant_middleware(request: Request, call_next):
    # Extracts tenant from X-Tenant-ID header
    # Sets in context variable
    # All subsequent code has access to tenant
```

### 2. Automatic Tenant Scoping
```python
# Projects are ALWAYS filtered by tenant
projects = db.query(Project).filter(
    Project.tenant_id == tenant_id  # From context
).all()
```

### 3. Context Variables
```python
# Thread-safe tenant tracking
current_tenant_id: ContextVar[Optional[str]] = ContextVar("current_tenant_id")
```

## Testing Tenant Isolation

```bash
# Tenant A tries to access Tenant B's project
curl "http://localhost:8000/projects/{project_from_tenant_b}" \
  -H "X-Tenant-ID: abc-123"

# Result: 404 Not Found (proper isolation!)
```

## Next Steps

- Add user authentication
- Add tenant-user relationships
- Add tenant-specific settings
- Add billing per tenant
- Add usage quotas
