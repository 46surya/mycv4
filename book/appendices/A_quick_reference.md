# Appendix A: Quick Reference Guide

Essential commands, patterns, and snippets for fast lookup.

---

## FastAPI Quick Reference

### Basic Application
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

# Run: uvicorn main:app --reload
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

### Request Body (Pydantic)
```python
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    price: float

@app.post("/items")
async def create_item(item: Item):
    return item
```

### Dependency Injection
```python
from fastapi import Depends

async def get_db():
    db = Database()
    try:
        yield db
    finally:
        db.close()

@app.get("/users")
async def list_users(db = Depends(get_db)):
    return db.query(User).all()
```

---

## SQLAlchemy Async Quick Reference

### Engine & Session
```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

engine = create_async_engine("postgresql+asyncpg://...")
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
```

### Models
```python
from sqlalchemy import Column, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    user_id = Column(String, primary_key=True)
    email = Column(String, unique=True)
```

### Queries
```python
from sqlalchemy import select

# Select all
result = await db.execute(select(User))
users = result.scalars().all()

# Select with filter
result = await db.execute(
    select(User).where(User.email == "test@example.com")
)
user = result.scalar_one_or_none()

# Insert
user = User(user_id="123", email="test@example.com")
db.add(user)
await db.commit()
await db.refresh(user)

# Update
user.email = "new@example.com"
await db.commit()

# Delete
await db.delete(user)
await db.commit()
```

---

## JWT Authentication Quick Reference

### Create Token
```python
import jwt
from datetime import datetime, timedelta

def create_token(user_id: str, secret: str) -> str:
    payload = {
        "sub": user_id,
        "exp": datetime.utcnow() + timedelta(minutes=15)
    }
    return jwt.encode(payload, secret, algorithm="HS256")
```

### Verify Token
```python
def verify_token(token: str, secret: str) -> dict:
    try:
        payload = jwt.decode(token, secret, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise ValueError("Token expired")
    except jwt.InvalidTokenError:
        raise ValueError("Invalid token")
```

### Protected Endpoint
```python
from fastapi import Header, HTTPException

async def get_current_user(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401)
    
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token, SECRET_KEY)
    return payload["sub"]

@app.get("/profile")
async def get_profile(user_id: str = Depends(get_current_user)):
    return {"user_id": user_id}
```

---

## Password Hashing Quick Reference

### Hash Password
```python
import bcrypt

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode(), salt)
    return hashed.decode()
```

### Verify Password
```python
def verify_password(password: str, hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), hash.encode())
```

---

## Async Python Quick Reference

### Basic Async Function
```python
import asyncio

async def fetch_data():
    await asyncio.sleep(1)
    return "data"

# Run
result = asyncio.run(fetch_data())
```

### Concurrent Execution
```python
async def main():
    results = await asyncio.gather(
        fetch_user(),
        fetch_posts(),
        fetch_comments()
    )
    return results
```

### Async Context Manager
```python
class AsyncResource:
    async def __aenter__(self):
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.disconnect()

async with AsyncResource() as resource:
    await resource.do_something()
```

---

## Database Migration Quick Reference

### Alembic Setup
```bash
pip install alembic
alembic init migrations
```

### Create Migration
```bash
alembic revision --autogenerate -m "Add users table"
```

### Apply Migration
```bash
alembic upgrade head
```

### Rollback Migration
```bash
alembic downgrade -1
```

---

## Docker Quick Reference

### Dockerfile
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0"]
```

### Build & Run
```bash
docker build -t myapp .
docker run -p 5000:5000 myapp
```

### Docker Compose
```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "5000:5000"
  db:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: password
```

```bash
docker-compose up -d
```

---

## Redis Quick Reference

### Connect
```python
import redis

r = redis.Redis(host='localhost', port=6379)
```

### Basic Operations
```python
# Set
r.set('key', 'value')
r.setex('key', 60, 'value')  # With expiration

# Get
value = r.get('key')

# Delete
r.delete('key')

# Increment
r.incr('counter')

# Hash
r.hset('user:1', 'name', 'John')
r.hget('user:1', 'name')
```

---

## Common HTTP Status Codes

| Code | Meaning | Usage |
|------|---------|-------|
| 200 | OK | Successful GET/PUT/PATCH |
| 201 | Created | Successful POST |
| 204 | No Content | Successful DELETE |
| 400 | Bad Request | Invalid input |
| 401 | Unauthorized | Missing/invalid auth |
| 403 | Forbidden | No permission |
| 404 | Not Found | Resource doesn't exist |
| 409 | Conflict | Duplicate resource |
| 422 | Unprocessable | Validation error |
| 500 | Server Error | Internal error |

---

## Environment Variables

### .env File
```bash
DATABASE_URL=postgresql://...
SECRET_KEY=your-secret-key
REDIS_URL=redis://localhost:6379
DEBUG=false
```

### Load with Pydantic
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    
    class Config:
        env_file = ".env"

settings = Settings()
```

---

## Useful Commands

### Python
```bash
# Virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install packages
pip install -r requirements.txt
pip freeze > requirements.txt

# Run
python main.py
uvicorn main:app --reload
```

### Database
```bash
# PostgreSQL
psql -U username -d database

# Common queries
\dt          # List tables
\d tablename # Describe table
\q           # Quit
```

### Git
```bash
git init
git add .
git commit -m "message"
git push origin main
```

---

**End of Quick Reference**
