-- ============================================================================
-- TEST DATA: USER ROLE ASSIGNMENTS
-- ============================================================================
-- Purpose: Assign roles to users for RBAC testing
-- Load Order: 8 (Final)
-- Dependencies: 005_test_data_users.sql and phtnai_roles
-- ============================================================================

\echo '========================================';
\echo 'Loading User Role Assignments';
\echo '========================================';

-- ============================================================================
-- CLEANUP (Optional - uncomment to reset)
-- ============================================================================
/*
DELETE FROM phtnai_users_roles WHERE user_id IN (
    SELECT id FROM phtnai_users WHERE username LIKE '%.%'
);
*/

-- ============================================================================
-- Helper Function: Get Role ID by Name
-- ============================================================================

CREATE OR REPLACE FUNCTION get_role_id(role_name VARCHAR) 
RETURNS UUID AS $$
DECLARE
    role_uuid UUID;
BEGIN
    SELECT id INTO role_uuid FROM phtnai_roles WHERE role_id = role_name LIMIT 1;
    IF role_uuid IS NULL THEN
        RAISE NOTICE 'Warning: Role % not found', role_name;
    END IF;
    RETURN role_uuid;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- 1. PLATFORM ADMIN ROLE
-- ============================================================================

-- Assign PLATFORM-ADMIN role to platform.admin
INSERT INTO phtnai_users_roles (
    user_id,
    role_id,
    status,
    assigned_by,
    assigned_at
) VALUES (
    '10000000-0000-0000-0001-000000000001'::uuid,  -- platform.admin
    get_role_id('PLATFORM-ADMIN'),
    'ACTIVE',
    '00000000-0000-0000-0000-000000000001'::uuid,  -- System
    NOW()
) ON CONFLICT DO NOTHING;

-- ============================================================================
-- 2. ORG ADMIN ROLES (Tenant Group Level)
-- ============================================================================

-- Assign ORG-ADMIN role to org.admin (Acme)
INSERT INTO phtnai_users_roles (
    user_id,
    role_id,
    tenant_group_id,
    status,
    assigned_by,
    assigned_at
) VALUES (
    '10000000-0000-0000-0002-000000000001'::uuid,  -- org.admin
    get_role_id('ORG-ADMIN'),
    '00000000-0000-0001-0000-000000000001'::uuid,  -- Acme Corp
    'ACTIVE',
    '10000000-0000-0000-0001-000000000001'::uuid,  -- platform.admin
    NOW()
) ON CONFLICT DO NOTHING;

-- Assign ORG-ADMIN role to techstart.admin (TechStart)
INSERT INTO phtnai_users_roles (
    user_id,
    role_id,
    tenant_group_id,
    status,
    assigned_by,
    assigned_at
) VALUES (
    '10000000-0000-0000-0002-000000000002'::uuid,  -- techstart.admin
    get_role_id('ORG-ADMIN'),
    '00000000-0000-0001-0000-000000000002'::uuid,  -- TechStart
    'ACTIVE',
    '10000000-0000-0000-0001-000000000001'::uuid,
    NOW()
) ON CONFLICT DO NOTHING;

-- ============================================================================
-- 3. TENANT ADMIN ROLES (Tenant Level)
-- ============================================================================

-- Assign TENANT-ADMIN role to eng.admin (Engineering Division)
INSERT INTO phtnai_users_roles (
    user_id,
    role_id,
    tenant_group_id,
    tenant_id,
    status,
    assigned_by,
    assigned_at
) VALUES (
    '10000000-0000-0000-0003-000000000001'::uuid,  -- eng.admin
    get_role_id('TENANT-ADMIN'),
    '00000000-0000-0001-0000-000000000001'::uuid,  -- Acme Corp
    '00000000-0000-0002-0001-000000000001'::uuid,  -- Engineering
    'ACTIVE',
    '10000000-0000-0000-0002-000000000001'::uuid,  -- org.admin
    NOW()
) ON CONFLICT DO NOTHING;

-- ============================================================================
-- 4. DOMAIN ADMIN ROLES (Domain Level)
-- ============================================================================

-- Assign DOMAIN-ADMIN role to backend.admin (Backend Engineering)
INSERT INTO phtnai_users_roles (
    user_id,
    role_id,
    tenant_group_id,
    tenant_id,
    domain_id,
    status,
    assigned_by,
    assigned_at
) VALUES (
    '10000000-0000-0000-0004-000000000001'::uuid,  -- backend.admin
    get_role_id('DOMAIN-ADMIN'),
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,  -- Backend Domain
    'ACTIVE',
    '10000000-0000-0000-0003-000000000001'::uuid,  -- eng.admin
    NOW()
) ON CONFLICT DO NOTHING;

-- ============================================================================
-- 5. TEAM ADMIN ROLES (Team Level)
-- ============================================================================

-- Assign TEAM-ADMIN role to platform.lead (Platform Team)
INSERT INTO phtnai_users_roles (
    user_id,
    role_id,
    tenant_group_id,
    tenant_id,
    domain_id,
    team_id,
    status,
    assigned_by,
    assigned_at
) VALUES (
    '10000000-0000-0000-0005-000000000001'::uuid,  -- platform.lead
    get_role_id('TEAM-ADMIN'),
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000001'::uuid,  -- Platform Team
    'ACTIVE',
    '10000000-0000-0000-0004-000000000001'::uuid,  -- backend.admin
    NOW()
) ON CONFLICT DO NOTHING;

-- Assign TEAM-ADMIN role to api.lead (API Team)
INSERT INTO phtnai_users_roles (
    user_id,
    role_id,
    tenant_group_id,
    tenant_id,
    domain_id,
    team_id,
    status,
    assigned_by,
    assigned_at
) VALUES (
    '10000000-0000-0000-0005-000000000002'::uuid,  -- api.lead
    get_role_id('TEAM-ADMIN'),
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000002'::uuid,  -- API Team
    'ACTIVE',
    '10000000-0000-0000-0004-000000000001'::uuid,
    NOW()
) ON CONFLICT DO NOTHING;

-- ============================================================================
-- 6. DEVELOPER ROLES (Project Contributors)
-- ============================================================================

-- Assign DEVELOPER role to john.doe (Platform Team)
INSERT INTO phtnai_users_roles (
    user_id,
    role_id,
    tenant_group_id,
    tenant_id,
    domain_id,
    team_id,
    status,
    assigned_by,
    assigned_at
) VALUES (
    '10000000-0000-0000-0006-000000000001'::uuid,  -- john.doe
    get_role_id('DEVELOPER'),
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000001'::uuid,
    'ACTIVE',
    '10000000-0000-0000-0005-000000000001'::uuid,  -- platform.lead
    NOW()
) ON CONFLICT DO NOTHING;

-- Assign DEVELOPER role to jane.smith (API Team)
INSERT INTO phtnai_users_roles (
    user_id,
    role_id,
    tenant_group_id,
    tenant_id,
    domain_id,
    team_id,
    status,
    assigned_by,
    assigned_at
) VALUES (
    '10000000-0000-0000-0006-000000000002'::uuid,  -- jane.smith
    get_role_id('DEVELOPER'),
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000002'::uuid,
    'ACTIVE',
    '10000000-0000-0000-0005-000000000002'::uuid,  -- api.lead
    NOW()
) ON CONFLICT DO NOTHING;

-- Assign DEVELOPER role to alice.johnson (UI Team)
INSERT INTO phtnai_users_roles (
    user_id,
    role_id,
    tenant_group_id,
    tenant_id,
    domain_id,
    team_id,
    status,
    assigned_by,
    assigned_at
) VALUES (
    '10000000-0000-0000-0006-000000000003'::uuid,  -- alice.johnson
    get_role_id('DEVELOPER'),
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000002'::uuid,
    '00000000-0000-0004-0002-000000000001'::uuid,
    'ACTIVE',
    '10000000-0000-0000-0004-000000000001'::uuid,  -- backend.admin (domain admin can assign)
    NOW()
) ON CONFLICT DO NOTHING;

-- ============================================================================
-- 7. PROJECT ADMIN ROLES (Project Management)
-- ============================================================================

-- Assign PROJECT-ADMIN role to john.doe for Auth System Project
INSERT INTO phtnai_users_roles (
    user_id,
    role_id,
    tenant_group_id,
    tenant_id,
    domain_id,
    team_id,
    status,
    assigned_by,
    assigned_at
) VALUES (
    '10000000-0000-0000-0006-000000000001'::uuid,
    get_role_id('PROJECT-ADMIN'),
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000001'::uuid,
    'ACTIVE',
    '10000000-0000-0000-0005-000000000001'::uuid,
    NOW()
) ON CONFLICT DO NOTHING;

-- ============================================================================
-- 8. VIEWER ROLES (Read-Only Access)
-- ============================================================================

-- Assign VIEWER role to viewer.user
INSERT INTO phtnai_users_roles (
    user_id,
    role_id,
    tenant_group_id,
    tenant_id,
    domain_id,
    team_id,
    status,
    assigned_by,
    assigned_at
) VALUES (
    '10000000-0000-0000-0006-000000000006'::uuid,  -- viewer.user
    get_role_id('VIEWER'),
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000001'::uuid,
    'ACTIVE',
    '10000000-0000-0000-0005-000000000001'::uuid,
    NOW()
) ON CONFLICT DO NOTHING;

-- ============================================================================
-- 9. REGULAR USER ROLES (Basic Access)
-- ============================================================================

-- Assign USER role to bob.wilson
INSERT INTO phtnai_users_roles (
    user_id,
    role_id,
    tenant_group_id,
    tenant_id,
    domain_id,
    team_id,
    status,
    assigned_by,
    assigned_at
) VALUES (
    '10000000-0000-0000-0006-000000000004'::uuid,  -- bob.wilson
    get_role_id('USER'),
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000001'::uuid,
    'ACTIVE',
    '10000000-0000-0000-0005-000000000001'::uuid,
    NOW()
) ON CONFLICT DO NOTHING;

-- Assign USER role to sales.rep
INSERT INTO phtnai_users_roles (
    user_id,
    role_id,
    tenant_group_id,
    tenant_id,
    domain_id,
    team_id,
    status,
    assigned_by,
    assigned_at
) VALUES (
    '10000000-0000-0000-0006-000000000005'::uuid,  -- sales.rep
    get_role_id('USER'),
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000002'::uuid,
    '00000000-0000-0003-0002-000000000001'::uuid,
    '00000000-0000-0004-0003-000000000001'::uuid,
    'ACTIVE',
    '10000000-0000-0000-0002-000000000001'::uuid,  -- org.admin
    NOW()
) ON CONFLICT DO NOTHING;

-- ============================================================================
-- 10. NO PERMISSIONS USER (for testing denial)
-- ============================================================================

-- NOTE: noperm.user intentionally has NO role assignments for testing 403 errors

-- ============================================================================
-- VERIFICATION
-- ============================================================================

DO $$
DECLARE
    count_result INTEGER;
    role_counts RECORD;
BEGIN
    SELECT COUNT(*) INTO count_result FROM phtnai_users_roles ur
    JOIN phtnai_users u ON ur.user_id = u.id
    WHERE u.username LIKE '%.%' AND ur.status = 'ACTIVE';
    
    RAISE NOTICE '✓ Role assignments created: %', count_result;
    
    -- Count by role
    FOR role_counts IN 
        SELECT r.role_id, COUNT(*) as cnt 
        FROM phtnai_users_roles ur
        JOIN phtnai_roles r ON ur.role_id = r.id
        JOIN phtnai_users u ON ur.user_id = u.id
        WHERE u.username LIKE '%.%' AND ur.status = 'ACTIVE'
        GROUP BY r.role_id
        ORDER BY cnt DESC
    LOOP
        RAISE NOTICE '  - % role: % users', role_counts.role_id, role_counts.cnt;
    END LOOP;
END $$;

-- Show all user-role assignments
SELECT 
    u.username,
    u.full_name,
    r.role_id as role,
    CASE 
        WHEN ur.team_id IS NOT NULL THEN 'Team'
        WHEN ur.domain_id IS NOT NULL THEN 'Domain'
        WHEN ur.tenant_id IS NOT NULL THEN 'Tenant'
        WHEN ur.tenant_group_id IS NOT NULL THEN 'Org'
        ELSE 'Platform'
    END as scope,
    ur.status
FROM phtnai_users_roles ur
JOIN phtnai_users u ON ur.user_id = u.id
JOIN phtnai_roles r ON ur.role_id = r.id
WHERE u.username LIKE '%.%'
ORDER BY 
    CASE r.role_id
        WHEN 'PLATFORM-ADMIN' THEN 1
        WHEN 'ORG-ADMIN' THEN 2
        WHEN 'TENANT-ADMIN' THEN 3
        WHEN 'DOMAIN-ADMIN' THEN 4
        WHEN 'TEAM-ADMIN' THEN 5
        WHEN 'PROJECT-ADMIN' THEN 6
        WHEN 'DEVELOPER' THEN 7
        WHEN 'USER' THEN 8
        WHEN 'VIEWER' THEN 9
        ELSE 10
    END,
    u.username;

-- Cleanup helper function
DROP FUNCTION IF EXISTS get_role_id(VARCHAR);

\echo '✓ User Role Assignments - COMPLETE';
\echo '';
\echo 'Test Users & Roles Summary:';
\echo '  1. platform.admin    → PLATFORM-ADMIN (highest level)';
\echo '  2. org.admin         → ORG-ADMIN @ Acme';
\echo '  3. techstart.admin   → ORG-ADMIN @ TechStart';
\echo '  4. eng.admin         → TENANT-ADMIN @ Engineering';
\echo '  5. backend.admin     → DOMAIN-ADMIN @ Backend';
\echo '  6. platform.lead     → TEAM-ADMIN @ Platform Team';
\echo '  7. api.lead          → TEAM-ADMIN @ API Team';
\echo '  8. john.doe          → DEVELOPER + PROJECT-ADMIN';
\echo '  9. jane.smith        → DEVELOPER';
\echo ' 10. alice.johnson     → DEVELOPER';
\echo ' 11. bob.wilson        → USER (basic access)';
\echo ' 12. sales.rep         → USER @ Sales';
\echo ' 13. viewer.user       → VIEWER (read-only)';
\echo ' 14. noperm.user       → NO ROLES (for 403 testing)';
\echo '';

