# Chapter 8: FastAPI Framework - Modern Python Web Framework

**Chapter Goal:** Master FastAPI - the framework PHTN middleware is built with.

**Time to Complete:** 2 weeks  
**Hands-On Projects:** 8  
**Exercises:** 22  

---

## Table of Contents
8.1 Why FastAPI?  
8.2 FastAPI Fundamentals  
8.3 Request and Response Models  
8.4 Path and Query Parameters  
8.5 Dependency Injection Deep Dive  
8.6 Middleware System  
8.7 Background Tasks  
8.8 File Uploads and Downloads  
8.9 CORS Configuration  
8.10 API Documentation  
8.11 Production Deployment  
8.12 Hands-On Projects  
8.13 Key Takeaways  

---

## 8.1 Why FastAPI?

### FastAPI vs Other Frameworks

| Feature | FastAPI | Flask | Django |
|---------|---------|-------|--------|
| **Speed** | Very Fast (async) | Moderate | Moderate |
| **Type Hints** | Required ✅ | Optional | Optional |
| **Auto Docs** | Built-in ✅ | None | None |
| **Validation** | Pydantic ✅ | Manual | Manual |
| **Async Support** | Native ✅ | Limited | Limited |
| **Learning Curve** | Medium | Easy | Steep |
| **Use Case** | APIs, Microservices | Small apps | Full websites |

**PHTN chose FastAPI for:**
- ⚡ High performance (async)
- 🔒 Type safety (Pydantic validation)
- 📖 Automatic API documentation
- 🎯 Modern Python features
- 🔧 Dependency injection

---

## 8.2 FastAPI Fundamentals

### Hello World

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Hello World"}

# Run: uvicorn main:app --reload
```

### Path Operations

```python
from fastapi import FastAPI

app = FastAPI()

# GET
@app.get("/items")
def list_items():
    return {"items": []}

# POST
@app.post("/items")
def create_item(item: dict):
    return {"created": item}

# PUT
@app.put("/items/{item_id}")
def update_item(item_id: int, item: dict):
    return {"item_id": item_id, "updated": item}

# DELETE
@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    return {"deleted": item_id}

# PATCH
@app.patch("/items/{item_id}")
def partial_update(item_id: int, updates: dict):
    return {"item_id": item_id, "updates": updates}
```

### Async Endpoints

```python
from fastapi import FastAPI
import httpx

app = FastAPI()

@app.get("/users/{user_id}")
async def get_user(user_id: str):
    # Async database call
    user = await db.get_user(user_id)
    
    # Async HTTP request
    async with httpx.AsyncClient() as client:
        response = await client.get(f"https://api.example.com/users/{user_id}")
    
    return {
        "user": user,
        "external_data": response.json()
    }
```

---

## 8.3 Request and Response Models

### Pydantic Models

```python
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum

# Request model
class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    name: str = Field(..., min_length=1, max_length=100)
    age: Optional[int] = Field(None, ge=0, le=150)
    role: UserRole = UserRole.USER
    tags: List[str] = []
    
    @validator('password')
    def validate_password(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('Must contain uppercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Must contain digit')
        return v
    
    class Config:
        schema_extra = {
            "example": {
                "email": "john@example.com",
                "password": "SecurePass123",
                "name": "John Doe",
                "age": 30,
                "role": "user",
                "tags": ["python", "fastapi"]
            }
        }

# Response model
class UserResponse(BaseModel):
    user_id: str
    email: str
    name: str
    age: Optional[int]
    role: UserRole
    tags: List[str]
    created_at: datetime
    
    class Config:
        orm_mode = True  # Works with SQLAlchemy models

# Use in endpoint
@app.post("/users", response_model=UserResponse, status_code=201)
async def create_user(user: UserCreate):
    # FastAPI automatically validates input
    new_user = await db.create_user(user)
    # FastAPI automatically serializes output
    return new_user
```

### Response Model Features

```python
from typing import List

# Exclude fields
class UserPublic(BaseModel):
    email: str
    name: str
    # password_hash excluded

@app.get("/users/public", response_model=List[UserPublic])
async def list_users_public():
    users = await db.get_all_users()
    return users  # password_hash automatically excluded

# Multiple response models
from fastapi import status
from fastapi.responses import JSONResponse

@app.post("/items")
async def create_item(item: ItemCreate):
    try:
        created = await db.create_item(item)
        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"item": created}
        )
    except DuplicateError:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"error": "Item already exists"}
        )
```

---

## 8.4 Path and Query Parameters

### Path Parameters

```python
from fastapi import Path

@app.get("/users/{user_id}")
async def get_user(
    user_id: str = Path(..., description="The ID of the user to retrieve")
):
    return {"user_id": user_id}

# With validation
@app.get("/items/{item_id}")
async def get_item(
    item_id: int = Path(..., ge=1, le=1000, description="Item ID")
):
    return {"item_id": item_id}

# Multiple path parameters
@app.get("/tenants/{tenant_id}/users/{user_id}")
async def get_tenant_user(
    tenant_id: str,
    user_id: str
):
    return {"tenant_id": tenant_id, "user_id": user_id}
```

### Query Parameters

```python
from typing import Optional, List
from fastapi import Query

@app.get("/items")
async def list_items(
    # Optional with default
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(10, ge=1, le=100, description="Max items to return"),
    
    # Optional without default
    search: Optional[str] = Query(None, min_length=3, max_length=50),
    
    # Required
    category: str = Query(..., description="Category to filter by"),
    
    # List of values
    tags: List[str] = Query([], description="Tags to filter by"),
    
    # Enum
    sort_by: Optional[str] = Query("created_at", regex="^(created_at|name|price)$")
):
    return {
        "skip": skip,
        "limit": limit,
        "search": search,
        "category": category,
        "tags": tags,
        "sort_by": sort_by
    }

# Example requests:
# /items?category=electronics
# /items?category=electronics&skip=10&limit=20
# /items?category=electronics&tags=sale&tags=featured&search=laptop
```

### Request Body

```python
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    tax: Optional[float] = None

@app.post("/items")
async def create_item(item: Item):
    return {
        "item": item,
        "total": item.price + (item.tax or 0)
    }

# Multiple body parameters
@app.post("/offers")
async def create_offer(
    item: Item,
    user_id: str,
    importance: int = Body(...)
):
    return {
        "item": item,
        "user_id": user_id,
        "importance": importance
    }
```

### Headers and Cookies

```python
from fastapi import Header, Cookie

@app.get("/items")
async def read_items(
    user_agent: Optional[str] = Header(None),
    authorization: Optional[str] = Header(None),
    x_request_id: Optional[str] = Header(None)
):
    return {
        "User-Agent": user_agent,
        "Authorization": authorization,
        "X-Request-ID": x_request_id
    }

@app.get("/profile")
async def get_profile(
    session_id: Optional[str] = Cookie(None)
):
    return {"session_id": session_id}
```

---

## 8.5 Dependency Injection Deep Dive

### Basic Dependencies

```python
from fastapi import Depends
from sqlalchemy.orm import Session

# Database session dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Use in endpoint
@app.get("/users")
async def list_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users
```

### Nested Dependencies

```python
from fastapi import Depends, HTTPException, Header

# Level 1: Get token from header
def get_token(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid token format")
    return authorization.replace("Bearer ", "")

# Level 2: Verify token and get user_id
def get_current_user_id(token: str = Depends(get_token)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload["user_id"]
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Level 3: Get full user from database
def get_current_user(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# Use in endpoint (FastAPI resolves all dependencies)
@app.get("/profile")
async def get_profile(current_user: User = Depends(get_current_user)):
    return current_user
```

### Class-Based Dependencies

```python
from fastapi import Depends

class Pagination:
    def __init__(
        self,
        skip: int = Query(0, ge=0),
        limit: int = Query(10, ge=1, le=100)
    ):
        self.skip = skip
        self.limit = limit

@app.get("/items")
async def list_items(
    pagination: Pagination = Depends()
):
    return {
        "skip": pagination.skip,
        "limit": pagination.limit
    }
```

### Permission Dependencies

```python
from fastapi import Depends, HTTPException

class PermissionChecker:
    def __init__(self, required_permission: str):
        self.required_permission = required_permission
    
    def __call__(self, current_user: User = Depends(get_current_user)):
        if self.required_permission not in current_user.permissions:
            raise HTTPException(
                status_code=403,
                detail=f"Permission '{self.required_permission}' required"
            )
        return current_user

# Use
@app.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    _: User = Depends(PermissionChecker("users:delete"))
):
    # User has permission if we get here
    return {"deleted": user_id}
```

---

## 8.6 Middleware System

### Custom Middleware

```python
from fastapi import FastAPI, Request
import time

app = FastAPI()

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

@app.middleware("http")
async def log_requests(request: Request, call_next):
    print(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    print(f"Response: {response.status_code}")
    return response
```

### Request ID Middleware

```python
import uuid
from starlette.middleware.base import BaseHTTPMiddleware

class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Generate or get request ID
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        
        # Store in request state
        request.state.request_id = request_id
        
        # Process request
        response = await call_next(request)
        
        # Add to response
        response.headers["X-Request-ID"] = request_id
        
        return response

app.add_middleware(RequestIDMiddleware)
```

### Authentication Middleware

```python
class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip auth for public endpoints
        if request.url.path in ["/health", "/docs", "/openapi.json"]:
            return await call_next(request)
        
        # Get token
        authorization = request.headers.get("Authorization")
        if not authorization:
            return JSONResponse(
                status_code=401,
                content={"error": "Missing authorization header"}
            )
        
        # Verify token
        try:
            token = authorization.replace("Bearer ", "")
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            request.state.user_id = payload["user_id"]
        except jwt.JWTError:
            return JSONResponse(
                status_code=401,
                content={"error": "Invalid token"}
            )
        
        return await call_next(request)

app.add_middleware(AuthMiddleware)
```

---

## 8.7 Background Tasks

### Simple Background Task

```python
from fastapi import BackgroundTasks

def send_email(email: str, message: str):
    # Simulate sending email
    time.sleep(2)
    print(f"Email sent to {email}: {message}")

@app.post("/send-notification")
async def send_notification(
    email: str,
    background_tasks: BackgroundTasks
):
    # Add task to background
    background_tasks.add_task(send_email, email, "Welcome!")
    
    # Return immediately (don't wait for email)
    return {"message": "Notification scheduled"}
```

### Multiple Background Tasks

```python
def write_log(message: str):
    with open("log.txt", "a") as f:
        f.write(f"{datetime.now()}: {message}\n")

def update_analytics(user_id: str, event: str):
    # Update analytics database
    pass

@app.post("/actions")
async def perform_action(
    user_id: str,
    action: str,
    background_tasks: BackgroundTasks
):
    # Add multiple background tasks
    background_tasks.add_task(write_log, f"User {user_id} performed {action}")
    background_tasks.add_task(update_analytics, user_id, action)
    background_tasks.add_task(send_email, "admin@example.com", f"New action: {action}")
    
    return {"message": "Action completed"}
```

---

## 8.8 File Uploads and Downloads

### File Upload

```python
from fastapi import File, UploadFile
from typing import List

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    # Read file
    contents = await file.read()
    
    # Save file
    with open(f"uploads/{file.filename}", "wb") as f:
        f.write(contents)
    
    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size": len(contents)
    }

# Multiple files
@app.post("/upload-multiple")
async def upload_multiple(files: List[UploadFile] = File(...)):
    file_info = []
    for file in files:
        contents = await file.read()
        with open(f"uploads/{file.filename}", "wb") as f:
            f.write(contents)
        file_info.append({
            "filename": file.filename,
            "size": len(contents)
        })
    return {"files": file_info}
```

### File Download

```python
from fastapi.responses import FileResponse

@app.get("/download/{filename}")
async def download_file(filename: str):
    file_path = f"uploads/{filename}"
    return FileResponse(
        file_path,
        media_type="application/octet-stream",
        filename=filename
    )

# Stream large files
from fastapi.responses import StreamingResponse

@app.get("/stream/{filename}")
async def stream_file(filename: str):
    def iterfile():
        with open(f"uploads/{filename}", "rb") as f:
            yield from f
    
    return StreamingResponse(
        iterfile(),
        media_type="application/octet-stream"
    )
```

---

## 8.9 CORS Configuration

```python
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://myapp.com",
        "https://www.myapp.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],  # Or specific: ["GET", "POST"]
    allow_headers=["*"],  # Or specific: ["Authorization", "Content-Type"]
    max_age=3600  # Cache preflight for 1 hour
)

# Allow all origins (development only!)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 8.10 API Documentation

### Auto-Generated Docs

FastAPI automatically generates:
- **Swagger UI**: `/docs`
- **ReDoc**: `/redoc`
- **OpenAPI JSON**: `/openapi.json`

### Customize Documentation

```python
from fastapi import FastAPI

app = FastAPI(
    title="My API",
    description="This is a comprehensive API for my application",
    version="1.0.0",
    terms_of_service="http://example.com/terms/",
    contact={
        "name": "API Support",
        "url": "http://example.com/contact/",
        "email": "support@example.com",
    },
    license_info={
        "name": "Apache 2.0",
        "url": "https://www.apache.org/licenses/LICENSE-2.0.html",
    },
)

# Add tags
@app.get("/users", tags=["users"])
async def list_users():
    pass

@app.post("/users", tags=["users"])
async def create_user():
    pass

@app.get("/posts", tags=["posts"])
async def list_posts():
    pass
```

### Document Endpoints

```python
from fastapi import status

@app.post(
    "/users",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
    description="Create a new user with the provided information. Email must be unique.",
    response_description="The created user",
    tags=["users"]
)
async def create_user(user: UserCreate):
    """
    Create a new user with all the information:
    
    - **email**: unique email address
    - **password**: strong password (min 8 chars, uppercase, digit)
    - **name**: full name
    - **age**: optional age
    - **role**: user role (admin, user, guest)
    """
    return await db.create_user(user)
```

---

## 8.11 Production Deployment

### Configuration

```python
from pydantic import BaseSettings

class Settings(BaseSettings):
    app_name: str = "My API"
    debug: bool = False
    database_url: str
    jwt_secret: str
    
    class Config:
        env_file = ".env"

settings = Settings()

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug
)
```

### Running with Uvicorn

```bash
# Development
uvicorn main:app --reload --port 8000

# Production (multiple workers)
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4

# With Gunicorn (production)
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

### Health Check Endpoint

```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }
```

---

## 8.12 Hands-On Projects

### Project 8.1: Blog API with FastAPI
Complete blog with users, posts, comments, using all FastAPI features.

### Project 8.2: File Upload Service
Image upload, resize, storage, with background processing.

### Project 8.3: Multi-Tenant SaaS API
Organizations, teams, users, with tenant isolation.

### Project 8.4: Real-Time Chat API
WebSocket chat with FastAPI, rooms, authentication.

### Project 8.5: E-Commerce API
Products, orders, payments, inventory management.

---

## 8.13 Key Takeaways

✅ **FastAPI is fast and modern** - async support, type hints  
✅ **Pydantic provides automatic validation** - request/response models  
✅ **Dependency injection keeps code clean** - reusable dependencies  
✅ **Middleware handles cross-cutting concerns** - logging, auth, CORS  
✅ **Background tasks for async operations** - email, analytics  
✅ **Auto-generated documentation** - Swagger UI, ReDoc  
✅ **Production-ready** - Uvicorn, Gunicorn, health checks  
✅ **PHTN uses FastAPI** - for all these benefits!  

---

## What's Next?

In **Chapter 9: Multi-Tenant Architecture**, you'll learn:
- What is multi-tenancy
- Tenant isolation strategies
- Database per tenant vs shared database
- Tenant context and middleware
- PHTN's multi-tenant system

**Continue to:** `book/chapters/09_multi_tenant.md`

---

**End of Chapter 8**

Total Pages: ~60
