# Chapter 7: Python Backend Development - Modern Practices

**Chapter Goal:** Master modern Python backend development patterns used in production systems like PHTN.

**Time to Complete:** 1-2 weeks  
**Hands-On Projects:** 6  
**Exercises:** 18  

---

## Table of Contents
7.1 Async Python Fundamentals  
7.2 Type Hints and Validation  
7.3 Dependency Injection  
7.4 Error Handling Patterns  
7.5 Logging and Debugging  
7.6 Testing Strategies  
7.7 Project Structure  
7.8 Configuration Management  
7.9 Best Practices  
7.10 Hands-On Projects  
7.11 Key Takeaways  

---

## 7.1 Async Python Fundamentals

### Sync vs Async

**Synchronous (blocking):**
```python
import time

def fetch_data():
    time.sleep(2)  # Blocks for 2 seconds
    return "data"

# Takes 6 seconds total (sequential)
data1 = fetch_data()
data2 = fetch_data()
data3 = fetch_data()
```

**Asynchronous (non-blocking):**
```python
import asyncio

async def fetch_data():
    await asyncio.sleep(2)  # Doesn't block
    return "data"

# Takes 2 seconds total (concurrent)
results = await asyncio.gather(
    fetch_data(),
    fetch_data(),
    fetch_data()
)
```

### async/await Keywords

```python
import asyncio

# Define async function
async def say_hello():
    await asyncio.sleep(1)
    return "Hello!"

# Call async function
async def main():
    result = await say_hello()
    print(result)

# Run
asyncio.run(main())
```

### Async with FastAPI

```python
from fastapi import FastAPI
import httpx

app = FastAPI()

@app.get("/users/{user_id}")
async def get_user(user_id: str):
    # Async database query
    user = await db.get_user(user_id)
    
    # Async HTTP request
    async with httpx.AsyncClient() as client:
        profile = await client.get(f"https://api.example.com/profiles/{user_id}")
    
    return {
        "user": user,
        "profile": profile.json()
    }
```

### When to Use Async

**✅ Use async for:**
- Database queries
- HTTP requests
- File I/O
- WebSocket connections
- Any I/O-bound operations

**❌ Don't need async for:**
- CPU-intensive tasks (use multiprocessing)
- Simple synchronous code
- Quick in-memory operations

---

## 7.2 Type Hints and Validation

### Type Hints

```python
from typing import List, Optional, Dict, Union

# Function type hints
def greet(name: str, age: int) -> str:
    return f"Hello {name}, you are {age} years old"

# Variable type hints
username: str = "john"
user_ids: List[str] = ["123", "456"]
config: Dict[str, any] = {"debug": True}

# Optional values
def find_user(user_id: str) -> Optional[User]:
    # Returns User or None
    pass

# Union types
def process(data: Union[str, int]) -> bool:
    # Accepts str or int
    pass
```

### Pydantic Models

```python
from pydantic import BaseModel, EmailStr, Field, validator
from typing import List, Optional
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    name: str = Field(..., min_length=1, max_length=100)
    age: Optional[int] = Field(None, ge=0, le=150)
    
    @validator('password')
    def validate_password(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain uppercase')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain number')
        return v

class User(BaseModel):
    user_id: str
    email: str
    name: str
    age: Optional[int]
    created_at: datetime
    
    class Config:
        orm_mode = True  # Works with SQLAlchemy models

# Usage
try:
    user = UserCreate(
        email="john@example.com",
        password="SecurePass123",
        name="John Doe"
    )
except ValidationError as e:
    print(e.json())
```

### FastAPI with Pydantic

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class CreatePostRequest(BaseModel):
    title: str
    content: str
    tags: List[str] = []

class PostResponse(BaseModel):
    post_id: str
    title: str
    content: str
    tags: List[str]
    created_at: datetime

@app.post("/posts", response_model=PostResponse)
async def create_post(post: CreatePostRequest):
    # FastAPI automatically validates input
    # and serializes output
    new_post = await db.create_post(post)
    return new_post
```

---

## 7.3 Dependency Injection

### What is Dependency Injection?

**Without DI:**
```python
@app.get("/users/{user_id}")
async def get_user(user_id: str):
    # Hardcoded dependencies
    session = get_db_session()
    current_user = get_current_user_from_token(request.headers['Authorization'])
    
    # Business logic
    user = session.query(User).filter(User.user_id == user_id).first()
    return user
```

**With DI:**
```python
from fastapi import Depends

@app.get("/users/{user_id}")
async def get_user(
    user_id: str,
    session: Session = Depends(get_db_session),
    current_user: User = Depends(get_current_user)
):
    # Dependencies injected automatically
    user = session.query(User).filter(User.user_id == user_id).first()
    return user
```

### Common Dependencies

```python
from fastapi import Depends, HTTPException, Header
from sqlalchemy.orm import Session

# Database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Current user from token
async def get_current_user(
    authorization: str = Header(...),
    db: Session = Depends(get_db)
):
    token = authorization.replace("Bearer ", "")
    payload = verify_jwt(token)
    user = db.query(User).filter(User.user_id == payload['user_id']).first()
    if not user:
        raise HTTPException(status_code=401)
    return user

# Require specific permission
def require_permission(permission: str):
    def permission_checker(current_user: User = Depends(get_current_user)):
        if permission not in current_user.permissions:
            raise HTTPException(status_code=403)
        return current_user
    return permission_checker

# Use in endpoints
@app.get("/profile")
async def get_profile(current_user: User = Depends(get_current_user)):
    return current_user

@app.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    current_user: User = Depends(require_permission("users:delete")),
    db: Session = Depends(get_db)
):
    db.query(User).filter(User.user_id == user_id).delete()
    db.commit()
    return {"message": "User deleted"}
```

---

## 7.4 Error Handling Patterns

### Custom Exceptions

```python
class AppException(Exception):
    """Base exception for application"""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class NotFoundError(AppException):
    def __init__(self, resource: str, resource_id: str):
        super().__init__(
            f"{resource} with ID {resource_id} not found",
            status_code=404
        )

class UnauthorizedError(AppException):
    def __init__(self, message: str = "Unauthorized"):
        super().__init__(message, status_code=401)

class ValidationError(AppException):
    def __init__(self, errors: dict):
        self.errors = errors
        super().__init__("Validation failed", status_code=422)
```

### Global Exception Handlers

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()

@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "message": exc.message,
                "status_code": exc.status_code,
                "path": str(request.url)
            }
        }
    )

@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    # Log error
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "message": "Internal server error",
                "request_id": request.state.request_id
            }
        }
    )
```

### Try/Except Patterns

```python
@app.get("/users/{user_id}")
async def get_user(user_id: str, db: Session = Depends(get_db)):
    try:
        user = db.query(User).filter(User.user_id == user_id).first()
        
        if not user:
            raise NotFoundError("User", user_id)
        
        return user
    
    except NotFoundError:
        # Let exception handler deal with it
        raise
    
    except Exception as e:
        # Log unexpected errors
        logger.error(f"Error fetching user {user_id}: {e}")
        raise AppException("Failed to fetch user")
```

---

## 7.5 Logging and Debugging

### Structured Logging

```python
import logging
import json
from datetime import datetime

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        if hasattr(record, 'user_id'):
            log_data['user_id'] = record.user_id
        
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_data)

# Setup logger
logger = logging.getLogger(__name__)
handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logger.addHandler(handler)
logger.setLevel(logging.INFO)

# Usage
logger.info("User logged in", extra={"user_id": "123"})
logger.error("Database connection failed")
```

### Request Logging Middleware

```python
import time
from fastapi import Request

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    # Log request
    logger.info(f"Request: {request.method} {request.url}")
    
    # Process request
    response = await call_next(request)
    
    # Log response
    duration = time.time() - start_time
    logger.info(
        f"Response: {response.status_code} ({duration:.3f}s)",
        extra={
            "method": request.method,
            "url": str(request.url),
            "status_code": response.status_code,
            "duration": duration
        }
    )
    
    return response
```

---

## 7.6 Testing Strategies

### Unit Tests

```python
import pytest
from my_app.services import UserService

def test_create_user():
    service = UserService()
    user = service.create_user(
        email="test@example.com",
        password="Password123",
        name="Test User"
    )
    
    assert user.email == "test@example.com"
    assert user.name == "Test User"
    assert user.password_hash != "Password123"  # Should be hashed

def test_create_user_duplicate_email():
    service = UserService()
    service.create_user("test@example.com", "Pass123", "User 1")
    
    with pytest.raises(ValidationError):
        service.create_user("test@example.com", "Pass123", "User 2")
```

### Integration Tests

```python
from fastapi.testclient import TestClient
from my_app.main import app

client = TestClient(app)

def test_register_and_login():
    # Register
    response = client.post("/register", json={
        "email": "test@example.com",
        "password": "Password123",
        "name": "Test User"
    })
    assert response.status_code == 201
    
    # Login
    response = client.post("/login", json={
        "email": "test@example.com",
        "password": "Password123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_protected_endpoint_without_auth():
    response = client.get("/profile")
    assert response.status_code == 401

def test_protected_endpoint_with_auth():
    # Get token
    login_response = client.post("/login", json={
        "email": "test@example.com",
        "password": "Password123"
    })
    token = login_response.json()["access_token"]
    
    # Access protected endpoint
    response = client.get(
        "/profile",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
```

### Fixtures

```python
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

@pytest.fixture
def db_session():
    """Create test database session"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    yield session
    
    session.close()

@pytest.fixture
def test_user(db_session):
    """Create test user"""
    user = User(
        email="test@example.com",
        password_hash="hashed",
        name="Test User"
    )
    db_session.add(user)
    db_session.commit()
    return user

# Use fixtures
def test_get_user(db_session, test_user):
    user = db_session.query(User).filter(
        User.email == "test@example.com"
    ).first()
    assert user.name == "Test User"
```

---

## 7.7 Project Structure

### Recommended Structure

```
my_app/
├── api/                    # API routes
│   ├── __init__.py
│   ├── auth.py            # Auth endpoints
│   ├── users.py           # User endpoints
│   └── posts.py           # Post endpoints
├── core/                   # Core functionality
│   ├── __init__.py
│   ├── config.py          # Configuration
│   ├── security.py        # JWT, hashing
│   └── dependencies.py    # FastAPI dependencies
├── database/              # Database
│   ├── __init__.py
│   ├── models.py          # SQLAlchemy models
│   ├── schemas.py         # Pydantic schemas
│   └── session.py         # DB session
├── services/              # Business logic
│   ├── __init__.py
│   ├── user_service.py
│   └── post_service.py
├── utils/                 # Utilities
│   ├── __init__.py
│   ├── logger.py
│   └── validators.py
├── tests/                 # Tests
│   ├── __init__.py
│   ├── test_auth.py
│   ├── test_users.py
│   └── conftest.py        # Pytest fixtures
├── migrations/            # Alembic migrations
├── .env                   # Environment variables
├── requirements.txt       # Dependencies
└── main.py               # Application entry point
```

---

## 7.8 Configuration Management

### Environment Variables

```python
# core/config.py
from pydantic import BaseSettings

class Settings(BaseSettings):
    # App settings
    app_name: str = "My App"
    debug: bool = False
    
    # Database
    database_url: str
    
    # JWT
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 1440
    
    # External APIs
    openai_api_key: str = None
    
    class Config:
        env_file = ".env"

settings = Settings()
```

### .env File

```bash
# .env
APP_NAME="My Awesome App"
DEBUG=true

DATABASE_URL="postgresql://user:pass@localhost/mydb"

JWT_SECRET_KEY="your-secret-key-change-in-production"
JWT_ALGORITHM="HS256"

OPENAI_API_KEY="sk-..."
```

### Usage

```python
from core.config import settings

# Use settings
print(settings.app_name)
print(settings.database_url)
```

---

## 7.9 Best Practices

### 1. Use Type Hints Everywhere

```python
def process_user(user_id: str, db: Session) -> User:
    # Clear types!
    pass
```

### 2. Validate All Inputs

```python
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
```

### 3. Handle Errors Gracefully

```python
try:
    # Operation
    pass
except SpecificError:
    # Handle specific errors
    pass
except Exception:
    # Log and handle generic errors
    logger.error("Unexpected error", exc_info=True)
    raise
```

### 4. Use Dependency Injection

```python
@app.get("/users")
async def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    pass
```

### 5. Write Tests

```python
def test_create_user():
    # Test all critical paths
    pass
```

### 6. Log Important Events

```python
logger.info("User created", extra={"user_id": user.user_id})
logger.error("Failed to send email", exc_info=True)
```

### 7. Use Environment Variables

```python
# Never hardcode secrets!
api_key = os.getenv("API_KEY")
```

### 8. Keep Functions Small

```python
# ✅ Good: Single responsibility
def validate_email(email: str) -> bool:
    pass

def hash_password(password: str) -> str:
    pass

# ❌ Bad: Does too much
def create_user_and_send_email_and_log(data):
    pass
```

---

## 7.10 Hands-On Projects

### Project 7.1: Async API with Database
Build async FastAPI with PostgreSQL.

### Project 7.2: Complete Auth System
JWT, refresh tokens, password reset.

### Project 7.3: Multi-Tenant SaaS
Tenant isolation, RBAC, billing.

### Project 7.4: Testing Suite
Unit tests, integration tests, fixtures.

### Project 7.5: Production-Ready App
Logging, monitoring, error handling.

### Project 7.6: CLI Tool
Build command-line interface for your API.

---

## 7.11 Key Takeaways

✅ **Use async for I/O-bound operations**  
✅ **Type hints improve code quality**  
✅ **Pydantic validates data automatically**  
✅ **Dependency injection keeps code clean**  
✅ **Handle errors gracefully with custom exceptions**  
✅ **Structured logging aids debugging**  
✅ **Write tests for critical functionality**  
✅ **Organize code in logical structure**  
✅ **Use environment variables for configuration**  
✅ **Follow Python best practices (PEP 8, type hints)**  

---

## 🎉 Part I Complete!

**Congratulations!** You've completed **Part I: Foundations** (Chapters 1-7).

You now understand:
- ✅ HTTP protocol and REST APIs
- ✅ WebSocket real-time communication
- ✅ Authentication (sessions, JWT, OAuth)
- ✅ Authorization and RBAC
- ✅ SQL databases and PostgreSQL
- ✅ Modern Python backend development

---

## What's Next?

In **Part II: Architectural Patterns** (Chapters 8-14), you'll learn:

**Chapter 8: FastAPI Framework** - Deep dive into FastAPI  
**Chapter 9: Multi-Tenant Architecture** - SaaS architecture patterns  
**Chapter 10: RBAC Implementation** - Production-grade permissions  
**Chapter 11: Repository Pattern** - Data access layer  
**Chapter 12: Service Layer Pattern** - Business logic separation  
**Chapter 13: Middleware Architecture** - Request/response processing  
**Chapter 14: Dependency Injection** - Advanced DI patterns  

**Ready to continue?** Tell me which chapters you'd like next!

---

**End of Chapter 7 & Part I**

Total Pages: ~50
