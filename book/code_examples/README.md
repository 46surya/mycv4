# Code Examples - Working Applications

Complete, runnable code examples demonstrating concepts from the book.

---

## 🚀 Available Examples

### **1. Simple Todo API** (`01_simple_api/`)
Basic FastAPI application with CRUD operations.

**From:** Chapter 8 - FastAPI Framework

**What You'll Learn:**
- FastAPI application setup
- Pydantic models for validation
- CRUD endpoints (GET, POST, PUT, DELETE)
- Query parameters and filters
- HTTP status codes
- In-memory data storage

**Files:**
- `main.py` - Complete API implementation
- `README.md` - Setup and usage instructions

**Run:**
```bash
cd 01_simple_api
pip install fastapi uvicorn pydantic
uvicorn main:app --reload
```

**API Endpoints:**
- `GET /` - Health check
- `POST /todos` - Create todo
- `GET /todos` - List todos (with filter)
- `GET /todos/{id}` - Get specific todo
- `PUT /todos/{id}` - Update todo
- `DELETE /todos/{id}` - Delete todo

---

### **2. Authentication System** (`02_auth_system/`)
Complete JWT authentication with bcrypt password hashing.

**From:** Chapters 15-16 - JWT + Password Security

**What You'll Learn:**
- User registration with validation
- Password hashing with bcrypt
- JWT token generation
- Token verification
- Protected endpoints with dependency injection
- Proper error handling

**Files:**
- `main.py` - Complete auth system
- `test_auth.py` - Comprehensive test suite
- `README.md` - Documentation

**Run:**
```bash
cd 02_auth_system
pip install fastapi uvicorn pydantic bcrypt pyjwt
uvicorn main:app --reload
```

**Features:**
- ✅ User registration
- ✅ Login with JWT tokens
- ✅ Password hashing (bcrypt, 12 rounds)
- ✅ Protected profile endpoint
- ✅ Token validation
- ✅ Comprehensive tests

---

### **3. Multi-Tenant Starter** (`03_multi_tenant_starter/`)
Multi-tenant application with tenant isolation.

**From:** Chapter 9 - Multi-Tenant Architecture

**What You'll Learn:**
- Tenant context extraction from headers
- Automatic tenant scoping in queries
- Context variables for tenant tracking
- Middleware for tenant validation
- Complete tenant isolation
- Flexible hierarchy handling

**Files:**
- `main.py` - Complete multi-tenant app
- `README.md` - Usage guide

**Run:**
```bash
cd 03_multi_tenant_starter
pip install fastapi uvicorn sqlalchemy pydantic
uvicorn main:app --reload
```

**Key Concepts:**
- Tenant middleware extracts from `X-Tenant-ID` header
- All queries automatically filtered by tenant
- Tenants completely isolated from each other
- Context variables for thread-safe tenant tracking

---

### **4. WebSocket Chat** (`04_websocket_chat/`)
Real-time chat application with WebSocket connections.

**From:** Chapter 19 - WebSocket Architecture

**What You'll Learn:**
- WebSocket connection management
- Real-time bidirectional communication
- Broadcasting to multiple clients
- Room-based chat
- Connection lifecycle handling
- Typing indicators
- User presence tracking

**Files:**
- `main.py` - WebSocket server
- `client.html` - Browser-based chat client
- `README.md` - Instructions

**Run:**
```bash
cd 04_websocket_chat
pip install fastapi uvicorn
uvicorn main:app --reload

# Open client.html in browser or visit:
# http://localhost:8000/?room=general&username=YourName
```

**Features:**
- ✅ Multiple chat rooms
- ✅ Real-time messaging
- ✅ User join/leave notifications
- ✅ Typing indicators
- ✅ User list
- ✅ Connection management
- ✅ Broadcast messages

---

## 📊 Example Comparison

| Example | Lines of Code | Concepts | Difficulty | Time to Complete |
|---------|---------------|----------|------------|------------------|
| Simple Todo API | ~120 | CRUD, FastAPI basics | Easy | 30 min |
| Auth System | ~200 | JWT, bcrypt, security | Medium | 1-2 hours |
| Multi-Tenant | ~180 | Middleware, context | Medium | 1-2 hours |
| WebSocket Chat | ~250 | Real-time, WebSockets | Hard | 2-3 hours |

---

## 🎯 How to Use These Examples

### 1. Learning Path
```
Simple API → Auth System → Multi-Tenant → WebSocket Chat
```
Build each example in order to progressively learn concepts.

### 2. As Templates
- Copy and modify for your projects
- Use as starting point for features
- Reference for best practices

### 3. For Practice
- Complete the TODOs in comments
- Add new features
- Extend functionality
- Write more tests

---

## 💡 Extending These Examples

### Simple Todo API
- ✅ Add database (PostgreSQL)
- ✅ Add user authentication
- ✅ Add todo sharing
- ✅ Add due dates and priorities

### Auth System
- ✅ Add refresh tokens
- ✅ Add OAuth2 support
- ✅ Add email verification
- ✅ Add password reset

### Multi-Tenant
- ✅ Add user-tenant relationships
- ✅ Add tenant-specific settings
- ✅ Add billing per tenant
- ✅ Add usage quotas

### WebSocket Chat
- ✅ Add message persistence
- ✅ Add file sharing
- ✅ Add private messages
- ✅ Add message reactions

---

## 🧪 Testing

All examples include testing guidance:

```bash
# Install testing dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest test_auth.py -v
```

---

## 📚 Related Book Chapters

| Example | Primary Chapters | Secondary Chapters |
|---------|-----------------|-------------------|
| Simple API | 8 | 2, 7 |
| Auth System | 15, 16 | 4, 5 |
| Multi-Tenant | 9, 22 | 10, 13 |
| WebSocket Chat | 19, 3 | 13, 18 |

---

## 🎓 Next Steps

After completing these examples:

1. **Combine concepts** - Build auth + multi-tenant + WebSockets
2. **Add features** - Implement suggestions above
3. **Deploy** - Put your apps in production
4. **Build portfolio** - Showcase your projects

---

**Total Examples: 4**  
**Total Lines: ~750**  
**Total Concepts: 20+**

These examples are production-ready starting points for your applications!
