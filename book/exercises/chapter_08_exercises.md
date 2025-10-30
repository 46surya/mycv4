# Chapter 8 Exercises: FastAPI Framework

Practice problems with solutions for Chapter 8.

---

## Exercise 1: Basic Endpoint (Easy)

**Task:** Create a GET endpoint that returns the current server time.

**Requirements:**
- Endpoint: `GET /time`
- Return current UTC time in ISO format
- Include timezone information

<details>
<summary>Solution</summary>

```python
from fastapi import FastAPI
from datetime import datetime

app = FastAPI()

@app.get("/time")
async def get_server_time():
    return {
        "current_time": datetime.utcnow().isoformat(),
        "timezone": "UTC"
    }
```
</details>

---

## Exercise 2: Path Parameters (Easy)

**Task:** Create an endpoint that greets a user by name.

**Requirements:**
- Endpoint: `GET /greet/{name}`
- Return personalized greeting
- Convert name to title case

<details>
<summary>Solution</summary>

```python
@app.get("/greet/{name}")
async def greet_user(name: str):
    return {
        "message": f"Hello, {name.title()}!",
        "timestamp": datetime.utcnow().isoformat()
    }
```
</details>

---

## Exercise 3: Query Parameters (Medium)

**Task:** Create a calculator endpoint.

**Requirements:**
- Endpoint: `GET /calculate`
- Query parameters: `a`, `b`, `operation`
- Support: add, subtract, multiply, divide
- Handle division by zero

<details>
<summary>Solution</summary>

```python
from fastapi import HTTPException

@app.get("/calculate")
async def calculate(a: float, b: float, operation: str):
    operations = {
        "add": a + b,
        "subtract": a - b,
        "multiply": a * b,
    }
    
    if operation == "divide":
        if b == 0:
            raise HTTPException(status_code=400, detail="Division by zero")
        return {"result": a / b}
    
    if operation not in operations:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid operation. Use: {', '.join(operations.keys())}, divide"
        )
    
    return {"result": operations[operation]}
```
</details>

---

## Exercise 4: Pydantic Models (Medium)

**Task:** Create a book management endpoint.

**Requirements:**
- POST endpoint to create books
- Fields: title, author, year, isbn
- Validate year (1000-2100)
- ISBN format: XXX-X-XX-XXXXXX-X

<details>
<summary>Solution</summary>

```python
from pydantic import BaseModel, Field, validator
import re

class Book(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(..., min_length=1, max_length=100)
    year: int = Field(..., ge=1000, le=2100)
    isbn: str
    
    @validator('isbn')
    def validate_isbn(cls, v):
        pattern = r'^\d{3}-\d-\d{2}-\d{6}-\d$'
        if not re.match(pattern, v):
            raise ValueError('Invalid ISBN format')
        return v

books = []

@app.post("/books", status_code=201)
async def create_book(book: Book):
    books.append(book)
    return book

@app.get("/books")
async def list_books():
    return books
```
</details>

---

## Exercise 5: Dependency Injection (Medium)

**Task:** Create a pagination dependency.

**Requirements:**
- Dependency function `get_pagination`
- Parameters: page (default 1), size (default 10)
- Max size: 100
- Return skip and limit values

<details>
<summary>Solution</summary>

```python
from fastapi import Depends, HTTPException

def get_pagination(page: int = 1, size: int = 10):
    if page < 1:
        raise HTTPException(status_code=400, detail="Page must be >= 1")
    
    if size < 1 or size > 100:
        raise HTTPException(status_code=400, detail="Size must be 1-100")
    
    skip = (page - 1) * size
    return {"skip": skip, "limit": size, "page": page}

@app.get("/items")
async def list_items(pagination: dict = Depends(get_pagination)):
    # Simulate database query
    all_items = [f"Item {i}" for i in range(1, 101)]
    
    items = all_items[pagination["skip"]:pagination["skip"] + pagination["limit"]]
    
    return {
        "items": items,
        "page": pagination["page"],
        "size": len(items),
        "total": len(all_items)
    }
```
</details>

---

## Exercise 6: Error Handling (Hard)

**Task:** Create a user management system with proper error handling.

**Requirements:**
- POST /users - Create user
- GET /users/{user_id} - Get user
- Handle duplicate emails (409)
- Handle not found (404)
- Validate email format

<details>
<summary>Solution</summary>

```python
from pydantic import BaseModel, EmailStr
import uuid

class UserCreate(BaseModel):
    name: str
    email: EmailStr

class User(BaseModel):
    id: str
    name: str
    email: str

users = {}
emails = set()

@app.post("/users", response_model=User, status_code=201)
async def create_user(user_data: UserCreate):
    # Check duplicate email
    if user_data.email in emails:
        raise HTTPException(
            status_code=409,
            detail=f"Email {user_data.email} already registered"
        )
    
    # Create user
    user_id = str(uuid.uuid4())
    user = User(
        id=user_id,
        name=user_data.name,
        email=user_data.email
    )
    
    users[user_id] = user
    emails.add(user_data.email)
    
    return user

@app.get("/users/{user_id}", response_model=User)
async def get_user(user_id: str):
    if user_id not in users:
        raise HTTPException(
            status_code=404,
            detail=f"User {user_id} not found"
        )
    
    return users[user_id]
```
</details>

---

## Exercise 7: Background Tasks (Hard)

**Task:** Create an email simulation endpoint with background task.

**Requirements:**
- POST /send-email
- Accept: to, subject, body
- Simulate 3-second email sending
- Return immediately
- Log when email is "sent"

<details>
<summary>Solution</summary>

```python
from fastapi import BackgroundTasks
import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailRequest(BaseModel):
    to: EmailStr
    subject: str
    body: str

async def send_email_background(email: EmailRequest):
    """Simulate sending email"""
    logger.info(f"Starting to send email to {email.to}")
    await asyncio.sleep(3)  # Simulate delay
    logger.info(f"Email sent to {email.to} - Subject: {email.subject}")

@app.post("/send-email")
async def send_email(
    email: EmailRequest,
    background_tasks: BackgroundTasks
):
    background_tasks.add_task(send_email_background, email)
    
    return {
        "message": "Email queued for sending",
        "to": email.to
    }
```
</details>

---

## Challenge Exercise: Complete CRUD API (Expert)

**Task:** Build a complete blog post API.

**Requirements:**
- CRUD operations for posts
- Posts have: title, content, author, created_at, updated_at
- List with pagination
- Filter by author
- Search by title/content
- Proper validation
- Error handling

<details>
<summary>Solution</summary>

```python
from typing import List, Optional
from datetime import datetime

class PostCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    author: str = Field(..., min_length=1, max_length=100)

class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)

class Post(BaseModel):
    id: str
    title: str
    content: str
    author: str
    created_at: datetime
    updated_at: datetime

posts = {}

@app.post("/posts", response_model=Post, status_code=201)
async def create_post(post_data: PostCreate):
    post_id = str(uuid.uuid4())
    now = datetime.utcnow()
    
    post = Post(
        id=post_id,
        title=post_data.title,
        content=post_data.content,
        author=post_data.author,
        created_at=now,
        updated_at=now
    )
    
    posts[post_id] = post
    return post

@app.get("/posts", response_model=List[Post])
async def list_posts(
    author: Optional[str] = None,
    search: Optional[str] = None,
    pagination: dict = Depends(get_pagination)
):
    result = list(posts.values())
    
    # Filter by author
    if author:
        result = [p for p in result if p.author.lower() == author.lower()]
    
    # Search in title/content
    if search:
        search_lower = search.lower()
        result = [
            p for p in result
            if search_lower in p.title.lower() or search_lower in p.content.lower()
        ]
    
    # Paginate
    total = len(result)
    result = result[pagination["skip"]:pagination["skip"] + pagination["limit"]]
    
    return result

@app.get("/posts/{post_id}", response_model=Post)
async def get_post(post_id: str):
    if post_id not in posts:
        raise HTTPException(status_code=404, detail="Post not found")
    return posts[post_id]

@app.put("/posts/{post_id}", response_model=Post)
async def update_post(post_id: str, post_update: PostUpdate):
    if post_id not in posts:
        raise HTTPException(status_code=404, detail="Post not found")
    
    post = posts[post_id]
    
    if post_update.title:
        post.title = post_update.title
    if post_update.content:
        post.content = post_update.content
    
    post.updated_at = datetime.utcnow()
    posts[post_id] = post
    
    return post

@app.delete("/posts/{post_id}", status_code=204)
async def delete_post(post_id: str):
    if post_id not in posts:
        raise HTTPException(status_code=404, detail="Post not found")
    
    del posts[post_id]
```
</details>

---

**Total Exercises: 8 (3 Easy, 3 Medium, 2 Hard)**

Practice these exercises to master FastAPI fundamentals!
