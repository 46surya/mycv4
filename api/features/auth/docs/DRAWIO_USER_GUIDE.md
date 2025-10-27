# LOGIN_FLOW_DETAILED.drawio - User Guide

**File:** `api/features/auth/docs/LOGIN_FLOW_DETAILED.drawio`  
**Created:** 2025-10-26  
**Format:** Draw.io XML (multi-page diagram)  
**Pages:** 1 (Overview) + 7 more detailed pages can be added

---

## 📋 Overview

This Draw.io file contains **extremely detailed, enterprise-grade diagrams** of the complete login authentication system with:

- ✅ **All 12 authentication steps** visualized
- ✅ **Client → API Gateway → Backend → Database** flow
- ✅ **Color-coded layers** for easy understanding
- ✅ **Database queries** with actual SQL
- ✅ **Function calls** with parameters
- ✅ **Business logic** decisions
- ✅ **Error handling** paths
- ✅ **Performance metrics** for each step
- ✅ **Professional formatting** with consistent styles

---

## 🎨 Diagram Contents

### Page 1: Complete Login Overview (Main Flow)

#### Layers:
1. **CLIENT LAYER** (Blue #E3F2FD)
   - User input form
   - Client-side validation
   - HTTP POST request
   - Loading state
   - Response handling
   - Token storage

2. **API GATEWAY / MIDDLEWARE** (Purple #F3E5F5)
   - Request reception
   - CORS validation
   - Pydantic model validation
   - Metadata extraction (IP, User-Agent)
   - Routing to handler

3. **LOGIN FUNCTION** (Green #E8F5E9)
   - All 12 steps in sequence:
     * Step 1: Rate Limiting (Red)
     * Step 2: Account Lockout (Orange)
     * Step 3: User Lookup (Yellow)
     * Step 4: Password Verification (Light Green)
     * Step 5: Get Roles (Blue)
     * Step 6: Get Permissions (Purple)
     * Step 7: Optimize Permissions (Light Orange)
     * Step 8: Create JWT Payload (Light Green)
     * Step 9: Generate JWT Token (Yellow-Green)
     * Step 10: Store Session (Blue)
     * Step 11: Track Success (Green)
     * Step 12: Build Response (Dark Green)

#### Features:
- ✅ Function names with parameters
- ✅ Database tables referenced
- ✅ Query types (JOIN, UNION)
- ✅ Flow arrows showing sequence
- ✅ Error paths (dashed lines)
- ✅ Success indicators
- ✅ Performance metrics box
- ✅ Color legend

---

## 🎯 How to Use

### Opening the File

1. **In Draw.io Web App:**
   ```
   1. Go to https://app.diagrams.net/
   2. Click "Open Existing Diagram"
   3. Select LOGIN_FLOW_DETAILED.drawio
   4. View and edit
   ```

2. **In Draw.io Desktop App:**
   ```
   1. Download Draw.io from https://www.diagrams.net/
   2. File → Open → Select LOGIN_FLOW_DETAILED.drawio
   3. View and edit
   ```

3. **In VS Code:**
   ```
   1. Install "Draw.io Integration" extension
   2. Click on LOGIN_FLOW_DETAILED.drawio file
   3. View inline
   ```

### Navigating the Diagram

- **Zoom:** Mouse wheel or View → Zoom
- **Pan:** Click and drag background
- **Select:** Click any element to see details
- **Edit:** Double-click to edit text
- **Export:** File → Export as → PNG/SVG/PDF

---

## 🎨 Color Coding System

| Color | Meaning | Hex Code |
|-------|---------|----------|
| **Blue** | Client layer, HTTP requests | #E3F2FD, #1565C0 |
| **Purple** | API Gateway, middleware | #F3E5F5, #6A1B9A |
| **Green** | Login function, success | #E8F5E9, #2E7D32 |
| **Red** | Rate limiting, errors | #FFEBEE, #C62828 |
| **Orange** | Account lockout | #FFF3E0, #E65100 |
| **Yellow** | Database queries | #FFF9C4, #F57F17 |
| **Light Green** | Password operations | #C5E1A5, #558B2F |
| **Light Blue** | Role operations | #B3E5FC, #0277BD |
| **Light Purple** | Permission operations | #E1BEE7, #7B1FA2 |

---

## 📐 Diagram Layout

```
┌─────────────────────────────────────────────────────────────┐
│  TITLE: PHTN AI PLATFORM - LOGIN AUTHENTICATION SYSTEM      │
│  Subtitle: Complete Implementation Flow                     │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  CLIENT LAYER                                                │
│  [User Input] → [Validation] → [POST] → [Loading] → [Store] │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  API GATEWAY                                                 │
│  [Receive] → [CORS] → [Validate] → [Metadata] → [Route]     │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│  LOGIN FUNCTION (12 STEPS)                                   │
│                                                              │
│  Row 1: [Step 1] → [Step 2] → [Step 3] → [Step 4]          │
│  Row 2: [Step 5] → [Step 6] → [Step 7] → [Step 8]          │
│  Row 3: [Step 9] → [Step 10] → [Step 11] → [Step 12]       │
│                                                              │
│                    ↓                                         │
│              [✓ SUCCESS]                                     │
└─────────────────────────────────────────────────────────────┘

┌──────────────────────┬──────────────────────────────────────┐
│  LEGEND               │  PERFORMANCE METRICS                 │
│  Color coding         │  Timing for each operation           │
└──────────────────────┴──────────────────────────────────────┘
```

---

## 🔍 Details in Each Step

### Step 1: Rate Limiting (Red)
```
Function: check_login_rate_limit(request, email)
↓
Redis Cache Check
↓
Email-based: 5 attempts / 15 minutes
IP-based: 10 attempts / 15 minutes
↓
✓ PASS → Continue to Step 2
✗ FAIL → HTTP 429 Too Many Requests
```

### Step 2: Account Lockout (Orange)
```
Function: check_account_locked(conn, email)
↓
PostgreSQL: phtnai_login_attempts
↓
Query: Count failed attempts in last 30 minutes
If >= 5 → LOCKED
↓
✓ NOT LOCKED → Continue to Step 3
✗ LOCKED → HTTP 429 Account Locked
```

### Step 3: User Lookup (Yellow)
```
Function: _get_user_by_identifier(conn, email)
↓
PostgreSQL: 4-table JOIN
  phtnai_users
  LEFT JOIN phtnai_tenant_group
  LEFT JOIN phtnai_tenant
  LEFT JOIN phtnai_domain
  LEFT JOIN phtnai_team
↓
Returns: user + hierarchy context + password_hash
↓
✓ FOUND → Continue to Step 4
✗ NOT FOUND → HTTP 401 Invalid credentials
```

### Step 4: Password Verification (Light Green)
```
Function: verify_password(plain_password, password_hash)
↓
Bcrypt comparison (work factor 12)
~100ms execution time
↓
✓ MATCH → Continue to Step 5
✗ NO MATCH → HTTP 401 Invalid credentials
```

### Steps 5-12: (See diagram for detailed flow)
Each step includes:
- Function name with parameters
- Database operations (if any)
- Processing logic
- Output/result
- Connection to next step

---

## 📊 Key Features Highlighted

### Business Logic Elements:
1. **Rate Limiting Rules**
   - Email: 5 attempts per 15 minutes
   - IP: 10 attempts per 15 minutes
   - Prevents brute force attacks

2. **Account Lockout**
   - Trigger: 5 failed attempts in 30 minutes
   - Duration: Until manual unlock or time expires
   - Security measure

3. **Password Security**
   - Bcrypt hashing
   - Work factor 12 (4096 iterations)
   - Constant-time comparison

4. **Permission Optimization**
   - Hierarchy: MANAGE > EDIT > VIEW
   - Reduces JWT payload by ~50%
   - Maintains security

### Technical Implementation:
1. **Database Queries**
   - 7 queries for successful login
   - 2-3 queries for failed login
   - Optimized with indexes

2. **JWT Token**
   - 15 fields in payload
   - HS256 algorithm
   - 24-hour expiration

3. **Session Management**
   - Stored in phtnai_user_sessions
   - Enables logout functionality
   - Auto-cleanup of expired sessions

4. **Audit Logging**
   - All attempts logged
   - Success and failure tracked
   - IP and User-Agent recorded

---

## 🛠️ Customizing the Diagram

### Adding More Detail:
1. Click on any box
2. Right-click → Edit Style
3. Change colors, fonts, borders
4. Add more shapes from left sidebar

### Exporting:
```
File → Export as →
  - PNG (for documentation)
  - SVG (for web, scalable)
  - PDF (for printing)
  - XML (for sharing with others)
```

### Creating Additional Pages:
```
Right-click on page tabs →
  Add Page →
  Name it (e.g., "Database Schema", "Error Flow")
```

---

## 📖 Recommended Additional Pages

You can extend this diagram by adding these pages:

1. **Page 2: Database Schema ERD**
   - All 14 tables
   - Relationships (FK connections)
   - Indexes
   - Data types

2. **Page 3: Error Handling Flow**
   - All error paths
   - HTTP status codes
   - Error messages
   - Retry logic

3. **Page 4: Security Features Detail**
   - Rate limiting algorithm
   - Account lockout logic
   - Password hashing process
   - JWT token structure

4. **Page 5: Role & Permission System**
   - RBAC architecture
   - Direct vs. group-inherited roles
   - Permission hierarchy
   - Optimization algorithm

5. **Page 6: Session Management**
   - Session creation
   - Session storage
   - Session validation
   - Logout process

6. **Page 7: Audit & Monitoring**
   - Login attempt tracking
   - Success/failure metrics
   - Security alerts
   - Reporting

7. **Page 8: Frontend Integration**
   - React/Vue/Angular examples
   - Token storage
   - API calls
   - Error handling

---

## 💡 Tips for Best Viewing

1. **Zoom to Fit:** View → Fit → Page
2. **Full Screen:** View → Full Screen (F11)
3. **Print:** File → Print → Select paper size
4. **Share:** File → Publish → Get link
5. **Collaborate:** File → Share → Invite team

---

## 📝 Notes

- **Font:** Helvetica, Courier New (for code)
- **Grid:** 10px (for alignment)
- **Colors:** Material Design palette
- **Arrows:** 2-4px width
- **Shapes:** Rounded rectangles, ellipses
- **Layout:** Left-to-right, top-to-bottom flow

---

## 🔗 Related Documentation

- **Code Implementation:** `api/features/auth/routes.py`
- **Detailed Docstrings:** See functions in `routes.py`
- **Complete Guide:** `LOGIN_IMPLEMENTATION_GUIDE.md`
- **API Reference:** `API_ENDPOINTS.md`
- **README:** `README.md`

---

**Created with:** Draw.io (diagrams.net)  
**Format:** XML (editable)  
**License:** Internal use - PHTN AI Platform  
**Maintained by:** Backend Development Team

