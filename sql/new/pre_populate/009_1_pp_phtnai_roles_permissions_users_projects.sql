-- =============================================================================
-- PHTN AI Platform - Pre-populate Role-Permission Mappings for Users, Projects, and Agents
-- Database: phtnai-platform-db
-- Essential system data - Map new permissions to appropriate roles
-- Created: 2025-10-13
-- =============================================================================

\echo 'Creating role-permission mappings for USER, PROJECT, and AGENT permissions...';

-- Insert role-permission mappings
-- Note: Using INSERT with ON CONFLICT DO NOTHING to avoid duplicate entries

-- ============================================================================
-- 1. PHTN-PLATFORM-ADMIN - Has ALL permissions (super admin)
-- ============================================================================
INSERT INTO phtnai_roles_permissions (role_id, permission_id, granted_by, created_by)
SELECT 
    '10000000-0000-0000-0000-000000000001'::uuid, -- PHTN-PLATFORM-ADMIN
    id,
    '00000000-0000-0000-0000-000000000001'::uuid,
    '00000000-0000-0000-0000-000000000001'::uuid
FROM phtnai_permissions
WHERE permission_id IN (
    -- USER permissions
    'CAN_VIEW_USER', 'CAN_EDIT_USER', 'CAN_MANAGE_USER',
    -- PROJECT permissions  
    'CAN_VIEW_PROJECT', 'CAN_EDIT_PROJECT', 'CAN_MANAGE_PROJECT',
    -- AGENT permissions
    'CAN_VIEW_AGENT', 'CAN_EDIT_AGENT', 'CAN_MANAGE_AGENT'
)
ON CONFLICT (role_id, permission_id) DO NOTHING;

-- ============================================================================
-- 2. TENANT-PLATFORM-ADMIN - Has ALL permissions within tenant scope
-- ============================================================================
INSERT INTO phtnai_roles_permissions (role_id, permission_id, granted_by, created_by)
SELECT 
    '10000000-0000-0000-0000-000000000002'::uuid, -- TENANT-PLATFORM-ADMIN
    id,
    '00000000-0000-0000-0000-000000000001'::uuid,
    '00000000-0000-0000-0000-000000000001'::uuid
FROM phtnai_permissions
WHERE permission_id IN (
    'CAN_VIEW_USER', 'CAN_EDIT_USER', 'CAN_MANAGE_USER',
    'CAN_VIEW_PROJECT', 'CAN_EDIT_PROJECT', 'CAN_MANAGE_PROJECT',
    'CAN_VIEW_AGENT', 'CAN_EDIT_AGENT', 'CAN_MANAGE_AGENT'
)
ON CONFLICT (role_id, permission_id) DO NOTHING;

-- ============================================================================
-- 3. TENANT-ADMIN - Has ALL permissions within tenant scope
-- ============================================================================
INSERT INTO phtnai_roles_permissions (role_id, permission_id, granted_by, created_by)
SELECT 
    '10000000-0000-0000-0000-000000000003'::uuid, -- TENANT-ADMIN
    id,
    '00000000-0000-0000-0000-000000000001'::uuid,
    '00000000-0000-0000-0000-000000000001'::uuid
FROM phtnai_permissions
WHERE permission_id IN (
    'CAN_VIEW_USER', 'CAN_EDIT_USER', 'CAN_MANAGE_USER',
    'CAN_VIEW_PROJECT', 'CAN_EDIT_PROJECT', 'CAN_MANAGE_PROJECT',
    'CAN_VIEW_AGENT', 'CAN_EDIT_AGENT', 'CAN_MANAGE_AGENT'
)
ON CONFLICT (role_id, permission_id) DO NOTHING;

-- ============================================================================
-- 4. DOMAIN-ADMIN - Can manage users, projects, and agents within domain
-- ============================================================================
INSERT INTO phtnai_roles_permissions (role_id, permission_id, granted_by, created_by)
SELECT 
    '10000000-0000-0000-0000-000000000004'::uuid, -- DOMAIN-ADMIN
    id,
    '00000000-0000-0000-0000-000000000001'::uuid,
    '00000000-0000-0000-0000-000000000001'::uuid
FROM phtnai_permissions
WHERE permission_id IN (
    'CAN_VIEW_USER', 'CAN_EDIT_USER', 'CAN_MANAGE_USER',
    'CAN_VIEW_PROJECT', 'CAN_EDIT_PROJECT', 'CAN_MANAGE_PROJECT',
    'CAN_VIEW_AGENT', 'CAN_EDIT_AGENT', 'CAN_MANAGE_AGENT'
)
ON CONFLICT (role_id, permission_id) DO NOTHING;

-- ============================================================================
-- 5. TEAM-ADMIN - Can manage users within team, view/manage projects and agents
-- Team Admin can create users (level 5)
-- ============================================================================
INSERT INTO phtnai_roles_permissions (role_id, permission_id, granted_by, created_by)
SELECT 
    '10000000-0000-0000-0000-000000000005'::uuid, -- TEAM-ADMIN
    id,
    '00000000-0000-0000-0000-000000000001'::uuid,
    '00000000-0000-0000-0000-000000000001'::uuid
FROM phtnai_permissions
WHERE permission_id IN (
    -- User management - TEAM ADMIN creates users
    'CAN_VIEW_USER', 'CAN_EDIT_USER', 'CAN_MANAGE_USER',
    -- Project management - Can manage projects within team
    'CAN_VIEW_PROJECT', 'CAN_EDIT_PROJECT', 'CAN_MANAGE_PROJECT',
    -- Agent management - Can manage agents within team's projects
    'CAN_VIEW_AGENT', 'CAN_EDIT_AGENT', 'CAN_MANAGE_AGENT'
)
ON CONFLICT (role_id, permission_id) DO NOTHING;

-- ============================================================================
-- 6. PROJECT-ADMIN - Can manage projects and agents within those projects
-- ============================================================================
INSERT INTO phtnai_roles_permissions (role_id, permission_id, granted_by, created_by)
SELECT 
    '10000000-0000-0000-0000-000000000006'::uuid, -- PROJECT-ADMIN
    id,
    '00000000-0000-0000-0000-000000000001'::uuid,
    '00000000-0000-0000-0000-000000000001'::uuid
FROM phtnai_permissions
WHERE permission_id IN (
    -- User - Read only
    'CAN_VIEW_USER',
    -- Project management - Full control
    'CAN_VIEW_PROJECT', 'CAN_EDIT_PROJECT', 'CAN_MANAGE_PROJECT',
    -- Agent management - Full control within their projects
    'CAN_VIEW_AGENT', 'CAN_EDIT_AGENT', 'CAN_MANAGE_AGENT'
)
ON CONFLICT (role_id, permission_id) DO NOTHING;

-- ============================================================================
-- 7. DEVELOPER - Can create projects and agents (regular user permissions)
-- User (level 5) can create projects (level 6) and agents (level 7)
-- ============================================================================
-- First, check if DEVELOPER role exists, if not we'll skip this section
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM phtnai_roles WHERE role_id = 'DEVELOPER') THEN
        INSERT INTO phtnai_roles_permissions (role_id, permission_id, granted_by, created_by)
        SELECT 
            (SELECT id FROM phtnai_roles WHERE role_id = 'DEVELOPER'),
            id,
            '00000000-0000-0000-0000-000000000001'::uuid,
            '00000000-0000-0000-0000-000000000001'::uuid
        FROM phtnai_permissions
        WHERE permission_id IN (
            -- User - Read only (can view team members)
            'CAN_VIEW_USER',
            -- Project - Full management (DEVELOPER can create projects)
            'CAN_VIEW_PROJECT', 'CAN_EDIT_PROJECT', 'CAN_MANAGE_PROJECT',
            -- Agent - Full management (DEVELOPER can create agents)
            'CAN_VIEW_AGENT', 'CAN_EDIT_AGENT', 'CAN_MANAGE_AGENT'
        )
        ON CONFLICT (role_id, permission_id) DO NOTHING;
        
        RAISE NOTICE '✅ Assigned permissions to DEVELOPER role';
    ELSE
        RAISE NOTICE '⚠️  DEVELOPER role not found, skipping';
    END IF;
END $$;

-- ============================================================================
-- 8. USER / TEAM-MEMBER - Basic user with ability to create projects and agents
-- This represents a regular team member (level 5 - User)
-- ============================================================================
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM phtnai_roles WHERE role_id IN ('USER', 'TEAM-MEMBER')) THEN
        INSERT INTO phtnai_roles_permissions (role_id, permission_id, granted_by, created_by)
        SELECT 
            (SELECT id FROM phtnai_roles WHERE role_id IN ('USER', 'TEAM-MEMBER') LIMIT 1),
            id,
            '00000000-0000-0000-0000-000000000001'::uuid,
            '00000000-0000-0000-0000-000000000001'::uuid
        FROM phtnai_permissions
        WHERE permission_id IN (
            -- User - Read only
            'CAN_VIEW_USER',
            -- Project - Full management (USER can create projects)
            'CAN_VIEW_PROJECT', 'CAN_EDIT_PROJECT', 'CAN_MANAGE_PROJECT',
            -- Agent - Full management (USER can create agents in their projects)
            'CAN_VIEW_AGENT', 'CAN_EDIT_AGENT', 'CAN_MANAGE_AGENT'
        )
        ON CONFLICT (role_id, permission_id) DO NOTHING;
        
        RAISE NOTICE '✅ Assigned permissions to USER/TEAM-MEMBER role';
    ELSE
        RAISE NOTICE '⚠️  USER/TEAM-MEMBER role not found, skipping';
    END IF;
END $$;

-- Verify role-permission mappings
DO $$
DECLARE
    platform_admin_count INTEGER;
    tenant_admin_count INTEGER;
    domain_admin_count INTEGER;
    team_admin_count INTEGER;
    project_admin_count INTEGER;
BEGIN
    -- Count permissions for each role
    SELECT COUNT(*) INTO platform_admin_count
    FROM phtnai_roles_permissions rp
    JOIN phtnai_permissions p ON rp.permission_id = p.id
    WHERE rp.role_id = '10000000-0000-0000-0000-000000000001'::uuid
    AND p.category IN ('USER_MANAGEMENT', 'PROJECT_MANAGEMENT', 'AGENT_SPECIFICATION_MANAGEMENT');
    
    SELECT COUNT(*) INTO tenant_admin_count
    FROM phtnai_roles_permissions rp
    JOIN phtnai_permissions p ON rp.permission_id = p.id
    WHERE rp.role_id = '10000000-0000-0000-0000-000000000003'::uuid
    AND p.category IN ('USER_MANAGEMENT', 'PROJECT_MANAGEMENT', 'AGENT_SPECIFICATION_MANAGEMENT');
    
    SELECT COUNT(*) INTO domain_admin_count
    FROM phtnai_roles_permissions rp
    JOIN phtnai_permissions p ON rp.permission_id = p.id
    WHERE rp.role_id = '10000000-0000-0000-0000-000000000004'::uuid
    AND p.category IN ('USER_MANAGEMENT', 'PROJECT_MANAGEMENT', 'AGENT_SPECIFICATION_MANAGEMENT');
    
    SELECT COUNT(*) INTO team_admin_count
    FROM phtnai_roles_permissions rp
    JOIN phtnai_permissions p ON rp.permission_id = p.id
    WHERE rp.role_id = '10000000-0000-0000-0000-000000000005'::uuid
    AND p.category IN ('USER_MANAGEMENT', 'PROJECT_MANAGEMENT', 'AGENT_SPECIFICATION_MANAGEMENT');
    
    SELECT COUNT(*) INTO project_admin_count
    FROM phtnai_roles_permissions rp
    JOIN phtnai_permissions p ON rp.permission_id = p.id
    WHERE rp.role_id = '10000000-0000-0000-0000-000000000006'::uuid
    AND p.category IN ('USER_MANAGEMENT', 'PROJECT_MANAGEMENT', 'AGENT_SPECIFICATION_MANAGEMENT');
    
    RAISE NOTICE '✅ Permission Assignment Summary:';
    RAISE NOTICE '   PHTN-PLATFORM-ADMIN: % permissions', platform_admin_count;
    RAISE NOTICE '   TENANT-ADMIN: % permissions', tenant_admin_count;
    RAISE NOTICE '   DOMAIN-ADMIN: % permissions', domain_admin_count;
    RAISE NOTICE '   TEAM-ADMIN: % permissions (Can create USERS)', team_admin_count;
    RAISE NOTICE '   PROJECT-ADMIN: % permissions', project_admin_count;
    RAISE NOTICE '';
    RAISE NOTICE '📋 Hierarchy Permissions:';
    RAISE NOTICE '   Level 4: TEAM → TEAM-ADMIN can create users';
    RAISE NOTICE '   Level 5: USER → Can create projects';
    RAISE NOTICE '   Level 6: PROJECT → User can create agents inside projects';
    RAISE NOTICE '   Level 7: AGENT SPECIFICATION';
END $$;

\echo 'Role-permission mappings for USER, PROJECT, and AGENT created successfully!';

