# Chapter 17: Database Connection Pooling - Performance at Scale

**Chapter Goal:** Master database connection pooling for high-performance applications like PHTN.

**Time to Complete:** 1 week  
**Hands-On Projects:** 4  
**Exercises:** 12  

---

## Table of Contents
17.1 Why Connection Pooling?  
17.2 Connection Pool Fundamentals  
17.3 SQLAlchemy Pooling  
17.4 Pool Configuration  
17.5 Connection Lifecycle  
17.6 Pool Monitoring  
17.7 Common Issues  
17.8 PHTN's Pool Configuration  
17.9 Hands-On Projects  
17.10 Key Takeaways  

---

## 17.1 Why Connection Pooling?

### The Problem: Creating Connections is Expensive

```python
# ❌ Bad: New connection per request
@app.get("/users")
async def get_users():
    conn = create_connection()  # Expensive! (50-100ms)
    users = conn.execute("SELECT * FROM users")
    conn.close()
    return users

# 1000 requests = 1000 connection creations = 50+ seconds wasted!
```

**Creating a connection involves:**
1. TCP handshake
2. Authentication
3. SSL negotiation
4. Server resource allocation

**Cost:** 50-100ms per connection

### The Solution: Connection Pool

```python
# ✅ Good: Reuse connections from pool
pool = create_pool(size=10)

@app.get("/users")
async def get_users():
    conn = pool.get_connection()  # Fast! (<1ms)
    users = conn.execute("SELECT * FROM users")
    pool.return_connection(conn)
    return users

# 1000 requests reuse 10 connections = <1 second total!
```

**Benefits:**
- ⚡ **Fast**: Reuse existing connections
- 💪 **Efficient**: Less memory, fewer DB resources
- 📈 **Scalable**: Handle more concurrent requests
- 🔒 **Stable**: Limit max connections

---

## 17.2 Connection Pool Fundamentals

### How It Works

```
Pool: [Conn1] [Conn2] [Conn3] [Conn4] [Conn5]
       ↓
Request 1 → Gets Conn1 → Uses → Returns Conn1
Request 2 → Gets Conn2 → Uses → Returns Conn2
Request 3 → Gets Conn3 → Uses → Returns Conn3
Request 4 → Gets Conn1 (reused!) → Uses → Returns
```

### Pool States

```
Available: [Conn1] [Conn2] [Conn3]
In Use:    [Conn4] [Conn5]
```

### Pool Parameters

**pool_size** = Number of connections to keep  
**max_overflow** = Additional connections when pool full  
**pool_timeout** = How long to wait for connection  
**pool_recycle** = Recycle connection after N seconds  

```
Total possible connections = pool_size + max_overflow

Example:
pool_size = 10
max_overflow = 5
Total = 15 max connections
```

---

## 17.3 SQLAlchemy Pooling

### Basic Configuration

```python
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

# Create engine with connection pool
engine = create_engine(
    "postgresql://user:pass@localhost/mydb",
    poolclass=QueuePool,
    pool_size=10,           # Keep 10 connections
    max_overflow=5,         # Allow 5 more if needed
    pool_timeout=30,        # Wait 30s for connection
    pool_recycle=3600,      # Recycle after 1 hour
    pool_pre_ping=True      # Verify connection before use
)
```

### Pool Classes

```python
from sqlalchemy.pool import (
    QueuePool,      # Default, thread-safe queue
    NullPool,       # No pooling (new connection each time)
    StaticPool,     # Single connection for all threads
    SingletonThreadPool  # One connection per thread
)

# Most common: QueuePool (default)
engine = create_engine(url, poolclass=QueuePool)

# For testing: NullPool (no pooling)
engine = create_engine(url, poolclass=NullPool)

# For SQLite: StaticPool
engine = create_engine("sqlite:///db.sqlite", poolclass=StaticPool)
```

### Using the Pool

```python
from sqlalchemy.orm import sessionmaker

# Create session factory
SessionLocal = sessionmaker(bind=engine)

# Get session (gets connection from pool)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()  # Returns connection to pool

# Use in FastAPI
@app.get("/users")
async def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users
```

---

## 17.4 Pool Configuration

### Production Configuration

```python
from sqlalchemy import create_engine

def create_production_engine(database_url: str):
    """Create production database engine"""
    return create_engine(
        database_url,
        
        # Pool settings
        pool_size=20,              # Base pool size
        max_overflow=10,           # Extra connections when busy
        pool_timeout=30,           # Wait 30s before giving up
        pool_recycle=3600,         # Recycle after 1 hour
        pool_pre_ping=True,        # Check connection health
        
        # Connection settings
        connect_args={
            "connect_timeout": 10,     # Connect timeout
            "options": "-c timezone=utc"
        },
        
        # Echo SQL (disable in production)
        echo=False,
        
        # Other settings
        pool_use_lifo=True,        # Use last connection first (keep hot)
    )

engine = create_production_engine(DATABASE_URL)
```

### Configuration Guidelines

**pool_size:**
```
Formula: (Number of CPU cores * 2) + 1

Example:
4 cores → (4 * 2) + 1 = 9 connections
8 cores → (8 * 2) + 1 = 17 connections
```

**max_overflow:**
```
Usually: pool_size / 2

Example:
pool_size = 20 → max_overflow = 10
```

**pool_timeout:**
```
30 seconds is reasonable
Lower for fast fail
Higher for bursty traffic
```

**pool_recycle:**
```
Set to < database wait_timeout

MySQL default: 28800s (8 hours)
PostgreSQL: Infinite (but use 3600s = 1 hour)
```

---

## 17.5 Connection Lifecycle

### Connection States

```
1. Created    → Connection established
2. Checked Out → Given to request
3. In Use     → Executing queries
4. Returned   → Back to pool
5. Recycled   → Closed and replaced
6. Closed     → Destroyed
```

### Pool Events

```python
from sqlalchemy import event

@event.listens_for(engine, "connect")
def receive_connect(dbapi_conn, connection_record):
    """Called when new connection created"""
    print(f"New connection: {id(dbapi_conn)}")
    # Set connection parameters
    cursor = dbapi_conn.cursor()
    cursor.execute("SET timezone='UTC'")
    cursor.close()

@event.listens_for(engine, "checkout")
def receive_checkout(dbapi_conn, connection_record, connection_proxy):
    """Called when connection checked out"""
    print(f"Connection checked out: {id(dbapi_conn)}")

@event.listens_for(engine, "checkin")
def receive_checkin(dbapi_conn, connection_record):
    """Called when connection returned"""
    print(f"Connection returned: {id(dbapi_conn)}")

@event.listens_for(engine, "close")
def receive_close(dbapi_conn, connection_record):
    """Called when connection closed"""
    print(f"Connection closed: {id(dbapi_conn)}")
```

---

## 17.6 Pool Monitoring

### Pool Status

```python
def get_pool_status(engine):
    """Get current pool status"""
    pool = engine.pool
    
    return {
        "pool_size": pool.size(),
        "checked_out": pool.checkedout(),
        "overflow": pool.overflow(),
        "available": pool.size() - pool.checkedout(),
        "total_possible": pool.size() + pool.overflow()
    }

# Usage
status = get_pool_status(engine)
print(f"Pool: {status['available']}/{status['pool_size']} available")
```

### Health Check Endpoint

```python
@app.get("/health/database")
async def database_health():
    """Check database connection pool health"""
    try:
        # Get pool status
        pool_status = get_pool_status(engine)
        
        # Test connection
        with engine.connect() as conn:
            conn.execute("SELECT 1")
        
        # Calculate health
        utilization = pool_status['checked_out'] / pool_status['pool_size']
        
        if utilization > 0.9:
            status = "warning"
        elif utilization > 0.75:
            status = "degraded"
        else:
            status = "healthy"
        
        return {
            "status": status,
            "pool": pool_status,
            "utilization": f"{utilization * 100:.1f}%"
        }
    
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }
```

### Metrics Collection

```python
from prometheus_client import Gauge

# Define metrics
pool_size_gauge = Gauge('db_pool_size', 'Current pool size')
pool_checked_out = Gauge('db_pool_checked_out', 'Connections in use')
pool_available = Gauge('db_pool_available', 'Available connections')

def update_pool_metrics():
    """Update Prometheus metrics"""
    status = get_pool_status(engine)
    
    pool_size_gauge.set(status['pool_size'])
    pool_checked_out.set(status['checked_out'])
    pool_available.set(status['available'])

# Call periodically (e.g., every 10 seconds)
```

---

## 17.7 Common Issues

### Issue 1: Pool Exhaustion

**Problem:** All connections in use, requests wait/timeout

```python
# Symptom
TimeoutError: QueuePool limit of size 10 overflow 5 reached

# Cause
@app.get("/slow")
async def slow_endpoint(db: Session = Depends(get_db)):
    time.sleep(10)  # Holds connection for 10 seconds!
    return db.query(User).all()

# 20 concurrent requests → pool exhausted
```

**Solutions:**
```python
# 1. Increase pool size
pool_size=20, max_overflow=10

# 2. Optimize queries (don't hold connections)
@app.get("/slow")
async def slow_endpoint(db: Session = Depends(get_db)):
    users = db.query(User).all()
    db.close()  # Release connection early
    
    # Do slow work without connection
    time.sleep(10)
    return users

# 3. Use async operations
```

### Issue 2: Stale Connections

**Problem:** Database closes connection, pool still thinks it's valid

```python
# Symptom
OperationalError: server closed the connection unexpectedly

# Solution: pool_pre_ping
engine = create_engine(
    url,
    pool_pre_ping=True  # Test connection before use
)
```

### Issue 3: Connection Leaks

**Problem:** Connections not returned to pool

```python
# ❌ Bad: Connection leak
def bad_function():
    db = SessionLocal()
    users = db.query(User).all()
    # Forgot to close!
    return users

# ✅ Good: Always close
def good_function():
    db = SessionLocal()
    try:
        users = db.query(User).all()
        return users
    finally:
        db.close()

# ✅ Better: Use context manager
def better_function():
    with SessionLocal() as db:
        users = db.query(User).all()
        return users
```

---

## 17.8 PHTN's Pool Configuration

```python
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

def create_phtn_engine(database_url: str, environment: str):
    """Create PHTN database engine"""
    
    # Base configuration
    config = {
        "poolclass": QueuePool,
        "pool_pre_ping": True,
        "echo": False,
        "connect_args": {
            "connect_timeout": 10,
            "options": "-c timezone=utc"
        }
    }
    
    # Environment-specific settings
    if environment == "production":
        config.update({
            "pool_size": 20,
            "max_overflow": 10,
            "pool_timeout": 30,
            "pool_recycle": 3600,
            "pool_use_lifo": True
        })
    
    elif environment == "development":
        config.update({
            "pool_size": 5,
            "max_overflow": 2,
            "pool_timeout": 10,
            "pool_recycle": 1800,
            "echo": True  # Log SQL
        })
    
    elif environment == "testing":
        config.update({
            "poolclass": NullPool,  # No pooling in tests
            "echo": False
        })
    
    return create_engine(database_url, **config)

# Usage
engine = create_phtn_engine(
    DATABASE_URL,
    environment=os.getenv("ENVIRONMENT", "development")
)
```

---

## 17.9 Hands-On Projects

### Project 17.1: Pool Configuration
Experiment with different pool sizes and measure performance.

### Project 17.2: Pool Monitoring
Build dashboard to monitor pool health.

### Project 17.3: Load Testing
Test pool under high concurrency.

### Project 17.4: Connection Leak Detection
Find and fix connection leaks.

---

## 17.10 Key Takeaways

✅ **Connection pooling reuses connections (fast!)**  
✅ **pool_size = (cores * 2) + 1**  
✅ **max_overflow = pool_size / 2**  
✅ **pool_pre_ping prevents stale connections**  
✅ **pool_recycle < database timeout**  
✅ **Always close/return connections**  
✅ **Monitor pool utilization**  
✅ **PHTN uses 20-connection pool in production**  

---

## What's Next?

In **Chapter 18: Async Python Programming**, you'll learn:
- Async/await fundamentals
- Event loop internals
- Async database operations
- Concurrent request handling
- Performance optimization

**Continue to:** `book/chapters/18_async_python.md`

---

**End of Chapter 17**

Total Pages: ~40
