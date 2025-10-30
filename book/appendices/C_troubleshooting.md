# Appendix C: Troubleshooting Guide

Common problems and solutions for issues you may encounter.

---

## Database Issues

### Problem: "Connection Pool Exhausted"
**Symptom:** `QueuePool limit of size 10 overflow 5 reached`

**Causes:**
- Too many concurrent requests
- Connections not being released
- Pool size too small

**Solutions:**
```python
# 1. Increase pool size
engine = create_async_engine(
    DATABASE_URL,
    pool_size=20,  # Increase
    max_overflow=10
)

# 2. Always close sessions
async with get_db() as db:
    # Your code
    pass  # Auto-closes

# 3. Use pool_pre_ping to detect stale connections
engine = create_async_engine(
    DATABASE_URL,
    pool_pre_ping=True
)
```

---

### Problem: "Database Connection Timeout"
**Symptom:** `asyncpg.exceptions.ConnectionTimeout`

**Solutions:**
```python
# 1. Increase connection timeout
engine = create_async_engine(
    DATABASE_URL,
    connect_args={"connect_timeout": 10}
)

# 2. Check database is running
# psql -U user -d database

# 3. Verify DATABASE_URL is correct
print(DATABASE_URL)
```

---

### Problem: "N+1 Query Problem"
**Symptom:** Slow performance with many database queries

**Solutions:**
```python
# ❌ Bad: N+1 queries
users = await db.execute(select(User))
for user in users:
    posts = await db.execute(
        select(Post).where(Post.user_id == user.id)
    )  # Separate query per user!

# ✅ Good: Eager loading
from sqlalchemy.orm import selectinload

result = await db.execute(
    select(User).options(selectinload(User.posts))
)
users = result.scalars().all()
# Only 2 queries total!
```

---

## Authentication Issues

### Problem: "Token Expired"
**Symptom:** `401 Unauthorized - Token expired`

**Solutions:**
```python
# 1. Implement refresh token flow
@app.post("/refresh")
async def refresh_token(refresh_token: str):
    payload = verify_refresh_token(refresh_token)
    new_access_token = create_access_token(payload["sub"])
    return {"access_token": new_access_token}

# 2. Increase token expiration (carefully)
exp = datetime.utcnow() + timedelta(minutes=30)  # Was 15

# 3. Frontend: Automatically refresh before expiry
```

---

### Problem: "Invalid Token"
**Symptom:** `401 Unauthorized - Invalid token`

**Causes:**
- Wrong SECRET_KEY
- Token from different environment
- Malformed token

**Solutions:**
```python
# 1. Verify SECRET_KEY matches
print(f"Using secret: {SECRET_KEY[:10]}...")

# 2. Check token format
token = "Bearer eyJhbGc..."
if not token.startswith("Bearer "):
    raise ValueError("Invalid format")

# 3. Add better error messages
try:
    payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
except jwt.ExpiredSignatureError:
    raise HTTPException(status_code=401, detail="Token expired")
except jwt.InvalidTokenError as e:
    raise HTTPException(status_code=401, detail=f"Invalid token: {e}")
```

---

## Async/Await Issues

### Problem: "RuntimeWarning: coroutine was never awaited"
**Symptom:** Warning in logs, function not executing

**Cause:** Forgot `await` keyword

**Solution:**
```python
# ❌ Bad
result = fetch_data()  # Returns coroutine, doesn't execute

# ✅ Good
result = await fetch_data()  # Actually executes
```

---

### Problem: "Task was destroyed but it is pending"
**Symptom:** Warning when tasks are cancelled

**Solution:**
```python
# Properly cancel tasks
async def cleanup():
    tasks = asyncio.all_tasks()
    for task in tasks:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
```

---

## FastAPI Issues

### Problem: "422 Unprocessable Entity"
**Symptom:** Validation error from Pydantic

**Cause:** Request data doesn't match model

**Solution:**
```python
# 1. Check request matches model
class UserCreate(BaseModel):
    email: str
    password: str
    age: int  # Required!

# Request must include age:
# {"email": "...", "password": "...", "age": 25}

# 2. Make fields optional
age: Optional[int] = None

# 3. Add custom validation
from pydantic import validator

@validator('email')
def validate_email(cls, v):
    if '@' not in v:
        raise ValueError('Invalid email')
    return v
```

---

### Problem: "CORS Error in Browser"
**Symptom:** `Access-Control-Allow-Origin` error

**Solution:**
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Your frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## WebSocket Issues

### Problem: "WebSocket Connection Failed"
**Symptom:** Connection drops immediately

**Solutions:**
```python
# 1. Accept connection
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()  # Don't forget!
    # ...

# 2. Check authentication
token = websocket.query_params.get("token")
if not token:
    await websocket.close(code=1008)
    return

# 3. Handle disconnects gracefully
try:
    while True:
        data = await websocket.receive_text()
        await websocket.send_text(f"Echo: {data}")
except WebSocketDisconnect:
    print("Client disconnected")
```

---

## Performance Issues

### Problem: "Slow API Response Times"
**Symptom:** Requests taking >1 second

**Debugging:**
```python
# 1. Add performance middleware
@app.middleware("http")
async def performance_middleware(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    
    if duration > 1.0:
        logger.warning(f"Slow request: {request.url} took {duration}s")
    
    return response

# 2. Profile specific endpoints
import cProfile

@app.get("/slow")
async def slow_endpoint():
    profiler = cProfile.Profile()
    profiler.enable()
    
    result = await heavy_operation()
    
    profiler.disable()
    profiler.print_stats(sort='cumtime')
    
    return result
```

**Common Fixes:**
- Add database indexes
- Use connection pooling
- Implement caching
- Use async operations
- Optimize queries (avoid N+1)

---

## Deployment Issues

### Problem: "Application Won't Start in Production"
**Symptoms:** Various errors

**Checklist:**
```bash
# 1. Check environment variables
env | grep DATABASE_URL
env | grep SECRET_KEY

# 2. Check database connectivity
psql $DATABASE_URL

# 3. Check migrations applied
alembic current
alembic upgrade head

# 4. Check logs
tail -f /var/log/app.log

# 5. Test locally with production config
ENVIRONMENT=production python main.py
```

---

### Problem: "Port Already in Use"
**Symptom:** `Address already in use`

**Solutions:**
```bash
# 1. Find process using port
lsof -i :5000
# or
netstat -tlnp | grep 5000

# 2. Kill process
kill -9 <PID>

# 3. Use different port
uvicorn main:app --port 5001
```

---

## Docker Issues

### Problem: "Container Exits Immediately"
**Solutions:**
```bash
# 1. Check logs
docker logs <container-id>

# 2. Run interactively
docker run -it myapp /bin/bash

# 3. Check CMD/ENTRYPOINT
docker inspect myapp
```

---

### Problem: "Can't Connect to Database from Container"
**Solutions:**
```yaml
# docker-compose.yml
services:
  api:
    environment:
      # ❌ Bad: localhost
      DATABASE_URL: postgresql://localhost/db
      
      # ✅ Good: service name
      DATABASE_URL: postgresql://db/database
    depends_on:
      - db
  
  db:
    image: postgres:16
```

---

## Common Error Messages

### "ModuleNotFoundError: No module named 'X'"
**Solution:**
```bash
pip install X
# or
pip install -r requirements.txt
```

---

### "TypeError: 'coroutine' object is not iterable"
**Solution:**
```python
# ❌ Bad
for item in async_function():
    pass

# ✅ Good
async for item in async_function():
    pass
# or
items = await async_function()
for item in items:
    pass
```

---

### "sqlalchemy.exc.IntegrityError"
**Cause:** Database constraint violation

**Solutions:**
```python
# Check for existing record first
existing = await db.execute(
    select(User).where(User.email == email)
)
if existing.scalar_one_or_none():
    raise HTTPException(status_code=409, detail="User already exists")

# Or handle the error
try:
    db.add(user)
    await db.commit()
except IntegrityError:
    await db.rollback()
    raise HTTPException(status_code=409, detail="Duplicate entry")
```

---

## Debug Checklist

When something goes wrong:

1. ✅ Check logs (application + database)
2. ✅ Verify environment variables
3. ✅ Test database connection
4. ✅ Check API with curl/Postman
5. ✅ Review recent code changes
6. ✅ Check dependencies are installed
7. ✅ Verify authentication tokens
8. ✅ Use debugger/print statements
9. ✅ Check network/firewall
10. ✅ Google the error message!

---

**End of Troubleshooting Guide**
