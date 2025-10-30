# Appendix D: Cheat Sheets

Quick reference cards for common tasks.

---

## FastAPI Cheat Sheet

### Application Setup
```python
from fastapi import FastAPI
app = FastAPI(title="My API", version="1.0.0")
```

### Routes
```python
@app.get("/")              # GET request
@app.post("/items")        # POST request
@app.put("/items/{id}")    # PUT request
@app.delete("/items/{id}") # DELETE request
@app.patch("/items/{id}")  # PATCH request
```

### Path Parameters
```python
@app.get("/users/{user_id}")
async def get_user(user_id: str):
    return {"user_id": user_id}
```

### Query Parameters
```python
@app.get("/items")
async def list_items(skip: int = 0, limit: int = 10):
    return {"skip": skip, "limit": limit}
```

### Request Body
```python
class Item(BaseModel):
    name: str
    price: float

@app.post("/items")
async def create_item(item: Item):
    return item
```

### Headers
```python
from fastapi import Header

@app.get("/")
async def read_header(user_agent: str = Header(None)):
    return {"User-Agent": user_agent}
```

### Dependencies
```python
from fastapi import Depends

def common_params(skip: int = 0, limit: int = 100):
    return {"skip": skip, "limit": limit}

@app.get("/items")
async def read_items(commons: dict = Depends(common_params)):
    return commons
```

### Status Codes
```python
from fastapi import status

@app.post("/items", status_code=status.HTTP_201_CREATED)
@app.delete("/items/{id}", status_code=status.HTTP_204_NO_CONTENT)
```

### Errors
```python
from fastapi import HTTPException

@app.get("/items/{item_id}")
async def read_item(item_id: str):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    return items[item_id]
```

---

## SQLAlchemy Async Cheat Sheet

### Setup
```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

engine = create_async_engine("postgresql+asyncpg://...")
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession)
```

### Models
```python
from sqlalchemy import Column, String, Integer
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String)
```

### Queries
```python
from sqlalchemy import select

# Select all
result = await session.execute(select(User))
users = result.scalars().all()

# Filter
result = await session.execute(
    select(User).where(User.name == "John")
)
user = result.scalar_one_or_none()

# Order
result = await session.execute(
    select(User).order_by(User.name)
)

# Limit
result = await session.execute(
    select(User).limit(10)
)
```

### Insert
```python
user = User(name="John")
session.add(user)
await session.commit()
await session.refresh(user)
```

### Update
```python
user.name = "Jane"
await session.commit()
```

### Delete
```python
await session.delete(user)
await session.commit()
```

---

## Pydantic Cheat Sheet

### Basic Model
```python
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int
    email: str
```

### Optional Fields
```python
from typing import Optional

class User(BaseModel):
    name: str
    age: Optional[int] = None
```

### Field Validation
```python
from pydantic import Field

class User(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    age: int = Field(..., ge=0, le=120)
```

### Custom Validation
```python
from pydantic import validator

class User(BaseModel):
    email: str
    
    @validator('email')
    def validate_email(cls, v):
        if '@' not in v:
            raise ValueError('invalid email')
        return v
```

### Config
```python
class User(BaseModel):
    name: str
    
    class Config:
        from_attributes = True  # For ORM
```

---

## JWT Cheat Sheet

### Create Token
```python
import jwt
from datetime import datetime, timedelta

payload = {
    "sub": "user-123",
    "exp": datetime.utcnow() + timedelta(minutes=15)
}
token = jwt.encode(payload, "secret", algorithm="HS256")
```

### Verify Token
```python
payload = jwt.decode(token, "secret", algorithms=["HS256"])
```

### Handle Errors
```python
try:
    payload = jwt.decode(token, "secret", algorithms=["HS256"])
except jwt.ExpiredSignatureError:
    # Token expired
except jwt.InvalidTokenError:
    # Invalid token
```

---

## Async Python Cheat Sheet

### Basic Async Function
```python
async def fetch_data():
    await asyncio.sleep(1)
    return "data"

result = await fetch_data()
```

### Run Async Function
```python
import asyncio

asyncio.run(fetch_data())
```

### Concurrent Execution
```python
results = await asyncio.gather(
    fetch_data(),
    fetch_data(),
    fetch_data()
)
```

### Async Context Manager
```python
async with resource as r:
    await r.do_something()
```

### Async Iteration
```python
async for item in async_generator():
    process(item)
```

---

## Docker Cheat Sheet

### Build Image
```bash
docker build -t myapp .
```

### Run Container
```bash
docker run -p 5000:5000 myapp
docker run -d -p 5000:5000 myapp  # Detached
```

### List Containers
```bash
docker ps       # Running
docker ps -a    # All
```

### Stop Container
```bash
docker stop <container-id>
```

### Remove Container
```bash
docker rm <container-id>
```

### View Logs
```bash
docker logs <container-id>
docker logs -f <container-id>  # Follow
```

### Docker Compose
```bash
docker-compose up          # Start
docker-compose up -d       # Start detached
docker-compose down        # Stop and remove
docker-compose logs -f     # View logs
```

---

## Git Cheat Sheet

### Basic Commands
```bash
git init                    # Initialize repo
git status                  # Check status
git add .                   # Stage all files
git commit -m "message"     # Commit
git push origin main        # Push to remote
git pull origin main        # Pull from remote
```

### Branching
```bash
git branch                  # List branches
git branch feature-x        # Create branch
git checkout feature-x      # Switch branch
git checkout -b feature-x   # Create and switch
git merge feature-x         # Merge branch
```

### Undo Changes
```bash
git reset --hard HEAD       # Discard all changes
git checkout -- file.py     # Discard file changes
git revert <commit-hash>    # Revert commit
```

---

## PostgreSQL Cheat Sheet

### Connect
```bash
psql -U username -d database
```

### Common Commands
```sql
\l              -- List databases
\c database     -- Connect to database
\dt             -- List tables
\d tablename    -- Describe table
\q              -- Quit
```

### Queries
```sql
SELECT * FROM users;
SELECT * FROM users WHERE age > 18;
SELECT * FROM users ORDER BY name;
SELECT * FROM users LIMIT 10;

INSERT INTO users (name, age) VALUES ('John', 25);
UPDATE users SET age = 26 WHERE name = 'John';
DELETE FROM users WHERE name = 'John';
```

---

## Redis Cheat Sheet

### Strings
```bash
SET key "value"
GET key
DEL key
EXISTS key
EXPIRE key 60  # 60 seconds
TTL key
```

### Hashes
```bash
HSET user:1 name "John"
HGET user:1 name
HGETALL user:1
HDEL user:1 name
```

### Lists
```bash
LPUSH list "item"
RPUSH list "item"
LPOP list
RPOP list
LRANGE list 0 -1
```

### Sets
```bash
SADD set "member"
SMEMBERS set
SREM set "member"
```

---

## Pytest Cheat Sheet

### Basic Test
```python
def test_addition():
    assert 1 + 1 == 2
```

### Fixtures
```python
import pytest

@pytest.fixture
def sample_data():
    return {"key": "value"}

def test_with_fixture(sample_data):
    assert sample_data["key"] == "value"
```

### Async Tests
```python
import pytest

@pytest.mark.asyncio
async def test_async_function():
    result = await async_function()
    assert result == expected
```

### Run Tests
```bash
pytest                  # Run all tests
pytest test_file.py     # Run specific file
pytest -v               # Verbose
pytest -k "test_name"   # Run matching tests
pytest --cov            # With coverage
```

---

**End of Cheat Sheets**
