# External Authentication - Testing Guide

## Overview

This guide provides comprehensive testing instructions for the external authentication implementation.

## Prerequisites

1. **Database Setup**
   - Ensure the GUEST role is created in the database
   - Run the SQL script: `sql/new/pre_populate/007_1_pp_phtnai_guest_role.sql`
   - Verify the role exists:
     ```sql
     SELECT * FROM phtnai_roles WHERE role_id = 'GUEST';
     SELECT * FROM phtnai_permissions WHERE permission_id = 'CAN_VIEW_AGENT_STUDIO_ACCESS';
     ```

2. **Server Running**
   - Start the FastAPI server: `python main.py`
   - Server should be accessible at `http://localhost:8000`
   - Check health endpoint: `curl http://localhost:8000/health`

3. **Dependencies**
   ```bash
   pip install requests colorama pyjwt
   ```

---

## Testing Methods

### Method 1: Automated Test Script (Recommended)

Run the comprehensive test suite:

```bash
cd tests
python test_external_auth.py
```

**Options:**
```bash
# Verbose output
python test_external_auth.py --verbose

# Custom host/port
python test_external_auth.py --host localhost --port 8000

# Custom base URL
python test_external_auth.py --base-url http://api.phtnai.com:8000
```

**What it tests:**
- ✅ Server health check
- ✅ New user creation with GUEST role
- ✅ Multiple providers (Okta, Azure AD, Google)
- ✅ JWT token generation and validation
- ✅ Existing user authentication (no duplicates)
- ✅ Authenticated endpoints (`/auth/me`, `/auth/permissions`)
- ✅ Error handling (invalid provider)
- ✅ Response validation

---

### Method 2: Manual cURL Tests

#### Test 1: New User with Okta

```bash
curl -X POST "http://localhost:8000/auth/external-login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@company.com",
    "provider": "OKTA",
    "external_id": "00u1234567890abcdef",
    "first_name": "John",
    "last_name": "Doe",
    "metadata": {
      "department": "Engineering"
    }
  }'
```

**Expected Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "user_id": "GUEST-ABC12345",
    "email": "john.doe@company.com",
    "username": "john.doe",
    "first_name": "John",
    "last_name": "Doe",
    "display_name": "John Doe",
    "user_type": "EXTERNAL",
    "status": "ACTIVE"
  },
  "context": {
    "tenant_group_name": "guest",
    "tenant_name": "guest",
    "domain_name": "guest"
  },
  "roles": [
    {
      "role_id": "GUEST",
      "role_name": "Guest User"
    }
  ],
  "permissions_count": 1,
  "roles_count": 1
}
```

#### Test 2: Existing User (Second Login)

Run the same cURL command again. Should return the same `user_id` (no duplicate created).

#### Test 3: Azure AD Provider

```bash
curl -X POST "http://localhost:8000/auth/external-login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "jane.smith@company.com",
    "provider": "AZURE_AD",
    "external_id": "azure-user-123456",
    "first_name": "Jane",
    "last_name": "Smith"
  }'
```

#### Test 4: Google Provider

```bash
curl -X POST "http://localhost:8000/auth/external-login" \
  -H "Content-Type": application/json" \
  -d '{
    "email": "bob.wilson@gmail.com",
    "provider": "GOOGLE",
    "external_id": "google-108123456789",
    "first_name": "Bob",
    "last_name": "Wilson"
  }'
```

#### Test 5: Invalid Provider (Error Case)

```bash
curl -X POST "http://localhost:8000/auth/external-login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "provider": "INVALID",
    "external_id": "test-123"
  }'
```

**Expected Response:** HTTP 400
```json
{
  "detail": "Invalid provider. Supported: OKTA, AZURE_AD, GOOGLE, INTRA, MICROSOFT, SAML"
}
```

#### Test 6: Authenticated Endpoint - Get Current User

First, save the token from a previous login:
```bash
TOKEN="<paste_token_here>"
```

Then test:
```bash
curl -X GET "http://localhost:8000/auth/me" \
  -H "Authorization: Bearer $TOKEN"
```

#### Test 7: Get User Permissions

```bash
curl -X GET "http://localhost:8000/auth/permissions" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "user_id": "...",
  "email": "john.doe@company.com",
  "name": "John Doe",
  "permissions": ["CAN_VIEW_AGENT_STUDIO_ACCESS"],
  "permissions_count": 1,
  "roles": [
    {
      "role_id": "GUEST",
      "role_name": "Guest User",
      "permissions": ["CAN_VIEW_AGENT_STUDIO_ACCESS"]
    }
  ],
  "roles_count": 1
}
```

---

### Method 3: Postman / Insomnia

1. Import the collection from `TechOps_API_Collection.json` (if exists)
2. Or create a new collection with these endpoints:

**External Login:**
- Method: POST
- URL: `http://localhost:8000/auth/external-login`
- Headers: `Content-Type: application/json`
- Body (JSON):
  ```json
  {
    "email": "test@example.com",
    "provider": "OKTA",
    "external_id": "00u123456",
    "first_name": "Test",
    "last_name": "User"
  }
  ```

**Get Current User:**
- Method: GET
- URL: `http://localhost:8000/auth/me`
- Headers: `Authorization: Bearer {{token}}`

---

### Method 4: Python Interactive Test

```python
import requests
import json

# Configuration
BASE_URL = "http://localhost:8000"
EMAIL = "test@example.com"

# Test external login
response = requests.post(
    f"{BASE_URL}/auth/external-login",
    json={
        "email": EMAIL,
        "provider": "OKTA",
        "external_id": "00u123456",
        "first_name": "Test",
        "last_name": "User"
    }
)

print(f"Status: {response.status_code}")
data = response.json()
print(json.dumps(data, indent=2))

# Extract token
token = data['access_token']
print(f"\nToken: {token[:50]}...")

# Test authenticated endpoint
me_response = requests.get(
    f"{BASE_URL}/auth/me",
    headers={"Authorization": f"Bearer {token}"}
)

print(f"\nMe endpoint: {me_response.status_code}")
print(json.dumps(me_response.json(), indent=2))
```

---

## Unit Tests

Run the comprehensive unit test suite:

```bash
# Run all tests
pytest tests/test_external_auth_complete.py -v

# Run with coverage
pytest tests/test_external_auth_complete.py --cov=api.features.auth --cov-report=html

# Run specific test class
pytest tests/test_external_auth_complete.py::TestExternalAuthRepository -v

# Run specific test
pytest tests/test_external_auth_complete.py::TestExternalAuthOrchestrator::test_authenticate_new_user -v
```

---

## Verification Checklist

After running tests, verify the following:

### Database Checks

```sql
-- 1. Check GUEST role exists
SELECT * FROM phtnai_roles WHERE role_id = 'GUEST';

-- 2. Check GUEST permission exists
SELECT p.* 
FROM phtnai_permissions p
WHERE p.permission_id = 'CAN_VIEW_AGENT_STUDIO_ACCESS';

-- 3. Check GUEST role has permission
SELECT r.role_id, p.permission_id
FROM phtnai_roles r
JOIN phtnai_roles_permissions rp ON r.id = rp.role_id
JOIN phtnai_permissions p ON rp.permission_id = p.id
WHERE r.role_id = 'GUEST';

-- 4. Check new users were created
SELECT user_id, email, username, user_type, status, external_auth_provider
FROM phtnai_users
WHERE user_type = 'EXTERNAL'
ORDER BY created_at DESC
LIMIT 10;

-- 5. Check users have GUEST role assigned
SELECT u.email, r.role_id
FROM phtnai_users u
JOIN phtnai_users_roles ur ON u.id = ur.user_id
JOIN phtnai_roles r ON ur.role_id = r.id
WHERE u.user_type = 'EXTERNAL'
AND r.role_id = 'GUEST';

-- 6. Check guest context exists
SELECT * FROM phtnai_tenant_group WHERE tenant_group_name = 'guest';
SELECT * FROM phtnai_tenant WHERE tenant_name = 'guest';
SELECT * FROM phtnai_domain WHERE domain_name = 'guest';
```

### Expected Results

✅ **New User Creation:**
- User created in `phtnai_users` table
- `user_id` format: `GUEST-XXXXXXXX` (8 characters)
- `user_type` = `EXTERNAL`
- `status` = `ACTIVE`
- `external_auth_provider` set (e.g., `OKTA`)
- `external_auth_id` set

✅ **Role Assignment:**
- Entry in `phtnai_users_roles` linking user to GUEST role
- User has exactly 1 role initially

✅ **Permissions:**
- User has `CAN_VIEW_AGENT_STUDIO_ACCESS` permission
- `permissions_count` = 1

✅ **Context:**
- User assigned to guest tenant group
- User assigned to guest tenant
- User assigned to guest domain
- Context names are all "guest"

✅ **JWT Token:**
- Valid JWT format
- Contains user_id, email, roles, permissions
- Contains tenant_group_id, tenant_id, domain_id
- Contains auth_provider
- Has expiration time (default 1 hour)

✅ **No Duplicates:**
- Same email logging in twice should return same user_id
- No duplicate user records created

---

## Troubleshooting

### Issue: "GUEST role not found"

**Solution:**
```bash
# Run the GUEST role creation script
psql -U your_user -d phtnai-platform-db -f sql/new/pre_populate/007_1_pp_phtnai_guest_role.sql
```

### Issue: "Permission not found"

**Solution:**
Ensure `CAN_VIEW_AGENT_STUDIO_ACCESS` permission exists:
```sql
INSERT INTO phtnai_permissions (id, permission_id, name, description)
VALUES (
    gen_random_uuid(),
    'CAN_VIEW_AGENT_STUDIO_ACCESS',
    'Can View Agent Studio Access',
    'Allows user to view and access the agent studio interface'
);
```

### Issue: "Cannot connect to database"

**Solution:**
Check database connection in `core/config.py` and ensure database is running.

### Issue: "Invalid provider"

**Solution:**
Use one of the supported providers: `OKTA`, `AZURE_AD`, `GOOGLE`, `INTRA`, `MICROSOFT`, `SAML`

### Issue: "Duplicate username"

This shouldn't happen with the current implementation (random suffix is added if username exists).
If it does, check the `user_creation_service.py` logic.

---

## Performance Benchmarks

Expected performance (approximate):

| Operation | Time | Queries |
|-----------|------|---------|
| New User (first login) | 50-100ms | 8-12 |
| Existing User (second login) | 20-30ms | 4-5 |
| JWT Generation | <5ms | 0 |
| Token Validation | <5ms | 0 |

---

## Security Considerations

When testing, consider:

1. **Token Security:**
   - Tokens should be transmitted over HTTPS only
   - Tokens should have expiration time
   - Tokens should not be logged in plaintext

2. **User Data:**
   - Email addresses should be validated
   - External IDs should be stored securely
   - Metadata should be sanitized

3. **Rate Limiting:**
   - Consider implementing rate limiting for auth endpoints
   - Prevent brute force attacks

4. **Audit Logging:**
   - All authentication attempts should be logged
   - Include timestamp, email, provider, result

---

## Next Steps

After successful testing:

1. **Production Deployment:**
   - Review security settings
   - Configure proper JWT secrets
   - Set up HTTPS
   - Configure rate limiting

2. **Monitoring:**
   - Set up alerts for failed authentications
   - Monitor user creation rate
   - Track GUEST role usage

3. **Documentation:**
   - Update API documentation
   - Create user guides
   - Document provider-specific setup

---

## Support

For issues or questions:
- Check [COMPLETE_GUIDE.md](../api/features/auth/COMPLETE_GUIDE.md)
- Review logs in `logs/` directory
- Contact the development team

---

**Last Updated:** October 21, 2025  
**Version:** 2.0.0

