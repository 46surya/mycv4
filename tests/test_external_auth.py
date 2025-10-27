#!/usr/bin/env python3
"""
External Authentication Testing Script
========================================

This script tests the external authentication endpoint with various scenarios:
1. New user creation with GUEST role
2. Existing user authentication
3. Multiple providers (Okta, Azure AD, Google)
4. Error handling
5. JWT token validation

Requirements:
- Running FastAPI server
- Database with GUEST role configured
- Network access to API endpoint

Usage:
    python test_external_auth.py
    python test_external_auth.py --host localhost --port 8000
    python test_external_auth.py --verbose

Author: PHTN AI Platform Team
Version: 2.0.0
Created: 2025-10-21
"""

import requests
import json
import jwt
import argparse
from datetime import datetime
from typing import Dict, Any, Optional
import sys
from colorama import init, Fore, Style
import time

# Initialize colorama for colored output
init(autoreset=True)

# ============================================================================
# CONFIGURATION
# ============================================================================

class TestConfig:
    """Test configuration"""
    API_BASE_URL = "http://localhost:8000"
    AUTH_ENDPOINT = "/api/v1/auth/external-login"  # Updated to match actual route
    ME_ENDPOINT = "/api/v1/auth/me"
    PERMISSIONS_ENDPOINT = "/api/v1/auth/permissions"
    TIMEOUT = 10
    
    # Test users
    TEST_USERS = [
        {
            "email": "test.user1@example.com",
            "provider": "OKTA",
            "external_id": "00u1234567890abcdef",
            "first_name": "Test",
            "last_name": "User One",
            "metadata": {
                "department": "Engineering",
                "team": "Platform"
            }
        },
        {
            "email": "test.user2@example.com",
            "provider": "AZURE_AD",
            "external_id": "azure-user-123",
            "first_name": "Test",
            "last_name": "User Two",
            "metadata": {
                "department": "Product",
                "office": "Remote"
            }
        },
        {
            "email": "test.user3@example.com",
            "provider": "GOOGLE",
            "external_id": "google-user-456",
            "first_name": "Test",
            "last_name": "User Three"
        }
    ]


# ============================================================================
# TEST UTILITIES
# ============================================================================

class TestLogger:
    """Colored logging for test results"""
    
    @staticmethod
    def info(message: str):
        print(f"{Fore.BLUE}ℹ️  {message}{Style.RESET_ALL}")
    
    @staticmethod
    def success(message: str):
        print(f"{Fore.GREEN}✅ {message}{Style.RESET_ALL}")
    
    @staticmethod
    def error(message: str):
        print(f"{Fore.RED}❌ {message}{Style.RESET_ALL}")
    
    @staticmethod
    def warning(message: str):
        print(f"{Fore.YELLOW}⚠️  {message}{Style.RESET_ALL}")
    
    @staticmethod
    def header(message: str):
        print(f"\n{Fore.CYAN}{'=' * 80}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{message.center(80)}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'=' * 80}{Style.RESET_ALL}\n")
    
    @staticmethod
    def subheader(message: str):
        print(f"\n{Fore.MAGENTA}{'-' * 80}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{message}{Style.RESET_ALL}")
        print(f"{Fore.MAGENTA}{'-' * 80}{Style.RESET_ALL}")


# ============================================================================
# TEST FUNCTIONS
# ============================================================================

def check_server_health(base_url: str) -> bool:
    """
    Check if the server is running and accessible
    
    Args:
        base_url: API base URL
    
    Returns:
        bool: True if server is healthy, False otherwise
    """
    try:
        TestLogger.info(f"Checking server health at {base_url}")
        response = requests.get(f"{base_url}/health", timeout=5)
        
        if response.status_code == 200:
            TestLogger.success(f"Server is healthy: {response.status_code}")
            return True
        else:
            TestLogger.warning(f"Server returned status: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        TestLogger.error(f"Cannot connect to server at {base_url}")
        TestLogger.info("Make sure the server is running: python main.py")
        return False
    except Exception as e:
        TestLogger.error(f"Health check failed: {str(e)}")
        return False


def test_external_login(
    base_url: str,
    user_data: Dict[str, Any],
    verbose: bool = False
) -> Optional[Dict[str, Any]]:
    """
    Test external login endpoint
    
    Args:
        base_url: API base URL
        user_data: User data for authentication
        verbose: Print detailed response
    
    Returns:
        Response data if successful, None otherwise
    """
    url = f"{base_url}{TestConfig.AUTH_ENDPOINT}"
    
    TestLogger.subheader(f"Testing: {user_data['email']} via {user_data['provider']}")
    
    try:
        # Send request
        TestLogger.info(f"POST {url}")
        if verbose:
            print(f"\n{Fore.WHITE}Request Body:{Style.RESET_ALL}")
            print(json.dumps(user_data, indent=2))
        
        start_time = time.time()
        response = requests.post(
            url,
            json=user_data,
            headers={"Content-Type": "application/json"},
            timeout=TestConfig.TIMEOUT
        )
        elapsed_time = time.time() - start_time
        
        # Check response
        TestLogger.info(f"Response Status: {response.status_code} (in {elapsed_time:.3f}s)")
        
        if response.status_code == 200:
            data = response.json()
            
            # Validate response structure
            assert "access_token" in data, "Missing access_token"
            assert "user" in data, "Missing user"
            assert "roles" in data, "Missing roles"
            assert "permissions" in data, "Missing permissions"
            assert "context" in data, "Missing context"
            
            TestLogger.success(f"Authentication successful!")
            
            # Print key information
            print(f"\n{Fore.WHITE}User Information:{Style.RESET_ALL}")
            print(f"  Email: {data['user']['email']}")
            print(f"  User ID: {data['user']['user_id']}")
            print(f"  Username: {data['user']['username']}")
            print(f"  Display Name: {data['user'].get('display_name', 'N/A')}")
            print(f"  Type: {data['user']['user_type']}")
            print(f"  Status: {data['user']['status']}")
            
            print(f"\n{Fore.WHITE}Context:{Style.RESET_ALL}")
            print(f"  Tenant Group: {data['context'].get('tenant_group_name', 'N/A')}")
            print(f"  Tenant: {data['context'].get('tenant_name', 'N/A')}")
            print(f"  Domain: {data['context'].get('domain_name', 'N/A')}")
            
            print(f"\n{Fore.WHITE}Roles & Permissions:{Style.RESET_ALL}")
            print(f"  Roles: {data['roles']}")
            print(f"  Permissions: {len(data['permissions'])} permissions")
            if data['permissions']:
                print(f"  Sample Permissions: {data['permissions'][:3]}")
            
            print(f"\n{Fore.WHITE}Token:{Style.RESET_ALL}")
            print(f"  Type: {data['token_type']}")
            print(f"  Expires In: {data['expires_in']}s ({data['expires_in'] // 3600}h)")
            print(f"  Token: {data['access_token'][:50]}...")
            
            if verbose:
                print(f"\n{Fore.WHITE}Full Response:{Style.RESET_ALL}")
                print(json.dumps(data, indent=2, default=str))
            
            return data
            
        else:
            TestLogger.error(f"Authentication failed: {response.status_code}")
            print(f"\n{Fore.RED}Error Response:{Style.RESET_ALL}")
            try:
                error_data = response.json()
                print(json.dumps(error_data, indent=2))
            except:
                print(response.text)
            return None
            
    except requests.exceptions.Timeout:
        TestLogger.error("Request timed out")
        return None
    except requests.exceptions.RequestException as e:
        TestLogger.error(f"Request failed: {str(e)}")
        return None
    except AssertionError as e:
        TestLogger.error(f"Response validation failed: {str(e)}")
        return None
    except Exception as e:
        TestLogger.error(f"Test failed: {str(e)}")
        return None


def decode_jwt_token(token: str, verbose: bool = False) -> Optional[Dict[str, Any]]:
    """
    Decode and validate JWT token
    
    Args:
        token: JWT token string
        verbose: Print detailed token info
    
    Returns:
        Decoded token payload if valid, None otherwise
    """
    TestLogger.subheader("JWT Token Analysis")
    
    try:
        # Decode without verification (for testing)
        # In production, you should verify the signature
        decoded = jwt.decode(token, options={"verify_signature": False})
        
        TestLogger.success("JWT token decoded successfully")
        
        print(f"\n{Fore.WHITE}Token Claims:{Style.RESET_ALL}")
        print(f"  User ID: {decoded.get('user_id')}")
        print(f"  Email: {decoded.get('email')}")
        print(f"  Username: {decoded.get('username')}")
        print(f"  Name: {decoded.get('name')}")
        print(f"  User Type: {decoded.get('user_type')}")
        print(f"  Auth Provider: {decoded.get('auth_provider')}")
        print(f"  Session ID: {decoded.get('session_id')}")
        
        print(f"\n{Fore.WHITE}Context:{Style.RESET_ALL}")
        print(f"  Tenant Group: {decoded.get('tenant_group_id')}")
        print(f"  Tenant: {decoded.get('tenant_id')}")
        print(f"  Domain: {decoded.get('domain_id')}")
        print(f"  Team: {decoded.get('team_id')}")
        
        print(f"\n{Fore.WHITE}Authorization:{Style.RESET_ALL}")
        print(f"  Roles: {decoded.get('roles')}")
        print(f"  Permissions: {decoded.get('permissions')}")
        
        print(f"\n{Fore.WHITE}Timestamps:{Style.RESET_ALL}")
        if 'iat' in decoded:
            iat = datetime.fromtimestamp(decoded['iat'])
            print(f"  Issued At: {iat}")
        if 'exp' in decoded:
            exp = datetime.fromtimestamp(decoded['exp'])
            print(f"  Expires At: {exp}")
            remaining = exp - datetime.now()
            print(f"  Time Remaining: {remaining}")
        
        if verbose:
            print(f"\n{Fore.WHITE}Full Token Payload:{Style.RESET_ALL}")
            print(json.dumps(decoded, indent=2, default=str))
        
        return decoded
        
    except jwt.DecodeError as e:
        TestLogger.error(f"Failed to decode JWT: {str(e)}")
        return None
    except Exception as e:
        TestLogger.error(f"Token analysis failed: {str(e)}")
        return None


def test_authenticated_endpoint(
    base_url: str,
    token: str,
    endpoint: str = "/auth/me"
) -> Optional[Dict[str, Any]]:
    """
    Test authenticated endpoint with JWT token
    
    Args:
        base_url: API base URL
        token: JWT access token
        endpoint: Endpoint to test
    
    Returns:
        Response data if successful, None otherwise
    """
    url = f"{base_url}{endpoint}"
    
    TestLogger.subheader(f"Testing Authenticated Endpoint: {endpoint}")
    
    try:
        TestLogger.info(f"GET {url}")
        
        response = requests.get(
            url,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            },
            timeout=TestConfig.TIMEOUT
        )
        
        TestLogger.info(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            TestLogger.success("Authenticated request successful!")
            
            print(f"\n{Fore.WHITE}Response:{Style.RESET_ALL}")
            print(json.dumps(data, indent=2, default=str))
            
            return data
        else:
            TestLogger.error(f"Request failed: {response.status_code}")
            print(response.text)
            return None
            
    except Exception as e:
        TestLogger.error(f"Authenticated request failed: {str(e)}")
        return None


def test_invalid_provider(base_url: str):
    """Test with invalid provider"""
    TestLogger.subheader("Testing Invalid Provider")
    
    invalid_data = {
        "email": "test@example.com",
        "provider": "INVALID_PROVIDER",
        "external_id": "test-123",
        "first_name": "Test",
        "last_name": "User"
    }
    
    url = f"{base_url}{TestConfig.AUTH_ENDPOINT}"
    
    try:
        response = requests.post(url, json=invalid_data, timeout=TestConfig.TIMEOUT)
        
        if response.status_code == 400:
            TestLogger.success("Invalid provider correctly rejected (400)")
            print(f"\n{Fore.WHITE}Error Response:{Style.RESET_ALL}")
            print(json.dumps(response.json(), indent=2))
        else:
            TestLogger.warning(f"Unexpected status code: {response.status_code}")
            
    except Exception as e:
        TestLogger.error(f"Test failed: {str(e)}")


def test_existing_user(base_url: str, user_data: Dict[str, Any]):
    """
    Test authenticating an existing user
    
    This tests that:
    1. First login creates the user
    2. Second login uses existing user (doesn't create duplicate)
    3. User data is consistent across logins
    """
    TestLogger.subheader("Testing Existing User Authentication")
    
    # First login - should create user
    TestLogger.info("First login (should create new user)...")
    first_response = test_external_login(base_url, user_data, verbose=False)
    
    if not first_response:
        TestLogger.error("First login failed")
        return
    
    first_user_id = first_response['user']['user_id']
    TestLogger.success(f"First login successful - User ID: {first_user_id}")
    
    # Wait a moment
    time.sleep(1)
    
    # Second login - should use existing user
    TestLogger.info("Second login (should use existing user)...")
    second_response = test_external_login(base_url, user_data, verbose=False)
    
    if not second_response:
        TestLogger.error("Second login failed")
        return
    
    second_user_id = second_response['user']['user_id']
    TestLogger.success(f"Second login successful - User ID: {second_user_id}")
    
    # Verify same user
    if first_user_id == second_user_id:
        TestLogger.success("✓ User ID matches (no duplicate created)")
    else:
        TestLogger.error("✗ User ID differs (duplicate user created!)")
    
    # Compare other fields
    if first_response['user']['email'] == second_response['user']['email']:
        TestLogger.success("✓ Email matches")
    else:
        TestLogger.error("✗ Email differs")
    
    if first_response['roles'] == second_response['roles']:
        TestLogger.success("✓ Roles match")
    else:
        TestLogger.warning("! Roles differ (might be expected if roles were updated)")


# ============================================================================
# MAIN TEST RUNNER
# ============================================================================

def run_all_tests(base_url: str, verbose: bool = False):
    """
    Run complete test suite
    
    Args:
        base_url: API base URL
        verbose: Enable verbose output
    """
    TestLogger.header("External Authentication Test Suite")
    
    # Check server health
    if not check_server_health(base_url):
        TestLogger.error("Server is not accessible. Exiting.")
        return False
    
    TestLogger.success("Server is accessible")
    
    # Test 1: New user authentication with different providers
    TestLogger.header("Test 1: New User Authentication")
    
    successful_tests = []
    
    for user_data in TestConfig.TEST_USERS:
        response = test_external_login(base_url, user_data, verbose=verbose)
        if response:
            successful_tests.append((user_data, response))
    
    if not successful_tests:
        TestLogger.error("All authentication tests failed. Cannot proceed with further tests.")
        return False
    
    TestLogger.success(f"{len(successful_tests)}/{len(TestConfig.TEST_USERS)} authentication tests passed")
    
    # Test 2: JWT Token Analysis
    TestLogger.header("Test 2: JWT Token Analysis")
    
    first_test_user, first_response = successful_tests[0]
    token = first_response['access_token']
    
    decoded = decode_jwt_token(token, verbose=verbose)
    if not decoded:
        TestLogger.warning("JWT decoding failed")
    
    # Test 3: Authenticated Endpoints
    TestLogger.header("Test 3: Authenticated Endpoints")
    
    # Test /auth/me
    me_response = test_authenticated_endpoint(base_url, token, "/auth/me")
    
    # Test /auth/permissions
    perms_response = test_authenticated_endpoint(base_url, token, "/auth/permissions")
    
    # Test 4: Invalid Provider
    TestLogger.header("Test 4: Error Handling - Invalid Provider")
    test_invalid_provider(base_url)
    
    # Test 5: Existing User Authentication
    TestLogger.header("Test 5: Existing User Authentication (No Duplicate)")
    test_existing_user(base_url, TestConfig.TEST_USERS[0])
    
    # Summary
    TestLogger.header("Test Summary")
    TestLogger.success(f"Completed all test scenarios")
    TestLogger.info(f"Base URL: {base_url}")
    TestLogger.info(f"Total users tested: {len(successful_tests)}")
    TestLogger.info(f"Providers tested: {set(u[0]['provider'] for u in successful_tests)}")
    
    return True


# ============================================================================
# CLI
# ============================================================================

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Test External Authentication Endpoints",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python test_external_auth.py
  python test_external_auth.py --host localhost --port 8000
  python test_external_auth.py --verbose
  python test_external_auth.py --base-url http://api.phtnai.com:8000
        """
    )
    
    parser.add_argument(
        '--host',
        default='localhost',
        help='API host (default: localhost)'
    )
    
    parser.add_argument(
        '--port',
        type=int,
        default=8000,
        help='API port (default: 8000)'
    )
    
    parser.add_argument(
        '--base-url',
        help='Full base URL (overrides host and port)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose output'
    )
    
    args = parser.parse_args()
    
    # Determine base URL
    if args.base_url:
        base_url = args.base_url.rstrip('/')
    else:
        base_url = f"http://{args.host}:{args.port}"
    
    TestConfig.API_BASE_URL = base_url
    
    # Run tests
    success = run_all_tests(base_url, verbose=args.verbose)
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

