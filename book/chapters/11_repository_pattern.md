# Chapter 11: Repository Pattern - Data Access Layer

**Chapter Goal:** Master the Repository Pattern for clean, testable data access - used throughout PHTN.

**Time to Complete:** 1 week  
**Hands-On Projects:** 4  
**Exercises:** 15  

---

## Table of Contents
11.1 Why Repository Pattern?  
11.2 Repository Interface Design  
11.3 Implementing Repositories  
11.4 Generic Repository  
11.5 Unit of Work Pattern  
11.6 Testing with Repositories  
11.7 PHTN's Repository Structure  
11.8 Hands-On Projects  
11.9 Key Takeaways  

---

## 11.1 Why Repository Pattern?

### The Problem: Direct Database Access

```python
# ❌ Bad: Business logic knows about database
@app.get("/users/{user_id}")
async def get_user(user_id: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404)
    return user

# What if we want to switch from SQL to MongoDB?
# Need to change every endpoint!
```

### The Solution: Repository Pattern

```python
# ✅ Good: Business logic uses repository interface
@app.get("/users/{user_id}")
async def get_user(
    user_id: str,
    user_repo: UserRepository = Depends(get_user_repository)
):
    user = await user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404)
    return user

# Database implementation hidden in repository
# Easy to test, easy to change database
```

### Benefits

✅ **Separation of Concerns**: Business logic doesn't know about database  
✅ **Testability**: Mock repositories for unit tests  
✅ **Flexibility**: Easy to change database  
✅ **Reusability**: Common queries in one place  
✅ **Maintainability**: Database logic centralized  

---

## 11.2 Repository Interface Design

### Base Repository Interface

```python
from abc import ABC, abstractmethod
from typing import List, Optional, TypeVar, Generic

T = TypeVar('T')  # Generic type

class IRepository(ABC, Generic[T]):
    """Base repository interface"""
    
    @abstractmethod
    async def get_by_id(self, id: str) -> Optional[T]:
        """Get entity by ID"""
        pass
    
    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        """Get all entities with pagination"""
        pass
    
    @abstractmethod
    async def create(self, entity: T) -> T:
        """Create new entity"""
        pass
    
    @abstractmethod
    async def update(self, entity: T) -> T:
        """Update existing entity"""
        pass
    
    @abstractmethod
    async def delete(self, id: str) -> bool:
        """Delete entity by ID"""
        pass
    
    @abstractmethod
    async def exists(self, id: str) -> bool:
        """Check if entity exists"""
        pass
```

### Domain-Specific Repository Interface

```python
class IUserRepository(IRepository[User]):
    """User repository interface"""
    
    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        pass
    
    @abstractmethod
    async def get_by_tenant(self, tenant_id: str) -> List[User]:
        """Get all users in tenant"""
        pass
    
    @abstractmethod
    async def search(self, query: str) -> List[User]:
        """Search users by name or email"""
        pass
```

---

## 11.3 Implementing Repositories

### SQLAlchemy User Repository

```python
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional

class UserRepository(IUserRepository):
    """SQLAlchemy implementation of user repository"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def get_by_id(self, user_id: str) -> Optional[User]:
        return self.db.query(User).filter(
            User.user_id == user_id
        ).first()
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        return self.db.query(User).offset(skip).limit(limit).all()
    
    async def create(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    async def update(self, user: User) -> User:
        self.db.merge(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    async def delete(self, user_id: str) -> bool:
        user = await self.get_by_id(user_id)
        if user:
            self.db.delete(user)
            self.db.commit()
            return True
        return False
    
    async def exists(self, user_id: str) -> bool:
        return self.db.query(User).filter(
            User.user_id == user_id
        ).first() is not None
    
    # Domain-specific methods
    async def get_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(
            User.email == email
        ).first()
    
    async def get_by_tenant(self, tenant_id: str) -> List[User]:
        return self.db.query(User).filter(
            User.tenant_id == tenant_id
        ).all()
    
    async def search(self, query: str) -> List[User]:
        search_pattern = f"%{query}%"
        return self.db.query(User).filter(
            or_(
                User.name.ilike(search_pattern),
                User.email.ilike(search_pattern)
            )
        ).all()
```

### Dependency Injection

```python
from fastapi import Depends

def get_user_repository(
    db: Session = Depends(get_db)
) -> UserRepository:
    """Dependency to inject user repository"""
    return UserRepository(db)

# Use in endpoints
@app.get("/users/{user_id}")
async def get_user(
    user_id: str,
    user_repo: UserRepository = Depends(get_user_repository)
):
    user = await user_repo.get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.get("/users/search")
async def search_users(
    q: str,
    user_repo: UserRepository = Depends(get_user_repository)
):
    users = await user_repo.search(q)
    return users
```

---

## 11.4 Generic Repository

### Generic SQL Repository

```python
from sqlalchemy.orm import Session
from typing import Type, TypeVar, Generic, List, Optional

T = TypeVar('T')

class GenericRepository(Generic[T]):
    """Generic repository for any SQLAlchemy model"""
    
    def __init__(self, model: Type[T], db: Session):
        self.model = model
        self.db = db
    
    async def get_by_id(self, id: str) -> Optional[T]:
        return self.db.query(self.model).filter(
            getattr(self.model, f"{self.model.__tablename__[:-1]}_id") == id
        ).first()
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        return self.db.query(self.model).offset(skip).limit(limit).all()
    
    async def create(self, entity: T) -> T:
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity
    
    async def update(self, entity: T) -> T:
        self.db.merge(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity
    
    async def delete(self, id: str) -> bool:
        entity = await self.get_by_id(id)
        if entity:
            self.db.delete(entity)
            self.db.commit()
            return True
        return False
    
    async def filter(self, **kwargs) -> List[T]:
        """Generic filter"""
        query = self.db.query(self.model)
        for key, value in kwargs.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        return query.all()

# Usage
post_repo = GenericRepository(Post, db)
posts = await post_repo.filter(tenant_id="123", published=True)
```

---

## 11.5 Unit of Work Pattern

### Unit of Work Interface

```python
class IUnitOfWork(ABC):
    """Unit of Work manages transactions across multiple repositories"""
    
    users: IUserRepository
    posts: IPostRepository
    comments: ICommentRepository
    
    @abstractmethod
    async def __aenter__(self):
        pass
    
    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass
    
    @abstractmethod
    async def commit(self):
        """Commit transaction"""
        pass
    
    @abstractmethod
    async def rollback(self):
        """Rollback transaction"""
        pass
```

### SQLAlchemy Unit of Work

```python
class SQLAlchemyUnitOfWork(IUnitOfWork):
    """SQLAlchemy implementation of Unit of Work"""
    
    def __init__(self, session_factory):
        self.session_factory = session_factory
    
    async def __aenter__(self):
        self.session = self.session_factory()
        
        # Initialize repositories
        self.users = UserRepository(self.session)
        self.posts = PostRepository(self.session)
        self.comments = CommentRepository(self.session)
        
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.rollback()
        self.session.close()
    
    async def commit(self):
        self.session.commit()
    
    async def rollback(self):
        self.session.rollback()

# Usage
async def create_post_with_comment(
    post_data: PostCreate,
    comment_text: str
):
    async with SQLAlchemyUnitOfWork(SessionLocal) as uow:
        # Create post
        post = Post(**post_data.dict())
        post = await uow.posts.create(post)
        
        # Create comment
        comment = Comment(post_id=post.post_id, content=comment_text)
        comment = await uow.comments.create(comment)
        
        # Commit both (or rollback both)
        await uow.commit()
        
        return post, comment
```

---

## 11.6 Testing with Repositories

### Mock Repository

```python
from unittest.mock import Mock

class MockUserRepository(IUserRepository):
    """Mock repository for testing"""
    
    def __init__(self):
        self.users = {}
    
    async def get_by_id(self, user_id: str) -> Optional[User]:
        return self.users.get(user_id)
    
    async def create(self, user: User) -> User:
        self.users[user.user_id] = user
        return user
    
    async def get_by_email(self, email: str) -> Optional[User]:
        for user in self.users.values():
            if user.email == email:
                return user
        return None
    
    # ... implement other methods

# Test
def test_create_user():
    repo = MockUserRepository()
    user = User(user_id="123", email="test@example.com", name="Test")
    
    created = await repo.create(user)
    
    assert created.user_id == "123"
    assert await repo.get_by_id("123") == user
```

### Integration Test with Real Repository

```python
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

@pytest.fixture
def test_db():
    """Create test database"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()

def test_user_repository(test_db):
    """Test with real repository"""
    repo = UserRepository(test_db)
    
    # Create user
    user = User(user_id="123", email="test@example.com", name="Test User")
    created = await repo.create(user)
    
    # Verify
    assert created.user_id == "123"
    
    # Get by ID
    fetched = await repo.get_by_id("123")
    assert fetched.email == "test@example.com"
    
    # Get by email
    fetched_by_email = await repo.get_by_email("test@example.com")
    assert fetched_by_email.user_id == "123"
```

---

## 11.7 PHTN's Repository Structure

### Repository Organization

```python
# repositories/__init__.py
from .user_repository import UserRepository
from .tenant_repository import TenantRepository
from .team_repository import TeamRepository
from .project_repository import ProjectRepository
from .agent_repository import AgentRepository

# repositories/user_repository.py
class UserRepository(GenericRepository[User]):
    """User repository with PHTN-specific methods"""
    
    async def get_by_tenant(
        self,
        tenant_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[User]:
        return self.db.query(User).filter(
            User.tenant_id == tenant_id
        ).offset(skip).limit(limit).all()
    
    async def get_with_roles(self, user_id: str) -> Optional[User]:
        """Get user with roles loaded"""
        return self.db.query(User).options(
            joinedload(User.roles)
        ).filter(User.user_id == user_id).first()
    
    async def get_team_members(self, team_id: str) -> List[User]:
        """Get all users in a team"""
        return self.db.query(User).join(
            user_teams
        ).filter(
            user_teams.c.team_id == team_id
        ).all()

# repositories/project_repository.py
class ProjectRepository(GenericRepository[Project]):
    """Project repository"""
    
    async def get_by_team(self, team_id: str) -> List[Project]:
        return self.db.query(Project).filter(
            Project.team_id == team_id
        ).all()
    
    async def get_with_agents(self, project_id: str) -> Optional[Project]:
        """Get project with AI agents"""
        return self.db.query(Project).options(
            joinedload(Project.agents)
        ).filter(Project.project_id == project_id).first()
```

---

## 11.8 Hands-On Projects

### Project 11.1: Blog with Repositories
Refactor blog API to use repository pattern.

### Project 11.2: E-Commerce Repositories
Product, Order, Customer repositories with Unit of Work.

### Project 11.3: Testing Suite
Write unit and integration tests for repositories.

### Project 11.4: Repository Performance
Add caching layer to repositories.

---

## 11.9 Key Takeaways

✅ **Repository pattern separates data access from business logic**  
✅ **Define interfaces for repositories (IRepository)**  
✅ **Implement specific repositories per domain (UserRepository)**  
✅ **Use dependency injection to provide repositories**  
✅ **Unit of Work manages transactions across repositories**  
✅ **Mock repositories for easy testing**  
✅ **PHTN uses repositories for all database access**  

---

## What's Next?

In **Chapter 12: Service Layer Pattern**, you'll learn:
- Business logic separation
- Service layer design
- Orchestrating multiple repositories
- Transaction management
- PHTN's service architecture

**Continue to:** `book/chapters/12_service_layer.md`

---

**End of Chapter 11**

Total Pages: ~40
