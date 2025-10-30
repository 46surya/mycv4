"""
Tests for Authentication System
"""

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_register():
    """Test user registration"""
    response = client.post("/register", json={
        "email": "test@example.com",
        "password": "SecurePass123!",
        "first_name": "John",
        "last_name": "Doe"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["first_name"] == "John"
    assert "user_id" in data


def test_register_duplicate_email():
    """Test registering with duplicate email"""
    # First registration
    client.post("/register", json={
        "email": "duplicate@example.com",
        "password": "Pass123!",
        "first_name": "First",
        "last_name": "User"
    })
    
    # Second registration with same email
    response = client.post("/register", json={
        "email": "duplicate@example.com",
        "password": "Pass456!",
        "first_name": "Second",
        "last_name": "User"
    })
    
    assert response.status_code == 409
    assert "already registered" in response.json()["detail"]


def test_login_success():
    """Test successful login"""
    # Register user
    client.post("/register", json={
        "email": "login@example.com",
        "password": "LoginPass123!",
        "first_name": "Login",
        "last_name": "Test"
    })
    
    # Login
    response = client.post("/login", json={
        "email": "login@example.com",
        "password": "LoginPass123!"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password():
    """Test login with wrong password"""
    # Register user
    client.post("/register", json={
        "email": "wrongpass@example.com",
        "password": "CorrectPass123!",
        "first_name": "Wrong",
        "last_name": "Pass"
    })
    
    # Login with wrong password
    response = client.post("/login", json={
        "email": "wrongpass@example.com",
        "password": "WrongPassword!"
    })
    
    assert response.status_code == 401
    assert "Invalid credentials" in response.json()["detail"]


def test_get_profile_authenticated():
    """Test getting profile with valid token"""
    # Register and login
    client.post("/register", json={
        "email": "profile@example.com",
        "password": "ProfilePass123!",
        "first_name": "Profile",
        "last_name": "User"
    })
    
    login_response = client.post("/login", json={
        "email": "profile@example.com",
        "password": "ProfilePass123!"
    })
    
    token = login_response.json()["access_token"]
    
    # Get profile
    response = client.get("/profile", headers={
        "Authorization": f"Bearer {token}"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "profile@example.com"
    assert data["first_name"] == "Profile"


def test_get_profile_no_token():
    """Test getting profile without token"""
    response = client.get("/profile")
    
    assert response.status_code == 422  # Missing required header


def test_get_profile_invalid_token():
    """Test getting profile with invalid token"""
    response = client.get("/profile", headers={
        "Authorization": "Bearer invalid-token"
    })
    
    assert response.status_code == 401
    assert "Invalid token" in response.json()["detail"]


# Run with: pytest test_auth.py -v
