# Appendix E: Architecture Patterns Summary

Quick reference for all major architectural patterns covered in the book.

---

## Repository Pattern

**Purpose:** Abstract data access logic from business logic

**Structure:**
```
Controller → Service → Repository → Database
```

**Key Characteristics:**
- Encapsulates database queries
- Provides collection-like interface
- Returns domain models (not DB models)
- Enables easy testing (mock repositories)

**Example:**
```python
class UserRepository:
    def get_by_id(self, user_id: str) -> User:
        # Database logic here
        pass
    
    def get_all(self) -> List[User]:
        pass
    
    def create(self, user: User) -> User:
        pass
```

**When to Use:**
- Complex database queries
- Multiple data sources
- Need to mock database in tests
- Want to change database later

---

## Service Layer Pattern

**Purpose:** Centralize business logic

**Structure:**
```
Controller → Service Layer → Repository
```

**Key Characteristics:**
- Contains business logic
- Orchestrates multiple repositories
- Handles transactions
- Independent of HTTP/transport layer

**Example:**
```python
class UserService:
    def __init__(self, user_repo, email_service):
        self.user_repo = user_repo
        self.email_service = email_service
    
    def register_user(self, email: str, password: str):
        # Business logic
        if self.user_repo.exists(email):
            raise DuplicateUserError()
        
        user = self.user_repo.create(email, password)
        self.email_service.send_welcome(user)
        return user
```

**When to Use:**
- Complex business logic
- Operations spanning multiple entities
- Need to reuse logic across endpoints
- Background jobs need same logic

---

## Middleware Pattern

**Purpose:** Process requests/responses in pipeline

**Structure:**
```
Request → Middleware 1 → Middleware 2 → ... → Handler
         ↓
         Middleware 1 ← Middleware 2 ← ... ← Response
```

**Key Characteristics:**
- Executed for every request
- Can modify request/response
- Can short-circuit pipeline
- Executed in order

**Example:**
```python
@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    start_time = time.time()
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    logger.info(f"{request.method} {request.url} - {duration}s")
    
    return response
```

**Common Uses:**
- Logging
- Authentication
- CORS
- Error handling
- Request timing

---

## Dependency Injection Pattern

**Purpose:** Provide dependencies to components

**Structure:**
```python
# Define dependency
def get_db():
    db = Database()
    try:
        yield db
    finally:
        db.close()

# Inject dependency
@app.get("/users")
async def list_users(db = Depends(get_db)):
    return db.query(User).all()
```

**Key Characteristics:**
- Dependencies declared in function signature
- Framework provides dependencies
- Enables testing with mocks
- Manages resource lifecycle

**Benefits:**
- Loose coupling
- Easy testing
- Clear dependencies
- Resource management

---

## Multi-Tenant Pattern

**Purpose:** Serve multiple customers with single instance

**Isolation Strategies:**

### 1. Separate Database per Tenant
```
Tenant A → Database A
Tenant B → Database B
```
- Strongest isolation
- Easy backup/restore
- Higher cost

### 2. Shared Database, Separate Schemas
```
Database
  ├── Schema A (Tenant A)
  └── Schema B (Tenant B)
```
- Good isolation
- Moderate cost
- PostgreSQL schemas

### 3. Shared Database, Shared Schema
```
Table: users
  ├── tenant_id: A (Tenant A users)
  └── tenant_id: B (Tenant B users)
```
- Lowest cost
- Must filter every query
- Row-level security

**Implementation:**
```python
# Middleware sets tenant context
@app.middleware("http")
async def tenant_middleware(request: Request, call_next):
    tenant_id = request.headers.get("X-Tenant-ID")
    set_current_tenant(tenant_id)
    return await call_next(request)

# Queries auto-filter by tenant
users = db.query(User).filter(
    User.tenant_id == get_current_tenant()
).all()
```

---

## RBAC Pattern

**Purpose:** Control access based on roles

**Components:**
1. **Users** - People using the system
2. **Roles** - Collections of permissions
3. **Permissions** - Specific actions
4. **Resources** - Things to access

**Structure:**
```
User → has → Role → contains → Permissions
                        ↓
                     Resource
```

**Example:**
```python
# Define permissions
CREATE_PROJECT = "project:create"
READ_PROJECT = "project:read"

# Define roles
ADMIN_ROLE = {
    "name": "Admin",
    "permissions": [CREATE_PROJECT, READ_PROJECT]
}

# Check permission
def has_permission(user: User, permission: str) -> bool:
    for role in user.roles:
        if permission in role.permissions:
            return True
    return False
```

**Best Practices:**
- Principle of least privilege
- Role hierarchies
- Permission naming convention
- Regular permission audits

---

## API Gateway Pattern

**Purpose:** Single entry point for multiple services

**Structure:**
```
Client → API Gateway → Service A
                   → Service B
                   → Service C
```

**Responsibilities:**
- Request routing
- Authentication
- Rate limiting
- Load balancing
- Response aggregation

**Example:**
```python
@app.get("/user-dashboard")
async def get_dashboard(user_id: str):
    # Call multiple services
    user = await user_service.get_user(user_id)
    projects = await project_service.get_projects(user_id)
    stats = await analytics_service.get_stats(user_id)
    
    # Aggregate response
    return {
        "user": user,
        "projects": projects,
        "stats": stats
    }
```

---

## Circuit Breaker Pattern

**Purpose:** Prevent cascading failures

**States:**
1. **Closed** - Normal operation
2. **Open** - Too many failures, reject requests
3. **Half-Open** - Testing if service recovered

**Example:**
```python
class CircuitBreaker:
    def __init__(self, failure_threshold=5):
        self.failure_count = 0
        self.threshold = failure_threshold
        self.state = "closed"
    
    async def call(self, func):
        if self.state == "open":
            raise CircuitBreakerOpen()
        
        try:
            result = await func()
            self.failure_count = 0
            return result
        except Exception as e:
            self.failure_count += 1
            if self.failure_count >= self.threshold:
                self.state = "open"
            raise
```

---

## Event-Driven Pattern

**Purpose:** Decouple components via events

**Structure:**
```
Component A → publishes → Event
                            ↓
Component B ← subscribes ← Event
```

**Example:**
```python
# Event
class UserRegistered:
    user_id: str
    email: str

# Publisher
def register_user(email: str):
    user = create_user(email)
    event_bus.publish(UserRegistered(user.id, user.email))

# Subscribers
@event_bus.subscribe(UserRegistered)
async def send_welcome_email(event: UserRegistered):
    await email_service.send_welcome(event.email)

@event_bus.subscribe(UserRegistered)
async def create_default_project(event: UserRegistered):
    await project_service.create_default(event.user_id)
```

**Benefits:**
- Loose coupling
- Extensibility
- Async processing
- Event sourcing

---

## Saga Pattern

**Purpose:** Manage distributed transactions

**Types:**

### 1. Choreography (Event-Based)
```
Service A → Event → Service B → Event → Service C
```

### 2. Orchestration (Central Controller)
```
Orchestrator → Service A
            → Service B
            → Service C
```

**Example (Orchestration):**
```python
class OrderSaga:
    async def execute(self, order_data):
        try:
            # Step 1: Reserve inventory
            inventory_id = await inventory_service.reserve(order_data)
            
            # Step 2: Process payment
            payment_id = await payment_service.charge(order_data)
            
            # Step 3: Ship order
            shipment_id = await shipping_service.ship(order_data)
            
            return {"status": "success"}
        
        except InventoryError:
            # No compensation needed
            raise
        
        except PaymentError:
            # Compensate: release inventory
            await inventory_service.release(inventory_id)
            raise
        
        except ShippingError:
            # Compensate: refund payment, release inventory
            await payment_service.refund(payment_id)
            await inventory_service.release(inventory_id)
            raise
```

---

## Summary Table

| Pattern | Purpose | When to Use |
|---------|---------|-------------|
| **Repository** | Abstract data access | Complex queries, testing |
| **Service Layer** | Business logic | Complex operations |
| **Middleware** | Request/response processing | Cross-cutting concerns |
| **Dependency Injection** | Provide dependencies | Loose coupling, testing |
| **Multi-Tenant** | Serve multiple customers | SaaS applications |
| **RBAC** | Access control | Permissions management |
| **API Gateway** | Single entry point | Microservices |
| **Circuit Breaker** | Prevent failures | External service calls |
| **Event-Driven** | Decouple components | Async workflows |
| **Saga** | Distributed transactions | Multi-service operations |

---

**End of Architecture Patterns**
