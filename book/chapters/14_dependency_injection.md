# Chapter 14: Dependency Injection - Advanced Patterns

**Chapter Goal:** Master advanced dependency injection - the backbone of PHTN's architecture.

**Time to Complete:** 1 week  
**Hands-On Projects:** 4  
**Exercises:** 15  

---

## Table of Contents
14.1 DI Fundamentals Recap  
14.2 Dependency Scopes  
14.3 Sub-Dependencies  
14.4 Dependency Caching  
14.5 Dependency Overrides (Testing)  
14.6 Class-Based Dependencies  
14.7 Generator Dependencies  
14.8 Security Dependencies  
14.9 PHTN's DI System  
14.10 Hands-On Projects  
14.11 Key Takeaways  

---

## 14.1 DI Fundamentals Recap

### Basic Dependency

```python
from fastapi import Depends

async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/users")
async def list_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users
```

### Benefits

✅ **Decoupling**: Endpoint doesn't create dependencies  
✅ **Reusability**: Same dependency in multiple endpoints  
✅ **Testability**: Easy to mock/override  
✅ **Composition**: Dependencies can depend on other dependencies  

---

## 14.2 Dependency Scopes

### Request-Scoped (Default)

```python
# New instance per request
async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/endpoint1")
async def endpoint1(db: Session = Depends(get_db)):
    # Gets new DB session
    pass

@app.get("/endpoint2")
async def endpoint2(db: Session = Depends(get_db)):
    # Gets new DB session (different from endpoint1)
    pass
```

### Shared Within Request

```python
# Same instance shared within single request
from functools import lru_cache

@lru_cache()
def get_settings():
    return Settings()

@app.get("/endpoint")
async def endpoint(
    settings1: Settings = Depends(get_settings),
    settings2: Settings = Depends(get_settings)
):
    # settings1 and settings2 are the SAME instance
    assert settings1 is settings2
```

### Application-Scoped (Singleton)

```python
# Single instance for entire application lifetime

class Database:
    def __init__(self):
        self.pool = create_connection_pool()

# Create once at startup
db_instance = Database()

def get_db():
    return db_instance

@app.get("/endpoint")
async def endpoint(db: Database = Depends(get_db)):
    # Always gets same db_instance
    pass
```

---

## 14.3 Sub-Dependencies

### Nested Dependencies

```python
# Level 1: Get token
async def get_token(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401)
    return authorization.replace("Bearer ", "")

# Level 2: Verify token
async def get_user_id(token: str = Depends(get_token)):
    try:
        payload = jwt.decode(token, SECRET_KEY)
        return payload["user_id"]
    except jwt.JWTError:
        raise HTTPException(status_code=401)

# Level 3: Get user from DB
async def get_current_user(
    user_id: str = Depends(get_user_id),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404)
    return user

# Use in endpoint
@app.get("/profile")
async def get_profile(current_user: User = Depends(get_current_user)):
    # FastAPI automatically resolves:
    # 1. get_db()
    # 2. get_token()
    # 3. get_user_id(token)
    # 4. get_current_user(user_id, db)
    return current_user
```

### Dependency Tree

```
get_profile
    ↓ depends on
get_current_user
    ├→ get_user_id
    │   └→ get_token
    │       └→ Header("Authorization")
    └→ get_db
```

---

## 14.4 Dependency Caching

### Cache Within Request

```python
from functools import lru_cache

# Cached - called once per request
@lru_cache()
async def get_current_user_cached(
    user_id: str = Depends(get_user_id),
    db: Session = Depends(get_db)
):
    # Only queries DB once per request
    print("Querying database...")
    return db.query(User).filter(User.user_id == user_id).first()

@app.get("/endpoint")
async def endpoint(
    user1: User = Depends(get_current_user_cached),
    user2: User = Depends(get_current_user_cached),
    user3: User = Depends(get_current_user_cached)
):
    # "Querying database..." printed only ONCE
    # user1, user2, user3 are the same instance
    pass
```

### Redis Cache

```python
import redis
import json
from typing import Optional

redis_client = redis.Redis()

def get_user_from_cache(user_id: str) -> Optional[User]:
    """Get user from Redis cache"""
    cached = redis_client.get(f"user:{user_id}")
    if cached:
        return User(**json.loads(cached))
    return None

def cache_user(user: User):
    """Cache user in Redis"""
    redis_client.setex(
        f"user:{user.user_id}",
        3600,  # 1 hour
        json.dumps(user.dict())
    )

async def get_current_user_with_cache(
    user_id: str = Depends(get_user_id),
    db: Session = Depends(get_db)
) -> User:
    # Try cache first
    user = get_user_from_cache(user_id)
    if user:
        return user
    
    # Query database
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404)
    
    # Cache for next time
    cache_user(user)
    
    return user
```

---

## 14.5 Dependency Overrides (Testing)

### Override for Testing

```python
from fastapi.testclient import TestClient

app = FastAPI()

# Real dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Mock dependency
def get_test_db():
    # Return mock database
    return MagicMock()

# Override in tests
def test_endpoint():
    app.dependency_overrides[get_db] = get_test_db
    
    client = TestClient(app)
    response = client.get("/users")
    
    # Clear override
    app.dependency_overrides = {}
```

### Testing with Fixtures

```python
import pytest

@pytest.fixture
def test_db():
    """Create test database"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    yield db
    db.close()

@pytest.fixture
def client(test_db):
    """Create test client with overridden DB"""
    def override_get_db():
        yield test_db
    
    app.dependency_overrides[get_db] = override_get_db
    
    yield TestClient(app)
    
    app.dependency_overrides = {}

def test_create_user(client):
    response = client.post("/users", json={
        "email": "test@example.com",
        "password": "Test123",
        "name": "Test User"
    })
    assert response.status_code == 201
```

---

## 14.6 Class-Based Dependencies

### Simple Class Dependency

```python
from fastapi import Query

class Pagination:
    def __init__(
        self,
        skip: int = Query(0, ge=0),
        limit: int = Query(10, ge=1, le=100)
    ):
        self.skip = skip
        self.limit = limit

@app.get("/users")
async def list_users(
    pagination: Pagination = Depends(),
    db: Session = Depends(get_db)
):
    users = db.query(User).offset(
        pagination.skip
    ).limit(
        pagination.limit
    ).all()
    return users
```

### Complex Class Dependency

```python
class FilterParams:
    def __init__(
        self,
        search: Optional[str] = Query(None),
        role: Optional[str] = Query(None),
        is_active: Optional[bool] = Query(None),
        created_after: Optional[datetime] = Query(None)
    ):
        self.search = search
        self.role = role
        self.is_active = is_active
        self.created_after = created_after
    
    def apply_to_query(self, query):
        """Apply filters to SQLAlchemy query"""
        if self.search:
            query = query.filter(
                or_(
                    User.name.ilike(f"%{self.search}%"),
                    User.email.ilike(f"%{self.search}%")
                )
            )
        
        if self.role:
            query = query.filter(User.role == self.role)
        
        if self.is_active is not None:
            query = query.filter(User.is_active == self.is_active)
        
        if self.created_after:
            query = query.filter(User.created_at >= self.created_after)
        
        return query

@app.get("/users")
async def list_users(
    filters: FilterParams = Depends(),
    db: Session = Depends(get_db)
):
    query = db.query(User)
    query = filters.apply_to_query(query)
    users = query.all()
    return users
```

---

## 14.7 Generator Dependencies

### Database Session (Cleanup)

```python
async def get_db():
    db = SessionLocal()
    try:
        yield db  # Endpoint runs here
    finally:
        db.close()  # Always runs, even on exception
```

### File Operations

```python
async def get_file_handle(filename: str):
    f = open(filename, 'r')
    try:
        yield f
    finally:
        f.close()

@app.get("/read-file")
async def read_file(file: file = Depends(get_file_handle)):
    content = file.read()
    return {"content": content}
```

### Transaction Management

```python
async def get_db_transaction():
    db = SessionLocal()
    try:
        yield db
        db.commit()  # Commit if successful
    except Exception:
        db.rollback()  # Rollback on error
        raise
    finally:
        db.close()

@app.post("/users")
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db_transaction)
):
    # If this raises exception, transaction rolls back
    user = User(**user_data.dict())
    db.add(user)
    # No need to call commit - dependency handles it
    return user
```

---

## 14.8 Security Dependencies

### Permission Checker

```python
def require_permission(permission: str):
    """Factory to create permission dependency"""
    async def permission_dependency(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        # Check permission
        has_perm = await check_user_permission(
            current_user.user_id,
            permission,
            db
        )
        
        if not has_perm:
            raise HTTPException(
                status_code=403,
                detail=f"Permission '{permission}' required"
            )
        
        return current_user
    
    return permission_dependency

# Use in endpoints
@app.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    _: User = Depends(require_permission("users:delete"))
):
    # Only executes if user has permission
    pass
```

### Tenant Scoped Access

```python
def require_tenant_access():
    """Ensure user can access current tenant"""
    async def check_access(
        current_user: User = Depends(get_current_user),
        tenant_id: str = Depends(get_tenant_id)
    ):
        if current_user.tenant_id != tenant_id:
            raise HTTPException(
                status_code=403,
                detail="No access to this tenant"
            )
        return current_user
    
    return check_access

@app.get("/tenants/{tenant_id}/users")
async def list_tenant_users(
    tenant_id: str,
    _: User = Depends(require_tenant_access())
):
    # User has access to this tenant
    pass
```

---

## 14.9 PHTN's DI System

### Complete Dependency Stack

```python
# Base dependencies
async def get_db() -> Session:
    """Database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def get_tenant_id(request: Request) -> str:
    """Current tenant ID from middleware"""
    if not hasattr(request.state, 'tenant_id'):
        raise HTTPException(status_code=400, detail="No tenant context")
    return request.state.tenant_id

async def get_current_user(request: Request) -> User:
    """Current authenticated user"""
    if not hasattr(request.state, 'user_id'):
        raise HTTPException(status_code=401, detail="Not authenticated")
    return await get_user_by_id(request.state.user_id)

# Repository dependencies
async def get_user_repository(
    db: Session = Depends(get_db)
) -> UserRepository:
    return UserRepository(db)

async def get_team_repository(
    db: Session = Depends(get_db)
) -> TeamRepository:
    return TeamRepository(db)

async def get_project_repository(
    db: Session = Depends(get_db)
) -> ProjectRepository:
    return ProjectRepository(db)

# Service dependencies
async def get_user_service(
    user_repo: UserRepository = Depends(get_user_repository),
    email_service: EmailService = Depends(get_email_service),
    audit_service: AuditService = Depends(get_audit_service)
) -> UserService:
    return UserService(user_repo, email_service, audit_service)

async def get_team_service(
    team_repo: TeamRepository = Depends(get_team_repository),
    user_repo: UserRepository = Depends(get_user_repository),
    permission_service: PermissionService = Depends(get_permission_service)
) -> TeamService:
    return TeamService(team_repo, user_repo, permission_service)

# Permission dependencies
def require_phtn_permission(permission: str):
    """PHTN permission checker"""
    async def check(
        current_user: User = Depends(get_current_user),
        tenant_id: str = Depends(get_tenant_id),
        permission_service: PermissionService = Depends(get_permission_service)
    ):
        has_perm = await permission_service.check_permission(
            user_id=current_user.user_id,
            permission=permission,
            tenant_id=tenant_id
        )
        
        if not has_perm:
            raise HTTPException(status_code=403, detail="Permission denied")
        
        return current_user
    
    return check

# Use in endpoints
@app.post("/teams")
async def create_team(
    team_data: TeamCreate,
    tenant_id: str = Depends(get_tenant_id),
    current_user: User = Depends(require_phtn_permission("team:create")),
    team_service: TeamService = Depends(get_team_service)
):
    team = await team_service.create_team(team_data, tenant_id, current_user.user_id)
    return team
```

---

## 14.10 Hands-On Projects

### Project 14.1: Complete DI System
Build app with repositories, services, all using DI.

### Project 14.2: Permission System
Implement full permission checking with DI.

### Project 14.3: Testing with Overrides
Write tests using dependency overrides.

### Project 14.4: Multi-Tenant DI
Implement tenant-scoped dependencies.

---

## 14.11 Key Takeaways

✅ **DI decouples code from dependencies**  
✅ **Dependencies can depend on other dependencies**  
✅ **Use `Depends()` for all reusable logic**  
✅ **Cache dependencies with `@lru_cache()`**  
✅ **Override dependencies for testing**  
✅ **Generator dependencies handle cleanup**  
✅ **Class-based dependencies for complex logic**  
✅ **PHTN uses DI for repositories, services, permissions**  

---

## 🎉 Part II Complete!

**Congratulations!** You've completed **Part II: Architectural Patterns** (Chapters 8-14).

You now understand:
- ✅ FastAPI framework deep dive
- ✅ Multi-tenant architecture
- ✅ Production RBAC implementation
- ✅ Repository pattern for data access
- ✅ Service layer for business logic
- ✅ Middleware for cross-cutting concerns
- ✅ Advanced dependency injection

---

## What's Next?

**Part III: Advanced Backend** (Chapters 15-21) covers:

- JWT tokens deep dive
- Password security
- Database connection pooling
- Async Python mastery
- WebSocket architecture
- Message queuing
- Observability (logging, metrics, tracing)

**Part IV: PHTN Middleware** (Chapters 22-27) covers:

- The 8-level hierarchical system
- LangFlow integration
- Ontological intelligence
- Complete request flow
- Building PHTN middleware
- Production deployment

**Ready to continue?** Tell me which part you'd like next!

---

**End of Chapter 14 & Part II**

Total Pages: ~50
