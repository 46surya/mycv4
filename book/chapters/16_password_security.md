# Chapter 16: Password Security - Protecting User Credentials

**Chapter Goal:** Master password security best practices - critical for any authentication system.

**Time to Complete:** 1 week  
**Hands-On Projects:** 5  
**Exercises:** 15  

---

## Table of Contents
16.1 Password Security Fundamentals  
16.2 Password Hashing with bcrypt  
16.3 Salt and Pepper  
16.4 Password Strength Validation  
16.5 Password Reset Flows  
16.6 Account Security Features  
16.7 Common Attacks and Prevention  
16.8 PHTN's Password System  
16.9 Hands-On Projects  
16.10 Key Takeaways  

---

## 16.1 Password Security Fundamentals

### Never Store Plaintext Passwords!

```python
# ❌ TERRIBLE - Never do this!
class User(Base):
    email = Column(String)
    password = Column(String)  # Storing plaintext!

user.password = "MyPassword123"  # Disaster!
```

**Why it's terrible:**
- Database breach = all passwords leaked
- Admins can see passwords
- Violates security best practices
- Illegal in many jurisdictions

### Hash Passwords

```python
# ✅ GOOD - Always hash
import bcrypt

password = "MyPassword123"
password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

class User(Base):
    email = Column(String)
    password_hash = Column(String)  # Store hash, not password

user.password_hash = password_hash.decode()
```

---

## 16.2 Password Hashing with bcrypt

### What is bcrypt?

**bcrypt** = Slow, adaptive hash function designed for passwords

**Key features:**
- **Slow by design** (prevents brute force)
- **Includes salt** (prevents rainbow tables)
- **Adaptive** (can increase cost as computers get faster)

### Basic Usage

```python
import bcrypt

# Hash password
def hash_password(password: str) -> str:
    """Hash password with bcrypt"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

# Verify password
def verify_password(password: str, password_hash: str) -> bool:
    """Verify password against hash"""
    return bcrypt.checkpw(
        password.encode('utf-8'),
        password_hash.encode('utf-8')
    )

# Usage
password = "MySecurePassword123"
hashed = hash_password(password)
print(hashed)
# $2b$12$KIXvBn7p2H.nJfF5nkjZTu7Vw2cW8LXJqN9mKp3oZ1QxY4zR6sT7e

# Verify
is_valid = verify_password("MySecurePassword123", hashed)
print(is_valid)  # True

is_valid = verify_password("WrongPassword", hashed)
print(is_valid)  # False
```

### Cost Factor

```python
# Cost factor (rounds): higher = slower = more secure
# Default: 12 rounds
# Each increment doubles the time

# Cost 10: ~0.07 seconds
bcrypt.gensalt(rounds=10)

# Cost 12: ~0.25 seconds (recommended)
bcrypt.gensalt(rounds=12)

# Cost 14: ~1 second (very secure)
bcrypt.gensalt(rounds=14)

# Production recommendation: 12-14 rounds
```

### Complete Password Service

```python
import bcrypt
from typing import Optional

class PasswordService:
    """Production password handling"""
    
    def __init__(self, cost_factor: int = 12):
        self.cost_factor = cost_factor
    
    def hash_password(self, password: str) -> str:
        """Hash password with bcrypt"""
        if not password:
            raise ValueError("Password cannot be empty")
        
        salt = bcrypt.gensalt(rounds=self.cost_factor)
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password against hash"""
        if not password or not password_hash:
            return False
        
        try:
            return bcrypt.checkpw(
                password.encode('utf-8'),
                password_hash.encode('utf-8')
            )
        except Exception:
            return False
    
    def needs_rehash(self, password_hash: str) -> bool:
        """Check if hash needs to be updated (cost factor changed)"""
        try:
            # Extract cost from hash
            parts = password_hash.split('$')
            current_cost = int(parts[2])
            return current_cost < self.cost_factor
        except:
            return True

# Usage
pwd_service = PasswordService(cost_factor=12)

# Register user
hashed = pwd_service.hash_password("UserPassword123")
# Save hashed to database

# Login user
is_valid = pwd_service.verify_password("UserPassword123", hashed)

# Rehash if needed (cost factor increased)
if pwd_service.needs_rehash(hashed):
    new_hash = pwd_service.hash_password("UserPassword123")
    # Update database
```

---

## 16.3 Salt and Pepper

### Salt (Included in bcrypt)

**Salt** = Random data added to password before hashing

```python
# bcrypt automatically generates salt
salt = bcrypt.gensalt()  # Random bytes
hashed = bcrypt.hashpw(password.encode(), salt)

# Salt is stored IN the hash
# $2b$12$SALTSALTSALTSALTSALTSALTHASHHASHHASHHASHHASHHASHHASH
#       ^^---- cost
#          ^^^^^^^^^^^^^^^^^^^--- salt (22 chars)
#                                ^^^^^^^^^^^^^^^^^^^--- hash
```

**Why salt?**
- Prevents rainbow table attacks
- Same password → different hash
- Each user gets unique salt

### Pepper (Additional Secret)

**Pepper** = Secret key added to password before hashing

```python
import hmac
import hashlib

PEPPER = "secret-pepper-key-in-env-variable"

class PasswordService:
    def __init__(self, pepper: str, cost_factor: int = 12):
        self.pepper = pepper
        self.cost_factor = cost_factor
    
    def _add_pepper(self, password: str) -> str:
        """Add pepper to password using HMAC"""
        return hmac.new(
            self.pepper.encode(),
            password.encode(),
            hashlib.sha256
        ).hexdigest()
    
    def hash_password(self, password: str) -> str:
        """Hash password with pepper + bcrypt"""
        # Add pepper
        peppered = self._add_pepper(password)
        
        # Hash with bcrypt
        salt = bcrypt.gensalt(rounds=self.cost_factor)
        hashed = bcrypt.hashpw(peppered.encode(), salt)
        return hashed.decode()
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password with pepper"""
        peppered = self._add_pepper(password)
        
        try:
            return bcrypt.checkpw(
                peppered.encode(),
                password_hash.encode()
            )
        except:
            return False

# Usage
pwd_service = PasswordService(pepper=PEPPER)
hashed = pwd_service.hash_password("UserPassword123")
```

**Pepper benefits:**
- Additional layer of security
- Even if database leaked, attacker needs pepper
- Pepper stored separately (environment variable, key management service)

---

## 16.4 Password Strength Validation

### Basic Validation

```python
import re

def validate_password_strength(password: str) -> tuple[bool, list[str]]:
    """Validate password strength"""
    errors = []
    
    # Length
    if len(password) < 8:
        errors.append("Password must be at least 8 characters")
    
    if len(password) > 128:
        errors.append("Password must be less than 128 characters")
    
    # Uppercase
    if not re.search(r"[A-Z]", password):
        errors.append("Password must contain at least one uppercase letter")
    
    # Lowercase
    if not re.search(r"[a-z]", password):
        errors.append("Password must contain at least one lowercase letter")
    
    # Digit
    if not re.search(r"\d", password):
        errors.append("Password must contain at least one digit")
    
    # Special character
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        errors.append("Password must contain at least one special character")
    
    is_valid = len(errors) == 0
    return is_valid, errors

# Usage
is_valid, errors = validate_password_strength("weak")
# (False, ['Password must be at least 8 characters', ...])

is_valid, errors = validate_password_strength("StrongPass123!")
# (True, [])
```

### Advanced Validation

```python
class PasswordValidator:
    """Advanced password validation"""
    
    # Common passwords (load from file in production)
    COMMON_PASSWORDS = {
        "password", "123456", "password123", "admin", 
        "letmein", "welcome", "monkey", "dragon"
    }
    
    def __init__(
        self,
        min_length: int = 8,
        max_length: int = 128,
        require_uppercase: bool = True,
        require_lowercase: bool = True,
        require_digit: bool = True,
        require_special: bool = True
    ):
        self.min_length = min_length
        self.max_length = max_length
        self.require_uppercase = require_uppercase
        self.require_lowercase = require_lowercase
        self.require_digit = require_digit
        self.require_special = require_special
    
    def validate(self, password: str, user_info: dict = None) -> tuple[bool, list[str]]:
        """Comprehensive password validation"""
        errors = []
        
        # Length
        if len(password) < self.min_length:
            errors.append(f"Minimum {self.min_length} characters required")
        
        if len(password) > self.max_length:
            errors.append(f"Maximum {self.max_length} characters allowed")
        
        # Character requirements
        if self.require_uppercase and not re.search(r"[A-Z]", password):
            errors.append("Must contain uppercase letter")
        
        if self.require_lowercase and not re.search(r"[a-z]", password):
            errors.append("Must contain lowercase letter")
        
        if self.require_digit and not re.search(r"\d", password):
            errors.append("Must contain digit")
        
        if self.require_special and not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            errors.append("Must contain special character")
        
        # Common passwords
        if password.lower() in self.COMMON_PASSWORDS:
            errors.append("Password is too common")
        
        # User info check
        if user_info:
            password_lower = password.lower()
            
            if user_info.get("email"):
                email_user = user_info["email"].split("@")[0].lower()
                if email_user in password_lower:
                    errors.append("Password cannot contain email")
            
            if user_info.get("name"):
                name_lower = user_info["name"].lower()
                if name_lower in password_lower:
                    errors.append("Password cannot contain your name")
        
        # Sequential characters
        if re.search(r"(012|123|234|345|456|567|678|789|890)", password):
            errors.append("Password contains sequential digits")
        
        if re.search(r"(abc|bcd|cde|def|efg|fgh|ghi|hij)", password.lower()):
            errors.append("Password contains sequential letters")
        
        # Repeated characters
        if re.search(r"(.)\1{2,}", password):
            errors.append("Password contains too many repeated characters")
        
        return len(errors) == 0, errors

# Usage
validator = PasswordValidator()

# Weak password
is_valid, errors = validator.validate("password")
# (False, ['Must contain uppercase letter', 'Must contain digit', ...])

# Strong password
is_valid, errors = validator.validate("MyStr0ng!Pass")
# (True, [])

# Password with user info
is_valid, errors = validator.validate(
    "JohnDoe123!",
    user_info={"name": "John Doe", "email": "john@example.com"}
)
# (False, ['Password cannot contain your name'])
```

---

## 16.5 Password Reset Flows

### Email-Based Reset

```python
import secrets
from datetime import datetime, timedelta

class PasswordResetService:
    """Handle password reset flows"""
    
    def __init__(self, db: Session, email_service: EmailService):
        self.db = db
        self.email_service = email_service
    
    def create_reset_token(self, email: str) -> Optional[str]:
        """Create password reset token"""
        # Find user
        user = self.db.query(User).filter(User.email == email).first()
        if not user:
            # Don't reveal if email exists
            return None
        
        # Generate secure token
        token = secrets.token_urlsafe(32)
        
        # Store token in database
        reset = PasswordReset(
            token=token,
            user_id=user.user_id,
            expires_at=datetime.utcnow() + timedelta(hours=1),
            created_at=datetime.utcnow()
        )
        self.db.add(reset)
        self.db.commit()
        
        # Send email
        reset_url = f"https://myapp.com/reset-password?token={token}"
        self.email_service.send_password_reset(user.email, reset_url)
        
        return token
    
    def verify_reset_token(self, token: str) -> Optional[str]:
        """Verify reset token and return user_id"""
        reset = self.db.query(PasswordReset).filter(
            PasswordReset.token == token,
            PasswordReset.used_at == None
        ).first()
        
        if not reset:
            return None
        
        # Check expiration
        if reset.expires_at < datetime.utcnow():
            return None
        
        return reset.user_id
    
    def reset_password(self, token: str, new_password: str) -> bool:
        """Reset password using token"""
        # Verify token
        user_id = self.verify_reset_token(token)
        if not user_id:
            return False
        
        # Get user
        user = self.db.query(User).filter(User.user_id == user_id).first()
        if not user:
            return False
        
        # Validate new password
        validator = PasswordValidator()
        is_valid, errors = validator.validate(new_password)
        if not is_valid:
            raise ValueError(f"Invalid password: {', '.join(errors)}")
        
        # Hash new password
        pwd_service = PasswordService()
        user.password_hash = pwd_service.hash_password(new_password)
        
        # Mark token as used
        reset = self.db.query(PasswordReset).filter(
            PasswordReset.token == token
        ).first()
        reset.used_at = datetime.utcnow()
        
        self.db.commit()
        
        return True

# Password Reset Table
class PasswordReset(Base):
    __tablename__ = "password_resets"
    
    token = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey("users.user_id"))
    created_at = Column(DateTime)
    expires_at = Column(DateTime)
    used_at = Column(DateTime, nullable=True)
```

### API Endpoints

```python
@app.post("/password/forgot")
async def forgot_password(email: str, reset_service: PasswordResetService = Depends()):
    """Request password reset"""
    await reset_service.create_reset_token(email)
    
    # Always return success (don't reveal if email exists)
    return {"message": "If that email exists, we sent a reset link"}

@app.post("/password/reset")
async def reset_password(
    token: str,
    new_password: str,
    reset_service: PasswordResetService = Depends()
):
    """Reset password with token"""
    try:
        success = await reset_service.reset_password(token, new_password)
        
        if not success:
            raise HTTPException(status_code=400, detail="Invalid or expired token")
        
        return {"message": "Password reset successful"}
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
```

---

## 16.6 Account Security Features

### Password Change

```python
async def change_password(
    user_id: str,
    current_password: str,
    new_password: str,
    db: Session
):
    """Change password (requires current password)"""
    user = db.query(User).filter(User.user_id == user_id).first()
    
    # Verify current password
    pwd_service = PasswordService()
    if not pwd_service.verify_password(current_password, user.password_hash):
        raise ValueError("Current password incorrect")
    
    # Validate new password
    validator = PasswordValidator()
    is_valid, errors = validator.validate(new_password)
    if not is_valid:
        raise ValueError(f"Invalid password: {', '.join(errors)}")
    
    # Check password history (prevent reuse)
    history = db.query(PasswordHistory).filter(
        PasswordHistory.user_id == user_id
    ).order_by(PasswordHistory.created_at.desc()).limit(5).all()
    
    for old_hash in history:
        if pwd_service.verify_password(new_password, old_hash.password_hash):
            raise ValueError("Cannot reuse recent passwords")
    
    # Update password
    new_hash = pwd_service.hash_password(new_password)
    
    # Save to history
    history_entry = PasswordHistory(
        user_id=user_id,
        password_hash=user.password_hash,
        created_at=datetime.utcnow()
    )
    db.add(history_entry)
    
    # Update user
    user.password_hash = new_hash
    user.password_changed_at = datetime.utcnow()
    
    db.commit()
```

### Account Lockout

```python
class LoginAttemptTracker:
    """Track failed login attempts"""
    
    MAX_ATTEMPTS = 5
    LOCKOUT_DURATION = timedelta(minutes=15)
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    def record_failed_attempt(self, email: str):
        """Record failed login attempt"""
        key = f"login_attempts:{email}"
        
        # Increment counter
        attempts = self.redis.incr(key)
        
        # Set expiration on first attempt
        if attempts == 1:
            self.redis.expire(key, int(self.LOCKOUT_DURATION.total_seconds()))
        
        return attempts
    
    def is_locked_out(self, email: str) -> bool:
        """Check if account is locked"""
        key = f"login_attempts:{email}"
        attempts = self.redis.get(key)
        
        if attempts and int(attempts) >= self.MAX_ATTEMPTS:
            return True
        
        return False
    
    def clear_attempts(self, email: str):
        """Clear failed attempts (on successful login)"""
        key = f"login_attempts:{email}"
        self.redis.delete(key)

# Use in login
@app.post("/login")
async def login(
    credentials: LoginRequest,
    tracker: LoginAttemptTracker = Depends()
):
    # Check lockout
    if tracker.is_locked_out(credentials.email):
        raise HTTPException(
            status_code=429,
            detail="Account locked due to too many failed attempts. Try again in 15 minutes."
        )
    
    # Authenticate
    user = await authenticate_user(credentials.email, credentials.password)
    
    if not user:
        # Record failed attempt
        attempts = tracker.record_failed_attempt(credentials.email)
        remaining = tracker.MAX_ATTEMPTS - attempts
        
        raise HTTPException(
            status_code=401,
            detail=f"Invalid credentials. {remaining} attempts remaining."
        )
    
    # Clear attempts on success
    tracker.clear_attempts(credentials.email)
    
    # Generate tokens
    return create_tokens(user)
```

---

## 16.7 Common Attacks and Prevention

### 1. Brute Force

**Attack:** Try many passwords

**Prevention:**
- Rate limiting
- Account lockout
- CAPTCHA after failures
- Slow hash function (bcrypt)

### 2. Rainbow Tables

**Attack:** Precomputed hash tables

**Prevention:**
- Salt (unique per password)
- bcrypt includes salt automatically

### 3. Dictionary Attack

**Attack:** Try common passwords

**Prevention:**
- Password strength validation
- Reject common passwords

### 4. Timing Attacks

**Attack:** Measure response time to guess if user exists

**Prevention:**
```python
# Always take same time, even if user doesn't exist
@app.post("/login")
async def login(email: str, password: str):
    user = await get_user(email)
    
    if user:
        is_valid = verify_password(password, user.password_hash)
    else:
        # Hash anyway (same timing)
        verify_password(password, "$2b$12$fakehashfakehashfakehashfakehash")
        is_valid = False
    
    if not is_valid:
        raise HTTPException(status_code=401)
    
    return create_tokens(user)
```

---

## 16.8 PHTN's Password System

```python
class PHTNPasswordService:
    """PHTN's complete password handling"""
    
    def __init__(
        self,
        pepper: str,
        cost_factor: int = 12,
        redis_client: redis.Redis = None
    ):
        self.pepper = pepper
        self.cost_factor = cost_factor
        self.redis = redis_client
        self.validator = PasswordValidator(min_length=12)
        self.lockout_tracker = LoginAttemptTracker(redis_client)
    
    # ... (combine all methods from above)
```

---

## 16.9 Hands-On Projects

### Project 16.1: Complete Password System
bcrypt hashing, validation, change, reset.

### Project 16.2: Account Security
Lockout, history, MFA preparation.

### Project 16.3: Password Strength Meter
Real-time strength indicator.

### Project 16.4: Security Audit
Find weak passwords, enforce rotation.

### Project 16.5: Attack Simulation
Test brute force protection.

---

## 16.10 Key Takeaways

✅ **Never store plaintext passwords**  
✅ **Use bcrypt for hashing (cost 12-14)**  
✅ **bcrypt includes salt automatically**  
✅ **Pepper adds extra security layer**  
✅ **Validate password strength**  
✅ **Implement password reset flow**  
✅ **Track failed attempts (lockout)**  
✅ **Prevent password reuse (history)**  
✅ **PHTN uses bcrypt + pepper + validation**  

---

## What's Next?

In **Chapter 17: Database Connection Pooling**, you'll learn:
- Connection pool fundamentals
- SQLAlchemy pooling
- Pool configuration
- Connection lifecycle
- Performance optimization

**Continue to:** `book/chapters/17_database_pooling.md`

---

**End of Chapter 16**

Total Pages: ~40
