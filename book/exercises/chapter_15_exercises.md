# Chapter 15 Exercises: JWT Tokens - Deep Dive

Practice problems with solutions for Chapter 15.

---

## Exercise 1: Token Creation (Easy)

**Task:** Create a function that generates a JWT token with custom claims.

**Requirements:**
- Include user_id, email, and role
- 30-minute expiration
- Use HS256 algorithm

<details>
<summary>Solution</summary>

```python
import jwt
from datetime import datetime, timedelta

SECRET_KEY = "your-secret-key"

def create_token(user_id: str, email: str, role: str) -> str:
    payload = {
        "sub": user_id,
        "email": email,
        "role": role,
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(minutes=30)
    }
    
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

# Test
token = create_token("user-123", "test@example.com", "admin")
print(token)
```
</details>

---

## Exercise 2: Token Verification (Easy)

**Task:** Create a function that verifies a JWT token and handles errors.

**Requirements:**
- Verify signature
- Check expiration
- Return payload on success
- Raise specific exceptions for different errors

<details>
<summary>Solution</summary>

```python
class TokenExpiredError(Exception):
    pass

class TokenInvalidError(Exception):
    pass

def verify_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload
    
    except jwt.ExpiredSignatureError:
        raise TokenExpiredError("Token has expired")
    
    except jwt.InvalidTokenError as e:
        raise TokenInvalidError(f"Invalid token: {e}")

# Test
try:
    payload = verify_token(token)
    print(f"User ID: {payload['sub']}")
except TokenExpiredError:
    print("Please login again")
except TokenInvalidError as e:
    print(f"Error: {e}")
```
</details>

---

## Exercise 3: Access + Refresh Tokens (Medium)

**Task:** Implement access and refresh token pattern.

**Requirements:**
- Access token: 15 minutes
- Refresh token: 7 days
- Different token types in payload
- Create both with single function

<details>
<summary>Solution</summary>

```python
from pydantic import BaseModel

class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

def create_token_pair(user_id: str, email: str) -> TokenPair:
    """Create access and refresh tokens"""
    now = datetime.utcnow()
    
    # Access token (15 min)
    access_payload = {
        "sub": user_id,
        "email": email,
        "token_type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=15)
    }
    access_token = jwt.encode(access_payload, SECRET_KEY, algorithm="HS256")
    
    # Refresh token (7 days)
    refresh_payload = {
        "sub": user_id,
        "token_type": "refresh",
        "iat": now,
        "exp": now + timedelta(days=7)
    }
    refresh_token = jwt.encode(refresh_payload, SECRET_KEY, algorithm="HS256")
    
    return TokenPair(
        access_token=access_token,
        refresh_token=refresh_token
    )

# Test
tokens = create_token_pair("user-123", "test@example.com")
print(f"Access: {tokens.access_token[:20]}...")
print(f"Refresh: {tokens.refresh_token[:20]}...")
```
</details>

---

## Exercise 4: Token Blacklist (Medium)

**Task:** Implement token revocation using Redis blacklist.

**Requirements:**
- Store revoked token IDs in Redis
- Check blacklist before accepting token
- Auto-expire blacklist entries

<details>
<summary>Solution</summary>

```python
import redis
import uuid

redis_client = redis.Redis(host='localhost', port=6379)

def create_token_with_jti(user_id: str, email: str) -> str:
    """Create token with unique JTI"""
    now = datetime.utcnow()
    exp = now + timedelta(minutes=15)
    
    payload = {
        "sub": user_id,
        "email": email,
        "jti": str(uuid.uuid4()),  # Unique token ID
        "iat": now,
        "exp": exp
    }
    
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

def revoke_token(token: str):
    """Add token to blacklist"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        jti = payload["jti"]
        exp = payload["exp"]
        
        # Calculate TTL (how long to keep in blacklist)
        ttl = exp - int(datetime.utcnow().timestamp())
        
        if ttl > 0:
            # Add to Redis with expiration
            redis_client.setex(f"blacklist:{jti}", ttl, "1")
            print(f"Token {jti} revoked for {ttl} seconds")
    
    except jwt.InvalidTokenError:
        pass

def is_token_revoked(token: str) -> bool:
    """Check if token is blacklisted"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        jti = payload["jti"]
        return redis_client.exists(f"blacklist:{jti}") > 0
    except:
        return True  # Treat invalid tokens as revoked

# Test
token = create_token_with_jti("user-123", "test@example.com")
print(f"Token created: {is_token_revoked(token)}")  # False

revoke_token(token)
print(f"After revocation: {is_token_revoked(token)}")  # True
```
</details>

---

## Exercise 5: Token Refresh Endpoint (Hard)

**Task:** Create a complete refresh token endpoint.

**Requirements:**
- Accept refresh token
- Verify it's a refresh token
- Check not revoked
- Create new token pair
- Return new tokens

<details>
<summary>Solution</summary>

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class RefreshRequest(BaseModel):
    refresh_token: str

def verify_refresh_token(token: str) -> dict:
    """Verify refresh token specifically"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        
        # Verify token type
        if payload.get("token_type") != "refresh":
            raise TokenInvalidError("Not a refresh token")
        
        # Check blacklist
        if is_token_revoked(token):
            raise TokenInvalidError("Token has been revoked")
        
        return payload
    
    except jwt.ExpiredSignatureError:
        raise TokenExpiredError("Refresh token expired")
    
    except jwt.InvalidTokenError as e:
        raise TokenInvalidError(f"Invalid token: {e}")

@app.post("/refresh", response_model=TokenPair)
async def refresh_tokens(request: RefreshRequest):
    """Refresh access token using refresh token"""
    try:
        # Verify refresh token
        payload = verify_refresh_token(request.refresh_token)
        user_id = payload["sub"]
        
        # In production: get user from database to get latest info
        # user = await get_user(user_id)
        email = "test@example.com"  # Simulated
        
        # Create new token pair
        tokens = create_token_pair(user_id, email)
        
        return tokens
    
    except TokenExpiredError:
        raise HTTPException(
            status_code=401,
            detail="Refresh token expired. Please login again."
        )
    
    except TokenInvalidError as e:
        raise HTTPException(status_code=401, detail=str(e))
```
</details>

---

## Exercise 6: Security Headers (Medium)

**Task:** Extract and validate JWT from different header formats.

**Requirements:**
- Support "Bearer {token}" format
- Support custom "X-Auth-Token" header
- Validate format before decoding
- Return helpful error messages

<details>
<summary>Solution</summary>

```python
from fastapi import Header, HTTPException

def extract_token_from_bearer(authorization: str = Header(...)) -> str:
    """Extract token from Authorization header"""
    if not authorization:
        raise HTTPException(
            status_code=401,
            detail="Missing Authorization header"
        )
    
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid authorization format. Use: Bearer {token}"
        )
    
    return authorization.replace("Bearer ", "")

def extract_token_from_custom(x_auth_token: str = Header(...)) -> str:
    """Extract token from custom header"""
    if not x_auth_token:
        raise HTTPException(
            status_code=401,
            detail="Missing X-Auth-Token header"
        )
    
    return x_auth_token

@app.get("/profile")
async def get_profile(authorization: str = Header(...)):
    """Get user profile using Bearer token"""
    token = extract_token_from_bearer(authorization)
    
    try:
        payload = verify_token(token)
        return {"user_id": payload["sub"], "email": payload["email"]}
    except TokenExpiredError:
        raise HTTPException(status_code=401, detail="Token expired")
    except TokenInvalidError:
        raise HTTPException(status_code=401, detail="Invalid token")
```
</details>

---

## Challenge Exercise: Complete Auth Flow (Expert)

**Task:** Implement complete authentication flow with all features.

**Requirements:**
- Login returns access + refresh tokens
- Refresh endpoint
- Logout (revoke tokens)
- Token validation middleware
- Token rotation on refresh

<details>
<summary>Solution</summary>

```python
from fastapi import Depends
from typing import Optional

# Login
@app.post("/login", response_model=TokenPair)
async def login(email: str, password: str):
    # Verify credentials (simulated)
    if email != "test@example.com" or password != "password":
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create token pair
    tokens = create_token_pair("user-123", email)
    return tokens

# Refresh
@app.post("/refresh", response_model=TokenPair)
async def refresh(request: RefreshRequest):
    payload = verify_refresh_token(request.refresh_token)
    
    # Revoke old refresh token (token rotation)
    revoke_token(request.refresh_token)
    
    # Create new pair
    tokens = create_token_pair(payload["sub"], "test@example.com")
    return tokens

# Logout
@app.post("/logout")
async def logout(
    authorization: str = Header(...),
    refresh_token: Optional[str] = None
):
    # Revoke access token
    access_token = extract_token_from_bearer(authorization)
    revoke_token(access_token)
    
    # Revoke refresh token if provided
    if refresh_token:
        revoke_token(refresh_token)
    
    return {"message": "Logged out successfully"}

# Protected endpoint
async def get_current_user(authorization: str = Header(...)) -> dict:
    """Middleware to get current user from token"""
    token = extract_token_from_bearer(authorization)
    
    if is_token_revoked(token):
        raise HTTPException(status_code=401, detail="Token revoked")
    
    try:
        payload = verify_token(token)
        return payload
    except TokenExpiredError:
        raise HTTPException(status_code=401, detail="Token expired")
    except TokenInvalidError:
        raise HTTPException(status_code=401, detail="Invalid token")

@app.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    return current_user
```
</details>

---

**Total Exercises: 7 (2 Easy, 3 Medium, 2 Hard)**

Master JWT authentication with these exercises!
