# Chapter 12: Service Layer Pattern - Business Logic Organization

**Chapter Goal:** Master the Service Layer Pattern - how PHTN organizes complex business logic.

**Time to Complete:** 1 week  
**Hands-On Projects:** 4  
**Exercises:** 15  

---

## Table of Contents
12.1 Why Service Layer?  
12.2 Service Design Principles  
12.3 Implementing Services  
12.4 Service Dependencies  
12.5 Transaction Management  
12.6 Error Handling in Services  
12.7 PHTN's Service Architecture  
12.8 Hands-On Projects  
12.9 Key Takeaways  

---

## 12.1 Why Service Layer?

### The Problem: Fat Controllers

```python
# ❌ Bad: Business logic in endpoint
@app.post("/users")
async def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    # Validation
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email exists")
    
    # Hash password
    password_hash = bcrypt.hashpw(user_data.password.encode(), bcrypt.gensalt())
    
    # Create user
    user = User(
        user_id=str(uuid4()),
        email=user_data.email,
        password_hash=password_hash.decode(),
        name=user_data.name
    )
    db.add(user)
    db.commit()
    
    # Send welcome email
    send_email(user.email, "Welcome!")
    
    # Create audit log
    log = AuditLog(action="user.created", user_id=user.user_id)
    db.add(log)
    db.commit()
    
    return user
```

### The Solution: Service Layer

```python
# ✅ Good: Business logic in service
@app.post("/users")
async def create_user(
    user_data: UserCreate,
    user_service: UserService = Depends(get_user_service)
):
    user = await user_service.create_user(user_data)
    return user

# Service handles all business logic
class UserService:
    async def create_user(self, user_data: UserCreate) -> User:
        # All logic encapsulated here
        await self._validate_user_data(user_data)
        user = await self.user_repo.create(user_data)
        await self._send_welcome_email(user)
        await self.audit_service.log_user_created(user)
        return user
```

### Benefits

✅ **Separation of Concerns**: Controllers stay thin  
✅ **Reusability**: Service methods can be called from anywhere  
✅ **Testability**: Test business logic without HTTP  
✅ **Transaction Management**: Services manage transactions  
✅ **Consistency**: Same logic everywhere  

---

## 12.2 Service Design Principles

### Single Responsibility

```python
# ✅ Good: Each service handles one domain
class UserService:
    """Handles user-related operations"""
    pass

class EmailService:
    """Handles email sending"""
    pass

class AuditService:
    """Handles audit logging"""
    pass

# ❌ Bad: Service does too much
class MegaService:
    """Handles everything - users, emails, logging, payments..."""
    pass
```

### Dependency Injection

```python
class UserService:
    def __init__(
        self,
        user_repo: IUserRepository,
        email_service: EmailService,
        audit_service: AuditService
    ):
        self.user_repo = user_repo
        self.email_service = email_service
        self.audit_service = audit_service
```

### Return Domain Objects

```python
# ✅ Good: Return domain objects
async def get_user(self, user_id: str) -> User:
    return await self.user_repo.get_by_id(user_id)

# ❌ Bad: Return HTTP responses
async def get_user(self, user_id: str) -> JSONResponse:
    user = await self.user_repo.get_by_id(user_id)
    return JSONResponse(content=user)
```

---

## 12.3 Implementing Services

### User Service

```python
from typing import Optional, List

class UserService:
    """User business logic"""
    
    def __init__(
        self,
        user_repo: IUserRepository,
        email_service: EmailService,
        audit_service: AuditService
    ):
        self.user_repo = user_repo
        self.email_service = email_service
        self.audit_service = audit_service
    
    async def create_user(self, user_data: UserCreate) -> User:
        """Create new user"""
        # Validate
        if await self.user_repo.get_by_email(user_data.email):
            raise ValueError("Email already exists")
        
        # Hash password
        password_hash = self._hash_password(user_data.password)
        
        # Create user
        user = User(
            user_id=str(uuid4()),
            email=user_data.email,
            password_hash=password_hash,
            name=user_data.name
        )
        user = await self.user_repo.create(user)
        
        # Send welcome email (async background task)
        await self.email_service.send_welcome_email(user.email)
        
        # Log
        await self.audit_service.log("user.created", user.user_id)
        
        return user
    
    async def authenticate(
        self,
        email: str,
        password: str
    ) -> Optional[User]:
        """Authenticate user"""
        user = await self.user_repo.get_by_email(email)
        
        if not user:
            return None
        
        if not self._verify_password(password, user.password_hash):
            return None
        
        if not user.is_active:
            raise ValueError("Account is disabled")
        
        # Log
        await self.audit_service.log("user.login", user.user_id)
        
        return user
    
    async def update_user(
        self,
        user_id: str,
        update_data: UserUpdate
    ) -> User:
        """Update user"""
        user = await self.user_repo.get_by_id(user_id)
        
        if not user:
            raise ValueError("User not found")
        
        # Update fields
        for key, value in update_data.dict(exclude_unset=True).items():
            setattr(user, key, value)
        
        user = await self.user_repo.update(user)
        
        # Log
        await self.audit_service.log("user.updated", user.user_id)
        
        return user
    
    async def delete_user(self, user_id: str) -> bool:
        """Delete user"""
        # Check if user exists
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            return False
        
        # Soft delete (set is_active = False)
        user.is_active = False
        await self.user_repo.update(user)
        
        # Or hard delete
        # await self.user_repo.delete(user_id)
        
        # Log
        await self.audit_service.log("user.deleted", user_id)
        
        return True
    
    def _hash_password(self, password: str) -> str:
        """Hash password with bcrypt"""
        import bcrypt
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode(), salt).decode()
    
    def _verify_password(self, password: str, hash: str) -> bool:
        """Verify password against hash"""
        import bcrypt
        return bcrypt.checkpw(password.encode(), hash.encode())
```

### Dependency Injection

```python
def get_user_service(
    user_repo: IUserRepository = Depends(get_user_repository),
    email_service: EmailService = Depends(get_email_service),
    audit_service: AuditService = Depends(get_audit_service)
) -> UserService:
    return UserService(user_repo, email_service, audit_service)

# Use in endpoints
@app.post("/users", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    user_service: UserService = Depends(get_user_service)
):
    user = await user_service.create_user(user_data)
    return user

@app.post("/login")
async def login(
    credentials: LoginRequest,
    user_service: UserService = Depends(get_user_service)
):
    user = await user_service.authenticate(
        credentials.email,
        credentials.password
    )
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Generate token (could be in auth service)
    token = create_jwt_token({"user_id": user.user_id})
    return {"access_token": token}
```

---

## 12.4 Service Dependencies

### Service Composition

```python
class PostService:
    """Post business logic"""
    
    def __init__(
        self,
        post_repo: IPostRepository,
        user_service: UserService,  # ← Depends on UserService
        audit_service: AuditService
    ):
        self.post_repo = post_repo
        self.user_service = user_service
        self.audit_service = audit_service
    
    async def create_post(
        self,
        post_data: PostCreate,
        author_id: str
    ) -> Post:
        """Create post"""
        # Verify author exists (use UserService)
        author = await self.user_service.get_user(author_id)
        if not author:
            raise ValueError("Author not found")
        
        # Create post
        post = Post(
            post_id=str(uuid4()),
            author_id=author_id,
            **post_data.dict()
        )
        post = await self.post_repo.create(post)
        
        # Log
        await self.audit_service.log("post.created", post.post_id)
        
        return post
```

### Avoiding Circular Dependencies

```python
# ❌ Bad: Circular dependency
class UserService:
    def __init__(self, post_service: PostService):  # Depends on PostService
        self.post_service = post_service

class PostService:
    def __init__(self, user_service: UserService):  # Depends on UserService
        self.user_service = user_service

# ✅ Good: Extract shared logic to separate service
class ValidationService:
    def __init__(self, user_repo, post_repo):
        self.user_repo = user_repo
        self.post_repo = post_repo

class UserService:
    def __init__(self, user_repo, validation_service):
        self.user_repo = user_repo
        self.validation_service = validation_service

class PostService:
    def __init__(self, post_repo, validation_service):
        self.post_repo = post_repo
        self.validation_service = validation_service
```

---

## 12.5 Transaction Management

### Service-Level Transactions

```python
class PostService:
    def __init__(
        self,
        post_repo: IPostRepository,
        tag_repo: ITagRepository,
        db: Session
    ):
        self.post_repo = post_repo
        self.tag_repo = tag_repo
        self.db = db
    
    async def create_post_with_tags(
        self,
        post_data: PostCreate,
        tag_names: List[str]
    ) -> Post:
        """Create post and tags in single transaction"""
        try:
            # Start transaction (implicit with SQLAlchemy)
            
            # Create post
            post = Post(**post_data.dict())
            post = await self.post_repo.create(post)
            
            # Create or get tags
            tags = []
            for tag_name in tag_names:
                tag = await self.tag_repo.get_by_name(tag_name)
                if not tag:
                    tag = Tag(tag_id=str(uuid4()), name=tag_name)
                    tag = await self.tag_repo.create(tag)
                tags.append(tag)
            
            # Associate tags with post
            post.tags = tags
            await self.post_repo.update(post)
            
            # Commit transaction
            self.db.commit()
            
            return post
        
        except Exception as e:
            # Rollback on error
            self.db.rollback()
            raise
```

### Using Unit of Work

```python
class PostService:
    def __init__(self, uow: IUnitOfWork):
        self.uow = uow
    
    async def create_post_with_tags(
        self,
        post_data: PostCreate,
        tag_names: List[str]
    ) -> Post:
        """Create post and tags using Unit of Work"""
        async with self.uow:
            # Create post
            post = Post(**post_data.dict())
            post = await self.uow.posts.create(post)
            
            # Create tags
            tags = []
            for tag_name in tag_names:
                tag = Tag(tag_id=str(uuid4()), name=tag_name)
                tag = await self.uow.tags.create(tag)
                tags.append(tag)
            
            post.tags = tags
            
            # Commit (or auto-rollback on exception)
            await self.uow.commit()
            
            return post
```

---

## 12.6 Error Handling in Services

### Service-Level Exceptions

```python
# Custom exceptions
class UserNotFoundError(Exception):
    pass

class EmailAlreadyExistsError(Exception):
    pass

class InvalidCredentialsError(Exception):
    pass

class UserService:
    async def create_user(self, user_data: UserCreate) -> User:
        # Check email exists
        if await self.user_repo.get_by_email(user_data.email):
            raise EmailAlreadyExistsError(f"Email {user_data.email} already exists")
        
        # Create user
        user = await self.user_repo.create(User(**user_data.dict()))
        return user
    
    async def get_user(self, user_id: str) -> User:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise UserNotFoundError(f"User {user_id} not found")
        return user

# Handle in controller
@app.post("/users")
async def create_user(
    user_data: UserCreate,
    user_service: UserService = Depends(get_user_service)
):
    try:
        user = await user_service.create_user(user_data)
        return user
    except EmailAlreadyExistsError as e:
        raise HTTPException(status_code=409, detail=str(e))
```

---

## 12.7 PHTN's Service Architecture

### Service Organization

```
services/
├── __init__.py
├── user_service.py
├── tenant_service.py
├── team_service.py
├── project_service.py
├── agent_service.py
├── auth_service.py
├── permission_service.py
└── langflow_service.py
```

### Team Service Example

```python
class TeamService:
    """Team management service"""
    
    def __init__(
        self,
        team_repo: ITeamRepository,
        user_repo: IUserRepository,
        domain_repo: IDomainRepository,
        permission_service: PermissionService,
        audit_service: AuditService
    ):
        self.team_repo = team_repo
        self.user_repo = user_repo
        self.domain_repo = domain_repo
        self.permission_service = permission_service
        self.audit_service = audit_service
    
    async def create_team(
        self,
        team_data: TeamCreate,
        domain_id: str,
        creator_id: str
    ) -> Team:
        """Create new team"""
        # Verify domain exists
        domain = await self.domain_repo.get_by_id(domain_id)
        if not domain:
            raise DomainNotFoundError()
        
        # Check permission
        if not await self.permission_service.has_permission(
            creator_id,
            "team:create",
            domain.tenant_id
        ):
            raise PermissionDeniedError()
        
        # Create team
        team = Team(
            team_id=str(uuid4()),
            domain_id=domain_id,
            tenant_id=domain.tenant_id,
            **team_data.dict()
        )
        team = await self.team_repo.create(team)
        
        # Add creator as team lead
        await self.add_member(team.team_id, creator_id, "team_lead")
        
        # Log
        await self.audit_service.log(
            action="team.created",
            resource_type="team",
            resource_id=team.team_id,
            user_id=creator_id
        )
        
        return team
    
    async def add_member(
        self,
        team_id: str,
        user_id: str,
        role: str
    ):
        """Add member to team"""
        team = await self.team_repo.get_by_id(team_id)
        user = await self.user_repo.get_by_id(user_id)
        
        if not team or not user:
            raise ValueError("Team or user not found")
        
        # Add user to team
        await self.team_repo.add_member(team_id, user_id, role)
        
        # Log
        await self.audit_service.log(
            action="team.member_added",
            resource_type="team",
            resource_id=team_id,
            details={"user_id": user_id, "role": role}
        )
```

---

## 12.8 Hands-On Projects

### Project 12.1: Refactor to Services
Take existing API and refactor to use service layer.

### Project 12.2: E-Commerce Services
Order, payment, inventory services with transactions.

### Project 12.3: Testing Services
Unit tests for services with mocked repositories.

### Project 12.4: Service Orchestration
Complex workflow using multiple services.

---

## 12.9 Key Takeaways

✅ **Service layer contains business logic**  
✅ **Controllers stay thin - just call services**  
✅ **Services orchestrate repositories and other services**  
✅ **Use dependency injection for service composition**  
✅ **Services manage transactions**  
✅ **Throw domain exceptions, handle in controllers**  
✅ **PHTN organizes all logic in services**  

---

## What's Next?

In **Chapter 13: Middleware Architecture**, you'll learn:
- Request/response processing
- Cross-cutting concerns
- Custom middleware
- Middleware ordering
- PHTN's middleware stack

**Continue to:** `book/chapters/13_middleware_architecture.md`

---

**End of Chapter 12**

Total Pages: ~40
