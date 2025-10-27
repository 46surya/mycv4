"""
Pytest fixtures for tenant management tests
"""

import pytest
import asyncio
from uuid import uuid4, UUID
from typing import Dict, Any
import asyncpg
from datetime import datetime

from api.features.auth.database import create_db_pool, close_db_pool


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def db_pool():
    """Create database connection pool for tests"""
    pool = await create_db_pool()
    yield pool
    await pool.close()


@pytest.fixture
async def clean_database(db_pool):
    """Clean database before and after each test"""
    async with db_pool.acquire() as conn:
        # Clean in reverse order of dependencies
        await conn.execute("DELETE FROM phtnai_ai_agent_catalog_specifications WHERE deleted_at IS NULL")
        await conn.execute("DELETE FROM phtnai_projects WHERE deleted_at IS NULL")
        await conn.execute("DELETE FROM phtnai_users_roles WHERE deleted_at IS NULL")
        await conn.execute("DELETE FROM phtnai_users WHERE deleted_at IS NULL")
        await conn.execute("DELETE FROM phtnai_team WHERE deleted_at IS NULL")
        await conn.execute("DELETE FROM phtnai_domain WHERE deleted_at IS NULL")
        await conn.execute("DELETE FROM phtnai_tenant WHERE deleted_at IS NULL")
        await conn.execute("DELETE FROM phtnai_tenant_group WHERE deleted_at IS NULL")
    
    yield
    
    # Clean again after test
    async with db_pool.acquire() as conn:
        await conn.execute("DELETE FROM phtnai_ai_agent_catalog_specifications WHERE deleted_at IS NULL")
        await conn.execute("DELETE FROM phtnai_projects WHERE deleted_at IS NULL")
        await conn.execute("DELETE FROM phtnai_users_roles WHERE deleted_at IS NULL")
        await conn.execute("DELETE FROM phtnai_users WHERE deleted_at IS NULL")
        await conn.execute("DELETE FROM phtnai_team WHERE deleted_at IS NULL")
        await conn.execute("DELETE FROM phtnai_domain WHERE deleted_at IS NULL")
        await conn.execute("DELETE FROM phtnai_tenant WHERE deleted_at IS NULL")
        await conn.execute("DELETE FROM phtnai_tenant_group WHERE deleted_at IS NULL")


@pytest.fixture
def platform_admin_id():
    """UUID for platform admin user"""
    return UUID("00000000-0000-0000-0000-000000000001")


@pytest.fixture
def tenant_admin_id():
    """UUID for tenant admin user"""
    return UUID("10000000-0000-0000-0000-000000000001")


@pytest.fixture
def domain_admin_id():
    """UUID for domain admin user"""
    return UUID("20000000-0000-0000-0000-000000000001")


@pytest.fixture
def team_admin_id():
    """UUID for team admin user"""
    return UUID("30000000-0000-0000-0000-000000000001")


@pytest.fixture
def regular_user_id():
    """UUID for regular user"""
    return UUID("40000000-0000-0000-0000-000000000001")


@pytest.fixture
async def sample_tenant_group(db_pool, platform_admin_id, clean_database):
    """Create a sample tenant group for testing"""
    async with db_pool.acquire() as conn:
        result = await conn.fetchrow(
            """
            INSERT INTO phtnai_tenant_group (
                id, tenant_group_id, name, primary_email, status,
                created_by, created_at
            ) VALUES ($1, $2, $3, $4, $5, $6, NOW())
            RETURNING *
            """,
            uuid4(),
            "test-tenant-group",
            "Test Tenant Group",
            "admin@test.com",
            "ACTIVE",
            platform_admin_id
        )
        return dict(result)


@pytest.fixture
async def sample_tenant(db_pool, sample_tenant_group, tenant_admin_id):
    """Create a sample tenant for testing"""
    async with db_pool.acquire() as conn:
        result = await conn.fetchrow(
            """
            INSERT INTO phtnai_tenant (
                id, tenant_id, name, tenant_group_id, primary_email,
                status, created_by, created_at
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, NOW())
            RETURNING *
            """,
            uuid4(),
            "test-tenant",
            "Test Tenant",
            sample_tenant_group['id'],
            "tenant@test.com",
            "ACTIVE",
            tenant_admin_id
        )
        return dict(result)


@pytest.fixture
async def sample_domain(db_pool, sample_tenant, domain_admin_id):
    """Create a sample domain for testing"""
    async with db_pool.acquire() as conn:
        result = await conn.fetchrow(
            """
            INSERT INTO phtnai_domain (
                id, domain_id, name, tenant_id, tenant_group_id,
                domain_email, status, created_by, created_at
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, NOW())
            RETURNING *
            """,
            uuid4(),
            "test-domain",
            "Test Domain",
            sample_tenant['id'],
            sample_tenant['tenant_group_id'],
            "domain@test.com",
            "ACTIVE",
            domain_admin_id
        )
        return dict(result)


@pytest.fixture
async def sample_team(db_pool, sample_domain, team_admin_id):
    """Create a sample team for testing"""
    async with db_pool.acquire() as conn:
        result = await conn.fetchrow(
            """
            INSERT INTO phtnai_team (
                id, team_id, name, domain_id, tenant_id, tenant_group_id,
                team_email, status, created_by, created_at
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, NOW())
            RETURNING *
            """,
            uuid4(),
            "test-team",
            "Test Team",
            sample_domain['id'],
            sample_domain['tenant_id'],
            sample_domain['tenant_group_id'],
            "team@test.com",
            "ACTIVE",
            team_admin_id
        )
        return dict(result)


@pytest.fixture
async def sample_user(db_pool, sample_team, regular_user_id):
    """Create a sample user for testing"""
    async with db_pool.acquire() as conn:
        result = await conn.fetchrow(
            """
            INSERT INTO phtnai_users (
                id, user_id, username, email, first_name, last_name,
                primary_team_id, tenant_group_id, tenant_id, domain_id,
                password_hash, status, created_by, created_at
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, NOW())
            RETURNING *
            """,
            regular_user_id,
            "test-user",
            "testuser",
            "user@test.com",
            "Test",
            "User",
            sample_team['id'],
            sample_team['tenant_group_id'],
            sample_team['tenant_id'],
            sample_team['domain_id'],
            "hashed_password",
            "ACTIVE",
            sample_team['created_by']
        )
        return dict(result)


@pytest.fixture
async def sample_project(db_pool, sample_team, sample_user):
    """Create a sample project for testing"""
    async with db_pool.acquire() as conn:
        result = await conn.fetchrow(
            """
            INSERT INTO phtnai_projects (
                id, project_id, name, primary_team_id, tenant_group_id,
                tenant_id, domain_id, status, created_by, created_at
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, NOW())
            RETURNING *
            """,
            uuid4(),
            "test-project",
            "Test Project",
            sample_team['id'],
            sample_team['tenant_group_id'],
            sample_team['tenant_id'],
            sample_team['domain_id'],
            "ACTIVE",
            sample_user['id']
        )
        return dict(result)


@pytest.fixture
def valid_tenant_group_data():
    """Valid tenant group creation data"""
    return {
        "tenant_group_id": "citi-group",
        "name": "Citi Group",
        "primary_email": "admin@citigroup.com",
        "max_tenants": 50,
        "subscription_tier": "ENTERPRISE"
    }


@pytest.fixture
def valid_tenant_data(sample_tenant_group):
    """Valid tenant creation data"""
    return {
        "tenant_id": "uspb",
        "name": "US Personal Banking",
        "tenant_group_id": sample_tenant_group['id'],
        "primary_email": "uspb@citigroup.com",
        "tenant_type": "BUSINESS_UNIT"
    }


@pytest.fixture
def valid_domain_data(sample_tenant):
    """Valid domain creation data"""
    return {
        "domain_id": "pbwm",
        "name": "Private Banking & Wealth Management",
        "tenant_id": sample_tenant['id'],
        "tenant_group_id": sample_tenant['tenant_group_id'],
        "domain_email": "pbwm@citigroup.com",
        "domain_type": "BUSINESS_LINE"
    }


@pytest.fixture
def valid_team_data(sample_domain):
    """Valid team creation data"""
    return {
        "team_id": "platform-team",
        "name": "Platform Development Team",
        "domain_id": sample_domain['id'],
        "tenant_id": sample_domain['tenant_id'],
        "tenant_group_id": sample_domain['tenant_group_id'],
        "team_email": "platform@citigroup.com",
        "team_type": "ENGINEERING"
    }


@pytest.fixture
def valid_user_data(sample_team):
    """Valid user creation data"""
    return {
        "user_id": "john.developer",
        "username": "john.developer",
        "email": "john@citigroup.com",
        "first_name": "John",
        "last_name": "Developer",
        "primary_team_id": sample_team['id'],
        "tenant_group_id": sample_team['tenant_group_id'],
        "tenant_id": sample_team['tenant_id'],
        "domain_id": sample_team['domain_id'],
        "password": "SecurePassword123!",
        "job_title": "Software Engineer"
    }


@pytest.fixture
def valid_project_data(sample_team):
    """Valid project creation data"""
    return {
        "project_id": "customer-portal",
        "name": "Customer Portal Redesign",
        "description": "Complete redesign of customer portal",
        "primary_team_id": sample_team['id'],
        "tenant_group_id": sample_team['tenant_group_id'],
        "tenant_id": sample_team['tenant_id'],
        "domain_id": sample_team['domain_id'],
        "project_type": "DEVELOPMENT",
        "priority": "HIGH"
    }


@pytest.fixture
def valid_agent_data(sample_project):
    """Valid agent specification creation data"""
    return {
        "specification_id": "support-chatbot",
        "name": "Customer Support Chatbot",
        "description": "24/7 AI-powered customer support",
        "project_id": sample_project['id'],
        "template_id": uuid4(),
        "catalog_id": uuid4(),
        "agent_type_id": uuid4(),
        "agent_configuration": {"model": "gpt-4", "temperature": 0.7}
    }

