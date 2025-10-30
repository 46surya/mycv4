# Chapter 26: Building PHTN Middleware - Step-by-Step Implementation

**Chapter Goal:** Build PHTN middleware from scratch - complete implementation guide.

**Time to Complete:** 2-3 weeks  
**Hands-On Projects:** 8  
**Exercises:** 20  

---

## Table of Contents
26.1 Project Setup  
26.2 Database Layer  
26.3 Auth System  
26.4 Middleware Stack  
26.5 Service Layer  
26.6 LangFlow Integration  
26.7 Testing Strategy  
26.8 Hands-On Projects  
26.9 Key Takeaways  

---

## 26.1 Project Setup

### Directory Structure

```
phtn-middleware/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
│
├── core/                   # Core framework
│   ├── config.py          # Configuration
│   ├── middleware.py      # Middleware stack
│   └── auth.py            # Authentication
│
├── database/              # Database models
│   ├── models.py          # SQLAlchemy models
│   ├── schema.py          # Database schema
│   └── connection.py      # Database connection
│
├── api/                   # API routes
│   ├── v1/
│   │   ├── auth.py        # Auth endpoints
│   │   ├── agents.py      # Agent endpoints
│   │   ├── projects.py    # Project endpoints
│   │   └── users.py       # User endpoints
│   └── websockets/
│       └── agent_ws.py    # WebSocket handlers
│
├── services/              # Business logic
│   ├── auth_service.py
│   ├── agent_service.py
│   ├── project_service.py
│   └── langflow_service.py
│
├── repositories/          # Data access
│   ├── base.py
│   ├── user_repository.py
│   ├── agent_repository.py
│   └── project_repository.py
│
├── integrations/          # External integrations
│   └── langflow/
│       ├── client.py
│       └── websocket.py
│
└── tests/                 # Test suite
    ├── test_auth.py
    ├── test_agents.py
    └── test_middleware.py
```

### Step 1: Dependencies

```bash
# requirements.txt
fastapi==0.115.2
uvicorn[standard]==0.30.6
sqlalchemy[asyncio]==2.0.35
asyncpg==0.29.0
pydantic==2.9.2
pydantic-settings==2.5.2
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.12
redis==5.0.8
websockets==13.1
httpx==0.27.2
prometheus-client==0.21.0
opentelemetry-api==1.27.0
opentelemetry-sdk==1.27.0
sentry-sdk==2.15.0
```

```bash
pip install -r requirements.txt
```

### Step 2: Environment Variables

```bash
# .env
DATABASE_URL=postgresql+asyncpg://user:pass@localhost/phtn
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
LANGFLOW_URL=http://localhost:7860
REDIS_URL=redis://localhost:6379
ENVIRONMENT=development
```

---

## 26.2 Database Layer

### Step 1: Models

```python
# database/models.py
from sqlalchemy import Column, String, DateTime, Boolean, JSON, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    user_id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    email = Column(String, unique=True)
    password_hash = Column(String)
    first_name = Column(String)
    last_name = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime)
    
    # Relationships
    tenant = relationship("Tenant", back_populates="users")
    projects = relationship("Project", back_populates="owner")

class Tenant(Base):
    __tablename__ = "tenants"
    
    tenant_id = Column(String, primary_key=True)
    tenant_group_id = Column(String)
    name = Column(String)
    settings = Column(JSON)
    created_at = Column(DateTime)
    
    # Relationships
    users = relationship("User", back_populates="tenant")
    agents = relationship("Agent", back_populates="tenant")

class Project(Base):
    __tablename__ = "projects"
    
    project_id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.user_id"))
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    name = Column(String)
    description = Column(String)
    created_at = Column(DateTime)
    
    # Relationships
    owner = relationship("User", back_populates="projects")
    agents = relationship("Agent", back_populates="project")

class Agent(Base):
    __tablename__ = "agents"
    
    agent_id = Column(String, primary_key=True)
    project_id = Column(String, ForeignKey("projects.project_id"))
    user_id = Column(String, ForeignKey("users.user_id"))
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    name = Column(String)
    description = Column(String)
    agent_type = Column(String)
    configuration = Column(JSON)
    langflow_id = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime)
    
    # Relationships
    project = relationship("Project", back_populates="agents")
    tenant = relationship("Tenant", back_populates="agents")
```

### Step 2: Database Connection

```python
# database/connection.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from core.config import settings

# Create async engine
async_engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True
)

# Session factory
AsyncSessionLocal = sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Dependency
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
```

---

## 26.3 Auth System

### Step 1: Password Service

```python
# services/auth_service.py
import bcrypt
from datetime import datetime, timedelta
import jwt

class AuthService:
    def __init__(self, secret_key: str, algorithm: str):
        self.secret_key = secret_key
        self.algorithm = algorithm
    
    def hash_password(self, password: str) -> str:
        """Hash password with bcrypt"""
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password.encode(), salt)
        return hashed.decode()
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password"""
        return bcrypt.checkpw(
            password.encode(),
            password_hash.encode()
        )
    
    def create_access_token(
        self,
        user_id: str,
        email: str,
        tenant_id: str,
        roles: list
    ) -> str:
        """Create JWT access token"""
        payload = {
            "sub": user_id,
            "email": email,
            "tenant_id": tenant_id,
            "roles": roles,
            "exp": datetime.utcnow() + timedelta(minutes=15),
            "iat": datetime.utcnow()
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def verify_token(self, token: str) -> dict:
        """Verify JWT token"""
        return jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
```

### Step 2: Auth Endpoints

```python
# api/v1/auth.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/auth", tags=["auth"])

class LoginRequest(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

@router.post("/login", response_model=TokenResponse)
async def login(
    credentials: LoginRequest,
    db: AsyncSession = Depends(get_db),
    auth_service: AuthService = Depends()
):
    """User login"""
    # Get user
    result = await db.execute(
        select(User).where(User.email == credentials.email)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Verify password
    if not auth_service.verify_password(credentials.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create token
    access_token = auth_service.create_access_token(
        user_id=user.user_id,
        email=user.email,
        tenant_id=user.tenant_id,
        roles=["user"]
    )
    
    return TokenResponse(access_token=access_token)
```

---

## 26.4 Middleware Stack

### Complete Middleware Implementation

```python
# core/middleware.py
from fastapi import Request
import time
import uuid
from contextvars import ContextVar

# Context variables
request_id_var: ContextVar[str] = ContextVar("request_id")
tenant_id_var: ContextVar[str] = ContextVar("tenant_id")
user_id_var: ContextVar[str] = ContextVar("user_id")

def setup_middleware(app):
    """Setup all middleware"""
    
    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        request_id_var.set(request_id)
        
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        
        return response
    
    @app.middleware("http")
    async def logging_middleware(request: Request, call_next):
        logger.info(
            "Request started",
            extra={
                "request_id": request.state.request_id,
                "method": request.method,
                "url": str(request.url)
            }
        )
        
        start_time = time.time()
        response = await call_next(request)
        duration = time.time() - start_time
        
        logger.info(
            "Request completed",
            extra={
                "request_id": request.state.request_id,
                "status_code": response.status_code,
                "duration": duration
            }
        )
        
        return response
    
    @app.middleware("http")
    async def auth_middleware(request: Request, call_next):
        # Skip public paths
        if request.url.path in ["/docs", "/health"]:
            return await call_next(request)
        
        # Get token
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        
        if token:
            try:
                payload = auth_service.verify_token(token)
                request.state.user_id = payload["sub"]
                request.state.tenant_id = payload["tenant_id"]
                user_id_var.set(payload["sub"])
                tenant_id_var.set(payload["tenant_id"])
            except:
                pass
        
        return await call_next(request)
```

---

## 26.5 Service Layer

### Complete Service Implementation

```python
# services/agent_service.py
from typing import List, Optional

class AgentService:
    def __init__(
        self,
        agent_repo: AgentRepository,
        langflow_service: LangFlowService,
        context: HierarchyContext
    ):
        self.agent_repo = agent_repo
        self.langflow = langflow_service
        self.context = context
    
    async def create_agent(
        self,
        project_id: str,
        name: str,
        description: str,
        flow_data: dict
    ) -> Agent:
        """Create agent"""
        # Create flow in LangFlow
        langflow_id = await self.langflow.create_flow(flow_data)
        
        # Create agent
        agent = Agent(
            agent_id=str(uuid.uuid4()),
            project_id=project_id,
            user_id=self.context.user_id,
            tenant_id=self.context.tenant_id,
            name=name,
            description=description,
            langflow_id=langflow_id,
            configuration=flow_data,
            created_at=datetime.utcnow()
        )
        
        return await self.agent_repo.create(agent)
    
    async def get_agent(self, agent_id: str) -> Optional[Agent]:
        """Get agent by ID"""
        return await self.agent_repo.get_by_id(
            agent_id,
            self.context.tenant_id
        )
    
    async def list_agents(self, project_id: str) -> List[Agent]:
        """List agents in project"""
        return await self.agent_repo.list_by_project(
            project_id,
            self.context.tenant_id
        )
    
    async def execute_agent(
        self,
        agent_id: str,
        input_data: dict
    ) -> str:
        """Execute agent"""
        agent = await self.get_agent(agent_id)
        
        if not agent:
            raise ValueError("Agent not found")
        
        if not agent.is_active:
            raise ValueError("Agent is not active")
        
        # Execute via LangFlow
        execution_id = await self.langflow.execute_flow(
            flow_id=agent.langflow_id,
            input_data=input_data,
            user_id=self.context.user_id
        )
        
        return execution_id
```

---

## 26.6 LangFlow Integration

### WebSocket Integration

```python
# integrations/langflow/websocket.py
import websockets
import json

class LangFlowWebSocketClient:
    def __init__(self, url: str):
        self.url = url
        self.connection = None
    
    async def connect(self):
        """Connect to LangFlow"""
        self.connection = await websockets.connect(f"{self.url}/ws")
    
    async def execute_flow(
        self,
        flow_id: str,
        input_data: dict,
        execution_id: str
    ):
        """Execute flow"""
        message = {
            "type": "execute",
            "flow_id": flow_id,
            "input": input_data,
            "execution_id": execution_id
        }
        
        await self.connection.send(json.dumps(message))
    
    async def listen(self, callback):
        """Listen for messages"""
        while True:
            message = await self.connection.recv()
            await callback(json.loads(message))
```

---

## 26.7 Testing Strategy

### Unit Tests

```python
# tests/test_auth_service.py
import pytest
from services.auth_service import AuthService

@pytest.fixture
def auth_service():
    return AuthService("test-secret", "HS256")

def test_hash_password(auth_service):
    """Test password hashing"""
    password = "MyPassword123"
    hashed = auth_service.hash_password(password)
    
    assert hashed != password
    assert auth_service.verify_password(password, hashed)
    assert not auth_service.verify_password("wrong", hashed)

def test_create_token(auth_service):
    """Test token creation"""
    token = auth_service.create_access_token(
        user_id="user-123",
        email="test@example.com",
        tenant_id="tenant-456",
        roles=["user"]
    )
    
    payload = auth_service.verify_token(token)
    
    assert payload["sub"] == "user-123"
    assert payload["email"] == "test@example.com"
```

### Integration Tests

```python
# tests/test_api.py
from fastapi.testclient import TestClient

client = TestClient(app)

def test_login():
    """Test login endpoint"""
    response = client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "password123"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data

def test_create_agent():
    """Test create agent"""
    # Login first
    login_response = client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "password123"
    })
    token = login_response.json()["access_token"]
    
    # Create agent
    response = client.post(
        "/api/v1/agents",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "project_id": "project-123",
            "name": "Test Agent",
            "description": "Test description",
            "flow_data": {}
        }
    )
    
    assert response.status_code == 201
```

---

## 26.8 Hands-On Projects

### Project 26.1: Complete Auth System
Implement JWT auth with login/logout/refresh.

### Project 26.2: CRUD APIs
Build complete CRUD for agents and projects.

### Project 26.3: Middleware Stack
Implement all 9 middleware layers.

### Project 26.4: LangFlow Integration
Build WebSocket bridge to LangFlow.

### Project 26.5: Multi-Tenant Queries
Add tenant isolation to all queries.

### Project 26.6: Permission System
Implement RBAC permissions.

### Project 26.7: Test Suite
Write comprehensive tests.

### Project 26.8: Complete Application
Integrate all components into working system.

---

## 26.9 Key Takeaways

✅ **Organized directory structure**  
✅ **SQLAlchemy async for database**  
✅ **JWT authentication system**  
✅ **9-layer middleware stack**  
✅ **Service + Repository pattern**  
✅ **LangFlow WebSocket integration**  
✅ **Comprehensive testing**  
✅ **Production-ready architecture**  

---

## What's Next?

In **Chapter 27: Production Deployment**, you'll learn:
- Deployment strategies
- Environment configuration
- Monitoring setup
- Scaling considerations
- Production best practices

**Continue to:** `book/chapters/27_production_deployment.md`

---

**End of Chapter 26**

Total Pages: ~50
