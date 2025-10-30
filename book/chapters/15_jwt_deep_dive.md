# Chapter 15: JWT Tokens - Deep Dive

**Chapter Goal:** Master JWT tokens for secure, stateless authentication - the foundation of PHTN's auth system.

**Time to Complete:** 1-2 weeks  
**Hands-On Projects:** 6  
**Exercises:** 18  

---

## Table of Contents
15.1 JWT Fundamentals  
15.2 JWT Structure Deep Dive  
15.3 Token Generation  
15.4 Token Verification  
15.5 Access vs Refresh Tokens  
15.6 Token Revocation Strategies  
15.7 JWT Security Best Practices  
15.8 PHTN's JWT Implementation  
15.9 Hands-On Projects  
15.10 Key Takeaways  

---

## 15.1 JWT Fundamentals

### What is JWT?

**JWT (JSON Web Token)** = Compact, URL-safe token for authentication

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c
```

**Three parts separated by dots (.):**
1. **Header**: Algorithm and token type
2. **Payload**: Claims (data)
3. **Signature**: Verification

### JWT vs Session Tokens

| Feature | JWT | Session Token |
|---------|-----|---------------|
| **Storage** | Client-side | Server-side |
| **Scalability** | Excellent (stateless) | Poor (needs shared store) |
| **Size** | Large (~200+ bytes) | Small (~32 bytes) |
| **Revocation** | Difficult | Easy |
| **Security** | Depends on secret | Depends on storage |
| **Best For** | Microservices, APIs | Monoliths |

**PHTN uses JWT** because it's stateless and scales across services.

---

## 15.2 JWT Structure Deep Dive

### Header

```json
{
  "alg": "HS256",
  "typ": "JWT"
}
```

**Algorithms:**
- **HS256**: HMAC with SHA-256 (symmetric, shared secret)
- **RS256**: RSA with SHA-256 (asymmetric, public/private key)
- **ES256**: ECDSA with SHA-256 (asymmetric, elliptic curve)

### Payload (Claims)

```json
{
  "sub": "user-123",           // Subject (user ID)
  "email": "john@example.com", // Custom claim
  "tenant_id": "tenant-456",   // Custom claim
  "roles": ["admin", "user"],  // Custom claim
  "iat": 1516239022,           // Issued At
  "exp": 1516242622,           // Expiration (1 hour later)
  "nbf": 1516239022,           // Not Before
  "jti": "abc-123"             // JWT ID (unique identifier)
}
```

**Standard Claims:**
- `iss` (issuer): Who created the token
- `sub` (subject): Who the token is about (user ID)
- `aud` (audience): Who should accept the token
- `exp` (expiration): When token expires (Unix timestamp)
- `iat` (issued at): When token was created
- `nbf` (not before): Token not valid before this time
- `jti` (JWT ID): Unique identifier for the token

**Custom Claims:**
- `email`, `name`, `tenant_id`, `roles`, etc.

### Signature

```
HMACSHA256(
  base64UrlEncode(header) + "." + base64UrlEncode(payload),
  secret
)
```

**Purpose:** Ensure token hasn't been tampered with

---

## 15.3 Token Generation

### Basic JWT Generation

```python
import jwt
from datetime import datetime, timedelta

SECRET_KEY = "your-secret-key-keep-this-safe"
ALGORITHM = "HS256"

def create_access_token(user_id: str, email: str) -> str:
    """Create JWT access token"""
    payload = {
        "sub": user_id,
        "email": email,
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(minutes=15)
    }
    
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token

# Usage
token = create_access_token("user-123", "john@example.com")
print(token)
# eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### Production Token Generation

```python
import jwt
from datetime import datetime, timedelta
from typing import Dict, Optional
import uuid

class TokenService:
    """Production-grade token service"""
    
    def __init__(self, secret_key: str, algorithm: str = "HS256"):
        self.secret_key = secret_key
        self.algorithm = algorithm
    
    def create_access_token(
        self,
        user_id: str,
        email: str,
        tenant_id: str,
        roles: list,
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """Create access token with custom claims"""
        if expires_delta is None:
            expires_delta = timedelta(minutes=15)
        
        now = datetime.utcnow()
        payload = {
            # Standard claims
            "sub": user_id,
            "iat": now,
            "exp": now + expires_delta,
            "jti": str(uuid.uuid4()),  # Unique token ID
            
            # Custom claims
            "email": email,
            "tenant_id": tenant_id,
            "roles": roles,
            "token_type": "access"
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def create_refresh_token(
        self,
        user_id: str,
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """Create refresh token (minimal claims)"""
        if expires_delta is None:
            expires_delta = timedelta(days=7)
        
        now = datetime.utcnow()
        payload = {
            "sub": user_id,
            "iat": now,
            "exp": now + expires_delta,
            "jti": str(uuid.uuid4()),
            "token_type": "refresh"
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)

# Usage
token_service = TokenService(SECRET_KEY)

access_token = token_service.create_access_token(
    user_id="user-123",
    email="john@example.com",
    tenant_id="tenant-456",
    roles=["admin", "user"]
)

refresh_token = token_service.create_refresh_token(user_id="user-123")
```

---

## 15.4 Token Verification

### Basic Verification

```python
def verify_token(token: str) -> Dict:
    """Verify and decode JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise ValueError("Token expired")
    except jwt.InvalidTokenError:
        raise ValueError("Invalid token")

# Usage
try:
    payload = verify_token(token)
    print(f"User ID: {payload['sub']}")
    print(f"Email: {payload['email']}")
except ValueError as e:
    print(f"Error: {e}")
```

### Production Verification

```python
from typing import Optional

class TokenVerificationError(Exception):
    pass

class TokenExpiredError(TokenVerificationError):
    pass

class TokenService:
    # ... (previous methods)
    
    def verify_access_token(self, token: str) -> Dict:
        """Verify access token"""
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )
            
            # Verify token type
            if payload.get("token_type") != "access":
                raise TokenVerificationError("Not an access token")
            
            return payload
        
        except jwt.ExpiredSignatureError:
            raise TokenExpiredError("Token expired")
        
        except jwt.InvalidTokenError as e:
            raise TokenVerificationError(f"Invalid token: {e}")
    
    def verify_refresh_token(self, token: str) -> Dict:
        """Verify refresh token"""
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )
            
            # Verify token type
            if payload.get("token_type") != "refresh":
                raise TokenVerificationError("Not a refresh token")
            
            return payload
        
        except jwt.ExpiredSignatureError:
            raise TokenExpiredError("Refresh token expired")
        
        except jwt.InvalidTokenError as e:
            raise TokenVerificationError(f"Invalid token: {e}")
    
    def get_user_id(self, token: str) -> str:
        """Extract user ID from token"""
        payload = self.verify_access_token(token)
        return payload["sub"]
    
    def get_tenant_id(self, token: str) -> Optional[str]:
        """Extract tenant ID from token"""
        payload = self.verify_access_token(token)
        return payload.get("tenant_id")
```

### FastAPI Dependency

```python
from fastapi import Depends, HTTPException, Header

async def get_current_user_id(
    authorization: str = Header(...)
) -> str:
    """Extract user ID from JWT token"""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization format")
    
    token = authorization.replace("Bearer ", "")
    
    try:
        token_service = TokenService(SECRET_KEY)
        payload = token_service.verify_access_token(token)
        return payload["sub"]
    
    except TokenExpiredError:
        raise HTTPException(status_code=401, detail="Token expired")
    
    except TokenVerificationError as e:
        raise HTTPException(status_code=401, detail=str(e))

# Use in endpoints
@app.get("/profile")
async def get_profile(user_id: str = Depends(get_current_user_id)):
    return {"user_id": user_id}
```

---

## 15.5 Access vs Refresh Tokens

### The Pattern

```
1. User logs in
   ↓
2. Server returns:
   - Access token (short-lived: 15 min)
   - Refresh token (long-lived: 7 days)
   ↓
3. Client uses access token for API calls
   ↓
4. Access token expires
   ↓
5. Client uses refresh token to get new access token
   ↓
6. Repeat
```

### Implementation

```python
from pydantic import BaseModel

class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class TokenService:
    # ... (previous methods)
    
    def create_token_pair(
        self,
        user_id: str,
        email: str,
        tenant_id: str,
        roles: list
    ) -> TokenPair:
        """Create access and refresh tokens"""
        access_token = self.create_access_token(
            user_id=user_id,
            email=email,
            tenant_id=tenant_id,
            roles=roles,
            expires_delta=timedelta(minutes=15)
        )
        
        refresh_token = self.create_refresh_token(
            user_id=user_id,
            expires_delta=timedelta(days=7)
        )
        
        return TokenPair(
            access_token=access_token,
            refresh_token=refresh_token
        )

# Login endpoint
@app.post("/login", response_model=TokenPair)
async def login(credentials: LoginRequest):
    # Authenticate user
    user = await authenticate_user(credentials.email, credentials.password)
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create tokens
    token_service = TokenService(SECRET_KEY)
    tokens = token_service.create_token_pair(
        user_id=user.user_id,
        email=user.email,
        tenant_id=user.tenant_id,
        roles=user.roles
    )
    
    return tokens

# Refresh endpoint
@app.post("/refresh", response_model=TokenPair)
async def refresh_tokens(refresh_token: str):
    token_service = TokenService(SECRET_KEY)
    
    try:
        # Verify refresh token
        payload = token_service.verify_refresh_token(refresh_token)
        user_id = payload["sub"]
        
        # Get user from database
        user = await get_user(user_id)
        
        # Create new token pair
        tokens = token_service.create_token_pair(
            user_id=user.user_id,
            email=user.email,
            tenant_id=user.tenant_id,
            roles=user.roles
        )
        
        return tokens
    
    except TokenExpiredError:
        raise HTTPException(status_code=401, detail="Refresh token expired - please log in")
    
    except TokenVerificationError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
```

---

## 15.6 Token Revocation Strategies

### Problem: JWTs Can't Be Revoked

Once issued, a JWT is valid until it expires. You can't invalidate it.

### Solution 1: Token Blacklist

```python
import redis

redis_client = redis.Redis()

class TokenService:
    # ... (previous methods)
    
    def revoke_token(self, token: str):
        """Add token to blacklist"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            jti = payload["jti"]  # Unique token ID
            exp = payload["exp"]  # Expiration
            
            # Calculate TTL (how long to keep in blacklist)
            ttl = exp - int(datetime.utcnow().timestamp())
            
            if ttl > 0:
                # Add to Redis with expiration
                redis_client.setex(f"blacklist:{jti}", ttl, "1")
        
        except jwt.InvalidTokenError:
            pass
    
    def is_token_revoked(self, token: str) -> bool:
        """Check if token is blacklisted"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            jti = payload["jti"]
            return redis_client.exists(f"blacklist:{jti}")
        except:
            return True

# Use in dependency
async def get_current_user_id_with_revocation(
    authorization: str = Header(...)
) -> str:
    token = authorization.replace("Bearer ", "")
    token_service = TokenService(SECRET_KEY)
    
    # Check if revoked
    if token_service.is_token_revoked(token):
        raise HTTPException(status_code=401, detail="Token revoked")
    
    # Verify token
    payload = token_service.verify_access_token(token)
    return payload["sub"]
```

### Solution 2: Token Version

```python
# Add version to user table
class User(Base):
    __tablename__ = "users"
    user_id = Column(String, primary_key=True)
    email = Column(String)
    token_version = Column(Integer, default=0)  # Increment to invalidate all tokens

# Include version in token
def create_access_token(user: User) -> str:
    payload = {
        "sub": user.user_id,
        "email": user.email,
        "token_version": user.token_version,  # Include version
        "exp": datetime.utcnow() + timedelta(minutes=15)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

# Verify version matches
async def verify_token_version(token: str, db: Session):
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    user = db.query(User).filter(User.user_id == payload["sub"]).first()
    
    if user.token_version != payload["token_version"]:
        raise HTTPException(status_code=401, detail="Token invalidated")
    
    return user

# Revoke all user tokens
async def logout_all_devices(user_id: str, db: Session):
    user = db.query(User).filter(User.user_id == user_id).first()
    user.token_version += 1  # Invalidates all existing tokens
    db.commit()
```

---

## 15.7 JWT Security Best Practices

### 1. Use Strong Secrets

```python
import secrets

# Generate strong secret
SECRET_KEY = secrets.token_urlsafe(32)  # 256-bit key
# Save this in environment variable, not in code!
```

### 2. Short Expiration Times

```python
# Access token: 15 minutes
access_expires = timedelta(minutes=15)

# Refresh token: 7 days
refresh_expires = timedelta(days=7)
```

### 3. HTTPS Only

```python
# Never send JWT over HTTP!
# Always use HTTPS in production

# Set secure cookie flag
response.set_cookie(
    key="refresh_token",
    value=refresh_token,
    httponly=True,  # Can't access via JavaScript
    secure=True,    # HTTPS only
    samesite="strict"
)
```

### 4. Validate All Claims

```python
def verify_token_strict(token: str, audience: str) -> Dict:
    """Strict token verification"""
    payload = jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM],
        audience=audience,  # Verify audience
        options={
            "verify_exp": True,  # Verify expiration
            "verify_iat": True,  # Verify issued at
            "verify_nbf": True,  # Verify not before
        }
    )
    return payload
```

### 5. Don't Store Sensitive Data

```python
# ❌ Bad: Sensitive data in JWT
payload = {
    "sub": user_id,
    "password_hash": "...",  # Never!
    "credit_card": "...",    # Never!
    "ssn": "..."             # Never!
}

# ✅ Good: Only non-sensitive data
payload = {
    "sub": user_id,
    "email": email,
    "roles": ["user"]
}
```

---

## 15.8 PHTN's JWT Implementation

### Complete Implementation

```python
from datetime import datetime, timedelta
from typing import Dict, Optional
import jwt
import uuid
import redis

class PHTNTokenService:
    """PHTN's complete token service"""
    
    def __init__(
        self,
        secret_key: str,
        algorithm: str = "HS256",
        redis_client: Optional[redis.Redis] = None
    ):
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.redis = redis_client
    
    def create_access_token(
        self,
        user_id: str,
        email: str,
        tenant_id: str,
        tenant_group_id: str,
        domain_id: Optional[str],
        team_id: Optional[str],
        roles: list,
        permissions: list
    ) -> str:
        """Create PHTN access token with hierarchy context"""
        now = datetime.utcnow()
        payload = {
            # Standard claims
            "sub": user_id,
            "iat": now,
            "exp": now + timedelta(minutes=15),
            "jti": str(uuid.uuid4()),
            "iss": "phtn-platform",
            "aud": "phtn-api",
            
            # User info
            "email": email,
            
            # Hierarchy context
            "tenant_id": tenant_id,
            "tenant_group_id": tenant_group_id,
            "domain_id": domain_id,
            "team_id": team_id,
            
            # Authorization
            "roles": roles,
            "permissions": permissions,  # Cached permissions
            
            # Token type
            "token_type": "access"
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def verify_and_extract(self, token: str) -> Dict:
        """Verify token and extract all claims"""
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm],
                audience="phtn-api"
            )
            
            # Check blacklist if Redis available
            if self.redis and self.is_blacklisted(payload["jti"]):
                raise TokenVerificationError("Token revoked")
            
            return payload
        
        except jwt.ExpiredSignatureError:
            raise TokenExpiredError("Token expired")
        
        except jwt.InvalidTokenError as e:
            raise TokenVerificationError(f"Invalid token: {e}")
    
    def blacklist_token(self, token: str):
        """Revoke token by adding to blacklist"""
        if not self.redis:
            return
        
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            jti = payload["jti"]
            exp = payload["exp"]
            ttl = exp - int(datetime.utcnow().timestamp())
            
            if ttl > 0:
                self.redis.setex(f"phtn:blacklist:{jti}", ttl, "1")
        except:
            pass
    
    def is_blacklisted(self, jti: str) -> bool:
        """Check if token ID is blacklisted"""
        if not self.redis:
            return False
        return self.redis.exists(f"phtn:blacklist:{jti}")
```

---

## 15.9 Hands-On Projects

### Project 15.1: Complete Auth System
Build login/logout/refresh with JWT.

### Project 15.2: Token Blacklist
Implement token revocation with Redis.

### Project 15.3: Multi-Device Management
Track and revoke tokens per device.

### Project 15.4: OAuth + JWT
Combine OAuth with JWT tokens.

### Project 15.5: Token Analytics
Track token usage and security metrics.

### Project 15.6: JWT Testing Suite
Comprehensive tests for token security.

---

## 15.10 Key Takeaways

✅ **JWT = Header + Payload + Signature**  
✅ **Access tokens: short-lived (15 min)**  
✅ **Refresh tokens: long-lived (7 days)**  
✅ **Include `jti` for revocation support**  
✅ **Use blacklist or version for revocation**  
✅ **Store secret key securely (env variable)**  
✅ **HTTPS only in production**  
✅ **Don't store sensitive data in JWT**  
✅ **PHTN includes hierarchy context in tokens**  

---

## What's Next?

In **Chapter 16: Password Security**, you'll learn:
- Password hashing with bcrypt
- Salt and pepper
- Password strength validation
- Password reset flows
- Account security best practices

**Continue to:** `book/chapters/16_password_security.md`

---

**End of Chapter 15**

Total Pages: ~50
