# Chapter 18: Async Python Programming - Concurrency Mastery

**Chapter Goal:** Master async Python for high-performance, concurrent applications like PHTN.

**Time to Complete:** 2 weeks  
**Hands-On Projects:** 6  
**Exercises:** 20  

---

## Table of Contents
18.1 Sync vs Async Fundamentals  
18.2 Event Loop Internals  
18.3 Async/Await Syntax  
18.4 Async Database Operations  
18.5 Concurrent Execution  
18.6 Async Context Managers  
18.7 Error Handling in Async  
18.8 Performance Optimization  
18.9 PHTN's Async Architecture  
18.10 Hands-On Projects  
18.11 Key Takeaways  

---

## 18.1 Sync vs Async Fundamentals

### Synchronous (Blocking)

```python
import time

def fetch_user(user_id):
    time.sleep(1)  # Simulate network I/O (blocks for 1 second)
    return {"user_id": user_id, "name": "John"}

# Sequential execution
start = time.time()
user1 = fetch_user(1)  # 1 second
user2 = fetch_user(2)  # 1 second
user3 = fetch_user(3)  # 1 second
print(f"Total time: {time.time() - start}")  # 3 seconds
```

### Asynchronous (Non-Blocking)

```python
import asyncio

async def fetch_user_async(user_id):
    await asyncio.sleep(1)  # Doesn't block! Other tasks can run
    return {"user_id": user_id, "name": "John"}

# Concurrent execution
async def main():
    start = time.time()
    users = await asyncio.gather(
        fetch_user_async(1),  # All 3 run concurrently!
        fetch_user_async(2),
        fetch_user_async(3)
    )
    print(f"Total time: {time.time() - start}")  # 1 second!

asyncio.run(main())
```

**Key Difference:**
- **Sync:** Waits (blocks) during I/O
- **Async:** Switches to other tasks during I/O

---

## 18.2 Event Loop Internals

### What is the Event Loop?

The event loop is a scheduler that runs async tasks:

```
Event Loop:
1. Task A starts
2. Task A hits await (I/O)
3. Loop switches to Task B
4. Task B hits await (I/O)
5. Loop switches to Task C
6. Task A's I/O completes
7. Loop resumes Task A
8. Repeat...
```

### Event Loop Example

```python
import asyncio

async def task1():
    print("Task 1: Start")
    await asyncio.sleep(1)
    print("Task 1: Done")

async def task2():
    print("Task 2: Start")
    await asyncio.sleep(0.5)
    print("Task 2: Done")

async def main():
    # Create tasks
    t1 = asyncio.create_task(task1())
    t2 = asyncio.create_task(task2())
    
    # Wait for both
    await t1
    await t2

asyncio.run(main())

# Output:
# Task 1: Start
# Task 2: Start
# Task 2: Done  (finishes first!)
# Task 1: Done
```

---

## 18.3 Async/Await Syntax

### Basic Async Function

```python
# Define async function
async def my_async_function():
    await asyncio.sleep(1)
    return "result"

# Call async function
result = await my_async_function()
```

### Rules

1. **`async def`** creates async function (coroutine)
2. **`await`** only works inside `async def`
3. **`await`** only works with awaitable objects
4. **`asyncio.run()`** to start from sync code

```python
# ✅ Valid
async def async_func():
    result = await other_async_func()
    return result

# ❌ Invalid: await outside async function
def sync_func():
    result = await async_func()  # SyntaxError!

# ✅ Valid: Run from sync code
def sync_func():
    result = asyncio.run(async_func())
```

### Awaitable Objects

```python
# 1. Coroutines (async functions)
async def my_coro():
    return "result"

result = await my_coro()

# 2. Tasks
task = asyncio.create_task(my_coro())
result = await task

# 3. Futures
future = asyncio.Future()
result = await future  # Waits until future.set_result() called
```

---

## 18.4 Async Database Operations

### Async SQLAlchemy

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Create async engine
async_engine = create_async_engine(
    "postgresql+asyncpg://user:pass@localhost/db",
    echo=True
)

# Create async session factory
AsyncSessionLocal = sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Async dependency
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

# Use in FastAPI
@app.get("/users/{user_id}")
async def get_user(user_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(User).where(User.user_id == user_id)
    )
    user = result.scalar_one_or_none()
    return user
```

### Async Queries

```python
from sqlalchemy import select

async def get_all_users(db: AsyncSession):
    """Get all users"""
    result = await db.execute(select(User))
    users = result.scalars().all()
    return users

async def get_user_by_email(db: AsyncSession, email: str):
    """Get user by email"""
    result = await db.execute(
        select(User).where(User.email == email)
    )
    user = result.scalar_one_or_none()
    return user

async def create_user(db: AsyncSession, user_data: dict):
    """Create user"""
    user = User(**user_data)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

async def update_user(db: AsyncSession, user_id: str, updates: dict):
    """Update user"""
    result = await db.execute(
        select(User).where(User.user_id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if user:
        for key, value in updates.items():
            setattr(user, key, value)
        await db.commit()
        await db.refresh(user)
    
    return user
```

---

## 18.5 Concurrent Execution

### asyncio.gather()

```python
# Run multiple tasks concurrently
async def fetch_data():
    user_task = fetch_user(1)
    posts_task = fetch_posts(1)
    comments_task = fetch_comments(1)
    
    # Wait for all (concurrent)
    user, posts, comments = await asyncio.gather(
        user_task,
        posts_task,
        comments_task
    )
    
    return {"user": user, "posts": posts, "comments": comments}

# Sequential (slow): 3 seconds total
user = await fetch_user(1)        # 1s
posts = await fetch_posts(1)      # 1s
comments = await fetch_comments(1) # 1s

# Concurrent (fast): 1 second total
user, posts, comments = await asyncio.gather(
    fetch_user(1),      # All run
    fetch_posts(1),     # at the
    comments_task(1)    # same time!
)
```

### asyncio.create_task()

```python
async def process_orders():
    # Create tasks (start immediately)
    task1 = asyncio.create_task(process_order(1))
    task2 = asyncio.create_task(process_order(2))
    task3 = asyncio.create_task(process_order(3))
    
    # Do other work while tasks run
    print("Tasks started, doing other work...")
    
    # Wait for results
    result1 = await task1
    result2 = await task2
    result3 = await task3
    
    return [result1, result2, result3]
```

### TaskGroup (Python 3.11+)

```python
async def process_batch():
    async with asyncio.TaskGroup() as tg:
        task1 = tg.create_task(process_order(1))
        task2 = tg.create_task(process_order(2))
        task3 = tg.create_task(process_order(3))
    
    # All tasks completed when exiting context
    return [task1.result(), task2.result(), task3.result()]
```

---

## 18.6 Async Context Managers

### Basic Async Context Manager

```python
class AsyncDatabaseConnection:
    async def __aenter__(self):
        print("Connecting to database...")
        await asyncio.sleep(0.1)  # Simulate connection
        self.conn = "connection"
        return self.conn
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        print("Closing database connection...")
        await asyncio.sleep(0.1)  # Simulate cleanup
        self.conn = None

# Usage
async def query_database():
    async with AsyncDatabaseConnection() as conn:
        print(f"Using {conn}")
        # Do database work
    # Connection automatically closed
```

### Real-World Example

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def get_async_session():
    """Async session context manager"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

# Usage
async def create_user(user_data: dict):
    async with get_async_session() as db:
        user = User(**user_data)
        db.add(user)
        # Auto-commit on success, auto-rollback on error
    return user
```

---

## 18.7 Error Handling in Async

### Try/Except in Async

```python
async def fetch_user(user_id: str):
    try:
        result = await db.execute(
            select(User).where(User.user_id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            raise ValueError("User not found")
        
        return user
    
    except ValueError as e:
        # Handle domain error
        print(f"User error: {e}")
        raise
    
    except Exception as e:
        # Handle unexpected error
        print(f"Database error: {e}")
        raise
```

### Error in asyncio.gather()

```python
# By default, first exception cancels all tasks
try:
    results = await asyncio.gather(
        task1(),  # Raises error
        task2(),  # Gets cancelled
        task3()   # Gets cancelled
    )
except Exception as e:
    print(f"Error: {e}")

# return_exceptions=True: Errors returned as results
results = await asyncio.gather(
    task1(),  # Returns exception object
    task2(),  # Returns result
    task3(),  # Returns result
    return_exceptions=True
)

for result in results:
    if isinstance(result, Exception):
        print(f"Task failed: {result}")
    else:
        print(f"Task succeeded: {result}")
```

---

## 18.8 Performance Optimization

### Batch Operations

```python
# ❌ Slow: N+1 queries
async def get_users_with_posts_slow(db: AsyncSession):
    users = await db.execute(select(User))
    
    for user in users.scalars():
        # N additional queries!
        posts = await db.execute(
            select(Post).where(Post.user_id == user.user_id)
        )
        user.posts = posts.scalars().all()
    
    return users

# ✅ Fast: Eager loading
from sqlalchemy.orm import selectinload

async def get_users_with_posts_fast(db: AsyncSession):
    result = await db.execute(
        select(User).options(selectinload(User.posts))
    )
    users = result.scalars().all()
    return users
```

### Connection Pooling

```python
# ✅ Use connection pool
async_engine = create_async_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True
)

# Each request reuses connection from pool
```

### Caching

```python
from functools import lru_cache

@lru_cache(maxsize=128)
async def get_user_cached(user_id: str, db: AsyncSession):
    """Cache user lookups"""
    result = await db.execute(
        select(User).where(User.user_id == user_id)
    )
    return result.scalar_one_or_none()
```

---

## 18.9 PHTN's Async Architecture

### Complete Async Stack

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from fastapi import FastAPI, Depends

# Create async engine
async_engine = create_async_engine(
    DATABASE_URL,
    echo=False,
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

# Repository (async)
class AsyncUserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_by_id(self, user_id: str):
        result = await self.db.execute(
            select(User).where(User.user_id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def create(self, user: User):
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

# Service (async)
class AsyncUserService:
    def __init__(self, user_repo: AsyncUserRepository):
        self.user_repo = user_repo
    
    async def get_user(self, user_id: str):
        return await self.user_repo.get_by_id(user_id)
    
    async def create_user(self, user_data: dict):
        user = User(**user_data)
        return await self.user_repo.create(user)

# Endpoint (async)
@app.get("/users/{user_id}")
async def get_user(
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    repo = AsyncUserRepository(db)
    service = AsyncUserService(repo)
    user = await service.get_user(user_id)
    
    if not user:
        raise HTTPException(status_code=404)
    
    return user
```

---

## 18.10 Hands-On Projects

### Project 18.1: Async API
Convert sync FastAPI app to async.

### Project 18.2: Concurrent Data Fetching
Fetch from multiple APIs concurrently.

### Project 18.3: Async Database Layer
Implement async repositories and services.

### Project 18.4: Performance Comparison
Benchmark sync vs async performance.

### Project 18.5: Async Background Tasks
Process tasks asynchronously.

### Project 18.6: Real-Time Data Pipeline
Stream data processing with async.

---

## 18.11 Key Takeaways

✅ **Async = Non-blocking I/O operations**  
✅ **Use `async def` and `await`**  
✅ **`asyncio.gather()` for concurrent execution**  
✅ **Async much faster for I/O-bound tasks**  
✅ **Use async SQLAlchemy for database**  
✅ **Eager loading prevents N+1 queries**  
✅ **Connection pooling essential for async**  
✅ **PHTN uses full async stack**  

---

## What's Next?

In **Chapter 19: WebSocket Architecture**, you'll learn:
- WebSocket protocol deep dive
- Connection management
- Broadcasting patterns
- Room-based messaging
- PHTN's WebSocket system

**Continue to:** `book/chapters/19_websocket_architecture.md`

---

**End of Chapter 18**

Total Pages: ~50
