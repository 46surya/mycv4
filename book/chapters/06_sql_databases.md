# Chapter 6: SQL & Databases - Data Persistence

**Chapter Goal:** Master SQL and PostgreSQL for building production database systems like PHTN uses.

**Time to Complete:** 2-3 weeks  
**Hands-On Projects:** 8  
**Exercises:** 25  

---

## Table of Contents
6.1 Database Fundamentals  
6.2 SQL Basics (Review)  
6.3 Advanced SQL Queries  
6.4 JOINs Mastery  
6.5 Database Design Principles  
6.6 Normalization  
6.7 Indexes and Performance  
6.8 Transactions and ACID  
6.9 PostgreSQL-Specific Features  
6.10 SQLAlchemy ORM  
6.11 Database Migrations  
6.12 PHTN's Database Schema  
6.13 Hands-On Projects  
6.14 Key Takeaways  

---

## 6.1 Database Fundamentals

### Why Databases?

**Without Database:**
```python
users = [
    {"id": 1, "name": "John", "email": "john@example.com"},
    {"id": 2, "name": "Jane", "email": "jane@example.com"}
]
# Lost when server restarts!
```

**With Database:**
```sql
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(255) UNIQUE
);

INSERT INTO users (name, email) VALUES ('John', 'john@example.com');
-- Data persists forever!
```

### ACID Properties

**Atomicity:** All or nothing
```sql
BEGIN;
UPDATE accounts SET balance = balance - 100 WHERE account_id = 1;
UPDATE accounts SET balance = balance + 100 WHERE account_id = 2;
COMMIT; -- Both happen or neither happens
```

**Consistency:** Valid states only
```sql
-- If constraint says balance >= 0, database enforces it
UPDATE accounts SET balance = -50 WHERE account_id = 1;
-- ERROR: check constraint violated
```

**Isolation:** Transactions don't interfere
```sql
-- Transaction 1 and Transaction 2 run simultaneously
-- Each sees consistent state
```

**Durability:** Committed data survives crashes
```sql
COMMIT; -- Data is now on disk, survives power loss
```

---

## 6.2 SQL Basics (Quick Review)

### CREATE TABLE

```sql
CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);
```

### INSERT

```sql
-- Single row
INSERT INTO users (email, password_hash, name)
VALUES ('john@example.com', 'hashed_password', 'John Doe');

-- Multiple rows
INSERT INTO users (email, password_hash, name) VALUES
    ('jane@example.com', 'hash1', 'Jane Smith'),
    ('bob@example.com', 'hash2', 'Bob Johnson');

-- Return inserted data
INSERT INTO users (email, password_hash, name)
VALUES ('alice@example.com', 'hash3', 'Alice Brown')
RETURNING *;
```

### SELECT

```sql
-- All columns
SELECT * FROM users;

-- Specific columns
SELECT email, name FROM users;

-- With WHERE clause
SELECT * FROM users WHERE is_active = true;

-- With ORDER BY
SELECT * FROM users ORDER BY created_at DESC;

-- With LIMIT
SELECT * FROM users LIMIT 10;

-- With OFFSET (pagination)
SELECT * FROM users LIMIT 10 OFFSET 20; -- Page 3
```

### UPDATE

```sql
-- Update single column
UPDATE users SET name = 'John Smith' WHERE user_id = '123';

-- Update multiple columns
UPDATE users 
SET name = 'John Smith', updated_at = CURRENT_TIMESTAMP
WHERE user_id = '123';

-- Update with RETURNING
UPDATE users SET is_active = false
WHERE user_id = '123'
RETURNING *;
```

### DELETE

```sql
-- Delete specific row
DELETE FROM users WHERE user_id = '123';

-- Delete with condition
DELETE FROM users WHERE is_active = false;

-- Delete all (careful!)
DELETE FROM users;
```

---

## 6.3 Advanced SQL Queries

### Aggregate Functions

```sql
-- Count
SELECT COUNT(*) FROM users;
SELECT COUNT(DISTINCT email) FROM users;

-- Sum
SELECT SUM(amount) FROM orders;

-- Average
SELECT AVG(price) FROM products;

-- Min/Max
SELECT MIN(created_at), MAX(created_at) FROM users;

-- GROUP BY
SELECT role, COUNT(*) as user_count
FROM users
GROUP BY role;

-- HAVING (filter groups)
SELECT role, COUNT(*) as user_count
FROM users
GROUP BY role
HAVING COUNT(*) > 10;
```

### Subqueries

```sql
-- Subquery in WHERE
SELECT * FROM users
WHERE user_id IN (
    SELECT user_id FROM orders WHERE total > 1000
);

-- Subquery in SELECT
SELECT 
    name,
    (SELECT COUNT(*) FROM orders WHERE orders.user_id = users.user_id) as order_count
FROM users;

-- WITH (Common Table Expression)
WITH active_users AS (
    SELECT * FROM users WHERE is_active = true
)
SELECT * FROM active_users WHERE created_at > '2025-01-01';
```

### CASE Statements

```sql
SELECT 
    name,
    CASE 
        WHEN age < 18 THEN 'Minor'
        WHEN age < 65 THEN 'Adult'
        ELSE 'Senior'
    END as age_category
FROM users;
```

### Window Functions

```sql
-- ROW_NUMBER
SELECT 
    name,
    ROW_NUMBER() OVER (ORDER BY created_at DESC) as row_num
FROM users;

-- RANK
SELECT 
    name,
    score,
    RANK() OVER (ORDER BY score DESC) as rank
FROM users;

-- Running total
SELECT 
    date,
    amount,
    SUM(amount) OVER (ORDER BY date) as running_total
FROM transactions;
```

---

## 6.4 JOINs Mastery

### Sample Tables

```sql
CREATE TABLE users (
    user_id INT PRIMARY KEY,
    name VARCHAR(100)
);

CREATE TABLE posts (
    post_id INT PRIMARY KEY,
    user_id INT,
    title VARCHAR(200),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- Data
INSERT INTO users VALUES (1, 'John'), (2, 'Jane'), (3, 'Bob');
INSERT INTO posts VALUES (1, 1, 'Post 1'), (2, 1, 'Post 2'), (3, 2, 'Post 3');
```

### INNER JOIN

```sql
-- Only rows that match in both tables
SELECT users.name, posts.title
FROM users
INNER JOIN posts ON users.user_id = posts.user_id;

/* Result:
   John | Post 1
   John | Post 2
   Jane | Post 3
   (Bob has no posts, so he's excluded)
*/
```

### LEFT JOIN

```sql
-- All rows from left table, matched rows from right
SELECT users.name, posts.title
FROM users
LEFT JOIN posts ON users.user_id = posts.user_id;

/* Result:
   John | Post 1
   John | Post 2
   Jane | Post 3
   Bob  | NULL  ← Bob included even though no posts
*/
```

### RIGHT JOIN

```sql
-- All rows from right table, matched rows from left
SELECT users.name, posts.title
FROM users
RIGHT JOIN posts ON users.user_id = posts.user_id;
-- (Opposite of LEFT JOIN)
```

### FULL OUTER JOIN

```sql
-- All rows from both tables
SELECT users.name, posts.title
FROM users
FULL OUTER JOIN posts ON users.user_id = posts.user_id;
-- Includes unmatched rows from both sides
```

### Multiple JOINs

```sql
SELECT 
    users.name,
    posts.title,
    comments.content
FROM users
INNER JOIN posts ON users.user_id = posts.user_id
LEFT JOIN comments ON posts.post_id = comments.post_id;
```

---

## 6.5 Database Design Principles

### Primary Keys

```sql
-- Auto-increment integer (simple)
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100)
);

-- UUID (distributed systems)
CREATE TABLE users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100)
);
```

### Foreign Keys

```sql
CREATE TABLE posts (
    post_id UUID PRIMARY KEY,
    user_id UUID NOT NULL,
    title VARCHAR(200),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
        ON DELETE CASCADE  -- Delete posts when user deleted
);
```

### One-to-Many Relationship

```sql
-- One user has many posts
users (user_id) ←─── posts (user_id)

SELECT users.name, COUNT(posts.post_id) as post_count
FROM users
LEFT JOIN posts ON users.user_id = posts.user_id
GROUP BY users.user_id, users.name;
```

### Many-to-Many Relationship

```sql
-- Students and Courses (many students take many courses)

CREATE TABLE students (
    student_id INT PRIMARY KEY,
    name VARCHAR(100)
);

CREATE TABLE courses (
    course_id INT PRIMARY KEY,
    name VARCHAR(100)
);

-- Junction table
CREATE TABLE enrollments (
    student_id INT,
    course_id INT,
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    FOREIGN KEY (course_id) REFERENCES courses(course_id)
);

-- Query: Which courses is student 1 taking?
SELECT courses.name
FROM courses
INNER JOIN enrollments ON courses.course_id = enrollments.course_id
WHERE enrollments.student_id = 1;
```

---

## 6.6 Normalization

### First Normal Form (1NF)

❌ **Violates 1NF (repeating groups):**
```
users:
| id | name | phone_1     | phone_2     |
|----|------|-------------|-------------|
| 1  | John | 555-0001    | 555-0002    |
```

✅ **1NF (atomic values):**
```
users:
| id | name |

user_phones:
| user_id | phone     |
|---------|-----------|
| 1       | 555-0001  |
| 1       | 555-0002  |
```

### Second Normal Form (2NF)

✅ **Remove partial dependencies**

### Third Normal Form (3NF)

✅ **Remove transitive dependencies**

---

## 6.7 Indexes and Performance

### Why Indexes?

**Without Index:**
```sql
SELECT * FROM users WHERE email = 'john@example.com';
-- Scans ALL rows (slow for millions of rows)
```

**With Index:**
```sql
CREATE INDEX idx_users_email ON users(email);
-- Fast lookup, like a book index!
```

### Types of Indexes

```sql
-- Single column
CREATE INDEX idx_users_email ON users(email);

-- Multi-column
CREATE INDEX idx_posts_user_created ON posts(user_id, created_at);

-- Unique index
CREATE UNIQUE INDEX idx_users_email_unique ON users(email);

-- Partial index
CREATE INDEX idx_active_users ON users(email)
WHERE is_active = true;
```

### EXPLAIN ANALYZE

```sql
EXPLAIN ANALYZE
SELECT * FROM users WHERE email = 'john@example.com';

-- Shows:
-- - Query plan
-- - Index usage
-- - Execution time
-- - Rows scanned
```

---

## 6.8 Transactions

### Basic Transactions

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

engine = create_engine(DATABASE_URL)

# Transaction
with Session(engine) as session:
    try:
        # Start transaction (implicit)
        user = User(email="john@example.com", name="John")
        session.add(user)
        
        post = Post(user_id=user.user_id, title="Hello")
        session.add(post)
        
        # Commit (all or nothing)
        session.commit()
    except Exception:
        # Rollback on error
        session.rollback()
        raise
```

### Isolation Levels

```sql
-- Read uncommitted (dirty reads)
SET TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;

-- Read committed (default in PostgreSQL)
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;

-- Repeatable read
SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;

-- Serializable (strictest)
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
```

---

## 6.9 PostgreSQL-Specific Features

### JSON/JSONB

```sql
CREATE TABLE events (
    event_id UUID PRIMARY KEY,
    data JSONB
);

INSERT INTO events (data) VALUES
    ('{"type": "login", "user_id": "123"}'),
    ('{"type": "purchase", "amount": 99.99}');

-- Query JSON
SELECT * FROM events WHERE data->>'type' = 'login';
SELECT * FROM events WHERE data->>'amount' > 50::text::numeric;

-- Index JSON
CREATE INDEX idx_events_type ON events ((data->>'type'));
```

### Arrays

```sql
CREATE TABLE posts (
    post_id UUID PRIMARY KEY,
    tags TEXT[]
);

INSERT INTO posts (tags) VALUES
    (ARRAY['python', 'fastapi']),
    (ARRAY['javascript', 'react']);

-- Query arrays
SELECT * FROM posts WHERE 'python' = ANY(tags);
SELECT * FROM posts WHERE tags @> ARRAY['python'];
```

### Full-Text Search

```sql
CREATE TABLE documents (
    doc_id UUID PRIMARY KEY,
    title TEXT,
    content TEXT,
    search_vector tsvector GENERATED ALWAYS AS (
        to_tsvector('english', title || ' ' || content)
    ) STORED
);

CREATE INDEX idx_documents_search ON documents USING GIN(search_vector);

-- Search
SELECT * FROM documents
WHERE search_vector @@ to_tsquery('english', 'fastapi & python');
```

---

## 6.10 SQLAlchemy ORM

### Models

```python
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime
import uuid

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    user_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    posts = relationship("Post", back_populates="author")

class Post(Base):
    __tablename__ = "posts"
    
    post_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.user_id"), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    author = relationship("User", back_populates="posts")
```

### CRUD Operations

```python
from sqlalchemy.orm import Session

# Create
def create_user(session: Session, email: str, password_hash: str, name: str):
    user = User(email=email, password_hash=password_hash, name=name)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

# Read
def get_user_by_email(session: Session, email: str):
    return session.query(User).filter(User.email == email).first()

# Update
def update_user(session: Session, user_id: str, name: str):
    user = session.query(User).filter(User.user_id == user_id).first()
    if user:
        user.name = name
        session.commit()
        session.refresh(user)
    return user

# Delete
def delete_user(session: Session, user_id: str):
    user = session.query(User).filter(User.user_id == user_id).first()
    if user:
        session.delete(user)
        session.commit()
```

### Queries

```python
# Get all
users = session.query(User).all()

# Filter
active_users = session.query(User).filter(User.is_active == True).all()

# Multiple filters
admins = session.query(User).filter(
    User.is_active == True,
    User.email.like('%@admin.com')
).all()

# Order by
recent_users = session.query(User).order_by(User.created_at.desc()).limit(10).all()

# Join
posts_with_authors = session.query(Post, User).join(User).all()

# Count
user_count = session.query(User).count()
```

---

## 6.11 Database Migrations

### Alembic Setup

```bash
pip install alembic
alembic init migrations
```

### Create Migration

```bash
# Auto-generate migration
alembic revision --autogenerate -m "Create users table"

# Manual migration
alembic revision -m "Add user roles"
```

### Migration File

```python
# migrations/versions/001_create_users.py
from alembic import op
import sqlalchemy as sa

def upgrade():
    op.create_table(
        'users',
        sa.Column('user_id', sa.String(), primary_key=True),
        sa.Column('email', sa.String(255), unique=True, nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now())
    )

def downgrade():
    op.drop_table('users')
```

### Run Migrations

```bash
# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1

# Show current version
alembic current
```

---

## 6.12 PHTN's Database Schema

### 19+ Tables

```sql
-- Platform Level
CREATE TABLE platforms (...);
CREATE TABLE tenant_groups (...);

-- Tenant Level
CREATE TABLE tenants (...);
CREATE TABLE domains (...);
CREATE TABLE teams (...);

-- User Level
CREATE TABLE users (...);
CREATE TABLE user_roles (...);
CREATE TABLE roles (...);
CREATE TABLE permissions (...);
CREATE TABLE role_permissions (...);

-- Project Level
CREATE TABLE projects (...);
CREATE TABLE ai_agents (...);
CREATE TABLE agent_configurations (...);

-- LangFlow Integration
CREATE TABLE langflow_flows (...);
CREATE TABLE langflow_nodes (...);

-- Audit & Logging
CREATE TABLE audit_logs (...);
CREATE TABLE api_usage_logs (...);

-- Authentication
CREATE TABLE external_auth_providers (...);
CREATE TABLE user_external_auths (...);
```

### Key Relationships

```
platforms 1───M tenant_groups 1───M tenants 1───M domains 1───M teams
                                      │
                                      └─1───M users
                                      
users M───M roles M───M permissions

teams 1───M projects 1───M ai_agents
```

---

## 6.13 Hands-On Projects

### Project 6.1: E-Commerce Database
Design complete schema with products, orders, customers.

### Project 6.2: Blog with Comments
Users, posts, comments, categories, tags (many-to-many).

### Project 6.3: Task Management
Organizations, projects, tasks, assignments.

### Project 6.4: Social Network
Users, friendships (self-referencing), posts, likes.

### Project 6.5: Performance Optimization
Analyze slow queries, add indexes, optimize.

---

## 6.14 Key Takeaways

✅ **Use UUIDs for distributed systems**  
✅ **Always use indexes on frequently queried columns**  
✅ **Foreign keys enforce referential integrity**  
✅ **Transactions ensure ACID properties**  
✅ **Normalize to reduce redundancy**  
✅ **Use migrations for schema changes**  
✅ **PostgreSQL has powerful features (JSONB, arrays, full-text search)**  
✅ **ORM (SQLAlchemy) simplifies database operations**  
✅ **EXPLAIN ANALYZE for query optimization**  

---

## What's Next?

In **Chapter 7: Python Backend Development**, you'll learn:
- Async Python fundamentals
- Dependency injection
- Error handling patterns
- Testing strategies
- Project structure
- Best practices

**Continue to:** `book/chapters/07_python_backend.md`

---

**End of Chapter 6**

Total Pages: ~60
