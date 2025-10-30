# Chapter 4: Authentication - Proving Who You Are

**Chapter Goal:** Master authentication systems from passwords to OAuth, including what PHTN middleware uses.

**Time to Complete:** 1-2 weeks  
**Hands-On Projects:** 6  
**Exercises:** 20  

---

## Table of Contents
4.1 Authentication vs Authorization  
4.2 Session-Based Authentication  
4.3 Token-Based Authentication  
4.4 Password Security Best Practices  
4.5 Hashing with bcrypt  
4.6 JWT Tokens (JSON Web Tokens)  
4.7 OAuth 2.0 and Social Login  
4.8 Multi-Factor Authentication (MFA)  
4.9 Account Security Features  
4.10 Building Authentication in FastAPI  
4.11 Hands-On Projects  
4.12 Common Mistakes  
4.13 Key Takeaways  

---

## 4.1 Authentication vs Authorization

### The Bouncer Analogy

Imagine a nightclub:

**Authentication** = Checking your ID at the door
- "Are you who you say you are?"
- Bouncer checks your driver's license
- You prove your identity

**Authorization** = Checking if you can enter VIP section
- "What are you allowed to do?"
- Even with valid ID, you might not have VIP access
- Permissions and roles matter

### In Technical Terms

**Authentication (AuthN):**
```
User claims: "I am john@example.com"
System asks: "Prove it!"
User provides: Password
System verifies: Password matches stored hash?
Result: "Yes, you are john@example.com" or "No, wrong password"
```

**Authorization (AuthZ):**
```
User (authenticated as john@example.com) requests: "Delete user 456"
System asks: "Does john@example.com have permission to delete users?"
System checks: Roles and permissions
Result: "Yes, allowed" or "No, forbidden"
```

### Visual Comparison

```
┌─────────────────────────────────────────┐
│           HTTP Request                  │
│  DELETE /users/456                      │
│  Authorization: Bearer <token>          │
└────────────┬────────────────────────────┘
             │
             ▼
┌────────────────────────────────────────┐
│        AUTHENTICATION                  │
│  "Who are you?"                        │
│  → Verify token                        │
│  → Extract user ID                     │
│  Result: john@example.com              │
└────────────┬───────────────────────────┘
             │
             ▼
┌────────────────────────────────────────┐
│        AUTHORIZATION                   │
│  "What can you do?"                    │
│  → Check user roles                    │
│  → Check permissions                   │
│  Result: Has CAN_DELETE_USERS? Yes/No  │
└────────────┬───────────────────────────┘
             │
             ▼
        Execute or Deny
```

### Key Differences

| Aspect | Authentication | Authorization |
|--------|----------------|---------------|
| **Question** | Who are you? | What can you do? |
| **Input** | Credentials (password, token) | User identity + permissions |
| **Output** | User identity | Allow/Deny |
| **Happens** | Once (login) | Every request |
| **Analogy** | ID check | Access control |
| **HTTP Code (fail)** | 401 Unauthorized | 403 Forbidden |

---

## 4.2 Session-Based Authentication

### How It Works

```
1. User logs in with username/password
2. Server creates a session
3. Server sends session ID to client (cookie)
4. Client includes session ID in future requests
5. Server looks up session to identify user
```

### The Process

**Step 1: Login**
```http
POST /login HTTP/1.1
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "secret123"
}
```

**Step 2: Server Response**
```http
HTTP/1.1 200 OK
Set-Cookie: session_id=abc123xyz; HttpOnly; Secure; SameSite=Strict

{
  "message": "Login successful"
}
```

**Step 3: Future Requests**
```http
GET /profile HTTP/1.1
Cookie: session_id=abc123xyz
```

**Step 4: Server Lookup**
```python
# Server looks up session
session_id = request.cookies.get('session_id')
session = sessions_db.get(session_id)  # {user_id: 123, expires: ...}
user = users_db.get(session['user_id'])
```

### Implementation in FastAPI

```python
from fastapi import FastAPI, HTTPException, Response, Cookie
from pydantic import BaseModel
import secrets
from datetime import datetime, timedelta
from typing import Optional

app = FastAPI()

# In-memory session storage (use Redis in production!)
sessions = {}
users_db = {
    "john@example.com": {
        "password_hash": "hashed_password_here",
        "user_id": "123",
        "name": "John Doe"
    }
}

class LoginRequest(BaseModel):
    email: str
    password: str

@app.post("/login")
def login(credentials: LoginRequest, response: Response):
    # Verify credentials
    user = users_db.get(credentials.email)
    if not user or not verify_password(credentials.password, user['password_hash']):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create session
    session_id = secrets.token_urlsafe(32)
    sessions[session_id] = {
        "user_id": user['user_id'],
        "email": credentials.email,
        "created_at": datetime.utcnow(),
        "expires_at": datetime.utcnow() + timedelta(hours=24)
    }
    
    # Set cookie
    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,  # JavaScript can't access
        secure=True,    # HTTPS only
        samesite="strict",  # CSRF protection
        max_age=86400   # 24 hours
    )
    
    return {"message": "Login successful"}

@app.get("/profile")
def get_profile(session_id: Optional[str] = Cookie(None)):
    # Verify session
    if not session_id or session_id not in sessions:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    session = sessions[session_id]
    
    # Check expiration
    if datetime.utcnow() > session['expires_at']:
        del sessions[session_id]
        raise HTTPException(status_code=401, detail="Session expired")
    
    # Get user
    user = users_db.get(session['email'])
    
    return {
        "user_id": user['user_id'],
        "email": session['email'],
        "name": user['name']
    }

@app.post("/logout")
def logout(response: Response, session_id: Optional[str] = Cookie(None)):
    if session_id and session_id in sessions:
        del sessions[session_id]
    
    # Clear cookie
    response.delete_cookie("session_id")
    
    return {"message": "Logged out"}
```

### Pros and Cons

**✅ Pros:**
- Server has full control (can revoke sessions)
- Easy to implement
- Session data can be stored server-side

**❌ Cons:**
- Doesn't scale well (session storage needed)
- CORS complications (cookies)
- Doesn't work well with mobile apps
- Server must store all sessions

---

## 4.3 Token-Based Authentication

### How It Works

```
1. User logs in
2. Server generates a token (JWT)
3. Server sends token to client
4. Client stores token (localStorage, memory)
5. Client sends token in Authorization header
6. Server verifies token (no database lookup needed!)
```

### The Process

**Step 1: Login**
```http
POST /login HTTP/1.1

{
  "email": "john@example.com",
  "password": "secret123"
}
```

**Step 2: Server Response**
```http
HTTP/1.1 200 OK

{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

**Step 3: Client Stores Token**
```javascript
localStorage.setItem('token', response.access_token);
```

**Step 4: Future Requests**
```http
GET /profile HTTP/1.1
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Step 5: Server Verifies Token**
```python
# Extract token
token = request.headers.get('Authorization').replace('Bearer ', '')

# Verify and decode (NO database lookup!)
payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
user_id = payload['user_id']
```

### Pros and Cons

**✅ Pros:**
- Stateless (no session storage)
- Scales horizontally (any server can verify)
- Works great with mobile apps
- No CORS issues
- Microservices-friendly

**❌ Cons:**
- Can't revoke tokens easily (until expiry)
- Tokens can be stolen (XSS attacks)
- Larger than session IDs

---

## 4.4 Password Security Best Practices

### ❌ NEVER Do This

**Storing Plain Text Passwords:**
```python
# ❌ NEVER!
users_db = {
    "john@example.com": "password123"
}
```

**Why it's bad:**
- Database breach = all passwords exposed
- Employees can see passwords
- Passwords leaked forever

### ✅ Always Do This

**Hash Passwords:**
```python
# ✅ ALWAYS!
users_db = {
    "john@example.com": "$2b$12$KIX..."  # Hashed password
}
```

### Password Hashing Principles

**1. One-Way Function**
```
"password123" → Hash → "a1b2c3d4e5f6..."
"a1b2c3d4e5f6..." → ??? → Can't get back to "password123"
```

**2. Same Input = Same Output**
```
hash("password123") = "a1b2c3d4e5f6..."
hash("password123") = "a1b2c3d4e5f6..." (always)
```

**3. Tiny Change = Completely Different Hash**
```
hash("password123") = "a1b2c3d4e5f6..."
hash("password124") = "z9y8x7w6v5u4..." (totally different)
```

### Password Validation Rules

```python
import re

def validate_password(password: str) -> tuple[bool, str]:
    """
    Validate password strength
    
    Returns: (is_valid, error_message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    
    if len(password) > 128:
        return False, "Password too long (max 128 characters)"
    
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain uppercase letter"
    
    if not re.search(r'[a-z]', password):
        return False, "Password must contain lowercase letter"
    
    if not re.search(r'[0-9]', password):
        return False, "Password must contain number"
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "Password must contain special character"
    
    # Check common passwords
    common_passwords = ["password", "12345678", "qwerty", "abc123"]
    if password.lower() in common_passwords:
        return False, "Password too common"
    
    return True, "Password valid"

# Usage
valid, msg = validate_password("Weak")
if not valid:
    print(msg)  # "Password must be at least 8 characters"
```

---

## 4.5 Hashing with bcrypt

### Why bcrypt?

**bcrypt** is specifically designed for password hashing:

✅ **Slow** - Takes time to hash (prevents brute force)  
✅ **Salted** - Adds random data (prevents rainbow tables)  
✅ **Adaptive** - Can increase difficulty over time  

### How bcrypt Works

**Salting:**
```
Password: "password123"
Salt: "a1b2c3d4e5f6" (random)
Combined: "password123a1b2c3d4e5f6"
Hashed: "$2b$12$a1b2c3d4e5f6...xyz"
```

Even same password = different hash (different salt each time):
```
hash("password123") = "$2b$12$salt1...hash1"
hash("password123") = "$2b$12$salt2...hash2"  # Different!
```

### bcrypt Cost Factor

The "cost" determines how slow hashing is:

```python
Cost 10 = 2^10 iterations ≈ 0.1 seconds
Cost 12 = 2^12 iterations ≈ 0.3 seconds (recommended)
Cost 14 = 2^14 iterations ≈ 1.0 seconds
Cost 16 = 2^16 iterations ≈ 4.0 seconds
```

**Recommendation: Use cost 12**

### Implementation

```python
import bcrypt

# Hash a password
def hash_password(password: str) -> str:
    """Hash password with bcrypt"""
    # Generate salt and hash
    salt = bcrypt.gensalt(rounds=12)  # Cost factor 12
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

# Verify a password
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )

# Example usage
password = "MySecurePassword123!"
hashed = hash_password(password)
print(hashed)
# $2b$12$KIXvCjQ9Y.../9uHN5X8VOeUIXJfW2

# Verify
print(verify_password("MySecurePassword123!", hashed))  # True
print(verify_password("WrongPassword", hashed))         # False
```

### Complete Registration Flow

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, validator
import bcrypt

app = FastAPI()

users_db = {}  # In production: use real database

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain uppercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain number')
        return v

@app.post("/register")
def register(user: RegisterRequest):
    # Check if user exists
    if user.email in users_db:
        raise HTTPException(
            status_code=409,
            detail="User already exists"
        )
    
    # Hash password
    hashed_password = bcrypt.hashpw(
        user.password.encode('utf-8'),
        bcrypt.gensalt(rounds=12)
    ).decode('utf-8')
    
    # Store user
    users_db[user.email] = {
        "email": user.email,
        "password_hash": hashed_password,
        "name": user.name,
        "user_id": str(uuid4())
    }
    
    return {
        "message": "User registered successfully",
        "user_id": users_db[user.email]['user_id']
    }

@app.post("/login")
def login(email: str, password: str):
    # Get user
    user = users_db.get(email)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Verify password
    if not bcrypt.checkpw(
        password.encode('utf-8'),
        user['password_hash'].encode('utf-8')
    ):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Generate token (we'll cover this in 4.6)
    token = create_jwt_token({"user_id": user['user_id']})
    
    return {
        "access_token": token,
        "token_type": "bearer"
    }
```

---

## 4.6 JWT Tokens (JSON Web Tokens)

**This is what PHTN middleware uses!**

### JWT Structure

A JWT has three parts separated by dots:

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoiMTIzIiwiZW1haWwiOiJqb2huQGV4YW1wbGUuY29tIn0.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c

├─────────── HEADER ────────────┤├────────── PAYLOAD ──────────┤├─────── SIGNATURE ───────┤
```

### Part 1: Header (Algorithm + Type)

```json
{
  "alg": "HS256",
  "typ": "JWT"
}
```

Base64 encoded: `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9`

### Part 2: Payload (Claims/Data)

```json
{
  "user_id": "123",
  "email": "john@example.com",
  "roles": ["user", "admin"],
  "exp": 1735516800,  // Expiration timestamp
  "iat": 1735430400   // Issued at timestamp
}
```

Base64 encoded: `eyJ1c2VyX2lkIjoiMTIzIi...`

### Part 3: Signature (Security)

```
HMACSHA256(
  base64UrlEncode(header) + "." +
  base64UrlEncode(payload),
  secret_key
)
```

**Important:** The signature proves the token hasn't been tampered with!

### Standard JWT Claims

| Claim | Name | Description |
|-------|------|-------------|
| `iss` | Issuer | Who created the token |
| `sub` | Subject | User ID |
| `aud` | Audience | Who should accept it |
| `exp` | Expiration | When it expires (timestamp) |
| `iat` | Issued At | When it was created |
| `nbf` | Not Before | Don't accept before this time |
| `jti` | JWT ID | Unique token ID |

### Creating JWTs in Python

```python
from jose import jwt
from datetime import datetime, timedelta
import os

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-this")
ALGORITHM = "HS256"

def create_jwt_token(data: dict, expires_delta: timedelta = None) -> str:
    """
    Create JWT token
    
    Args:
        data: Dict of claims to include
        expires_delta: How long until expiration (default: 24 hours)
    """
    to_encode = data.copy()
    
    # Set expiration
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=24)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow()
    })
    
    # Create token
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_jwt_token(token: str) -> dict:
    """
    Verify and decode JWT token
    
    Returns: Decoded payload
    Raises: JWTError if invalid
    """
    from jose import JWTError
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError as e:
        raise ValueError(f"Invalid token: {e}")

# Usage
token = create_jwt_token({
    "user_id": "123",
    "email": "john@example.com",
    "roles": ["user", "admin"]
})

print(token)
# eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# Verify
payload = verify_jwt_token(token)
print(payload)
# {'user_id': '123', 'email': 'john@example.com', ...}
```

### Complete JWT Auth in FastAPI

```python
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from pydantic import BaseModel
from datetime import datetime, timedelta
from typing import Optional

app = FastAPI()
security = HTTPBearer()

SECRET_KEY = "your-secret-key-change-this"
ALGORITHM = "HS256"

users_db = {}

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class LoginRequest(BaseModel):
    email: str
    password: str

def create_access_token(data: dict) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=24)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:
    """
    Dependency to get current authenticated user
    """
    token = credentials.credentials
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("user_id")
        
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        
        return payload
    
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )

@app.post("/login", response_model=Token)
def login(credentials: LoginRequest):
    """Login endpoint - returns JWT token"""
    # Verify credentials (simplified)
    user = users_db.get(credentials.email)
    if not user or not verify_password(credentials.password, user['password_hash']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Create token
    access_token = create_access_token({
        "user_id": user['user_id'],
        "email": user['email']
    })
    
    return {"access_token": access_token}

@app.get("/profile")
def get_profile(current_user: dict = Depends(get_current_user)):
    """Protected endpoint - requires valid JWT"""
    return {
        "user_id": current_user['user_id'],
        "email": current_user['email']
    }

@app.get("/admin")
def admin_only(current_user: dict = Depends(get_current_user)):
    """Admin-only endpoint"""
    if "admin" not in current_user.get("roles", []):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return {"message": "Welcome, admin!"}
```

### JWT Security Considerations

**✅ Do:**
- Use strong secret keys (256+ bits random)
- Set reasonable expiration times (15 min - 24 hours)
- Use HTTPS only
- Store tokens securely (not in localStorage if XSS risk)

**❌ Don't:**
- Put sensitive data in payload (it's Base64, not encrypted!)
- Use weak secret keys
- Set very long expiration times
- Send tokens over HTTP

---

## 4.7 OAuth 2.0 and Social Login

### What is OAuth 2.0?

**OAuth 2.0** lets users log in with existing accounts (Google, GitHub, Facebook) without sharing passwords.

### The Flow

```
1. User clicks "Login with Google"
2. Redirected to Google login page
3. User logs in to Google
4. Google asks: "Allow MyApp to access your info?"
5. User clicks "Allow"
6. Google redirects back with authorization code
7. Your server exchanges code for access token
8. Your server uses token to get user info from Google
9. Your server creates session/JWT for user
```

### Example: Google OAuth

```python
from fastapi import FastAPI, HTTPException
from authlib.integrations.starlette_client import OAuth
import os

app = FastAPI()

# Configure OAuth
oauth = OAuth()
oauth.register(
    name='google',
    client_id=os.getenv('GOOGLE_CLIENT_ID'),
    client_secret=os.getenv('GOOGLE_CLIENT_SECRET'),
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'}
)

@app.get('/login/google')
async def login_google():
    """Redirect to Google login"""
    redirect_uri = 'http://localhost:8000/auth/google/callback'
    return await oauth.google.authorize_redirect(redirect_uri)

@app.get('/auth/google/callback')
async def auth_google_callback(code: str):
    """Handle Google callback"""
    try:
        # Exchange code for token
        token = await oauth.google.authorize_access_token()
        
        # Get user info
        user_info = await oauth.google.parse_id_token(token)
        
        # Create or get user in your database
        user = get_or_create_user(
            email=user_info['email'],
            name=user_info['name'],
            provider='google',
            provider_id=user_info['sub']
        )
        
        # Create JWT for your app
        access_token = create_access_token({"user_id": user['user_id']})
        
        return {"access_token": access_token}
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
```

---

## 4.8 Multi-Factor Authentication (MFA)

### What is MFA?

**Multiple factors to prove identity:**

1. **Something you know** - Password
2. **Something you have** - Phone, security key
3. **Something you are** - Fingerprint, face

### TOTP (Time-Based One-Time Password)

```python
import pyotp
import qrcode
from io import BytesIO
import base64

def generate_totp_secret() -> str:
    """Generate TOTP secret for user"""
    return pyotp.random_base64()

def get_totp_uri(secret: str, email: str, issuer: str = "MyApp") -> str:
    """Get URI for QR code"""
    return pyotp.totp.TOTP(secret).provisioning_uri(
        name=email,
        issuer_name=issuer
    )

def verify_totp_code(secret: str, code: str) -> bool:
    """Verify TOTP code"""
    totp = pyotp.TOTP(secret)
    return totp.verify(code, valid_window=1)

# Setup MFA for user
@app.post("/mfa/setup")
def setup_mfa(current_user: dict = Depends(get_current_user)):
    # Generate secret
    secret = generate_totp_secret()
    
    # Store secret for user
    users_db[current_user['email']]['mfa_secret'] = secret
    
    # Generate QR code
    uri = get_totp_uri(secret, current_user['email'])
    
    return {
        "secret": secret,
        "qr_code_uri": uri
    }

# Verify MFA code
@app.post("/mfa/verify")
def verify_mfa(code: str, current_user: dict = Depends(get_current_user)):
    user = users_db[current_user['email']]
    secret = user.get('mfa_secret')
    
    if not secret:
        raise HTTPException(status_code=400, detail="MFA not set up")
    
    if not verify_totp_code(secret, code):
        raise HTTPException(status_code=401, detail="Invalid MFA code")
    
    return {"message": "MFA verified"}
```

---

## 4.9 Account Security Features

### 1. Account Lockout

```python
from datetime import datetime, timedelta

# Track failed login attempts
login_attempts = {}

def check_account_lockout(email: str):
    """Check if account is locked"""
    if email in login_attempts:
        attempts = login_attempts[email]
        
        # Clear old attempts
        cutoff = datetime.utcnow() - timedelta(minutes=15)
        attempts['times'] = [t for t in attempts['times'] if t > cutoff]
        
        # Check if locked
        if len(attempts['times']) >= 5:
            if attempts['locked_until'] and datetime.utcnow() < attempts['locked_until']:
                raise HTTPException(
                    status_code=429,
                    detail="Account locked. Try again in 15 minutes."
                )

def record_failed_login(email: str):
    """Record failed login attempt"""
    if email not in login_attempts:
        login_attempts[email] = {'times': [], 'locked_until': None}
    
    login_attempts[email]['times'].append(datetime.utcnow())
    
    # Lock account after 5 failed attempts
    if len(login_attempts[email]['times']) >= 5:
        login_attempts[email]['locked_until'] = datetime.utcnow() + timedelta(minutes=15)
```

### 2. Password Reset

```python
import secrets
from datetime import datetime, timedelta

# Store reset tokens
reset_tokens = {}

@app.post("/password/reset-request")
def request_password_reset(email: str):
    """Request password reset"""
    user = users_db.get(email)
    if not user:
        # Don't reveal if email exists
        return {"message": "If email exists, reset link sent"}
    
    # Generate reset token
    token = secrets.token_urlsafe(32)
    reset_tokens[token] = {
        'email': email,
        'expires': datetime.utcnow() + timedelta(hours=1)
    }
    
    # Send email (simplified)
    send_email(email, f"Reset link: http://myapp.com/reset?token={token}")
    
    return {"message": "If email exists, reset link sent"}

@app.post("/password/reset")
def reset_password(token: str, new_password: str):
    """Reset password with token"""
    if token not in reset_tokens:
        raise HTTPException(status_code=400, detail="Invalid token")
    
    reset_data = reset_tokens[token]
    
    # Check expiration
    if datetime.utcnow() > reset_data['expires']:
        del reset_tokens[token]
        raise HTTPException(status_code=400, detail="Token expired")
    
    # Update password
    email = reset_data['email']
    users_db[email]['password_hash'] = hash_password(new_password)
    
    # Invalidate token
    del reset_tokens[token]
    
    return {"message": "Password reset successful"}
```

### 3. Email Verification

```python
@app.post("/register")
def register(user: RegisterRequest):
    # Create user
    user_id = create_user(user)
    
    # Generate verification token
    token = secrets.token_urlsafe(32)
    verification_tokens[token] = {
        'user_id': user_id,
        'expires': datetime.utcnow() + timedelta(hours=24)
    }
    
    # Send verification email
    send_email(
        user.email,
        f"Verify: http://myapp.com/verify?token={token}"
    )
    
    return {"message": "Registration successful. Check email to verify."}

@app.get("/verify")
def verify_email(token: str):
    """Verify email address"""
    if token not in verification_tokens:
        raise HTTPException(status_code=400, detail="Invalid token")
    
    data = verification_tokens[token]
    
    # Check expiration
    if datetime.utcnow() > data['expires']:
        del verification_tokens[token]
        raise HTTPException(status_code=400, detail="Token expired")
    
    # Mark user as verified
    for user in users_db.values():
        if user['user_id'] == data['user_id']:
            user['email_verified'] = True
            break
    
    del verification_tokens[token]
    
    return {"message": "Email verified!"}
```

---

## 4.10 Building Complete Authentication System

*[This section would contain a complete, production-ready authentication system integrating all concepts]*

---

## 4.11 Hands-On Projects

### Project 4.1: Complete User Authentication API

### Project 4.2: OAuth Social Login

### Project 4.3: MFA Implementation

### Project 4.4: Password Reset Flow

### Project 4.5: Email Verification System

### Project 4.6: Session Management Dashboard

---

## 4.12 Common Mistakes

### Mistake 1: Storing Plain Text Passwords
Never ever store passwords in plain text!

### Mistake 2: Weak Secret Keys
Use strong, random secret keys for JWT.

### Mistake 3: No Password Validation
Always validate password strength.

### Mistake 4: Revealing User Existence
Don't say "User not found" vs "Wrong password" - use generic "Invalid credentials".

### Mistake 5: No Rate Limiting
Implement rate limiting on login endpoints.

---

## 4.13 Key Takeaways

✅ **Authentication = Who are you, Authorization = What can you do**  
✅ **Never store plain text passwords - always hash with bcrypt**  
✅ **JWT tokens are stateless and scalable**  
✅ **Session-based auth stores state server-side**  
✅ **Use cost factor 12 for bcrypt**  
✅ **Implement account lockout after failed attempts**  
✅ **Add MFA for extra security**  
✅ **Use OAuth for social login**  
✅ **Validate password strength**  
✅ **Always use HTTPS in production**  

---

## What's Next?

In **Chapter 5: Authorization & RBAC**, you'll learn:
- Role-Based Access Control (RBAC)
- Permission systems
- Hierarchical roles
- Context-aware authorization
- Implementing RBAC in FastAPI
- What PHTN middleware uses

**Continue to:** `book/chapters/05_authorization_rbac.md`

---

**End of Chapter 4**

Total Pages: ~50
