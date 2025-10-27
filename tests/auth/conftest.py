"""
Pytest configuration and fixtures for authentication tests.

This module provides shared fixtures, mocks, and utilities for testing
the login authentication system.
"""

import pytest
import asyncio
from datetime import datetime, timedelta
from typing import AsyncGenerator, Dict, Any
from unittest.mock import Mock, AsyncMock, MagicMock
import asyncpg
from fastapi import Request
from fastapi.testclient import TestClient

# Test data constants
TEST_USER_EMAIL = "test@phtn.ai"
TEST_USER_PASSWORD = "TestPassword@2024"
TEST_USER_ID = "00000000-0000-0000-0000-000000000001"
TEST_SESSION_ID = "test-session-id-12345"
TEST_JWT_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.test.token"

# Mock user data
MOCK_USER_RECORD = {
    'id': TEST_USER_ID,
    'email': TEST_USER_EMAIL,
    'password_hash': '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS4HBX3dO',  # TestPassword@2024
    'full_name': 'Test User',
    'first_name': 'Test',
    'last_name': 'User',
    'user_type': 'STANDARD_USER',
    'tenant_group_id': '00000000-0000-0000-0000-000000000010',
    'tenant_id': '00000000-0000-0000-0000-000000000011',
    'domain_id': '00000000-0000-0000-0000-000000000012',
    'primary_team_id': '00000000-0000-0000-0000-000000000013',
    'tenant_group_name': 'Test Group',
    'tenant_name': 'Test Tenant',
    'domain_name': 'Test Domain',
    'team_name': 'Test Team',
    'status': 'ACTIVE',
    'is_deleted': False,
    'created_at': datetime.utcnow(),
    'updated_at': datetime.utcnow()
}

# Mock roles data
MOCK_ROLES = [
    {
        'role_id': 'TEST-ROLE-1',
        'role_name': 'Test Role',
        'role_description': 'Test role description'
    }
]

# Mock permissions data
MOCK_PERMISSIONS = [
    {'permission_id': 'CAN_VIEW_USER'},
    {'permission_id': 'CAN_EDIT_USER'},
    {'permission_id': 'CAN_MANAGE_USER'},
    {'permission_id': 'CAN_VIEW_PROJECT'},
    {'permission_id': 'CAN_EDIT_PROJECT'}
]


@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def mock_db_connection():
    """
    Mock asyncpg database connection with common queries.
    
    This mock ensures NO actual database connection is made,
    making tests safe for CI/CD pipelines where DB is not available.
    
    Returns:
        AsyncMock: Mocked database connection with fetch/fetchrow/execute methods
    """
    conn = AsyncMock(spec=asyncpg.Connection)
    
    # Track query calls for debugging
    query_log = []
    
    # Mock user lookup query
    async def mock_fetchrow(*args, **kwargs):
        query = args[0] if args else ""
        query_log.append(('fetchrow', query))
        
        if "phtnai_users" in query and "WHERE u.email" in query:
            # Check email parameter
            email_param = kwargs.get('email') or (args[1] if len(args) > 1 else None)
            if email_param == TEST_USER_EMAIL:
                return MOCK_USER_RECORD
            return None
        return None
    
    # Mock roles query
    async def mock_fetch(*args, **kwargs):
        query = args[0] if args else ""
        query_log.append(('fetch', query))
        
        # Roles query
        if "phtnai_users_roles" in query or "phtnai_roles" in query:
            return MOCK_ROLES
        
        # Permissions query
        if "phtnai_users_permissions" in query or "phtnai_permissions" in query:
            return MOCK_PERMISSIONS
        
        # Login attempts query (for lockout check)
        if "phtnai_login_attempts" in query:
            return []  # No failed attempts by default
        
        return []
    
    # Mock execute for INSERT/UPDATE
    async def mock_execute(*args, **kwargs):
        query = args[0] if args else ""
        query_log.append(('execute', query))
        return "INSERT 0 1"
    
    conn.fetchrow = AsyncMock(side_effect=mock_fetchrow)
    conn.fetch = AsyncMock(side_effect=mock_fetch)
    conn.execute = AsyncMock(side_effect=mock_execute)
    conn.query_log = query_log  # For debugging in tests
    
    # Ensure connection never actually connects
    conn.close = AsyncMock()
    conn._connection = None
    
    return conn


@pytest.fixture
def mock_request():
    """
    Mock FastAPI Request object.
    
    Returns:
        Mock: Mocked FastAPI Request with headers and client info
    """
    request = Mock(spec=Request)
    request.headers = {
        'User-Agent': 'pytest/1.0',
        'X-Forwarded-For': '127.0.0.1'
    }
    request.client = Mock()
    request.client.host = '127.0.0.1'
    return request


@pytest.fixture
def valid_login_request():
    """
    Valid login request data.
    
    Returns:
        Dict: Valid email and password
    """
    return {
        "email": TEST_USER_EMAIL,
        "password": TEST_USER_PASSWORD
    }


@pytest.fixture
def invalid_login_request():
    """
    Invalid login request data.
    
    Returns:
        Dict: Invalid credentials
    """
    return {
        "email": "nonexistent@phtn.ai",
        "password": "WrongPassword123"
    }


@pytest.fixture
def mock_redis_client():
    """
    Mock Redis client for rate limiting tests.
    
    Returns:
        AsyncMock: Mocked Redis client
    """
    redis = AsyncMock()
    redis.get = AsyncMock(return_value=None)
    redis.set = AsyncMock(return_value=True)
    redis.incr = AsyncMock(return_value=1)
    redis.expire = AsyncMock(return_value=True)
    redis.delete = AsyncMock(return_value=True)
    return redis


@pytest.fixture
def mock_jwt_utils(monkeypatch):
    """
    Mock JWT utility functions.
    
    Args:
        monkeypatch: Pytest monkeypatch fixture
        
    Returns:
        Dict: Mocked JWT functions
    """
    def mock_create_jwt_token(payload, expires_delta):
        return TEST_JWT_TOKEN
    
    def mock_verify_jwt_token(token):
        if token == TEST_JWT_TOKEN:
            return {
                "user_id": TEST_USER_ID,
                "email": TEST_USER_EMAIL,
                "session_id": TEST_SESSION_ID
            }
        return None
    
    monkeypatch.setattr(
        "api.features.auth.jwt_utils.create_jwt_token",
        mock_create_jwt_token
    )
    monkeypatch.setattr(
        "api.features.auth.jwt_utils.verify_jwt_token",
        mock_verify_jwt_token
    )
    
    return {
        "create_jwt_token": mock_create_jwt_token,
        "verify_jwt_token": mock_verify_jwt_token
    }


@pytest.fixture
def mock_security_functions(monkeypatch):
    """
    Mock security-related functions to prevent any external dependencies.
    
    These mocks ensure NO actual Redis/Database operations occur,
    making tests safe for CI/CD pipelines.
    
    Args:
        monkeypatch: Pytest monkeypatch fixture
        
    Returns:
        Dict: Mocked security functions with call tracking
    """
    # Track calls for test verification
    call_tracker = {
        'rate_limit_checks': [],
        'lockout_checks': [],
        'failed_logins': [],
        'successful_logins': [],
        'reset_attempts': [],
        'store_sessions': [],
        'reset_limits': []
    }
    
    async def mock_check_rate_limit(request, email):
        call_tracker['rate_limit_checks'].append({'email': email, 'ip': request.client.host})
        # No rate limit by default
        pass
    
    async def mock_check_account_locked(conn, email):
        call_tracker['lockout_checks'].append({'email': email})
        return False, None  # Not locked by default
    
    async def mock_track_failed_login(conn, email, ip, user_agent):
        call_tracker['failed_logins'].append({'email': email, 'ip': ip})
        pass
    
    async def mock_track_successful_login(conn, user_id, email, ip, user_agent, session_id):
        call_tracker['successful_logins'].append({'user_id': user_id, 'email': email, 'session_id': session_id})
        pass
    
    async def mock_reset_failed_attempts(conn, email):
        call_tracker['reset_attempts'].append({'email': email})
        pass
    
    async def mock_store_session(conn, session_id, user_id, token, expires_at, ip, user_agent):
        call_tracker['store_sessions'].append({'session_id': session_id, 'user_id': user_id})
        pass
    
    async def mock_reset_rate_limit(email, ip):
        call_tracker['reset_limits'].append({'email': email, 'ip': ip})
        pass
    
    # Patch all security functions
    monkeypatch.setattr(
        "api.features.auth.routes.check_login_rate_limit",
        mock_check_rate_limit
    )
    monkeypatch.setattr(
        "api.features.auth.routes.check_account_locked",
        mock_check_account_locked
    )
    monkeypatch.setattr(
        "api.features.auth.routes.track_failed_login",
        mock_track_failed_login
    )
    monkeypatch.setattr(
        "api.features.auth.routes.track_successful_login",
        mock_track_successful_login
    )
    monkeypatch.setattr(
        "api.features.auth.routes.reset_failed_attempts",
        mock_reset_failed_attempts
    )
    monkeypatch.setattr(
        "api.features.auth.routes.store_session",
        mock_store_session
    )
    monkeypatch.setattr(
        "api.features.auth.routes.reset_login_rate_limit",
        mock_reset_rate_limit
    )
    
    return {
        "check_rate_limit": mock_check_rate_limit,
        "check_account_locked": mock_check_account_locked,
        "track_failed_login": mock_track_failed_login,
        "track_successful_login": mock_track_successful_login,
        "reset_failed_attempts": mock_reset_failed_attempts,
        "store_session": mock_store_session,
        "reset_rate_limit": mock_reset_rate_limit,
        "call_tracker": call_tracker  # For test verification
    }


@pytest.fixture
async def mock_get_db_connection(monkeypatch, mock_db_connection):
    """
    Mock database connection getter to prevent actual DB connections.
    
    This fixture ensures that no actual database connection is attempted
    during tests, making it safe for CI/CD pipelines.
    
    Args:
        monkeypatch: Pytest monkeypatch fixture
        mock_db_connection: Mocked database connection
        
    Returns:
        AsyncMock: Mocked get_db_connection function
    """
    async def mock_conn():
        # Return mock connection instead of real one
        return mock_db_connection
    
    # Patch all possible import paths
    monkeypatch.setattr(
        "api.features.auth.database.get_db_connection",
        mock_conn
    )
    monkeypatch.setattr(
        "api.features.auth.routes.get_db_connection",
        mock_conn
    )
    
    # Also patch the connection pool to prevent initialization
    mock_pool = AsyncMock()
    mock_pool.acquire = AsyncMock(return_value=mock_db_connection)
    mock_pool.close = AsyncMock()
    
    monkeypatch.setattr(
        "api.features.auth.database._db_pool",
        mock_pool
    )
    monkeypatch.setattr(
        "api.features.auth.database.get_db_pool",
        AsyncMock(return_value=mock_pool)
    )
    
    return mock_conn


# Helper functions for tests
def assert_successful_login_response(response_data: Dict[str, Any]):
    """
    Assert that a login response has all required fields.
    
    Args:
        response_data: Response JSON data
    """
    assert "session_id" in response_data
    assert "message" in response_data
    assert response_data["message"] == "Login successful"
    assert "access_token" in response_data
    assert "token_type" in response_data
    assert response_data["token_type"] == "bearer"
    assert "expires_in" in response_data
    assert "user" in response_data
    
    user_data = response_data["user"]
    assert "id" in user_data
    assert "email" in user_data
    assert "name" in user_data
    assert "user_type" in user_data
    assert "roles" in user_data
    assert "permissions" in user_data
    assert "total_roles" in user_data
    assert "total_permissions" in user_data


def assert_error_response(response_data: Dict[str, Any], expected_detail: str = None):
    """
    Assert that an error response has the correct structure.
    
    Args:
        response_data: Response JSON data
        expected_detail: Expected error detail message (optional)
    """
    assert "detail" in response_data
    if expected_detail:
        assert response_data["detail"] == expected_detail

