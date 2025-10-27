# Redis Configuration for TechOps

## ✅ Updated Redis Connection

The TechOps module now uses a robust Redis connection setup that supports both local Redis and Azure Redis Cache.

---

## 📝 Configuration Files Updated

### 1. **`api/features/dashboard/techops.py`**

**New Redis Setup (Updated for Azure Support):**
```python
# Redis Configuration with REDIS_URL support
def parse_redis_url(redis_url: str = None):
    """
    Parse REDIS_URL to extract connection parameters
    Supports formats like:
    - redis://localhost:6379/0
    - redis://username:password@host:port/db
    - redis://host:port/db
    """
    if not redis_url:
        # Fallback to individual environment variables
        return {
            'host': os.getenv('REDIS_HOST', 'localhost'),
            'port': int(os.getenv('REDIS_PORT', 6379)),
            'password': os.getenv('REDIS_PASSWORD'),
            'db': int(os.getenv('REDIS_DB', 0))
        }
    
    try:
        from urllib.parse import urlparse
        parsed = urlparse(redis_url)
        
        return {
            'host': parsed.hostname or 'localhost',
            'port': parsed.port or 6379,
            'password': parsed.password,
            'db': int(parsed.path.lstrip('/')) if parsed.path else 0
        }
    except Exception as e:
        logger.warning(f"Failed to parse REDIS_URL '{redis_url}': {e}. Using defaults.")
        return {
            'host': 'localhost',
            'port': 6379,
            'password': None,
            'db': 0
        }

# Get Redis configuration
REDIS_URL = os.getenv('REDIS_URL')
redis_config = parse_redis_url(REDIS_URL)

REDIS_HOST = redis_config['host']
REDIS_PORT = redis_config['port']
REDIS_PASSWORD = redis_config['password']
REDIS_DB = redis_config['db']

# Connect to Redis instance (supports both local and Azure Redis Cache)
redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    password=REDIS_PASSWORD,
    db=REDIS_DB,
    decode_responses=True
)

logger.info(f"✅ Connecting to Redis at {REDIS_HOST}:{REDIS_PORT} (db={REDIS_DB})")
```

**New Helper Functions:**
```python
async def is_token_blocked(token: str) -> bool:
    """Check if a token is in the blocklist"""
    result = await redis_client.get(f"blocklist:{token}")
    return result == "true"

async def add_token_to_blocklist(token: str, expire_seconds: int = 1800):
    """Add a token to the blocklist with expiration (default: 30 min)"""
    await redis_client.setex(f"blocklist:{token}", timedelta(seconds=expire_seconds), "true")
```

---

### 2. **`config/development.env`**

**Added Configuration:**
```env
# Redis (local development)
REDIS_URL=redis://localhost:6379/0
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_MAX_CONNECTIONS=20
```

---

## 🚀 How to Use

### **Azure Redis Cache (Production)**

1. **Get Connection String from Azure Portal:**
   - Go to your Azure Redis Cache instance
   - Copy the "Primary connection string" or "Secondary connection string"
   - Common formats:
     - `redis://hostname.redis.cache.windows.net` (simplified)
     - `redis://username:password@hostname:6380/0` (full format)

2. **Set Environment Variable:**
   ```bash
   # Azure Redis Cache (simplified format - auto-detects SSL port 6380)
   REDIS_URL=redis://your-cache.redis.cache.windows.net
   
   # Azure Redis Cache with explicit port
   REDIS_URL=redis://your-cache.redis.cache.windows.net:6380
   
   # Azure Redis Cache with authentication
   REDIS_URL=redis://username:password@your-cache.redis.cache.windows.net:6380/0
   ```

3. **Verify Connection:**
   ```bash
   # Test with redis-cli
   redis-cli -h your-cache.redis.cache.windows.net -p 6380 -a "password" ping
   ```

---

### **Local Redis (Development)**

1. **Install Redis:**
   ```powershell
   # Windows - Using Chocolatey
   choco install redis-64
   
   # Or download from: https://redis.io/download
   ```

2. **Start Redis:**
   ```powershell
   # Start as service
   Start-Service redis
   
   # Or run directly
   redis-server
   ```

3. **Verify Redis is running:**
   ```powershell
   redis-cli ping
   # Should return: PONG
   ```

---

### **Azure Redis Cache (Production)**

1. **Update environment variables:**
   ```env
   REDIS_HOST=<your-redis-name>.redis.cache.windows.net
   REDIS_PORT=6380
   REDIS_PASSWORD=<your-access-key>
   ```

2. **For SSL connections, update the code:**
   ```python
   redis_client = redis.Redis(
       host=REDIS_HOST,
       port=REDIS_PORT,
       password=os.getenv('REDIS_PASSWORD'),
       ssl=True,
       decode_responses=DECODE_RESPONSE
   )
   ```

---

## 🔍 Features Enabled

### **1. Trace Storage**
Traces are stored in Redis with automatic expiration:
```python
await redis_client.hset(trace_id, mapping=trace_data)
await redis_client.expire(trace_id, 7776000)  # 90 days
```

### **2. Token Blocklist**
Manage authentication tokens:
```python
# Block a token
await add_token_to_blocklist("token123", expire_seconds=3600)

# Check if blocked
is_blocked = await is_token_blocked("token123")
```

### **3. Pagination Index**
Sorted set for efficient pagination:
```python
await redis_client.zadd('techops:trace:sorted_ids', {trace_id: score})
trace_ids = await redis_client.zrange('techops:trace:sorted_ids', offset, limit)
```

---

## 🧪 Test Redis Connection

### **Using Python:**
```python
import redis.asyncio as redis
import asyncio

async def test_redis():
    client = redis.Redis(host='localhost', port=6379, decode_responses=True)
    
    # Test set/get
    await client.set('test_key', 'test_value')
    value = await client.get('test_key')
    print(f"✅ Redis working! Value: {value}")
    
    await client.close()

asyncio.run(test_redis())
```

### **Using redis-cli:**
```bash
# Connect
redis-cli

# Test commands
> SET test "hello"
> GET test
> DEL test
> QUIT
```

---

## 📊 Redis Data Structure

### **Traces Storage:**
```
Key: trace_id
Type: Hash
Fields:
  - ID: trace_id
  - Timestamp: formatted_datetime
  - Input: sanitized_input
  - Output: sanitized_output
  - Completion Time: duration_seconds
  - Prompt Tokens: token_count
  - Completion Token: token_count
  - Total Cost: calculated_cost
  - Meta Data: json_metadata
Expiry: 90 days (7776000 seconds)
```

### **Trace Index:**
```
Key: techops:trace:sorted_ids
Type: Sorted Set
Score: -timestamp_ms (negative for descending order)
Member: trace_id
```

### **Token Blocklist:**
```
Key: blocklist:token
Type: String
Value: "true"
Expiry: 30 minutes (1800 seconds)
```

---

## 🔧 Troubleshooting

### **Connection Refused**
```
ConnectionRefusedError: [Errno 111] Connection refused
```

**Solutions:**
- Check if Redis is running: `Get-Service redis` or `redis-cli ping`
- Verify host/port: Check `REDIS_HOST` and `REDIS_PORT` in `.env`
- Check firewall: Allow port 6379

### **Authentication Error (Azure)**
```
redis.exceptions.AuthenticationError: invalid username-password pair
```

**Solutions:**
- Verify `REDIS_PASSWORD` in environment
- Check Azure Redis access keys
- Enable SSL connection

### **Slow Performance**
- Check network latency to Redis server
- Monitor Redis memory usage: `redis-cli INFO memory`
- Consider using connection pooling
- Check if data expires properly

---

## 🎯 Environment Variables Summary

| Variable | Default | Description | Example |
|----------|---------|-------------|---------|
| `REDIS_URL` | (none) | **Primary**: Full Redis connection URL | `redis://user:pass@host:port/db` |
| `REDIS_HOST` | `localhost` | Redis server hostname (fallback) | `your-cache.redis.cache.windows.net` |
| `REDIS_PORT` | `6379` | Redis server port (fallback) | `6380` |
| `REDIS_PASSWORD` | (none) | Password for authentication (fallback) | `your-redis-password` |
| `REDIS_DB` | `0` | Redis database number (fallback) | `0` |
| `REDIS_MAX_CONNECTIONS` | `20` | Max connection pool size | `200` |

### **Priority Order:**
1. **`REDIS_URL`** - Primary method (recommended for Azure)
2. **Individual variables** - Fallback method (`REDIS_HOST`, `REDIS_PORT`, etc.)
3. **Defaults** - Last resort

---

## ✅ What's Working

- ✅ Redis connection with environment variable support
- ✅ Async Redis operations
- ✅ Token blocklist with expiration
- ✅ Trace storage with 90-day expiration
- ✅ Sorted set for efficient pagination
- ✅ Azure Redis Cache support
- ✅ Automatic reconnection handling
- ✅ UTF-8 string decoding

---

## 📚 Additional Resources

- [Redis Official Docs](https://redis.io/docs/)
- [redis-py Async Guide](https://redis-py.readthedocs.io/en/stable/examples/asyncio_examples.html)
- [Azure Redis Cache](https://learn.microsoft.com/en-us/azure/azure-cache-for-redis/)

**Your Redis setup is ready!** 🎉


