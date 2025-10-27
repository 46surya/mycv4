"""
Example usage of External Authentication API

This file demonstrates how to test the external authentication
endpoints with different providers.
"""

import requests
import json

# Base URL
BASE_URL = "http://localhost:8000/api/v1"

# ========================================================================
# Example 1: Okta Authentication - New User (Guest Provisioning)
# ========================================================================

def test_okta_new_user():
    """Test Okta authentication for a new user (will create guest user)"""
    
    url = f"{BASE_URL}/auth/external-login"
    
    payload = {
        "email": "new.user@company.com",
        "provider": "OKTA",
        "external_id": "00u1234567890abcdef",
        "id_token": "eyJraWQiOiJxMnJ...",  # Optional: for token verification
        "first_name": "New",
        "last_name": "User",
        "metadata": {
            "department": "Engineering",
            "manager": "manager@company.com",
            "location": "San Francisco"
        }
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Okta Login Successful (New User - Guest Provisioning)")
        print(f"   User ID: {data['user']['user_id']}")
        print(f"   Email: {data['user']['email']}")
        print(f"   User Type: {data['user']['user_type']}")
        print(f"   Roles: {[role['role_id'] for role in data['roles']]}")
        print(f"   Permissions Count: {data['permissions_count']}")
        print(f"   Access Token: {data['access_token'][:50]}...")
        print()
        return data['access_token']
    else:
        print(f"❌ Login Failed: {response.status_code}")
        print(f"   Error: {response.text}")
        return None


# ========================================================================
# Example 2: Okta Authentication - Existing User
# ========================================================================

def test_okta_existing_user():
    """Test Okta authentication for an existing user"""
    
    url = f"{BASE_URL}/auth/external-login"
    
    payload = {
        "email": "new.user@company.com",  # Same email as above
        "provider": "OKTA",
        "external_id": "00u1234567890abcdef"
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Okta Login Successful (Existing User)")
        print(f"   User ID: {data['user']['user_id']}")
        print(f"   Roles: {[role['role_id'] for role in data['roles']]}")
        print(f"   Permissions Count: {data['permissions_count']}")
        print()
        return data['access_token']
    else:
        print(f"❌ Login Failed: {response.status_code}")
        print(f"   Error: {response.text}")
        return None


# ========================================================================
# Example 3: Azure AD Authentication
# ========================================================================

def test_azure_ad():
    """Test Azure AD authentication"""
    
    url = f"{BASE_URL}/auth/external-login"
    
    payload = {
        "email": "azure.user@company.com",
        "provider": "AZURE_AD",
        "external_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
        "first_name": "Azure",
        "last_name": "User",
        "metadata": {
            "tenant_id": "company.onmicrosoft.com",
            "object_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef"
        }
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Azure AD Login Successful")
        print(f"   User ID: {data['user']['user_id']}")
        print(f"   Email: {data['user']['email']}")
        print(f"   Roles: {[role['role_id'] for role in data['roles']]}")
        print()
        return data['access_token']
    else:
        print(f"❌ Login Failed: {response.status_code}")
        print(f"   Error: {response.text}")
        return None


# ========================================================================
# Example 4: Google Authentication
# ========================================================================

def test_google():
    """Test Google authentication"""
    
    url = f"{BASE_URL}/auth/external-login"
    
    payload = {
        "email": "google.user@gmail.com",
        "provider": "GOOGLE",
        "external_id": "123456789012345678901",
        "first_name": "Google",
        "last_name": "User"
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Google Login Successful")
        print(f"   User ID: {data['user']['user_id']}")
        print(f"   Email: {data['user']['email']}")
        print(f"   Roles: {[role['role_id'] for role in data['roles']]}")
        print()
        return data['access_token']
    else:
        print(f"❌ Login Failed: {response.status_code}")
        print(f"   Error: {response.text}")
        return None


# ========================================================================
# Example 5: Intra Login
# ========================================================================

def test_intra_login():
    """Test internal company authentication"""
    
    url = f"{BASE_URL}/auth/external-login"
    
    payload = {
        "email": "intra.user@company.com",
        "provider": "INTRA",
        "external_id": "intra_emp_12345",
        "first_name": "Intra",
        "last_name": "User",
        "metadata": {
            "employee_id": "EMP12345",
            "department": "Sales",
            "location": "New York"
        }
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Intra Login Successful")
        print(f"   User ID: {data['user']['user_id']}")
        print(f"   Email: {data['user']['email']}")
        print(f"   Roles: {[role['role_id'] for role in data['roles']]}")
        print()
        return data['access_token']
    else:
        print(f"❌ Login Failed: {response.status_code}")
        print(f"   Error: {response.text}")
        return None


# ========================================================================
# Example 6: Get Current User Info
# ========================================================================

def test_get_current_user(access_token):
    """Test getting current user info using JWT token"""
    
    url = f"{BASE_URL}/auth/me"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Get Current User Successful")
        print(f"   User ID: {data['id']}")
        print(f"   Email: {data['email']}")
        print(f"   Name: {data['name']}")
        print(f"   Roles: {[role.get('role_id', role.get('name')) for role in data['roles']]}")
        print()
    else:
        print(f"❌ Get User Failed: {response.status_code}")
        print(f"   Error: {response.text}")


# ========================================================================
# Example 7: Get User Permissions
# ========================================================================

def test_get_permissions(access_token):
    """Test getting user permissions"""
    
    url = f"{BASE_URL}/auth/permissions"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Get Permissions Successful")
        print(f"   Total Permissions: {data['permissions_count']}")
        print(f"   Permissions: {data['permissions']}")
        print()
    else:
        print(f"❌ Get Permissions Failed: {response.status_code}")
        print(f"   Error: {response.text}")


# ========================================================================
# Example 8: Test Invalid Provider
# ========================================================================

def test_invalid_provider():
    """Test authentication with invalid provider"""
    
    url = f"{BASE_URL}/auth/external-login"
    
    payload = {
        "email": "test@example.com",
        "provider": "INVALID_PROVIDER",
        "external_id": "123"
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 400:
        print("✅ Invalid Provider Test Passed (Expected 400)")
        print(f"   Error: {response.json()['detail']}")
        print()
    else:
        print(f"❌ Unexpected Response: {response.status_code}")


# ========================================================================
# Run All Tests
# ========================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("External Authentication API Tests")
    print("=" * 70)
    print()
    
    # Test 1: New user with Okta
    print("Test 1: Okta New User (Guest Provisioning)")
    print("-" * 70)
    token1 = test_okta_new_user()
    
    # Test 2: Same user logs in again
    if token1:
        print("Test 2: Okta Existing User")
        print("-" * 70)
        token2 = test_okta_existing_user()
        
        # Test 6: Get current user info
        if token2:
            print("Test 6: Get Current User Info")
            print("-" * 70)
            test_get_current_user(token2)
            
            # Test 7: Get user permissions
            print("Test 7: Get User Permissions")
            print("-" * 70)
            test_get_permissions(token2)
    
    # Test 3: Azure AD
    print("Test 3: Azure AD Authentication")
    print("-" * 70)
    test_azure_ad()
    
    # Test 4: Google
    print("Test 4: Google Authentication")
    print("-" * 70)
    test_google()
    
    # Test 5: Intra Login
    print("Test 5: Intra Login")
    print("-" * 70)
    test_intra_login()
    
    # Test 8: Invalid provider
    print("Test 8: Invalid Provider")
    print("-" * 70)
    test_invalid_provider()
    
    print("=" * 70)
    print("All Tests Completed!")
    print("=" * 70)


# ========================================================================
# CURL Examples
# ========================================================================

"""
# Example 1: Okta Login
curl -X POST http://localhost:8000/api/v1/auth/external-login \\
  -H "Content-Type: application/json" \\
  -d '{
    "email": "new.user@company.com",
    "provider": "OKTA",
    "external_id": "00u1234567890abcdef",
    "first_name": "New",
    "last_name": "User"
  }'

# Example 2: Azure AD Login
curl -X POST http://localhost:8000/api/v1/auth/external-login \\
  -H "Content-Type: application/json" \\
  -d '{
    "email": "azure.user@company.com",
    "provider": "AZURE_AD",
    "external_id": "a1b2c3d4-e5f6-7890-1234-567890abcdef",
    "first_name": "Azure",
    "last_name": "User"
  }'

# Example 3: Get Current User
curl -X GET http://localhost:8000/api/v1/auth/me \\
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"

# Example 4: Get User Permissions
curl -X GET http://localhost:8000/api/v1/auth/permissions \\
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
"""

