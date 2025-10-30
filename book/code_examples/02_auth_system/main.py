"""
Complete Authentication System
From Chapters 15-16: JWT + Password Security

Demonstrates JWT authentication with bcrypt password hashing.
"""

from fastapi import FastAPI, Depends, HTTPException, Header
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta
from typing import Optional
import bcrypt
import jwt
import uuid

app = FastAPI(title="Auth System Example")

# Configuration
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15

# In-memory user storage (use database in production)
users_db = {}


# Models
class UserRegister(BaseModel):
    email: EmailStr
    password: str
    first_name: str
    last_name: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class User(BaseModel):
    user_id: str
    email: str
    first_name: str
    last_name: str


# Password Utilities
def hash_password(password: str) -> str:
    """Hash password with bcrypt"""
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(password.encode(), salt)
    return hashed.decode()


def verify_password(password: str, password_hash: str) -> bool:
    """Verify password against hash"""
    return bcrypt.checkpw(password.encode(), password_hash.encode())


# JWT Utilities
def create_access_token(user_id: str, email: str) -> str:
    """Create JWT access token"""
    payload = {
        "sub": user_id,
        "email": email,
        "exp": datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
        "iat": datetime.utcnow()
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def verify_token(token: str) -> dict:
    """Verify JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


# Dependencies
async def get_current_user_id(authorization: str = Header(...)) -> str:
    """Extract user ID from JWT token"""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization format")
    
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    return payload["sub"]


# Routes
@app.post("/register", response_model=User, status_code=201)
async def register(user_data: UserRegister):
    """Register new user"""
    # Check if user exists
    if any(u["email"] == user_data.email for u in users_db.values()):
        raise HTTPException(status_code=409, detail="Email already registered")
    
    # Create user
    user_id = str(uuid.uuid4())
    users_db[user_id] = {
        "user_id": user_id,
        "email": user_data.email,
        "password_hash": hash_password(user_data.password),
        "first_name": user_data.first_name,
        "last_name": user_data.last_name
    }
    
    return User(
        user_id=user_id,
        email=user_data.email,
        first_name=user_data.first_name,
        last_name=user_data.last_name
    )


@app.post("/login", response_model=Token)
async def login(credentials: UserLogin):
    """User login"""
    # Find user
    user = next(
        (u for u in users_db.values() if u["email"] == credentials.email),
        None
    )
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Verify password
    if not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create token
    access_token = create_access_token(user["user_id"], user["email"])
    
    return Token(access_token=access_token)


@app.get("/profile", response_model=User)
async def get_profile(user_id: str = Depends(get_current_user_id)):
    """Get current user profile (protected endpoint)"""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user = users_db[user_id]
    return User(
        user_id=user["user_id"],
        email=user["email"],
        first_name=user["first_name"],
        last_name=user["last_name"]
    )


@app.get("/")
async def root():
    return {
        "message": "Auth System API",
        "endpoints": {
            "register": "POST /register",
            "login": "POST /login",
            "profile": "GET /profile (requires auth)"
        }
    }


# Run with: uvicorn main:app --reload
