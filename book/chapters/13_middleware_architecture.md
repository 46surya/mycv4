# Chapter 13: Middleware Architecture - Cross-Cutting Concerns

**Chapter Goal:** Master middleware patterns for handling concerns like auth, logging, and tenant context - as used in PHTN.

**Time to Complete:** 1 week  
**Hands-On Projects:** 5  
**Exercises:** 12  

---

## Table of Contents
13.1 What is Middleware?  
13.2 Middleware Order and Flow  
13.3 Built-in FastAPI Middleware  
13.4 Custom Middleware  
13.5 Request Context  
13.6 Error Handling Middleware  
13.7 Performance Monitoring  
13.8 PHTN's Middleware Stack  
13.9 Hands-On Projects  
13.10 Key Takeaways  

---

## 13.1 What is Middleware?

### The Concept

Middleware wraps every HTTP request like layers of an onion:

```
Request → Middleware 1 → Middleware 2 → Middleware 3 → Endpoint
            ↑              ↑              ↑            ↓
Response ← Middleware 1 ← Middleware 2 ← Middleware 3 ←
```

**Each middleware can:**
- Inspect/modify the request
- Execute code before endpoint
- Execute code after endpoint
- Modify the response
- Short-circuit (stop processing)

### Use Cases

✅ **Authentication**: Verify tokens  
✅ **Authorization**: Check permissions  
✅ **Logging**: Log all requests  
✅ **Metrics**: Track response times  
✅ **CORS**: Add CORS headers  
✅ **Compression**: Compress responses  
✅ **Rate Limiting**: Limit requests  
✅ **Tenant Context**: Extract tenant ID  

---

## 13.2 Middleware Order and Flow

### Order Matters!

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Order: Last added = First executed
app.add_middleware(LoggingMiddleware)      # 3rd to execute
app.add_middleware(AuthMiddleware)         # 2nd to execute
app.add_middleware(CORSMiddleware)         # 1st to execute

# Request flow:
# Request → CORS → Auth → Logging → Endpoint
#                                  ↓
# Response ← CORS ← Auth ← Logging ←
```

### Example Flow

```
1. Request arrives
2. CORS middleware adds headers
3. Auth middleware verifies token
4. Logging middleware logs request
5. Endpoint processes request
6. Logging middleware logs response
7. Auth middleware (does nothing on response)
8. CORS middleware (already added headers)
9. Response sent
```

---

## 13.3 Built-in FastAPI Middleware

### CORS Middleware

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://myapp.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### HTTPS Redirect

```python
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

app.add_middleware(HTTPSRedirectMiddleware)
```

### Trusted Host

```python
from fastapi.middleware.trustedhost import TrustedHostMiddleware

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*.myapp.com", "myapp.com"]
)
```

### GZip Compression

```python
from fastapi.middleware.gzip import GZipMiddleware

app.add_middleware(GZipMiddleware, minimum_size=1000)
```

---

## 13.4 Custom Middleware

### Simple Middleware

```python
from fastapi import Request
import time

@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start_time = time.time()
    
    # Process request
    response = await call_next(request)
    
    # Add header
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    
    return response
```

### Class-Based Middleware

```python
from starlette.middleware.base import BaseHTTPMiddleware

class ProcessTimeMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        return response

app.add_middleware(ProcessTimeMiddleware)
```

### Request ID Middleware

```python
import uuid

class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Generate or get request ID
        request_id = request.headers.get("X-Request-ID")
        if not request_id:
            request_id = str(uuid.uuid4())
        
        # Store in request state
        request.state.request_id = request_id
        
        # Process request
        response = await call_next(request)
        
        # Add to response
        response.headers["X-Request-ID"] = request_id
        
        return response
```

### Tenant Context Middleware

```python
class TenantMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip for public endpoints
        if request.url.path in ["/health", "/docs"]:
            return await call_next(request)
        
        # Extract tenant from subdomain
        host = request.headers.get("host", "")
        subdomain = host.split(".")[0]
        
        # Get tenant
        tenant = await get_tenant_by_subdomain(subdomain)
        if not tenant:
            return JSONResponse(
                status_code=404,
                content={"error": "Tenant not found"}
            )
        
        # Store in request state
        request.state.tenant_id = tenant.tenant_id
        request.state.tenant = tenant
        
        # Process request
        response = await call_next(request)
        
        # Add tenant header
        response.headers["X-Tenant-ID"] = tenant.tenant_id
        
        return response
```

---

## 13.5 Request Context

### Storing Data in Request State

```python
class UserContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Get token
        auth_header = request.headers.get("Authorization")
        if auth_header:
            token = auth_header.replace("Bearer ", "")
            try:
                payload = jwt.decode(token, SECRET_KEY)
                request.state.user_id = payload["user_id"]
                request.state.user_email = payload["email"]
            except:
                pass
        
        return await call_next(request)

# Access in endpoints
@app.get("/profile")
async def get_profile(request: Request):
    if not hasattr(request.state, "user_id"):
        raise HTTPException(status_code=401)
    
    user_id = request.state.user_id
    return {"user_id": user_id}
```

### Context Variables (Advanced)

```python
from contextvars import ContextVar

# Create context var
request_id_var: ContextVar[str] = ContextVar("request_id", default=None)
user_id_var: ContextVar[str] = ContextVar("user_id", default=None)

class ContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Set context
        request_id = str(uuid.uuid4())
        request_id_var.set(request_id)
        
        if hasattr(request.state, "user_id"):
            user_id_var.set(request.state.user_id)
        
        response = await call_next(request)
        return response

# Access anywhere in code
def some_deep_function():
    request_id = request_id_var.get()
    user_id = user_id_var.get()
    logger.info(f"Request {request_id} by user {user_id}")
```

---

## 13.6 Error Handling Middleware

### Global Error Handler

```python
class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        try:
            response = await call_next(request)
            return response
        
        except HTTPException:
            # Let FastAPI handle HTTP exceptions
            raise
        
        except ValueError as e:
            # Handle validation errors
            return JSONResponse(
                status_code=400,
                content={"error": str(e)}
            )
        
        except Exception as e:
            # Log unexpected errors
            logger.error(f"Unhandled exception: {e}", exc_info=True)
            
            return JSONResponse(
                status_code=500,
                content={
                    "error": "Internal server error",
                    "request_id": getattr(request.state, "request_id", None)
                }
            )
```

---

## 13.7 Performance Monitoring

### Response Time Middleware

```python
class PerformanceMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        response = await call_next(request)
        
        duration = time.time() - start_time
        
        # Log slow requests
        if duration > 1.0:  # Slower than 1 second
            logger.warning(
                f"Slow request: {request.method} {request.url.path} "
                f"took {duration:.2f}s"
            )
        
        # Add metrics
        response.headers["X-Response-Time"] = f"{duration:.3f}s"
        
        return response
```

### Request Logging

```python
class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Log request
        logger.info(
            f"Request: {request.method} {request.url.path}",
            extra={
                "method": request.method,
                "path": request.url.path,
                "query_params": dict(request.query_params),
                "client_host": request.client.host if request.client else None
            }
        )
        
        # Process request
        start_time = time.time()
        response = await call_next(request)
        duration = time.time() - start_time
        
        # Log response
        logger.info(
            f"Response: {response.status_code} ({duration:.3f}s)",
            extra={
                "status_code": response.status_code,
                "duration": duration
            }
        )
        
        return response
```

---

## 13.8 PHTN's Middleware Stack

### Complete Stack (Order Matters!)

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# 1. CORS (first - handles preflight)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://phtn-app.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Request ID (early - for logging)
app.add_middleware(RequestIDMiddleware)

# 3. Logging (early - log everything)
app.add_middleware(LoggingMiddleware)

# 4. Performance Monitoring
app.add_middleware(PerformanceMiddleware)

# 5. Error Handling
app.add_middleware(ErrorHandlingMiddleware)

# 6. Tenant Context (before auth - needed for auth)
app.add_middleware(TenantMiddleware)

# 7. Authentication (before authorization)
app.add_middleware(AuthenticationMiddleware)

# 8. Rate Limiting
app.add_middleware(RateLimitMiddleware)

# 9. Compression (last - compress final response)
app.add_middleware(GZipMiddleware, minimum_size=1000)
```

### Authentication Middleware

```python
class AuthenticationMiddleware(BaseHTTPMiddleware):
    """PHTN authentication middleware"""
    
    SKIP_PATHS = [
        "/health",
        "/metrics",
        "/docs",
        "/openapi.json",
        "/api/v1/auth/login",
        "/api/v1/auth/register"
    ]
    
    async def dispatch(self, request: Request, call_next):
        # Skip auth for public endpoints
        if request.url.path in self.SKIP_PATHS:
            return await call_next(request)
        
        # Get token
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return JSONResponse(
                status_code=401,
                content={"error": "Missing authorization header"}
            )
        
        if not auth_header.startswith("Bearer "):
            return JSONResponse(
                status_code=401,
                content={"error": "Invalid authorization format"}
            )
        
        token = auth_header.replace("Bearer ", "")
        
        # Verify token
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            
            # Store user context
            request.state.user_id = payload["user_id"]
            request.state.user_email = payload.get("email")
            request.state.tenant_id = payload.get("tenant_id")
            
            # Verify tenant matches (if tenant middleware ran)
            if hasattr(request.state, "tenant_id"):
                if request.state.tenant_id != payload.get("tenant_id"):
                    return JSONResponse(
                        status_code=403,
                        content={"error": "Tenant mismatch"}
                    )
        
        except jwt.ExpiredSignatureError:
            return JSONResponse(
                status_code=401,
                content={"error": "Token expired"}
            )
        
        except jwt.JWTError:
            return JSONResponse(
                status_code=401,
                content={"error": "Invalid token"}
            )
        
        # Process request
        return await call_next(request)
```

---

## 13.9 Hands-On Projects

### Project 13.1: Custom Logging Middleware
Build comprehensive logging with request/response bodies.

### Project 13.2: Rate Limiting
Implement token bucket rate limiting per user.

### Project 13.3: API Versioning Middleware
Route requests based on version header.

### Project 13.4: Caching Middleware
Cache GET responses with TTL.

### Project 13.5: Security Headers
Add security headers (CSP, X-Frame-Options, etc).

---

## 13.10 Key Takeaways

✅ **Middleware wraps every request/response**  
✅ **Order matters - last added = first executed**  
✅ **Use middleware for cross-cutting concerns**  
✅ **Store context in request.state**  
✅ **Handle errors gracefully in middleware**  
✅ **PHTN has 9-layer middleware stack**  
✅ **Authentication before authorization**  
✅ **Logging early, compression last**  

---

## What's Next?

In **Chapter 14: Dependency Injection**, you'll learn:
- Advanced DI patterns
- Scoped dependencies
- Dependency overrides for testing
- Caching dependencies
- PHTN's DI system

**Continue to:** `book/chapters/14_dependency_injection.md`

---

**End of Chapter 13**

Total Pages: ~50
