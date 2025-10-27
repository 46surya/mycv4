# Authentication Documentation

**Version:** 2.0  
**Last Updated:** October 26, 2024  
**Status:** ✅ Production Ready

---

## 📖 Main Documentation

### **[AUTHENTICATION_COMPLETE_GUIDE.md](AUTHENTICATION_COMPLETE_GUIDE.md)** ⭐ START HERE

This is the **ONE comprehensive guide** with everything you need:
- Internal Authentication (Email/Password)
- External Authentication (Okta/Azure AD/Google/SAML)
- API Reference with examples
- Database schema and setup
- Security best practices
- RBAC and permissions
- Testing and troubleshooting
- Deployment checklist

**Read this first!**

---

## 📚 Additional References

These are quick reference guides for specific topics:

### [API_ENDPOINTS.md](API_ENDPOINTS.md)
Quick API reference with cURL examples for all endpoints.

### [PERMISSION_HIERARCHY.md](PERMISSION_HIERARCHY.md)
Detailed explanation of permission hierarchy (MANAGE > EDIT > VIEW).

### [DIAGRAMS_GUIDE.md](DIAGRAMS_GUIDE.md)
Guide to architecture and workflow diagrams (.drawio files).

### [DRAWIO_USER_GUIDE.md](DRAWIO_USER_GUIDE.md)
How to view and edit .drawio diagram files.

---

## 🚀 Quick Start

```bash
# 1. Setup database
PGPASSWORD=root psql -U postgres -d phtnai_platform_db \
  -f sql/new/environments/dev_seed.sql

# 2. Start server
python main.py

# 3. Test standard login
curl -X POST "http://localhost:8000/api/v1/auth/user-login" \
  -H "Content-Type: application/json" \
  -d '{"email": "superadmin@phtn.ai", "password": "SuperAdmin@2024"}'

# 4. Test external login
curl -X POST "http://localhost:8000/api/v1/auth/external-login" \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "provider": "OKTA", "external_id": "00u123", "first_name": "Test", "last_name": "User"}'
```

---

## 📁 File Structure

```
docs/
├── README.md (This file - Quick navigation)
├── AUTHENTICATION_COMPLETE_GUIDE.md (Main guide - read this!)
├── API_ENDPOINTS.md (Quick API reference)
├── PERMISSION_HIERARCHY.md (RBAC details)
├── DIAGRAMS_GUIDE.md (Visual guides)
├── DRAWIO_USER_GUIDE.md (Diagram editing)
├── External_Auth_Architecture.drawio
├── External_Auth_Database_Schema.drawio
├── External_Auth_Workflow.drawio
└── LOGIN_FLOW_DETAILED.drawio
```

---

## 💡 What Documentation to Read?

| I want to... | Read this |
|--------------|-----------|
| **Understand everything about authentication** | [AUTHENTICATION_COMPLETE_GUIDE.md](AUTHENTICATION_COMPLETE_GUIDE.md) |
| **See API endpoints quickly** | [API_ENDPOINTS.md](API_ENDPOINTS.md) |
| **Understand permissions** | [PERMISSION_HIERARCHY.md](PERMISSION_HIERARCHY.md) |
| **View architecture diagrams** | [DIAGRAMS_GUIDE.md](DIAGRAMS_GUIDE.md) |
| **Edit diagrams** | [DRAWIO_USER_GUIDE.md](DRAWIO_USER_GUIDE.md) |

---

## 🎯 Documentation Coverage

| Topic | Covered in AUTHENTICATION_COMPLETE_GUIDE.md |
|-------|---------------------------------------------|
| Internal Login (Email/Password) | ✅ Part 2 |
| External Login (SSO) | ✅ Part 3 |
| RBAC & Permissions | ✅ Part 4 |
| API Reference | ✅ Part 5 |
| Database Setup | ✅ Part 6 |
| Security Features | ✅ Part 7 |
| Testing & Deployment | ✅ Part 8 |

---

**Copyright © 2024 PHTN AI Platform. All rights reserved.**

