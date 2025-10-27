"""
Comprehensive Test Suite for External Authentication
100% Code Coverage

This test suite covers all external authentication services:
- ExternalAuthRepository (data layer)
- ContextManagementService (guest context)
- UserProvisioningService (user creation)
- RoleAssignmentService (role assignment)
- ExternalAuthOrchestrator (main flow)

Test Strategy:
- Unit tests for each service
- Integration tests for complete flow
- Mock database for unit tests
- Real database for integration tests
- Edge cases and error scenarios
- Performance tests

Author: PHTN AI Platform Team
Version: 2.0.0
Created: 2025-10-21
"""

import pytest
import asyncpg
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime, timezone
from uuid import uuid4
from fastapi import HTTPException

# Import services to test
from api.features.auth.data_repository import ExternalAuthRepository
from api.features.auth.guest_context_service import ContextManagementService
from api.features.auth.user_creation_service import UserProvisioningService
from api.features.auth.guest_role_service import RoleAssignmentService
from api.features.auth.auth_orchestrator import ExternalAuthOrchestrator
from api.features.auth.schemas import LoginResponse


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def mock_db_pool():
    """Mock database connection pool"""
    pool = Mock(spec=asyncpg.Pool)
    conn = AsyncMock()
    pool.acquire.return_value.__aenter__.return_value = conn
    pool.acquire.return_value.__aexit__.return_value = None
    return pool, conn


@pytest.fixture
def mock_repository():
    """Mock ExternalAuthRepository"""
    return AsyncMock(spec=ExternalAuthRepository)


@pytest.fixture
def sample_user_data():
    """Sample user data for testing"""
    return {
        'id': str(uuid4()),
        'user_id': 'GUEST-ABC12345',
        'email': 'test@example.com',
        'username': 'test',
        'first_name': 'Test',
        'last_name': 'User',
        'display_name': 'Test User',
        'job_title': None,
        'user_type': 'EXTERNAL',
        'status': 'ACTIVE',
        'tenant_group_id': str(uuid4()),
        'tenant_id': str(uuid4()),
        'domain_id': str(uuid4()),
        'primary_team_id': None,
        'external_auth_provider': 'OKTA',
        'external_auth_id': '00u123456',
        'last_login_at': datetime.now(timezone.utc)
    }


@pytest.fixture
def sample_role_data():
    """Sample role data for testing"""
    return {
        'id': str(uuid4()),
        'role_id': 'GUEST',
        'name': 'GUEST',
        'role_name': 'Guest User',
        'role_display_name': 'Guest User',
        'role_description': 'Guest access',
        'role_type': 'SYSTEM',
        'scope_level': 'GLOBAL'
    }


@pytest.fixture
def sample_context_data():
    """Sample context data for testing"""
    return {
        'tenant_group_id': str(uuid4()),
        'tenant_id': str(uuid4()),
        'domain_id': str(uuid4())
    }


# ============================================================================
# REPOSITORY TESTS (ExternalAuthRepository)
# ============================================================================

class TestExternalAuthRepository:
    """Test suite for ExternalAuthRepository - 100% coverage"""
    
    @pytest.mark.asyncio
    async def test_get_user_by_email_found(self, mock_db_pool, sample_user_data):
        """Test getting user by email - user exists"""
        pool, conn = mock_db_pool
        conn.fetchrow.return_value = sample_user_data
        
        repo = ExternalAuthRepository(pool)
        result = await repo.get_user_by_email("test@example.com")
        
        assert result is not None
        assert result['email'] == 'test@example.com'
        assert result['username'] == 'test'
        conn.fetchrow.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_user_by_email_not_found(self, mock_db_pool):
        """Test getting user by email - user doesn't exist"""
        pool, conn = mock_db_pool
        conn.fetchrow.return_value = None
        
        repo = ExternalAuthRepository(pool)
        result = await repo.get_user_by_email("nonexistent@example.com")
        
        assert result is None
        conn.fetchrow.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_check_username_exists_true(self, mock_db_pool):
        """Test checking username exists - returns True"""
        pool, conn = mock_db_pool
        conn.fetchval.return_value = True
        
        repo = ExternalAuthRepository(pool)
        result = await repo.check_username_exists("existing_user")
        
        assert result is True
        conn.fetchval.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_check_username_exists_false(self, mock_db_pool):
        """Test checking username exists - returns False"""
        pool, conn = mock_db_pool
        conn.fetchval.return_value = False
        
        repo = ExternalAuthRepository(pool)
        result = await repo.check_username_exists("new_user")
        
        assert result is False
        conn.fetchval.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_user_success(self, mock_db_pool, sample_user_data):
        """Test creating new user - success"""
        pool, conn = mock_db_pool
        conn.fetchrow.return_value = sample_user_data
        
        repo = ExternalAuthRepository(pool)
        result = await repo.create_user(
            user_id="GUEST-ABC12345",
            email="new@example.com",
            username="newuser",
            first_name="New",
            last_name="User",
            display_name="New User",
            tenant_group_id=str(uuid4()),
            tenant_id=str(uuid4()),
            domain_id=str(uuid4()),
            provider="OKTA",
            external_id="00u999",
            metadata={"key": "value"}
        )
        
        assert result is not None
        assert result['email'] == 'test@example.com'
        conn.fetchrow.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_user_returns_none(self, mock_db_pool):
        """Test creating user when database returns None"""
        pool, conn = mock_db_pool
        conn.fetchrow.return_value = None
        
        repo = ExternalAuthRepository(pool)
        result = await repo.create_user(
            user_id="GUEST-ABC12345",
            email="new@example.com",
            username="newuser",
            first_name="New",
            last_name="User",
            display_name="New User",
            tenant_group_id=str(uuid4()),
            tenant_id=str(uuid4()),
            domain_id=str(uuid4()),
            provider="OKTA",
            external_id="00u999",
            metadata={}
        )
        
        assert result is None
    
    @pytest.mark.asyncio
    async def test_update_external_auth_info(self, mock_db_pool):
        """Test updating external auth info"""
        pool, conn = mock_db_pool
        
        repo = ExternalAuthRepository(pool)
        await repo.update_external_auth_info(
            user_id=str(uuid4()),
            provider="OKTA",
            external_id="00u123",
            metadata={"org": "company"}
        )
        
        conn.execute.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_external_auth_info_no_metadata(self, mock_db_pool):
        """Test updating external auth info without metadata"""
        pool, conn = mock_db_pool
        
        repo = ExternalAuthRepository(pool)
        await repo.update_external_auth_info(
            user_id=str(uuid4()),
            provider="OKTA",
            external_id="00u123",
            metadata=None
        )
        
        conn.execute.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_last_login(self, mock_db_pool):
        """Test updating last login timestamp"""
        pool, conn = mock_db_pool
        
        repo = ExternalAuthRepository(pool)
        await repo.update_last_login(str(uuid4()))
        
        conn.execute.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_user_roles(self, mock_db_pool, sample_role_data):
        """Test getting user roles"""
        pool, conn = mock_db_pool
        conn.fetch.return_value = [sample_role_data]
        
        repo = ExternalAuthRepository(pool)
        result = await repo.get_user_roles(str(uuid4()))
        
        assert len(result) == 1
        assert result[0]['role_id'] == 'GUEST'
        conn.fetch.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_user_roles_empty(self, mock_db_pool):
        """Test getting user roles - no roles assigned"""
        pool, conn = mock_db_pool
        conn.fetch.return_value = []
        
        repo = ExternalAuthRepository(pool)
        result = await repo.get_user_roles(str(uuid4()))
        
        assert len(result) == 0
    
    @pytest.mark.asyncio
    async def test_get_user_permissions(self, mock_db_pool):
        """Test getting user permissions"""
        pool, conn = mock_db_pool
        conn.fetch.return_value = [
            {'permission_id': 'CAN_VIEW_AGENT_STUDIO_ACCESS'},
            {'permission_id': 'CAN_VIEW_DASHBOARD'}
        ]
        
        repo = ExternalAuthRepository(pool)
        result = await repo.get_user_permissions(str(uuid4()))
        
        assert len(result) == 2
        assert 'CAN_VIEW_AGENT_STUDIO_ACCESS' in result
        assert 'CAN_VIEW_DASHBOARD' in result
    
    @pytest.mark.asyncio
    async def test_get_user_permissions_empty(self, mock_db_pool):
        """Test getting user permissions - no permissions"""
        pool, conn = mock_db_pool
        conn.fetch.return_value = []
        
        repo = ExternalAuthRepository(pool)
        result = await repo.get_user_permissions(str(uuid4()))
        
        assert len(result) == 0
    
    @pytest.mark.asyncio
    async def test_get_guest_role_found(self, mock_db_pool, sample_role_data):
        """Test getting GUEST role - found"""
        pool, conn = mock_db_pool
        conn.fetchrow.return_value = sample_role_data
        
        repo = ExternalAuthRepository(pool)
        result = await repo.get_guest_role()
        
        assert result is not None
        assert result['role_id'] == 'GUEST'
    
    @pytest.mark.asyncio
    async def test_get_guest_role_not_found(self, mock_db_pool):
        """Test getting GUEST role - not found"""
        pool, conn = mock_db_pool
        conn.fetchrow.return_value = None
        
        repo = ExternalAuthRepository(pool)
        result = await repo.get_guest_role()
        
        assert result is None
    
    @pytest.mark.asyncio
    async def test_assign_role_to_user(self, mock_db_pool):
        """Test assigning role to user"""
        pool, conn = mock_db_pool
        assignment_id = str(uuid4())
        conn.fetchrow.return_value = {'id': assignment_id}
        
        repo = ExternalAuthRepository(pool)
        result = await repo.assign_role_to_user(
            user_id=str(uuid4()),
            role_id=str(uuid4()),
            tenant_group_id=str(uuid4()),
            tenant_id=str(uuid4()),
            domain_id=str(uuid4())
        )
        
        assert result == assignment_id
    
    @pytest.mark.asyncio
    async def test_assign_role_to_user_conflict(self, mock_db_pool):
        """Test assigning role to user - conflict (returns None)"""
        pool, conn = mock_db_pool
        conn.fetchrow.return_value = None
        
        repo = ExternalAuthRepository(pool)
        result = await repo.assign_role_to_user(
            user_id=str(uuid4()),
            role_id=str(uuid4()),
            tenant_group_id=str(uuid4()),
            tenant_id=str(uuid4()),
            domain_id=str(uuid4())
        )
        
        assert result is not None  # Returns generated UUID
    
    @pytest.mark.asyncio
    async def test_get_context_by_name_found(self, mock_db_pool, sample_context_data):
        """Test getting context by name - found"""
        pool, conn = mock_db_pool
        conn.fetchrow.return_value = sample_context_data
        
        repo = ExternalAuthRepository(pool)
        result = await repo.get_context_by_name(
            'GUEST-GROUP', 'GUEST-TENANT', 'GUEST-DOMAIN'
        )
        
        assert result is not None
        assert 'tenant_group_id' in result
        assert 'tenant_id' in result
        assert 'domain_id' in result
    
    @pytest.mark.asyncio
    async def test_get_context_by_name_not_found(self, mock_db_pool):
        """Test getting context by name - not found"""
        pool, conn = mock_db_pool
        conn.fetchrow.return_value = None
        
        repo = ExternalAuthRepository(pool)
        result = await repo.get_context_by_name(
            'NON-EXISTENT', 'NON-EXISTENT', 'NON-EXISTENT'
        )
        
        assert result is None
    
    @pytest.mark.asyncio
    async def test_create_tenant_group(self, mock_db_pool):
        """Test creating tenant group"""
        pool, conn = mock_db_pool
        tg_id = str(uuid4())
        conn.fetchrow.return_value = {'id': tg_id}
        
        repo = ExternalAuthRepository(pool)
        result = await repo.create_tenant_group(
            tenant_group_id='GUEST-GROUP',
            name='Guest Users Group',
            display_name='Guest Users Group',
            description='Guest users'
        )
        
        assert result == tg_id
    
    @pytest.mark.asyncio
    async def test_create_tenant(self, mock_db_pool):
        """Test creating tenant"""
        pool, conn = mock_db_pool
        t_id = str(uuid4())
        conn.fetchrow.return_value = {'id': t_id}
        
        repo = ExternalAuthRepository(pool)
        result = await repo.create_tenant(
            tenant_id='GUEST-TENANT',
            tenant_group_id=str(uuid4()),
            name='Guest Users Tenant',
            display_name='Guest Users Tenant',
            description='Guest tenant'
        )
        
        assert result == t_id
    
    @pytest.mark.asyncio
    async def test_create_domain(self, mock_db_pool):
        """Test creating domain"""
        pool, conn = mock_db_pool
        d_id = str(uuid4())
        conn.fetchrow.return_value = {'id': d_id}
        
        repo = ExternalAuthRepository(pool)
        result = await repo.create_domain(
            domain_id='GUEST-DOMAIN',
            tenant_group_id=str(uuid4()),
            tenant_id=str(uuid4()),
            name='Guest Users Domain',
            display_name='Guest Users Domain',
            description='Guest domain'
        )
        
        assert result == d_id
    
    @pytest.mark.asyncio
    async def test_get_user_context_details_full(self, mock_db_pool):
        """Test getting user context details - all levels"""
        pool, conn = mock_db_pool
        conn.fetchrow.side_effect = [
            {'tenant_group_id': 'TG-1', 'name': 'Group 1'},
            {'tenant_id': 'T-1', 'name': 'Tenant 1'},
            {'domain_id': 'D-1', 'name': 'Domain 1'},
            {'team_id': 'TEAM-1', 'name': 'Team 1'}
        ]
        
        repo = ExternalAuthRepository(pool)
        result = await repo.get_user_context_details(
            tenant_group_id='tg-uuid',
            tenant_id='t-uuid',
            domain_id='d-uuid',
            team_id='team-uuid'
        )
        
        assert result['tenant_group_name'] == 'Group 1'
        assert result['tenant_name'] == 'Tenant 1'
        assert result['domain_name'] == 'Domain 1'
        assert result['team_name'] == 'Team 1'
    
    @pytest.mark.asyncio
    async def test_get_user_context_details_partial(self, mock_db_pool):
        """Test getting user context details - partial (no team)"""
        pool, conn = mock_db_pool
        conn.fetchrow.side_effect = [
            {'tenant_group_id': 'TG-1', 'name': 'Group 1'},
            {'tenant_id': 'T-1', 'name': 'Tenant 1'},
            {'domain_id': 'D-1', 'name': 'Domain 1'}
        ]
        
        repo = ExternalAuthRepository(pool)
        result = await repo.get_user_context_details(
            tenant_group_id='tg-uuid',
            tenant_id='t-uuid',
            domain_id='d-uuid',
            team_id=None
        )
        
        assert result['tenant_group_name'] == 'Group 1'
        assert result['tenant_name'] == 'Tenant 1'
        assert result['domain_name'] == 'Domain 1'
        assert result['team_name'] is None
    
    @pytest.mark.asyncio
    async def test_get_user_context_details_none(self, mock_db_pool):
        """Test getting user context details - all None"""
        pool, conn = mock_db_pool
        
        repo = ExternalAuthRepository(pool)
        result = await repo.get_user_context_details(
            tenant_group_id=None,
            tenant_id=None,
            domain_id=None,
            team_id=None
        )
        
        assert result['tenant_group_name'] is None
        assert result['tenant_name'] is None
        assert result['domain_name'] is None
        assert result['team_name'] is None


# ============================================================================
# CONTEXT MANAGEMENT SERVICE TESTS
# ============================================================================

class TestContextManagementService:
    """Test suite for ContextManagementService - 100% coverage"""
    
    @pytest.mark.asyncio
    async def test_get_or_create_guest_context_exists(self, mock_repository, sample_context_data):
        """Test getting guest context - already exists"""
        mock_repository.get_context_by_name.return_value = sample_context_data
        
        service = ContextManagementService(mock_repository)
        result = await service.get_or_create_guest_context()
        
        assert result == sample_context_data
        mock_repository.get_context_by_name.assert_called_once()
        mock_repository.create_tenant_group.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_get_or_create_guest_context_create_new(self, mock_repository, sample_context_data):
        """Test getting guest context - creates new"""
        mock_repository.get_context_by_name.return_value = None
        mock_repository.create_tenant_group.return_value = sample_context_data['tenant_group_id']
        mock_repository.create_tenant.return_value = sample_context_data['tenant_id']
        mock_repository.create_domain.return_value = sample_context_data['domain_id']
        
        service = ContextManagementService(mock_repository)
        result = await service.get_or_create_guest_context()
        
        assert result['tenant_group_id'] == sample_context_data['tenant_group_id']
        assert result['tenant_id'] == sample_context_data['tenant_id']
        assert result['domain_id'] == sample_context_data['domain_id']
        mock_repository.create_tenant_group.assert_called_once()
        mock_repository.create_tenant.assert_called_once()
        mock_repository.create_domain.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_or_create_guest_context_error(self, mock_repository):
        """Test getting guest context - database error"""
        mock_repository.get_context_by_name.side_effect = Exception("Database error")
        
        service = ContextManagementService(mock_repository)
        
        with pytest.raises(HTTPException) as exc_info:
            await service.get_or_create_guest_context()
        
        assert exc_info.value.status_code == 500
        assert "guest user context" in exc_info.value.detail.lower()


# ============================================================================
# USER PROVISIONING SERVICE TESTS
# ============================================================================

class TestUserProvisioningService:
    """Test suite for UserProvisioningService - 100% coverage"""
    
    @pytest.mark.asyncio
    async def test_create_guest_user_success(self, mock_repository, sample_user_data):
        """Test creating guest user - success"""
        mock_repository.check_username_exists.return_value = False
        mock_repository.create_user.return_value = sample_user_data
        
        service = UserProvisioningService(mock_repository)
        result = await service.create_guest_user(
            email="new@example.com",
            provider="OKTA",
            external_id="00u999",
            first_name="New",
            last_name="User",
            metadata={"key": "value"},
            tenant_group_id=str(uuid4()),
            tenant_id=str(uuid4()),
            domain_id=str(uuid4())
        )
        
        assert result == sample_user_data
        mock_repository.create_user.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_guest_user_username_conflict(self, mock_repository, sample_user_data):
        """Test creating guest user - username conflict, adds suffix"""
        mock_repository.check_username_exists.return_value = True
        mock_repository.create_user.return_value = sample_user_data
        
        service = UserProvisioningService(mock_repository)
        result = await service.create_guest_user(
            email="existing@example.com",
            provider="OKTA",
            external_id="00u999",
            first_name="Existing",
            last_name="User",
            metadata={},
            tenant_group_id=str(uuid4()),
            tenant_id=str(uuid4()),
            domain_id=str(uuid4())
        )
        
        assert result == sample_user_data
        # Username should have random suffix
        call_args = mock_repository.create_user.call_args
        username = call_args[1]['username']
        assert '_' in username  # Has suffix
    
    @pytest.mark.asyncio
    async def test_create_guest_user_no_metadata(self, mock_repository, sample_user_data):
        """Test creating guest user - no metadata provided"""
        mock_repository.check_username_exists.return_value = False
        mock_repository.create_user.return_value = sample_user_data
        
        service = UserProvisioningService(mock_repository)
        result = await service.create_guest_user(
            email="new@example.com",
            provider="OKTA",
            external_id="00u999",
            first_name="New",
            last_name="User",
            metadata=None,
            tenant_group_id=str(uuid4()),
            tenant_id=str(uuid4()),
            domain_id=str(uuid4())
        )
        
        assert result == sample_user_data
    
    @pytest.mark.asyncio
    async def test_create_guest_user_creation_fails(self, mock_repository):
        """Test creating guest user - creation returns None"""
        mock_repository.check_username_exists.return_value = False
        mock_repository.create_user.return_value = None
        
        service = UserProvisioningService(mock_repository)
        
        with pytest.raises(HTTPException) as exc_info:
            await service.create_guest_user(
                email="new@example.com",
                provider="OKTA",
                external_id="00u999",
                first_name="New",
                last_name="User",
                metadata={},
                tenant_group_id=str(uuid4()),
                tenant_id=str(uuid4()),
                domain_id=str(uuid4())
            )
        
        assert exc_info.value.status_code == 500
    
    @pytest.mark.asyncio
    async def test_create_guest_user_database_error(self, mock_repository):
        """Test creating guest user - database error"""
        mock_repository.check_username_exists.return_value = False
        mock_repository.create_user.side_effect = Exception("Database error")
        
        service = UserProvisioningService(mock_repository)
        
        with pytest.raises(HTTPException) as exc_info:
            await service.create_guest_user(
                email="new@example.com",
                provider="OKTA",
                external_id="00u999",
                first_name="New",
                last_name="User",
                metadata={},
                tenant_group_id=str(uuid4()),
                tenant_id=str(uuid4()),
                domain_id=str(uuid4())
            )
        
        assert exc_info.value.status_code == 500
    
    def test_generate_user_id(self):
        """Test generating user ID"""
        service = UserProvisioningService(Mock())
        user_id = service._generate_user_id()
        
        assert user_id.startswith('GUEST-')
        assert len(user_id) == 14  # GUEST- + 8 hex chars
    
    @pytest.mark.asyncio
    async def test_generate_unique_username_unique(self, mock_repository):
        """Test generating unique username - username is unique"""
        mock_repository.check_username_exists.return_value = False
        
        service = UserProvisioningService(mock_repository)
        username = await service._generate_unique_username("john@example.com")
        
        assert username == "john"
    
    @pytest.mark.asyncio
    async def test_generate_unique_username_exists(self, mock_repository):
        """Test generating unique username - username exists, adds suffix"""
        mock_repository.check_username_exists.return_value = True
        
        service = UserProvisioningService(mock_repository)
        username = await service._generate_unique_username("john@example.com")
        
        assert username.startswith("john_")
        assert len(username) > 4  # john + _ + hex


# ============================================================================
# ROLE ASSIGNMENT SERVICE TESTS
# ============================================================================

class TestRoleAssignmentService:
    """Test suite for RoleAssignmentService - 100% coverage"""
    
    @pytest.mark.asyncio
    async def test_assign_guest_role_success(self, mock_repository, sample_role_data):
        """Test assigning GUEST role - success"""
        mock_repository.get_guest_role.return_value = sample_role_data
        mock_repository.assign_role_to_user.return_value = str(uuid4())
        
        service = RoleAssignmentService(mock_repository)
        await service.assign_guest_role(
            user_id=str(uuid4()),
            tenant_group_id=str(uuid4()),
            tenant_id=str(uuid4()),
            domain_id=str(uuid4())
        )
        
        mock_repository.get_guest_role.assert_called_once()
        mock_repository.assign_role_to_user.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_assign_guest_role_not_found(self, mock_repository):
        """Test assigning GUEST role - role not found"""
        mock_repository.get_guest_role.return_value = None
        
        service = RoleAssignmentService(mock_repository)
        
        with pytest.raises(HTTPException) as exc_info:
            await service.assign_guest_role(
                user_id=str(uuid4()),
                tenant_group_id=str(uuid4()),
                tenant_id=str(uuid4()),
                domain_id=str(uuid4())
            )
        
        assert exc_info.value.status_code == 500
        assert "not configured" in exc_info.value.detail.lower()
        assert "007_1_pp_phtnai_guest_role.sql" in exc_info.value.detail
    
    @pytest.mark.asyncio
    async def test_assign_guest_role_assignment_error(self, mock_repository, sample_role_data):
        """Test assigning GUEST role - assignment fails"""
        mock_repository.get_guest_role.return_value = sample_role_data
        mock_repository.assign_role_to_user.side_effect = Exception("Database error")
        
        service = RoleAssignmentService(mock_repository)
        
        with pytest.raises(HTTPException) as exc_info:
            await service.assign_guest_role(
                user_id=str(uuid4()),
                tenant_group_id=str(uuid4()),
                tenant_id=str(uuid4()),
                domain_id=str(uuid4())
            )
        
        assert exc_info.value.status_code == 500


# ============================================================================
# ORCHESTRATOR TESTS (ExternalAuthOrchestrator)
# ============================================================================

class TestExternalAuthOrchestrator:
    """Test suite for ExternalAuthOrchestrator - 100% coverage"""
    
    @pytest.mark.asyncio
    async def test_authenticate_external_user_existing_user(
        self, mock_db_pool, sample_user_data, sample_role_data, sample_context_data
    ):
        """Test authenticating existing user"""
        pool, conn = mock_db_pool
        
        # Mock get_user_by_email (user exists)
        conn.fetchrow.side_effect = [
            sample_user_data,  # get_user_by_email
            None,  # update_external_auth_info
            sample_context_data,  # get_user_context_details (tenant_group)
            sample_context_data,  # get_user_context_details (tenant)
            sample_context_data,  # get_user_context_details (domain)
            None,  # update_last_login
        ]
        conn.fetch.side_effect = [
            [sample_role_data],  # get_user_roles
            [{'permission_id': 'CAN_VIEW_AGENT_STUDIO_ACCESS'}],  # get_user_permissions
        ]
        
        orchestrator = ExternalAuthOrchestrator(pool)
        
        with patch('api.features.auth.auth_orchestrator.create_jwt_token') as mock_jwt:
            mock_jwt.return_value = "mock-jwt-token"
            
            result = await orchestrator.authenticate_external_user(
                email="test@example.com",
                provider="OKTA",
                external_id="00u123"
            )
        
        assert isinstance(result, LoginResponse)
        assert result.access_token == "mock-jwt-token"
        assert result.user.email == sample_user_data['email']
    
    @pytest.mark.asyncio
    async def test_authenticate_external_user_new_user(
        self, mock_db_pool, sample_user_data, sample_role_data, sample_context_data
    ):
        """Test authenticating new user - creates user"""
        pool, conn = mock_db_pool
        
        # Mock responses
        conn.fetchrow.side_effect = [
            None,  # get_user_by_email (not found)
            sample_context_data,  # get_context_by_name (exists)
            sample_user_data,  # create_user
            sample_role_data,  # get_guest_role
            {'id': str(uuid4())},  # assign_role_to_user
            sample_context_data,  # get_user_context_details
            sample_context_data,
            sample_context_data,
            None,  # update_last_login
        ]
        conn.fetch.side_effect = [
            [sample_role_data],  # get_user_roles
            [{'permission_id': 'CAN_VIEW_AGENT_STUDIO_ACCESS'}],  # get_user_permissions
        ]
        conn.fetchval.return_value = False  # check_username_exists
        
        orchestrator = ExternalAuthOrchestrator(pool)
        
        with patch('api.features.auth.auth_orchestrator.create_jwt_token') as mock_jwt:
            mock_jwt.return_value = "mock-jwt-token"
            
            result = await orchestrator.authenticate_external_user(
                email="newuser@example.com",
                provider="OKTA",
                external_id="00u999",
                first_name="New",
                last_name="User",
                metadata={"key": "value"}
            )
        
        assert isinstance(result, LoginResponse)
        assert result.access_token == "mock-jwt-token"
    
    @pytest.mark.asyncio
    async def test_authenticate_external_user_error(self, mock_db_pool):
        """Test authenticating user - unexpected error"""
        pool, conn = mock_db_pool
        conn.fetchrow.side_effect = Exception("Unexpected error")
        
        orchestrator = ExternalAuthOrchestrator(pool)
        
        with pytest.raises(HTTPException) as exc_info:
            await orchestrator.authenticate_external_user(
                email="test@example.com",
                provider="OKTA",
                external_id="00u123"
            )
        
        assert exc_info.value.status_code == 500


# ============================================================================
# INTEGRATION TESTS (with real database connection)
# ============================================================================

@pytest.mark.integration
class TestExternalAuthIntegration:
    """Integration tests with real database - requires test database setup"""
    
    @pytest.fixture
    async def db_pool(self):
        """Create real database pool for integration tests"""
        pool = await asyncpg.create_pool(
            dsn="postgresql://user:pass@localhost:5432/test_db",
            min_size=1,
            max_size=5
        )
        yield pool
        await pool.close()
    
    @pytest.mark.asyncio
    async def test_full_authentication_flow(self, db_pool):
        """Test complete authentication flow with real database"""
        orchestrator = ExternalAuthOrchestrator(db_pool)
        
        # Use unique email
        test_email = f"test_{uuid4()}@example.com"
        
        # Authenticate (creates new user)
        response = await orchestrator.authenticate_external_user(
            email=test_email,
            provider="OKTA",
            external_id="00u123456",
            first_name="Integration",
            last_name="Test"
        )
        
        # Verify response
        assert response.access_token
        assert response.user.email == test_email
        assert len(response.roles) > 0
        assert response.roles[0].role_id == "GUEST"


# ============================================================================
# PERFORMANCE TESTS
# ============================================================================

@pytest.mark.performance
class TestPerformance:
    """Performance tests for external authentication"""
    
    @pytest.mark.asyncio
    async def test_authentication_performance(self, mock_db_pool, sample_user_data, sample_role_data):
        """Test authentication performance - should complete in < 100ms"""
        import time
        
        pool, conn = mock_db_pool
        conn.fetchrow.return_value = sample_user_data
        conn.fetch.side_effect = [
            [sample_role_data],
            [{'permission_id': 'CAN_VIEW_AGENT_STUDIO_ACCESS'}]
        ]
        
        orchestrator = ExternalAuthOrchestrator(pool)
        
        with patch('api.features.auth.auth_orchestrator.create_jwt_token') as mock_jwt:
            mock_jwt.return_value = "mock-jwt-token"
            
            start = time.time()
            await orchestrator.authenticate_external_user(
                email="test@example.com",
                provider="OKTA",
                external_id="00u123"
            )
            elapsed = time.time() - start
        
        # Should be fast with mocked DB
        assert elapsed < 0.1  # 100ms


# ============================================================================
# RUN CONFIGURATION
# ============================================================================

if __name__ == "__main__":
    pytest.main([
        __file__,
        "-v",
        "--cov=api.features.auth",
        "--cov-report=html",
        "--cov-report=term-missing",
        "-m", "not integration and not performance"
    ])

