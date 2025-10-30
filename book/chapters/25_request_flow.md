# Chapter 25: Complete Request Flow - End-to-End Walkthrough

**Chapter Goal:** Understand the complete request flow through all PHTN layers.

**Time to Complete:** 1 week  
**Hands-On Projects:** 3  
**Exercises:** 10  

---

## Table of Contents
25.1 Request Overview  
25.2 Layer-by-Layer Walkthrough  
25.3 Agent Execution Flow  
25.4 Performance Characteristics  
25.5 Debugging Techniques  
25.6 Hands-On Projects  
25.7 Key Takeaways  

---

## 25.1 Request Overview

### Simple Request Example

**User Action:** Execute AI agent

**Request Journey:**
```
1. Frontend → HTTP POST /api/v1/agents/{agent_id}/execute
2. CORS Middleware → Allow origin
3. Request ID Middleware → Generate unique ID
4. Logging Middleware → Log request
5. Performance Middleware → Start timer
6. Error Handling Middleware → Wrap in try/catch
7. Tenant Middleware → Extract tenant context
8. Auth Middleware → Verify JWT token
9. Rate Limiting Middleware → Check rate limits
10. Compression Middleware → Prepare response compression
11. FastAPI Router → Route to endpoint
12. Dependency Injection → Inject dependencies
13. Permission Check → Verify user can execute
14. Service Layer → Business logic
15. Repository Layer → Database queries
16. LangFlow Integration → Execute agent
17. WebSocket → Stream results
18. Response → Return to user
```

---

## 25.2 Layer-by-Layer Walkthrough

### Complete Example Request

```bash
POST /api/v1/agents/agent-123/execute HTTP/1.1
Host: phtn.example.com
Authorization: Bearer eyJhbGc...
Content-Type: application/json

{
  "input": {
    "message": "Hello, AI agent!"
  }
}
```

### Layer 1: CORS Middleware

```python
@app.middleware("http")
async def cors_middleware(request: Request, call_next):
    """Handle CORS"""
    
    # Check origin
    origin = request.headers.get("origin")
    
    # Call next
    response = await call_next(request)
    
    # Add CORS headers
    response.headers["Access-Control-Allow-Origin"] = origin
    response.headers["Access-Control-Allow-Credentials"] = "true"
    
    return response
    
# ✅ CORS headers added
```

### Layer 2: Request ID Middleware

```python
@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    """Generate request ID"""
    
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    request_id_var.set(request_id)
    
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    
    return response

# ✅ Request ID: "550e8400-e29b-41d4-a716-446655440000"
```

### Layer 3: Logging Middleware

```python
@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    """Log request"""
    
    logger.info(
        "Request started",
        extra={
            "request_id": request.state.request_id,
            "method": "POST",
            "url": "/api/v1/agents/agent-123/execute",
            "client_ip": "192.168.1.100"
        }
    )
    
    response = await call_next(request)
    
    return response

# ✅ Log: {"timestamp": "2025-10-30T10:15:23Z", "level": "INFO", ...}
```

### Layer 4: Performance Middleware

```python
@app.middleware("http")
async def performance_middleware(request: Request, call_next):
    """Track performance"""
    
    start_time = time.time()
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    
    # Record metric
    http_request_duration_seconds.labels(
        method="POST",
        endpoint="/api/v1/agents/{agent_id}/execute"
    ).observe(duration)
    
    response.headers["X-Response-Time"] = f"{duration:.3f}"
    
    return response

# ✅ Metric recorded: 0.245 seconds
```

### Layer 5: Error Handling Middleware

```python
@app.middleware("http")
async def error_handling_middleware(request: Request, call_next):
    """Handle errors"""
    
    try:
        response = await call_next(request)
        return response
    
    except HTTPException as e:
        # Already handled
        raise
    
    except Exception as e:
        # Log error
        logger.error(
            "Unhandled exception",
            extra={"request_id": request.state.request_id},
            exc_info=True
        )
        
        # Send to Sentry
        sentry_sdk.capture_exception(e)
        
        # Return error response
        return JSONResponse(
            status_code=500,
            content={"error": "Internal server error"}
        )

# ✅ Error handling ready
```

### Layer 6: Tenant Middleware

```python
@app.middleware("http")
async def tenant_middleware(request: Request, call_next):
    """Extract tenant context"""
    
    # Get token
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    
    if token:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            request.state.tenant_id = payload["tenant_id"]
            request.state.tenant_group_id = payload["tenant_group_id"]
            tenant_id_var.set(payload["tenant_id"])
        except:
            pass
    
    response = await call_next(request)
    return response

# ✅ Tenant context: tenant_id="tenant-456"
```

### Layer 7: Auth Middleware

```python
@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    """Authenticate user"""
    
    # Skip for public endpoints
    if request.url.path in PUBLIC_PATHS:
        return await call_next(request)
    
    # Get token
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    
    if not token:
        return JSONResponse(
            status_code=401,
            content={"error": "Missing authorization token"}
        )
    
    try:
        # Verify token
        payload = token_service.verify_access_token(token)
        
        # Set user context
        request.state.user_id = payload["sub"]
        request.state.user_email = payload["email"]
        request.state.roles = payload["roles"]
        request.state.permissions = payload["permissions"]
        
        user_id_var.set(payload["sub"])
        
    except TokenExpiredError:
        return JSONResponse(
            status_code=401,
            content={"error": "Token expired"}
        )
    
    except TokenVerificationError:
        return JSONResponse(
            status_code=401,
            content={"error": "Invalid token"}
        )
    
    response = await call_next(request)
    return response

# ✅ User authenticated: user_id="user-123"
```

### Layer 8: Rate Limiting Middleware

```python
@app.middleware("http")
async def rate_limiting_middleware(request: Request, call_next):
    """Rate limiting"""
    
    user_id = getattr(request.state, 'user_id', None)
    
    if user_id:
        # Check rate limit
        key = f"ratelimit:{user_id}"
        count = redis_client.incr(key)
        
        if count == 1:
            redis_client.expire(key, 60)  # 1 minute window
        
        if count > 100:  # 100 requests per minute
            return JSONResponse(
                status_code=429,
                content={"error": "Rate limit exceeded"}
            )
    
    response = await call_next(request)
    return response

# ✅ Rate limit checked: 15/100 requests
```

### Layer 9: FastAPI Router

```python
@app.post("/api/v1/agents/{agent_id}/execute")
async def execute_agent(
    agent_id: str,
    input_data: AgentExecutionInput,
    db: AsyncSession = Depends(get_db),
    context: HierarchyContext = Depends(get_hierarchy_context)
):
    """Execute agent endpoint"""
    
    # Service layer
    agent_service = AgentService(db, langflow_client, context)
    
    # Execute
    execution_id = await agent_service.execute_agent(
        agent_id=agent_id,
        input_data=input_data.dict()
    )
    
    return {
        "execution_id": execution_id,
        "status": "started"
    }

# ✅ Routed to endpoint
```

### Layer 10: Dependency Injection

```python
async def get_db():
    """Get database session"""
    async with AsyncSessionLocal() as session:
        yield session

async def get_hierarchy_context(request: Request) -> HierarchyContext:
    """Get hierarchy context"""
    return request.state.hierarchy_context

# ✅ Dependencies injected
```

### Layer 11: Permission Check

```python
class AgentService:
    async def execute_agent(self, agent_id: str, input_data: dict):
        # Get agent
        agent = await self.get_agent(agent_id)
        
        # Permission check
        if not self.can_execute_agent(agent):
            raise HTTPException(
                status_code=403,
                detail="Permission denied"
            )
        
        # Continue...

# ✅ Permission verified
```

### Layer 12: Service Layer

```python
class AgentService:
    async def execute_agent(self, agent_id: str, input_data: dict):
        # Business logic
        agent = await self.repository.get_agent(agent_id, self.context.tenant_id)
        
        if not agent:
            raise ValueError("Agent not found")
        
        if not agent.is_active:
            raise ValueError("Agent is not active")
        
        # Create execution record
        execution = await self.repository.create_execution(
            agent_id=agent_id,
            user_id=self.context.user_id,
            input_data=input_data
        )
        
        # Execute in LangFlow
        await ws_bridge.execute_agent(
            agent=agent,
            input_data=input_data,
            user_id=self.context.user_id
        )
        
        return execution.execution_id

# ✅ Business logic executed
```

### Layer 13: Repository Layer

```python
class AgentRepository:
    async def get_agent(self, agent_id: str, tenant_id: str):
        """Get agent with tenant isolation"""
        result = await self.db.execute(
            select(Agent).where(
                Agent.agent_id == agent_id,
                Agent.tenant_id == tenant_id  # ✅ Tenant isolation
            )
        )
        
        return result.scalar_one_or_none()

# ✅ Database query executed
```

### Layer 14: LangFlow Integration

```python
# WebSocket bridge
await ws_bridge.execute_agent(
    agent=agent,
    input_data=input_data,
    user_id=user_id
)

# Sends to LangFlow via WebSocket
await langflow_manager.execute_flow(
    flow_id=agent.langflow_id,
    input_data=input_data,
    execution_id=execution_id
)

# ✅ LangFlow executing
```

### Layer 15: Response

```python
# Return response
return {
    "execution_id": "exec-789",
    "status": "started"
}

# HTTP/1.1 200 OK
# X-Request-ID: 550e8400-e29b-41d4-a716-446655440000
# X-Response-Time: 0.245
# Content-Type: application/json
#
# {
#   "execution_id": "exec-789",
#   "status": "started"
# }

# ✅ Response sent
```

---

## 25.3 Agent Execution Flow

### Complete Execution Timeline

```
T+0ms:    Request received
T+2ms:    Middlewares processed
T+5ms:    Token verified
T+8ms:    Database query (agent lookup)
T+10ms:   Permission checked
T+15ms:   Execution record created
T+20ms:   WebSocket message sent to LangFlow
T+25ms:   Response returned to user
          [User receives execution_id]

T+50ms:   LangFlow starts processing
T+100ms:  LangFlow calls OpenAI
T+2000ms: OpenAI responds
T+2050ms: LangFlow processes result
T+2100ms: LangFlow sends result via WebSocket
T+2105ms: PHTN relays to user WebSocket
T+2110ms: User receives final result
T+2120ms: Execution record updated
```

---

## 25.4 Performance Characteristics

### Performance Metrics

**Request Processing (PHTN):**
- Middleware stack: ~5-10ms
- Database queries: ~5-20ms
- Permission checks: ~2-5ms
- **Total PHTN overhead: ~20-50ms**

**LangFlow Execution:**
- Flow orchestration: ~50-100ms
- LLM calls: ~1-5 seconds
- **Total execution: ~1-5 seconds**

**WebSocket Streaming:**
- Token latency: ~10-50ms per token
- **Total streaming: Real-time**

### Optimization Points

**1. Connection Pooling**
```python
# 50-100ms saved per request
pool_size=20  # Reuse connections
```

**2. Caching**
```python
# Cache user permissions
@lru_cache(maxsize=1000)
def get_user_permissions(user_id: str):
    # 10-20ms saved
    pass
```

**3. Async Operations**
```python
# Concurrent execution
await asyncio.gather(
    check_permissions(),
    load_agent(),
    verify_quota()
)
# 50% faster than sequential
```

---

## 25.5 Debugging Techniques

### Trace Request with Request ID

```bash
# Search logs by request ID
grep "550e8400-e29b-41d4-a716-446655440000" /var/log/phtn/*.log

# Output:
# 2025-10-30 10:15:23 INFO Request started request_id=550e...
# 2025-10-30 10:15:23 INFO Token verified request_id=550e...
# 2025-10-30 10:15:23 INFO Agent loaded request_id=550e...
# 2025-10-30 10:15:25 INFO Execution completed request_id=550e...
```

### Distributed Tracing

```python
# View trace in Jaeger
# Shows all spans across services
#
# PHTN Middleware (50ms)
#   ├─ Auth (10ms)
#   ├─ DB Query (15ms)
#   └─ LangFlow Call (25ms)
#       └─ OpenAI API (2000ms)
```

### Performance Profiling

```python
# Enable profiling
import cProfile

@app.get("/profile")
async def profile_endpoint():
    profiler = cProfile.Profile()
    profiler.enable()
    
    # Your code
    result = await heavy_operation()
    
    profiler.disable()
    profiler.print_stats()
    
    return result
```

---

## 25.6 Hands-On Projects

### Project 25.1: Request Tracer
Build tool to trace requests end-to-end.

### Project 25.2: Performance Dashboard
Visualize request performance metrics.

### Project 25.3: Debug Mode
Add detailed debug logging for troubleshooting.

---

## 25.7 Key Takeaways

✅ **9 middleware layers process each request**  
✅ **PHTN overhead: 20-50ms**  
✅ **LangFlow execution: 1-5 seconds**  
✅ **Request ID enables end-to-end tracing**  
✅ **Tenant isolation at every layer**  
✅ **WebSocket enables real-time streaming**  
✅ **Async operations for performance**  
✅ **Complete observability for debugging**  

---

## What's Next?

In **Chapter 26: Building PHTN Middleware**, you'll learn:
- Step-by-step implementation
- Code organization
- Testing strategies
- Deployment preparation

**Continue to:** `book/chapters/26_building_phtn.md`

---

**End of Chapter 25**

Total Pages: ~40
