"""
Unit tests for Permission Hierarchy in RBAC

Tests the hierarchical permission system where:
- MANAGE permissions imply EDIT and VIEW permissions
- EDIT permissions imply VIEW permissions  
- Super admins with MANAGE_TEAMS can VIEW_TEAMS and EDIT_TEAMS

This ensures that users with higher-level permissions automatically
have access to lower-level operations without needing explicit permissions.
"""

import pytest
from fastapi import HTTPException
from unittest.mock import Mock, MagicMock

from api.features.auth.dependencies import require_permission
from api.features.auth.models import UserInfo


class TestPermissionHierarchy:
    """Test permission hierarchy logic"""
    
    def test_direct_permission_match(self):
        """User with exact permission should be granted access"""
        # Mock user with CAN_VIEW_TEAMS permission
        mock_user = UserInfo(
            id="user-123",
            email="user@test.com",
            name="Test User",
            userType="EMPLOYEE",
            tenantId="tenant-123",
            tenantName="Test Tenant",
            domainId="domain-123",
            domainName="Test Domain",
            teamId="team-123",
            teamName="Test Team",
            roles=[{
                "role_id": "TEAM-ADMIN",
                "name": "Team Admin",
                "permissions": ["CAN_VIEW_TEAMS", "CAN_EDIT_TEAMS"]
            }]
        )
        
        # Create permission checker
        checker = require_permission("CAN_VIEW_TEAMS")
        
        # Should not raise exception
        result = checker.dependency(mock_user)
        assert result == mock_user
    
    def test_manage_implies_view(self):
        """User with MANAGE permission should be able to VIEW"""
        # Mock user with only CAN_MANAGE_TEAMS permission
        mock_user = UserInfo(
            id="user-123",
            email="admin@test.com",
            name="Admin User",
            userType="EMPLOYEE",
            tenantId="tenant-123",
            tenantName="Test Tenant",
            domainId="domain-123",
            domainName="Test Domain",
            teamId="team-123",
            teamName="Test Team",
            roles=[{
                "role_id": "DOMAIN-ADMIN",
                "name": "Domain Admin",
                "permissions": ["CAN_MANAGE_TEAMS"]
            }]
        )
        
        # Create permission checker for VIEW
        checker = require_permission("CAN_VIEW_TEAMS")
        
        # Should not raise exception because MANAGE implies VIEW
        result = checker.dependency(mock_user)
        assert result == mock_user
    
    def test_manage_implies_edit(self):
        """User with MANAGE permission should be able to EDIT"""
        # Mock user with only CAN_MANAGE_TEAMS permission
        mock_user = UserInfo(
            id="user-123",
            email="admin@test.com",
            name="Admin User",
            userType="EMPLOYEE",
            tenantId="tenant-123",
            tenantName="Test Tenant",
            domainId="domain-123",
            domainName="Test Domain",
            teamId="team-123",
            teamName="Test Team",
            roles=[{
                "role_id": "DOMAIN-ADMIN",
                "name": "Domain Admin",
                "permissions": ["CAN_MANAGE_TEAMS"]
            }]
        )
        
        # Create permission checker for EDIT
        checker = require_permission("CAN_EDIT_TEAMS")
        
        # Should not raise exception because MANAGE implies EDIT
        result = checker.dependency(mock_user)
        assert result == mock_user
    
    def test_edit_implies_view(self):
        """User with EDIT permission should be able to VIEW"""
        # Mock user with only CAN_EDIT_TEAMS permission
        mock_user = UserInfo(
            id="user-123",
            email="editor@test.com",
            name="Editor User",
            userType="EMPLOYEE",
            tenantId="tenant-123",
            tenantName="Test Tenant",
            domainId="domain-123",
            domainName="Test Domain",
            teamId="team-123",
            teamName="Test Team",
            roles=[{
                "role_id": "TEAM-EDITOR",
                "name": "Team Editor",
                "permissions": ["CAN_EDIT_TEAMS"]
            }]
        )
        
        # Create permission checker for VIEW
        checker = require_permission("CAN_VIEW_TEAMS")
        
        # Should not raise exception because EDIT implies VIEW
        result = checker.dependency(mock_user)
        assert result == mock_user
    
    def test_view_only_cannot_edit(self):
        """User with only VIEW permission should NOT be able to EDIT"""
        # Mock user with only CAN_VIEW_TEAMS permission
        mock_user = UserInfo(
            id="user-123",
            email="viewer@test.com",
            name="Viewer User",
            userType="EMPLOYEE",
            tenantId="tenant-123",
            tenantName="Test Tenant",
            domainId="domain-123",
            domainName="Test Domain",
            teamId="team-123",
            teamName="Test Team",
            roles=[{
                "role_id": "TEAM-VIEWER",
                "name": "Team Viewer",
                "permissions": ["CAN_VIEW_TEAMS"]
            }]
        )
        
        # Create permission checker for EDIT
        checker = require_permission("CAN_EDIT_TEAMS")
        
        # Should raise HTTPException because VIEW does not imply EDIT
        with pytest.raises(HTTPException) as exc_info:
            checker.dependency(mock_user)
        
        assert exc_info.value.status_code == 403
        assert "Insufficient permissions" in str(exc_info.value.detail)
    
    def test_view_only_cannot_manage(self):
        """User with only VIEW permission should NOT be able to MANAGE"""
        # Mock user with only CAN_VIEW_TEAMS permission
        mock_user = UserInfo(
            id="user-123",
            email="viewer@test.com",
            name="Viewer User",
            userType="EMPLOYEE",
            tenantId="tenant-123",
            tenantName="Test Tenant",
            domainId="domain-123",
            domainName="Test Domain",
            teamId="team-123",
            teamName="Test Team",
            roles=[{
                "role_id": "TEAM-VIEWER",
                "name": "Team Viewer",
                "permissions": ["CAN_VIEW_TEAMS"]
            }]
        )
        
        # Create permission checker for MANAGE
        checker = require_permission("CAN_MANAGE_TEAMS")
        
        # Should raise HTTPException because VIEW does not imply MANAGE
        with pytest.raises(HTTPException) as exc_info:
            checker.dependency(mock_user)
        
        assert exc_info.value.status_code == 403
        assert "Insufficient permissions" in str(exc_info.value.detail)
    
    def test_edit_only_cannot_manage(self):
        """User with only EDIT permission should NOT be able to MANAGE"""
        # Mock user with only CAN_EDIT_TEAMS permission
        mock_user = UserInfo(
            id="user-123",
            email="editor@test.com",
            name="Editor User",
            userType="EMPLOYEE",
            tenantId="tenant-123",
            tenantName="Test Tenant",
            domainId="domain-123",
            domainName="Test Domain",
            teamId="team-123",
            teamName="Test Team",
            roles=[{
                "role_id": "TEAM-EDITOR",
                "name": "Team Editor",
                "permissions": ["CAN_EDIT_TEAMS"]
            }]
        )
        
        # Create permission checker for MANAGE
        checker = require_permission("CAN_MANAGE_TEAMS")
        
        # Should raise HTTPException because EDIT does not imply MANAGE
        with pytest.raises(HTTPException) as exc_info:
            checker.dependency(mock_user)
        
        assert exc_info.value.status_code == 403
        assert "Insufficient permissions" in str(exc_info.value.detail)
    
    def test_super_admin_scenario(self):
        """
        Super admin with MANAGE_TEAMS should be able to do everything:
        VIEW_TEAMS, EDIT_TEAMS, and MANAGE_TEAMS
        
        This is the main use case the user reported - super admins were
        getting "invalid permission" errors because they had MANAGE but
        endpoints required VIEW.
        """
        # Mock super admin with all MANAGE permissions
        mock_super_admin = UserInfo(
            id="super-admin-123",
            email="superadmin@phtn.ai",
            name="Super Admin",
            userType="EMPLOYEE",
            tenantId="tenant-123",
            tenantName="PHTN",
            domainId=None,
            domainName=None,
            teamId=None,
            teamName=None,
            roles=[{
                "role_id": "PLATFORM-SUPER-ADMIN",
                "name": "Platform Super Admin",
                "permissions": [
                    "CAN_MANAGE_TENANT_GROUP",
                    "CAN_MANAGE_TENANT",
                    "CAN_MANAGE_DOMAINS",
                    "CAN_MANAGE_TEAMS",
                    "CAN_MANAGE_AGENTS",
                    # Super admin has all MANAGE but not explicit VIEW/EDIT
                ]
            }]
        )
        
        # Test VIEW access
        view_checker = require_permission("CAN_VIEW_TEAMS")
        result = view_checker.dependency(mock_super_admin)
        assert result == mock_super_admin
        
        # Test EDIT access
        edit_checker = require_permission("CAN_EDIT_TEAMS")
        result = edit_checker.dependency(mock_super_admin)
        assert result == mock_super_admin
        
        # Test MANAGE access
        manage_checker = require_permission("CAN_MANAGE_TEAMS")
        result = manage_checker.dependency(mock_super_admin)
        assert result == mock_super_admin
    
    def test_multi_role_user_aggregate_permissions(self):
        """User with multiple roles should have aggregate of all permissions"""
        # Mock user with multiple roles
        mock_user = UserInfo(
            id="user-123",
            email="multiuser@test.com",
            name="Multi Role User",
            userType="EMPLOYEE",
            tenantId="tenant-123",
            tenantName="Test Tenant",
            domainId="domain-123",
            domainName="Test Domain",
            teamId="team-123",
            teamName="Test Team",
            roles=[
                {
                    "role_id": "TEAM-ADMIN",
                    "name": "Team Admin",
                    "permissions": ["CAN_VIEW_TEAMS", "CAN_EDIT_TEAMS"]
                },
                {
                    "role_id": "AGENT-BUILDER",
                    "name": "Agent Builder",
                    "permissions": ["CAN_VIEW_AGENTS", "CAN_MANAGE_AGENTS"]
                }
            ]
        )
        
        # Should have access to team permissions
        team_checker = require_permission("CAN_VIEW_TEAMS")
        result = team_checker.dependency(mock_user)
        assert result == mock_user
        
        # Should have access to agent permissions
        agent_checker = require_permission("CAN_VIEW_AGENTS")
        result = agent_checker.dependency(mock_user)
        assert result == mock_user
    
    def test_hierarchy_works_across_resources(self):
        """Permission hierarchy should work for all resource types"""
        # Test with DOMAINS
        mock_user = UserInfo(
            id="user-123",
            email="admin@test.com",
            name="Admin",
            userType="EMPLOYEE",
            tenantId="tenant-123",
            tenantName="Test Tenant",
            domainId="domain-123",
            domainName="Test Domain",
            teamId=None,
            teamName=None,
            roles=[{
                "role_id": "TENANT-ADMIN",
                "name": "Tenant Admin",
                "permissions": ["CAN_MANAGE_DOMAINS"]
            }]
        )
        
        # MANAGE_DOMAINS should imply VIEW_DOMAINS
        checker = require_permission("CAN_VIEW_DOMAINS")
        result = checker.dependency(mock_user)
        assert result == mock_user
        
        # MANAGE_DOMAINS should imply EDIT_DOMAINS
        checker = require_permission("CAN_EDIT_DOMAINS")
        result = checker.dependency(mock_user)
        assert result == mock_user
    
    def test_no_permission_at_all(self):
        """User with no permissions should be denied"""
        # Mock user with no permissions
        mock_user = UserInfo(
            id="user-123",
            email="noone@test.com",
            name="No Permissions User",
            userType="EMPLOYEE",
            tenantId="tenant-123",
            tenantName="Test Tenant",
            domainId=None,
            domainName=None,
            teamId=None,
            teamName=None,
            roles=[]
        )
        
        # Should raise HTTPException
        checker = require_permission("CAN_VIEW_TEAMS")
        with pytest.raises(HTTPException) as exc_info:
            checker.dependency(mock_user)
        
        assert exc_info.value.status_code == 403
    
    def test_wrong_resource_permission(self):
        """User with MANAGE_TEAMS should not have access to DOMAINS"""
        # Mock user with team permissions only
        mock_user = UserInfo(
            id="user-123",
            email="team@test.com",
            name="Team Admin",
            userType="EMPLOYEE",
            tenantId="tenant-123",
            tenantName="Test Tenant",
            domainId="domain-123",
            domainName="Test Domain",
            teamId="team-123",
            teamName="Test Team",
            roles=[{
                "role_id": "TEAM-ADMIN",
                "name": "Team Admin",
                "permissions": ["CAN_MANAGE_TEAMS"]
            }]
        )
        
        # Should NOT have access to domains
        checker = require_permission("CAN_VIEW_DOMAINS")
        with pytest.raises(HTTPException) as exc_info:
            checker.dependency(mock_user)
        
        assert exc_info.value.status_code == 403
        assert "Insufficient permissions" in str(exc_info.value.detail)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

