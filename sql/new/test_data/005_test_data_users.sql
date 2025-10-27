-- ============================================================================
-- TEST DATA: LEVEL 5 - USERS (Team Members & Admins)
-- ============================================================================
-- Purpose: Create test users at all permission levels
-- Load Order: 5
-- Dependencies: 004_test_data_teams.sql
-- Password: All users have password 'admin123' (hashed)
-- ============================================================================

\echo '========================================';
\echo 'Loading Level 5: Users';
\echo '========================================';

-- ============================================================================
-- CLEANUP (Optional - uncomment to reset)
-- ============================================================================
/*
DELETE FROM phtnai_users WHERE username IN (
    'platform.admin', 'org.admin', 'techstart.admin', 'eng.admin',
    'backend.admin', 'platform.lead', 'api.lead', 'john.doe',
    'jane.smith', 'ui.developer', 'alice.johnson', 'bob.wilson',
    'sales.rep', 'viewer.user'
);
*/

-- ============================================================================
-- ADMIN USERS (Hierarchy Levels)
-- ============================================================================

-- 1. PLATFORM ADMIN (Highest Level - Manages Tenant Groups)
INSERT INTO phtnai_users (
    id, username, email, full_name, first_name, last_name,
    password_hash, user_type, status, email_verified,
    created_at
) VALUES (
    '10000000-0000-0000-0001-000000000001'::uuid,
    'platform.admin',
    'platform.admin@phtnai.com',
    'Platform Administrator',
    'Platform',
    'Admin',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5ztP.TxqEPPGy', -- admin123
    'ADMIN',
    'ACTIVE',
    true,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- 2. ORG ADMIN - Acme (Manages Tenants within Tenant Group)
INSERT INTO phtnai_users (
    id, username, email, full_name, first_name, last_name,
    password_hash, user_type, status, email_verified,
    created_at
) VALUES (
    '10000000-0000-0000-0002-000000000001'::uuid,
    'org.admin',
    'org.admin@acme-corp.com',
    'Organization Administrator',
    'Org',
    'Admin',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5ztP.TxqEPPGy',
    'ORG_ADMIN',
    'ACTIVE',
    true,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- 3. ORG ADMIN - TechStart
INSERT INTO phtnai_users (
    id, username, email, full_name, first_name, last_name,
    password_hash, user_type, status, email_verified,
    created_at
) VALUES (
    '10000000-0000-0000-0002-000000000002'::uuid,
    'techstart.admin',
    'admin@techstart.io',
    'TechStart Administrator',
    'TechStart',
    'Admin',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5ztP.TxqEPPGy',
    'ORG_ADMIN',
    'ACTIVE',
    true,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- 4. TENANT ADMIN - Engineering (Manages Domains within Tenant)
INSERT INTO phtnai_users (
    id, username, email, full_name, first_name, last_name,
    password_hash, user_type, status, email_verified,
    created_at
) VALUES (
    '10000000-0000-0000-0003-000000000001'::uuid,
    'eng.admin',
    'eng.admin@acme-corp.com',
    'Engineering Administrator',
    'Engineering',
    'Admin',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5ztP.TxqEPPGy',
    'TENANT_ADMIN',
    'ACTIVE',
    true,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- 5. DOMAIN ADMIN - Backend (Manages Teams within Domain)
INSERT INTO phtnai_users (
    id, username, email, full_name, first_name, last_name,
    password_hash, user_type, status, email_verified,
    created_at
) VALUES (
    '10000000-0000-0000-0004-000000000001'::uuid,
    'backend.admin',
    'backend.admin@acme-corp.com',
    'Backend Engineering Admin',
    'Backend',
    'Admin',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5ztP.TxqEPPGy',
    'DOMAIN_ADMIN',
    'ACTIVE',
    true,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- TEAM LEADS (Manage Users, Projects, Agents)
-- ============================================================================

-- 6. TEAM LEAD - Platform Team
INSERT INTO phtnai_users (
    id, username, email, full_name, first_name, last_name,
    password_hash, user_type, status, email_verified,
    tenant_group_id, tenant_id, domain_id, team_id,
    created_at
) VALUES (
    '10000000-0000-0000-0005-000000000001'::uuid,
    'platform.lead',
    'platform.lead@acme-corp.com',
    'Platform Team Lead',
    'Platform',
    'Lead',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5ztP.TxqEPPGy',
    'TEAM_LEAD',
    'ACTIVE',
    true,
    '00000000-0000-0001-0000-000000000001'::uuid,  -- Acme Corp
    '00000000-0000-0002-0001-000000000001'::uuid,  -- Engineering
    '00000000-0000-0003-0001-000000000001'::uuid,  -- Backend
    '00000000-0000-0004-0001-000000000001'::uuid,  -- Platform Team
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- 7. TEAM LEAD - API Team
INSERT INTO phtnai_users (
    id, username, email, full_name, first_name, last_name,
    password_hash, user_type, status, email_verified,
    tenant_group_id, tenant_id, domain_id, team_id,
    created_at
) VALUES (
    '10000000-0000-0000-0005-000000000002'::uuid,
    'api.lead',
    'api.lead@acme-corp.com',
    'API Team Lead',
    'API',
    'Lead',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5ztP.TxqEPPGy',
    'TEAM_LEAD',
    'ACTIVE',
    true,
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000002'::uuid,  -- API Team
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- DEVELOPERS & REGULAR USERS
-- ============================================================================

-- 8. DEVELOPER - Platform Team (John Doe)
INSERT INTO phtnai_users (
    id, username, email, full_name, first_name, last_name,
    password_hash, user_type, status, email_verified,
    tenant_group_id, tenant_id, domain_id, team_id,
    created_at
) VALUES (
    '10000000-0000-0000-0006-000000000001'::uuid,
    'john.doe',
    'john.doe@acme-corp.com',
    'John Doe',
    'John',
    'Doe',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5ztP.TxqEPPGy',
    'DEVELOPER',
    'ACTIVE',
    true,
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000001'::uuid,  -- Platform Team
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- 9. DEVELOPER - API Team (Jane Smith)
INSERT INTO phtnai_users (
    id, username, email, full_name, first_name, last_name,
    password_hash, user_type, status, email_verified,
    tenant_group_id, tenant_id, domain_id, team_id,
    created_at
) VALUES (
    '10000000-0000-0000-0006-000000000002'::uuid,
    'jane.smith',
    'jane.smith@acme-corp.com',
    'Jane Smith',
    'Jane',
    'Smith',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5ztP.TxqEPPGy',
    'DEVELOPER',
    'ACTIVE',
    true,
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000002'::uuid,  -- API Team
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- 10. DEVELOPER - UI Team (Alice Johnson)
INSERT INTO phtnai_users (
    id, username, email, full_name, first_name, last_name,
    password_hash, user_type, status, email_verified,
    tenant_group_id, tenant_id, domain_id, team_id,
    created_at
) VALUES (
    '10000000-0000-0000-0006-000000000003'::uuid,
    'alice.johnson',
    'alice.johnson@acme-corp.com',
    'Alice Johnson',
    'Alice',
    'Johnson',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5ztP.TxqEPPGy',
    'DEVELOPER',
    'ACTIVE',
    true,
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000002'::uuid,  -- Frontend Domain
    '00000000-0000-0004-0002-000000000001'::uuid,  -- UI Team
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- 11. REGULAR USER - Platform Team (Bob Wilson)
INSERT INTO phtnai_users (
    id, username, email, full_name, first_name, last_name,
    password_hash, user_type, status, email_verified,
    tenant_group_id, tenant_id, domain_id, team_id,
    created_at
) VALUES (
    '10000000-0000-0000-0006-000000000004'::uuid,
    'bob.wilson',
    'bob.wilson@acme-corp.com',
    'Bob Wilson',
    'Bob',
    'Wilson',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5ztP.TxqEPPGy',
    'USER',
    'ACTIVE',
    true,
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- 12. SALES REP - Enterprise Sales
INSERT INTO phtnai_users (
    id, username, email, full_name, first_name, last_name,
    password_hash, user_type, status, email_verified,
    tenant_group_id, tenant_id, domain_id, team_id,
    created_at
) VALUES (
    '10000000-0000-0000-0006-000000000005'::uuid,
    'sales.rep',
    'sales.rep@acme-corp.com',
    'Sales Representative',
    'Sales',
    'Rep',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5ztP.TxqEPPGy',
    'USER',
    'ACTIVE',
    true,
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000002'::uuid,  -- Sales Division
    '00000000-0000-0003-0002-000000000001'::uuid,  -- Enterprise Sales
    '00000000-0000-0004-0003-000000000001'::uuid,  -- Enterprise Sales Team
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- 13. VIEWER ONLY USER (for testing view permissions)
INSERT INTO phtnai_users (
    id, username, email, full_name, first_name, last_name,
    password_hash, user_type, status, email_verified,
    tenant_group_id, tenant_id, domain_id, team_id,
    created_at
) VALUES (
    '10000000-0000-0000-0006-000000000006'::uuid,
    'viewer.user',
    'viewer.user@acme-corp.com',
    'Viewer User',
    'Viewer',
    'User',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5ztP.TxqEPPGy',
    'USER',
    'ACTIVE',
    true,
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- 14. NO PERMISSIONS USER (for testing permission denial)
INSERT INTO phtnai_users (
    id, username, email, full_name, first_name, last_name,
    password_hash, user_type, status, email_verified,
    tenant_group_id, tenant_id, domain_id, team_id,
    created_at
) VALUES (
    '10000000-0000-0000-0006-000000000007'::uuid,
    'noperm.user',
    'noperm.user@acme-corp.com',
    'No Permissions User',
    'NoPermissions',
    'User',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5ztP.TxqEPPGy',
    'USER',
    'ACTIVE',
    true,
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- VERIFICATION
-- ============================================================================

DO $$
DECLARE
    count_result INTEGER;
    admin_count INTEGER;
    lead_count INTEGER;
    dev_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO count_result FROM phtnai_users
    WHERE username LIKE '%.%';
    
    RAISE NOTICE '✓ Users created: %', count_result;
    
    SELECT COUNT(*) INTO admin_count FROM phtnai_users
    WHERE user_type IN ('ADMIN', 'ORG_ADMIN', 'TENANT_ADMIN', 'DOMAIN_ADMIN');
    
    SELECT COUNT(*) INTO lead_count FROM phtnai_users
    WHERE user_type = 'TEAM_LEAD';
    
    SELECT COUNT(*) INTO dev_count FROM phtnai_users
    WHERE user_type IN ('DEVELOPER', 'USER');
    
    RAISE NOTICE '  - Admins: %', admin_count;
    RAISE NOTICE '  - Team Leads: %', lead_count;
    RAISE NOTICE '  - Developers/Users: %', dev_count;
END $$;

-- Show created users with hierarchy
SELECT 
    u.username,
    u.full_name,
    u.user_type,
    COALESCE(tg.tenant_group_id, 'N/A') as org,
    COALESCE(tm.team_id, 'N/A') as team,
    u.status
FROM phtnai_users u
LEFT JOIN phtnai_tenant_group tg ON u.tenant_group_id = tg.id
LEFT JOIN phtnai_team tm ON u.team_id = tm.id
WHERE u.username LIKE '%.%'
ORDER BY u.user_type, u.username;

\echo '✓ Level 5: Users - COMPLETE';
\echo '';
\echo 'All users have password: admin123';
\echo '';

