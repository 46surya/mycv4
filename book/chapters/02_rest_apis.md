# Chapter 2: REST APIs - Building Communication Contracts

**Chapter Goal:** Master RESTful API design principles and build production-quality APIs with FastAPI.

**Time to Complete:** 1-2 weeks  
**Hands-On Projects:** 8  
**Exercises:** 20  

---

## Table of Contents
2.1 What is REST?  
2.2 The Six Constraints of REST  
2.3 Resources and URIs  
2.4 HTTP Methods and CRUD  
2.5 Idempotency and Safety  
2.6 REST API Design Patterns  
2.7 API Versioning Strategies  
2.8 Pagination, Filtering, and Sorting  
2.9 Error Handling in REST APIs  
2.10 Building REST APIs with FastAPI  
2.11 Hands-On Projects  
2.12 Best Practices  
2.13 Common Mistakes  
2.14 Key Takeaways  

---

## 2.1 What is REST?

**REST** (REpresentational State Transfer) is an **architectural style** for designing networked applications. It's NOT a protocol or standard—it's a set of design principles.

Think of it like architectural styles for buildings:
- **Gothic architecture** has pointed arches and flying buttresses
- **Modern architecture** has clean lines and minimal ornamentation  
- **REST architecture** has resources, uniform interfaces, and stateless communication

REST was defined by Roy Fielding in his 2000 PhD dissertation.

### The Restaurant Analogy (Extended)

Imagine a restaurant where:

**Resources** = Items on the menu
- `/pizzas` = All pizzas
- `/pizzas/margherita` = Margherita pizza
- `/pizzas/margherita/reviews` = Reviews for margherita pizza

**HTTP Methods** = What you do
- `GET /pizzas` = "Show me all pizzas"
- `POST /pizzas` = "Create a new pizza"
- `PUT /pizzas/margherita` = "Replace the margherita recipe completely"
- `PATCH /pizzas/margherita` = "Just change the price"
- `DELETE /pizzas/margherita` = "Remove margherita from menu"

**Representations** = Different formats
- JSON = Structured data for apps
- HTML = Webpage for humans
- XML = Old-school data format

**Stateless** = Each order is independent
- You don't say "I want that" (referring to previous conversation)
- You say "I want pizza #5" (complete information)

---

## 2.2 The Six Constraints of REST

For an API to be truly RESTful, it must follow these six constraints:

### Constraint 1: Client-Server Architecture

**Separation of concerns** - Client and server are independent.

```
Client (React App)              Server (FastAPI Backend)
    ↓                                    ↓
User Interface                  Data + Business Logic  
Presentation Logic              Database Operations
User Interactions               Authentication
                                Authorization
```

**Benefits:**
- ✅ Independent evolution (change UI without changing backend)
- ✅ Different clients can use same server (web, mobile, desktop)
- ✅ Team specialization (frontend team, backend team)

**Example:**
```
Same API serves:
- React web app (browser)
- React Native mobile app (iOS/Android)
- Python CLI tool
- Third-party integrations
```

### Constraint 2: Stateless

**Each request contains ALL information needed** - Server doesn't remember previous requests.

❌ **Stateful (Bad - Violates REST):**
```
Request 1: POST /login
   Body: {"email": "john@example.com", "password": "secret"}
   Server stores: "Session 123 is John"

Request 2: GET /profile
   Server thinks: "You're session 123, so you're John, here's your profile"
```

Problem: Server must store session state. Doesn't scale well!

✅ **Stateless (Good - RESTful):**
```
Request 1: POST /login
   Body: {"email": "john@example.com", "password": "secret"}
   Response: {"token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."}

Request 2: GET /profile
   Headers: Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
   Server thinks: "This token says you're John, here's your profile"
```

**Benefits:**
- ✅ Scalability (add servers without session sharing)
- ✅ Reliability (server crash doesn't lose sessions)
- ✅ Simplicity (no session management)

### Constraint 3: Cacheable

**Responses must say if they can be cached.**

```http
HTTP/1.1 200 OK
Cache-Control: public, max-age=3600
ETag: "v1.23"

{"user_id": "123", "name": "John Doe"}
```

This says: "You can cache this for 1 hour (3600 seconds)"

**Benefits:**
- ✅ Reduced server load
- ✅ Faster client responses
- ✅ Better scalability

### Constraint 4: Uniform Interface

**All resources follow the same patterns.**

Same URL structure, same methods, same response formats.

**Example - Consistent patterns:**
```
GET    /users          →  List all users
GET    /users/123      →  Get user 123
POST   /users          →  Create user
PUT    /users/123      →  Update user 123
DELETE /users/123      →  Delete user 123

GET    /posts          →  List all posts
GET    /posts/456      →  Get post 456
POST   /posts          →  Create post
PUT    /posts/456      →  Update post 456
DELETE /posts/456      →  Delete post 456
```

Notice the pattern? Same structure for all resources!

**Benefits:**
- ✅ Predictable (easy to guess endpoints)
- ✅ Learnable (learn once, apply everywhere)
- ✅ Toolable (automated tools can work with it)

### Constraint 5: Layered System

**Client doesn't know what's behind the API.**

```
Client
   ↓
Load Balancer
   ↓
API Gateway (rate limiting, auth)
   ↓
Application Server
   ↓
Database
```

Client just calls `https://api.example.com` and doesn't know about all these layers!

**Benefits:**
- ✅ Can add caching layer transparently
- ✅ Can add security layer
- ✅ Can change backend without affecting client

### Constraint 6: Code on Demand (Optional)

**Server can send executable code to client.**

Example: Server sends JavaScript that client executes.

This is optional and rarely used in modern REST APIs.

---

## 2.3 Resources and URIs

In REST, **everything is a resource**. A resource is any information that can be named.

### What Can Be a Resource?

✅ **Physical objects:**
- A specific user: `/users/123`
- A specific product: `/products/ABC`

✅ **Collections:**
- All users: `/users`
- All products: `/products`

✅ **Conceptual:**
- User's shopping cart: `/users/123/cart`
- Today's weather: `/weather/today`

✅ **Relationships:**
- User's projects: `/users/123/projects`
- Project's team members: `/projects/456/members`

✅ **Operations/Processes:**
- Search results: `/search?q=python`
- Export operation: `/reports/sales/export`

### URI Design Principles

**1. Use Nouns, Not Verbs**

❌ **Bad (verbs in URL):**
```
POST /createUser
GET /getUser/123
DELETE /deleteUser/123
POST /updateUser/123
```

✅ **Good (nouns + HTTP methods):**
```
POST   /users       # HTTP method is the verb
GET    /users/123
DELETE /users/123
PUT    /users/123
```

**2. Use Plural Nouns for Collections**

❌ **Bad (inconsistent):**
```
GET /user
GET /user/123
POST /user
```

✅ **Good (always plural):**
```
GET /users
GET /users/123
POST /users
```

**3. Use Hierarchy to Show Relationships**

❌ **Bad (flat structure):**
```
GET /user-projects?user_id=123
GET /project-members?project_id=456
```

✅ **Good (hierarchical):**
```
GET /users/123/projects
GET /projects/456/members
```

**4. Use Kebab-Case or Snake_Case (Be Consistent)**

✅ **Kebab-case (recommended):**
```
GET /api/v1/user-profiles
GET /api/v1/blog-posts
```

✅ **Snake_case (also fine):**
```
GET /api/v1/user_profiles
GET /api/v1/blog_posts
```

❌ **CamelCase (not recommended in URLs):**
```
GET /api/v1/userProfiles
```

**5. Keep URLs Readable and Meaningful**

❌ **Bad (cryptic):**
```
GET /u/123/p
GET /data?t=1&id=x
```

✅ **Good (clear):**
```
GET /users/123/projects
GET /search?type=products&query=laptop
```

### URI Structure Patterns

**Pattern 1: Collection → Resource**
```
/collection              # List of resources
/collection/{id}         # Specific resource
```

**Example:**
```
GET /users               # All users
GET /users/123           # User 123
```

**Pattern 2: Resource → Sub-collection**
```
/collection/{id}/subcollection              # Related resources
/collection/{id}/subcollection/{subid}      # Specific related resource
```

**Example:**
```
GET /users/123/projects          # User 123's projects
GET /users/123/projects/456      # User 123's project 456
```

**Pattern 3: Complex Hierarchies**
```
/tenants/acme/teams/engineering/users/john/projects
```

But don't go too deep! This is getting complex.

**Better:**
```
/users/john/projects
/teams/engineering/members
```

---

## 2.4 HTTP Methods and CRUD

REST maps HTTP methods to CRUD operations:

| CRUD Operation | HTTP Method | Example | Response |
|----------------|-------------|---------|----------|
| **Create** | POST | `POST /users` | 201 Created |
| **Read (list)** | GET | `GET /users` | 200 OK |
| **Read (one)** | GET | `GET /users/123` | 200 OK |
| **Update (full)** | PUT | `PUT /users/123` | 200 OK |
| **Update (partial)** | PATCH | `PATCH /users/123` | 200 OK |
| **Delete** | DELETE | `DELETE /users/123` | 204 No Content |

### POST - Create New Resource

**Request:**
```http
POST /api/users HTTP/1.1
Host: api.example.com
Content-Type: application/json

{
  "email": "jane@example.com",
  "name": "Jane Doe",
  "role": "user"
}
```

**Response:**
```http
HTTP/1.1 201 Created
Location: /api/users/456
Content-Type: application/json

{
  "user_id": "456",
  "email": "jane@example.com",
  "name": "Jane Doe",
  "role": "user",
  "created_at": "2025-10-29T12:00:00Z"
}
```

**Key points:**
- Returns `201 Created` (not 200)
- Includes `Location` header with new resource URL
- Returns the created resource in body

### GET - Read Resources

**List all:**
```http
GET /api/users HTTP/1.1

Response: 200 OK
[
  {"user_id": "123", "name": "John"},
  {"user_id": "456", "name": "Jane"}
]
```

**Get specific:**
```http
GET /api/users/123 HTTP/1.1

Response: 200 OK
{
  "user_id": "123",
  "name": "John Doe",
  "email": "john@example.com"
}
```

**Get related resources:**
```http
GET /api/users/123/projects HTTP/1.1

Response: 200 OK
[
  {"project_id": "789", "name": "Website Redesign"},
  {"project_id": "101", "name": "Mobile App"}
]
```

### PUT - Replace Entire Resource

**Request (must include ALL fields):**
```http
PUT /api/users/123 HTTP/1.1
Content-Type: application/json

{
  "email": "john.doe@example.com",
  "name": "John Smith",
  "role": "admin"
}
```

**Response:**
```http
HTTP/1.1 200 OK

{
  "user_id": "123",
  "email": "john.doe@example.com",
  "name": "John Smith",
  "role": "admin",
  "updated_at": "2025-10-29T13:00:00Z"
}
```

⚠️ **Important:** PUT replaces the ENTIRE resource. If you don't include a field, it might be deleted!

### PATCH - Update Partial Resource

**Request (only changed fields):**
```http
PATCH /api/users/123 HTTP/1.1
Content-Type: application/json

{
  "role": "admin"
}
```

**Response:**
```http
HTTP/1.1 200 OK

{
  "user_id": "123",
  "email": "john@example.com",
  "name": "John Doe",
  "role": "admin",              # ← Changed
  "updated_at": "2025-10-29T13:00:00Z"
}
```

✅ Only `role` changed, other fields stay the same!

### DELETE - Remove Resource

**Request:**
```http
DELETE /api/users/123 HTTP/1.1
```

**Response:**
```http
HTTP/1.1 204 No Content
```

**Key points:**
- Returns `204 No Content` (not 200)
- No body in response
- Subsequent GET to `/users/123` should return 404

---

## 2.5 Idempotency and Safety

Two critical properties of HTTP methods:

### Safe Methods

**Definition:** Doesn't modify server state (read-only)

✅ **Safe methods:**
- GET
- HEAD
- OPTIONS

❌ **Not safe:**
- POST (creates)
- PUT (updates)
- PATCH (updates)
- DELETE (removes)

**Why it matters:**
```python
# Safe - can call 1000 times, same result
for i in range(1000):
    response = requests.get('/users/123')
# User data unchanged!

# Not safe - creates 1000 users!
for i in range(1000):
    response = requests.post('/users', json={'name': 'John'})
# Oops! 1000 duplicate users
```

### Idempotent Methods

**Definition:** Calling once or multiple times has the same effect

✅ **Idempotent methods:**
- GET (always returns same data)
- PUT (setting same value multiple times)
- DELETE (deleting already-deleted resource)
- HEAD
- OPTIONS

❌ **Not idempotent:**
- POST (creates new resource each time)

**Examples:**

**DELETE is idempotent:**
```python
# First delete
requests.delete('/users/123')  # 204 No Content - User deleted

# Second delete (user already gone)
requests.delete('/users/123')  # 404 Not Found - But same end state!

# Third delete
requests.delete('/users/123')  # 404 Not Found - Still same state

# End result: User 123 doesn't exist
```

**PUT is idempotent:**
```python
user_data = {'name': 'John', 'email': 'john@example.com'}

# Call PUT 5 times
requests.put('/users/123', json=user_data)  # Updates user
requests.put('/users/123', json=user_data)  # Same update
requests.put('/users/123', json=user_data)  # Same update
requests.put('/users/123', json=user_data)  # Same update
requests.put('/users/123', json=user_data)  # Same update

# End result: User 123 has name='John', email='john@example.com'
# Same as calling it once!
```

**POST is NOT idempotent:**
```python
new_user = {'name': 'Jane', 'email': 'jane@example.com'}

# Call POST 3 times
requests.post('/users', json=new_user)  # Creates user 1
requests.post('/users', json=new_user)  # Creates user 2 (duplicate!)
requests.post('/users', json=new_user)  # Creates user 3 (duplicate!)

# End result: 3 different users with same data - NOT idempotent!
```

### Idempotency Table

| Method | Safe | Idempotent | Why |
|--------|------|------------|-----|
| GET | ✅ Yes | ✅ Yes | Read-only, always same result |
| POST | ❌ No | ❌ No | Creates new resource each call |
| PUT | ❌ No | ✅ Yes | Sets same state each call |
| PATCH | ❌ No | ⚠️ Depends | Implementation-specific |
| DELETE | ❌ No | ✅ Yes | Same end state (deleted) |
| HEAD | ✅ Yes | ✅ Yes | Like GET, read-only |
| OPTIONS | ✅ Yes | ✅ Yes | Read-only, metadata |

---

## 2.6 REST API Design Patterns

### Pattern 1: Collection + Resource

**Standard CRUD:**
```
GET    /users          # List collection
POST   /users          # Create in collection
GET    /users/{id}     # Get from collection
PUT    /users/{id}     # Replace in collection
PATCH  /users/{id}     # Update in collection
DELETE /users/{id}     # Remove from collection
```

### Pattern 2: Nested Resources

**Related resources:**
```
GET /users/{userId}/projects                    # User's projects
GET /users/{userId}/projects/{projectId}        # Specific project
POST /users/{userId}/projects                   # Create project for user
```

**Don't nest too deep!**

❌ **Too deep:**
```
GET /organizations/{orgId}/departments/{deptId}/teams/{teamId}/users/{userId}/projects/{projectId}
```

✅ **Better:**
```
GET /projects/{projectId}
GET /teams/{teamId}/members
GET /organizations/{orgId}/users
```

### Pattern 3: Filtering

**Use query parameters:**
```
GET /users?role=admin
GET /users?role=admin&status=active
GET /users?created_after=2025-01-01
GET /products?category=electronics&price_max=1000
```

**Don't create separate endpoints:**
❌ **Bad:**
```
GET /admin-users
GET /active-users
GET /admin-active-users
```

### Pattern 4: Sorting

```
GET /users?sort=created_at          # Ascending
GET /users?sort=-created_at         # Descending (note the -)
GET /users?sort=last_name,first_name  # Multiple fields
```

### Pattern 5: Pagination

**Offset-based:**
```
GET /users?offset=0&limit=20        # First page
GET /users?offset=20&limit=20       # Second page
```

**Page-based:**
```
GET /users?page=1&per_page=20       # First page
GET /users?page=2&per_page=20       # Second page
```

**Response includes metadata:**
```json
{
  "data": [
    {"user_id": "1", "name": "John"},
    {"user_id": "2", "name": "Jane"}
  ],
  "pagination": {
    "total": 100,
    "page": 1,
    "per_page": 20,
    "pages": 5,
    "has_next": true,
    "has_prev": false
  }
}
```

### Pattern 6: Search

```
GET /search?q=python&type=users
GET /users/search?q=john
```

### Pattern 7: Actions (Non-CRUD Operations)

Sometimes you need operations that don't fit CRUD:

**Option 1: Use POST to a sub-resource**
```
POST /users/123/activate
POST /orders/456/cancel
POST /invoices/789/send
```

**Option 2: Use PATCH with status field**
```
PATCH /users/123
{"status": "active"}

PATCH /orders/456
{"status": "cancelled"}
```

**Option 3: Treat action as a resource**
```
POST /activations
{"user_id": "123"}

POST /cancellations
{"order_id": "456"}
```

---

## 2.7 API Versioning Strategies

APIs evolve. You need versioning to avoid breaking existing clients.

### Strategy 1: URI Versioning (Most Common)

```
https://api.example.com/v1/users
https://api.example.com/v2/users
```

**Pros:**
- ✅ Very clear
- ✅ Easy to test (just change URL)
- ✅ Easy to route
- ✅ Cache-friendly

**Cons:**
- ❌ Duplicates URL structure
- ❌ Not "pure" REST

**Example in FastAPI:**
```python
from fastapi import FastAPI

app = FastAPI()

# Version 1
@app.get("/api/v1/users")
def get_users_v1():
    return {"version": "v1", "users": [...]}

# Version 2 (new format)
@app.get("/api/v2/users")
def get_users_v2():
    return {
        "meta": {"version": "v2"},
        "data": {"users": [...]}
    }
```

### Strategy 2: Header Versioning

```http
GET /api/users HTTP/1.1
Accept: application/vnd.myapi.v1+json
```

or

```http
GET /api/users HTTP/1.1
API-Version: 1
```

**Pros:**
- ✅ Clean URLs
- ✅ "Pure" REST

**Cons:**
- ❌ Less visible
- ❌ Harder to test in browser
- ❌ More complex routing

### Strategy 3: Query Parameter

```
GET /api/users?version=1
GET /api/users?v=2
```

**Pros:**
- ✅ Simple
- ✅ Easy to test

**Cons:**
- ❌ Pollutes query parameters
- ❌ Not recommended

### Which to Choose?

**For PHTN Middleware (and most APIs):**
→ Use **URI Versioning** (`/api/v1/...`)

It's the most practical and widely adopted.

---

## 2.8 Pagination, Filtering, and Sorting

### Pagination Strategies

#### Offset-Based Pagination

**Client request:**
```
GET /users?offset=20&limit=10
```

**Server logic:**
```python
@app.get("/users")
def get_users(offset: int = 0, limit: int = 10):
    users = db.query(User).offset(offset).limit(limit).all()
    total = db.query(User).count()
    
    return {
        "data": users,
        "pagination": {
            "offset": offset,
            "limit": limit,
            "total": total
        }
    }
```

**Pros:**
- ✅ Simple to implement
- ✅ Can jump to any page

**Cons:**
- ❌ Performance degrades with high offsets
- ❌ Inconsistent results if data changes

#### Page-Based Pagination

**Client request:**
```
GET /users?page=2&per_page=20
```

**Server logic:**
```python
@app.get("/users")
def get_users(page: int = 1, per_page: int = 20):
    offset = (page - 1) * per_page
    users = db.query(User).offset(offset).limit(per_page).all()
    total = db.query(User).count()
    total_pages = (total + per_page - 1) // per_page
    
    return {
        "data": users,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1
        }
    }
```

#### Cursor-Based Pagination (Best for Large Datasets)

**Client request:**
```
GET /users?cursor=eyJpZCI6MTIzfQ==&limit=20
```

**Server logic:**
```python
import base64
import json

@app.get("/users")
def get_users(cursor: str = None, limit: int = 20):
    query = db.query(User).order_by(User.id)
    
    if cursor:
        # Decode cursor
        cursor_data = json.loads(base64.b64decode(cursor))
        last_id = cursor_data['id']
        query = query.filter(User.id > last_id)
    
    users = query.limit(limit + 1).all()
    
    # Check if there's a next page
    has_next = len(users) > limit
    if has_next:
        users = users[:limit]
    
    # Generate next cursor
    next_cursor = None
    if has_next:
        last_user = users[-1]
        next_cursor = base64.b64encode(
            json.dumps({'id': last_user.id}).encode()
        ).decode()
    
    return {
        "data": users,
        "pagination": {
            "next_cursor": next_cursor,
            "has_next": has_next
        }
    }
```

**Pros:**
- ✅ Consistent results even if data changes
- ✅ Great performance at any position
- ✅ Used by Facebook, Twitter

**Cons:**
- ❌ Can't jump to arbitrary page
- ❌ More complex implementation

### Filtering

**Multiple filters:**
```python
@app.get("/users")
def get_users(
    role: Optional[str] = None,
    status: Optional[str] = None,
    created_after: Optional[datetime] = None,
    search: Optional[str] = None
):
    query = db.query(User)
    
    if role:
        query = query.filter(User.role == role)
    
    if status:
        query = query.filter(User.status == status)
    
    if created_after:
        query = query.filter(User.created_at >= created_after)
    
    if search:
        query = query.filter(User.name.contains(search))
    
    return query.all()
```

**Request:**
```
GET /users?role=admin&status=active&created_after=2025-01-01
```

### Sorting

```python
@app.get("/users")
def get_users(sort: str = "created_at"):
    # Handle descending (- prefix)
    if sort.startswith("-"):
        field = sort[1:]
        query = db.query(User).order_by(getattr(User, field).desc())
    else:
        query = db.query(User).order_by(getattr(User, sort))
    
    return query.all()
```

**Requests:**
```
GET /users?sort=name              # Ascending
GET /users?sort=-created_at       # Descending
```

---

## 2.9 Error Handling in REST APIs

### Consistent Error Format

**Always return a consistent error structure:**

```json
{
  "error": {
    "code": "USER_NOT_FOUND",
    "message": "User with ID 123 was not found",
    "details": {
      "user_id": "123"
    },
    "timestamp": "2025-10-29T12:00:00Z",
    "request_id": "abc-123-def",
    "path": "/api/v1/users/123"
  }
}
```

### Error Response Examples

**404 Not Found:**
```json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "The requested resource was not found",
    "path": "/api/v1/users/999"
  }
}
```

**400 Bad Request:**
```json
{
  "error": {
    "code": "INVALID_REQUEST",
    "message": "Invalid JSON in request body",
    "details": {
      "line": 3,
      "column": 12,
      "error": "Unexpected token }"
    }
  }
}
```

**422 Validation Error:**
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": {
      "email": ["Invalid email format"],
      "age": ["Must be at least 18"],
      "password": ["Must be at least 8 characters"]
    }
  }
}
```

**500 Internal Server Error:**
```json
{
  "error": {
    "code": "INTERNAL_ERROR",
    "message": "An unexpected error occurred",
    "request_id": "abc-123",
    "support_message": "Please contact support with this request ID"
  }
}
```

**Don't leak sensitive information in errors!**

❌ **Bad:**
```json
{
  "error": "Database connection failed: host=10.0.0.5, user=admin, password=secret123"
}
```

✅ **Good:**
```json
{
  "error": {
    "code": "SERVICE_UNAVAILABLE",
    "message": "Database temporarily unavailable",
    "request_id": "abc-123"
  }
}
```

---

## 2.10 Building REST APIs with FastAPI

Now let's build a complete RESTful API!

### Project: Blog API

**Resources:**
- Posts
- Comments
- Authors

**Features:**
- CRUD for posts
- Nested comments
- Filtering and pagination
- Validation
- Error handling

### Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install fastapi uvicorn pydantic sqlalchemy
```

### Code Implementation

```python
# File: main.py
from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from datetime import datetime
from uuid import uuid4, UUID

app = FastAPI(
    title="Blog API",
    description="A RESTful blog API",
    version="1.0.0"
)

# ========== MODELS (Pydantic Schemas) ==========

class AuthorCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    bio: Optional[str] = Field(None, max_length=500)

class Author(BaseModel):
    author_id: UUID
    name: str
    email: str
    bio: Optional[str]
    created_at: datetime

class PostCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    author_id: UUID
    published: bool = False
    tags: List[str] = []

class PostUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    published: Optional[bool] = None
    tags: Optional[List[str]] = None

class Post(BaseModel):
    post_id: UUID
    title: str
    content: str
    author_id: UUID
    published: bool
    tags: List[str]
    created_at: datetime
    updated_at: datetime

class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000)
    author_name: str = Field(..., min_length=1, max_length=100)

class Comment(BaseModel):
    comment_id: UUID
    post_id: UUID
    content: str
    author_name: str
    created_at: datetime

# ========== IN-MEMORY DATABASE ==========

authors_db = {}
posts_db = {}
comments_db = {}

# ========== AUTHORS ENDPOINTS ==========

@app.post("/api/v1/authors", response_model=Author, status_code=status.HTTP_201_CREATED)
def create_author(author_data: AuthorCreate):
    """Create a new author"""
    # Check if email already exists
    if any(a['email'] == author_data.email for a in authors_db.values()):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Author with email {author_data.email} already exists"
        )
    
    author_id = uuid4()
    author = {
        "author_id": author_id,
        **author_data.dict(),
        "created_at": datetime.utcnow()
    }
    
    authors_db[author_id] = author
    return author

@app.get("/api/v1/authors", response_model=List[Author])
def list_authors(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """List all authors with pagination"""
    all_authors = list(authors_db.values())
    return all_authors[offset:offset + limit]

@app.get("/api/v1/authors/{author_id}", response_model=Author)
def get_author(author_id: UUID):
    """Get a specific author"""
    if author_id not in authors_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Author {author_id} not found"
        )
    return authors_db[author_id]

# ========== POSTS ENDPOINTS ==========

@app.post("/api/v1/posts", response_model=Post, status_code=status.HTTP_201_CREATED)
def create_post(post_data: PostCreate):
    """Create a new post"""
    # Verify author exists
    if post_data.author_id not in authors_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Author {post_data.author_id} not found"
        )
    
    post_id = uuid4()
    now = datetime.utcnow()
    post = {
        "post_id": post_id,
        **post_data.dict(),
        "created_at": now,
        "updated_at": now
    }
    
    posts_db[post_id] = post
    return post

@app.get("/api/v1/posts", response_model=List[Post])
def list_posts(
    published: Optional[bool] = None,
    author_id: Optional[UUID] = None,
    tag: Optional[str] = None,
    search: Optional[str] = None,
    sort: str = Query("-created_at"),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """
    List all posts with filtering, sorting, and pagination
    
    - **published**: Filter by published status
    - **author_id**: Filter by author
    - **tag**: Filter by tag
    - **search**: Search in title and content
    - **sort**: Sort field (prefix with - for descending)
    - **limit**: Number of results (1-100)
    - **offset**: Number to skip
    """
    posts = list(posts_db.values())
    
    # Apply filters
    if published is not None:
        posts = [p for p in posts if p['published'] == published]
    
    if author_id:
        posts = [p for p in posts if p['author_id'] == author_id]
    
    if tag:
        posts = [p for p in posts if tag in p['tags']]
    
    if search:
        search_lower = search.lower()
        posts = [
            p for p in posts
            if search_lower in p['title'].lower()
            or search_lower in p['content'].lower()
        ]
    
    # Apply sorting
    reverse = sort.startswith('-')
    sort_field = sort[1:] if reverse else sort
    posts.sort(key=lambda p: p.get(sort_field, ''), reverse=reverse)
    
    # Apply pagination
    return posts[offset:offset + limit]

@app.get("/api/v1/posts/{post_id}", response_model=Post)
def get_post(post_id: UUID):
    """Get a specific post"""
    if post_id not in posts_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post {post_id} not found"
        )
    return posts_db[post_id]

@app.put("/api/v1/posts/{post_id}", response_model=Post)
def update_post_full(post_id: UUID, post_data: PostCreate):
    """Replace entire post (full update)"""
    if post_id not in posts_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post {post_id} not found"
        )
    
    # Verify author exists
    if post_data.author_id not in authors_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Author {post_data.author_id} not found"
        )
    
    created_at = posts_db[post_id]['created_at']
    
    posts_db[post_id] = {
        "post_id": post_id,
        **post_data.dict(),
        "created_at": created_at,
        "updated_at": datetime.utcnow()
    }
    
    return posts_db[post_id]

@app.patch("/api/v1/posts/{post_id}", response_model=Post)
def update_post_partial(post_id: UUID, post_data: PostUpdate):
    """Update specific fields of a post (partial update)"""
    if post_id not in posts_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post {post_id} not found"
        )
    
    post = posts_db[post_id]
    
    # Update only provided fields
    update_data = post_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        post[field] = value
    
    post["updated_at"] = datetime.utcnow()
    
    return post

@app.delete("/api/v1/posts/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(post_id: UUID):
    """Delete a post"""
    if post_id not in posts_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post {post_id} not found"
        )
    
    # Also delete associated comments
    comments_to_delete = [
        c_id for c_id, c in comments_db.items()
        if c['post_id'] == post_id
    ]
    for c_id in comments_to_delete:
        del comments_db[c_id]
    
    del posts_db[post_id]
    return None

# ========== COMMENTS ENDPOINTS (Nested Resource) ==========

@app.post(
    "/api/v1/posts/{post_id}/comments",
    response_model=Comment,
    status_code=status.HTTP_201_CREATED
)
def create_comment(post_id: UUID, comment_data: CommentCreate):
    """Add a comment to a post"""
    if post_id not in posts_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post {post_id} not found"
        )
    
    comment_id = uuid4()
    comment = {
        "comment_id": comment_id,
        "post_id": post_id,
        **comment_data.dict(),
        "created_at": datetime.utcnow()
    }
    
    comments_db[comment_id] = comment
    return comment

@app.get("/api/v1/posts/{post_id}/comments", response_model=List[Comment])
def list_comments(
    post_id: UUID,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """List comments for a post"""
    if post_id not in posts_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post {post_id} not found"
        )
    
    comments = [
        c for c in comments_db.values()
        if c['post_id'] == post_id
    ]
    
    # Sort by created_at descending (newest first)
    comments.sort(key=lambda c: c['created_at'], reverse=True)
    
    return comments[offset:offset + limit]

@app.delete("/api/v1/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(comment_id: UUID):
    """Delete a comment"""
    if comment_id not in comments_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Comment {comment_id} not found"
        )
    
    del comments_db[comment_id]
    return None

# ========== CUSTOM ERROR HANDLERS ==========

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return {
        "error": {
            "code": exc.status_code,
            "message": exc.detail,
            "path": str(request.url)
        }
    }

# ========== RUN SERVER ==========

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### Testing the API

```python
# File: test_blog_api.py
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

# Create author
author_response = requests.post(f"{BASE_URL}/authors", json={
    "name": "John Doe",
    "email": "john@example.com",
    "bio": "Tech blogger"
})
author = author_response.json()
author_id = author['author_id']
print(f"Created author: {author_id}")

# Create post
post_response = requests.post(f"{BASE_URL}/posts", json={
    "title": "Introduction to REST APIs",
    "content": "REST APIs are awesome...",
    "author_id": author_id,
    "published": True,
    "tags": ["REST", "API", "Tutorial"]
})
post = post_response.json()
post_id = post['post_id']
print(f"Created post: {post_id}")

# List posts (with filtering)
posts_response = requests.get(
    f"{BASE_URL}/posts",
    params={"published": True, "limit": 5}
)
print(f"Found {len(posts_response.json())} published posts")

# Add comment
comment_response = requests.post(
    f"{BASE_URL}/posts/{post_id}/comments",
    json={
        "content": "Great post!",
        "author_name": "Jane Reader"
    }
)
comment = comment_response.json()
print(f"Created comment: {comment['comment_id']}")

# Get comments
comments_response = requests.get(f"{BASE_URL}/posts/{post_id}/comments")
print(f"Post has {len(comments_response.json())} comments")

# Update post (partial)
requests.patch(f"{BASE_URL}/posts/{post_id}", json={
    "title": "Introduction to RESTful APIs"
})
print("Updated post title")

# Delete comment
requests.delete(f"{BASE_URL}/comments/{comment['comment_id']}")
print("Deleted comment")
```

---

## 2.11 Hands-On Projects

### Project 2.1: E-Commerce API

Build a REST API for an e-commerce platform:

**Resources:**
- Products
- Categories
- Shopping Carts
- Orders

**Endpoints to implement:**
```
# Products
GET    /api/v1/products
GET    /api/v1/products/{id}
POST   /api/v1/products
PUT    /api/v1/products/{id}
DELETE /api/v1/products/{id}

# Categories
GET    /api/v1/categories
GET    /api/v1/categories/{id}/products

# Shopping Carts
GET    /api/v1/carts/{user_id}
POST   /api/v1/carts/{user_id}/items
DELETE /api/v1/carts/{user_id}/items/{item_id}

# Orders
POST   /api/v1/orders
GET    /api/v1/orders/{id}
GET    /api/v1/users/{user_id}/orders
```

### Project 2.2: Task Management API

Build a Trello-like API:

**Resources:**
- Boards
- Lists (columns)
- Cards (tasks)
- Comments

**Hierarchy:**
```
Board → Lists → Cards → Comments
```

### Project 2.3: Social Media API

Build a simple social media API:

**Resources:**
- Users
- Posts
- Likes
- Follows

**Special endpoints:**
```
GET /users/{id}/followers
GET /users/{id}/following
POST /users/{id}/follow
POST /posts/{id}/like
GET /feed  # Get posts from followed users
```

---

## 2.12 Best Practices

### 1. Use Nouns, Not Verbs

❌ Bad: `/createUser`, `/getUsers`, `/deleteUser`  
✅ Good: `POST /users`, `GET /users`, `DELETE /users/{id}`

### 2. Use Plural Nouns

❌ Bad: `/user`, `/user/123`  
✅ Good: `/users`, `/users/123`

### 3. Use HTTP Status Codes Correctly

Don't return 200 for everything!

### 4. Version Your API

Always version from day one: `/api/v1/...`

### 5. Use Query Parameters for Filtering

❌ Bad: `/admin-users`, `/active-users`  
✅ Good: `/users?role=admin`, `/users?status=active`

### 6. Provide Pagination

Always paginate large collections

### 7. Use Meaningful Error Messages

Include error codes, messages, and request IDs

### 8. Document Your API

FastAPI does this automatically at `/docs`!

### 9. Use HTTPS in Production

Never send sensitive data over HTTP

### 10. Rate Limit Your API

Prevent abuse and protect your servers

---

## 2.13 Common Mistakes

### Mistake 1: Using GET for State-Changing Operations

❌ Wrong:
```
GET /users/123/delete
```

✅ Correct:
```
DELETE /users/123
```

### Mistake 2: Deeply Nested URLs

❌ Too deep:
```
GET /organizations/1/departments/2/teams/3/users/4/projects/5
```

✅ Better:
```
GET /projects/5
GET /teams/3/members
```

### Mistake 3: Ignoring Idempotency

Make PUT and DELETE idempotent!

### Mistake 4: Not Using 201 for Created

❌ Wrong:
```python
@app.post("/users")
def create_user(user):
    # ...
    return user  # Returns 200
```

✅ Correct:
```python
@app.post("/users", status_code=status.HTTP_201_CREATED)
def create_user(user):
    # ...
    return user  # Returns 201
```

---

## 2.14 Key Takeaways

✅ **REST is an architectural style** with six constraints  
✅ **Resources are nouns**, accessed via URIs  
✅ **HTTP methods map to CRUD** - GET, POST, PUT, PATCH, DELETE  
✅ **Stateless** - each request is independent  
✅ **Use proper status codes** - 2xx, 4xx, 5xx  
✅ **Version your API** from day one  
✅ **Pagination, filtering, sorting** are essential  
✅ **Consistent error handling** improves DX  
✅ **FastAPI makes it easy** with automatic docs and validation  

---

## What's Next?

In **Chapter 3: WebSockets**, you'll learn:
- How WebSockets differ from HTTP
- The WebSocket handshake
- Building real-time bidirectional systems
- WebSocket servers with FastAPI
- Connection management and broadcasting

**Continue to:** `book/chapters/03_websockets.md`

---

**End of Chapter 2**

Total Pages: ~45
