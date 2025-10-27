-- ============================================================================
-- MASTER LOADER: Load All Test Data in Hierarchy Order
-- ============================================================================
-- Purpose: Load complete test data set for RBAC testing
-- Usage: psql -U postgres -d phtnai_platform_db -f LOAD_ALL.sql
-- ============================================================================

\set ON_ERROR_STOP on
\timing on

\echo '';
\echo '██████████████████████████████████████████████████████████████████████';
\echo '█                                                                     █';
\echo '█          RBAC TENANT MANAGEMENT - TEST DATA LOADER                 █';
\echo '█                                                                     █';
\echo '██████████████████████████████████████████████████████████████████████';
\echo '';
\echo 'Loading comprehensive test data for all hierarchy levels...';
\echo '';

-- ============================================================================
-- Prerequisites Check
-- ============================================================================

\echo '→ Checking prerequisites...';

DO $$
DECLARE
    roles_count INTEGER;
    permissions_count INTEGER;
BEGIN
    -- Check roles exist
    SELECT COUNT(*) INTO roles_count FROM phtnai_roles;
    IF roles_count = 0 THEN
        RAISE EXCEPTION 'No roles found. Please run role pre-populate scripts first.';
    END IF;
    RAISE NOTICE '✓ Roles found: %', roles_count;
    
    -- Check permissions exist
    SELECT COUNT(*) INTO permissions_count FROM phtnai_permissions;
    IF permissions_count = 0 THEN
        RAISE EXCEPTION 'No permissions found. Please run permission pre-populate scripts first.';
    END IF;
    RAISE NOTICE '✓ Permissions found: %', permissions_count;
END $$;

\echo '';

-- ============================================================================
-- Load Data in Hierarchy Order
-- ============================================================================

-- LEVEL 1: Tenant Groups (Organizations)
\echo '→ Loading Level 1: Tenant Groups...';
\i 001_test_data_tenant_groups.sql

-- LEVEL 2: Tenants (Business Divisions)
\echo '→ Loading Level 2: Tenants...';
\i 002_test_data_tenants.sql

-- LEVEL 3: Domains (Departments)
\echo '→ Loading Level 3: Domains...';
\i 003_test_data_domains.sql

-- LEVEL 4: Teams (Working Units)
\echo '→ Loading Level 4: Teams...';
\i 004_test_data_teams.sql

-- LEVEL 5: Users (Team Members & Admins)
\echo '→ Loading Level 5: Users...';
\i 005_test_data_users.sql

-- LEVEL 6: Projects
\echo '→ Loading Level 6: Projects...';
\i 006_test_data_projects.sql

-- LEVEL 7: AI Agent Specifications
\echo '→ Loading Level 7: AI Agents...';
\i 007_test_data_agents.sql

-- ROLE ASSIGNMENTS: Map users to roles
\echo '→ Loading Role Assignments...';
\i 008_test_data_user_roles.sql

-- ============================================================================
-- Final Summary
-- ============================================================================

\echo '';
\echo '██████████████████████████████████████████████████████████████████████';
\echo '█                                                                     █';
\echo '█                    DATA LOAD SUMMARY                               █';
\echo '█                                                                     █';
\echo '██████████████████████████████████████████████████████████████████████';
\echo '';

SELECT 
    '1. Tenant Groups' as hierarchy_level,
    COUNT(*) as count
FROM phtnai_tenant_group
WHERE tenant_group_id IN ('acme-corp', 'techstart-ventures', 'small-biz')

UNION ALL

SELECT 
    '2. Tenants',
    COUNT(*)
FROM phtnai_tenant
WHERE tenant_id IN ('acme-engineering', 'acme-sales', 'techstart-product')

UNION ALL

SELECT 
    '3. Domains',
    COUNT(*)
FROM phtnai_domain
WHERE domain_id IN ('backend-engineering', 'frontend-engineering', 'enterprise-sales', 'product-management')

UNION ALL

SELECT 
    '4. Teams',
    COUNT(*)
FROM phtnai_team
WHERE team_id IN ('platform-team', 'api-team', 'ui-team', 'enterprise-sales-team', 'product-team')

UNION ALL

SELECT 
    '5. Users',
    COUNT(*)
FROM phtnai_users
WHERE user_type IN ('ADMIN', 'ORG_ADMIN', 'TENANT_ADMIN', 'DOMAIN_ADMIN', 'TEAM_LEAD', 'DEVELOPER', 'USER')

UNION ALL

SELECT 
    '6. Projects',
    COUNT(*)
FROM phtnai_projects
WHERE created_by != '00000000-0000-0000-0000-000000000000'::uuid

UNION ALL

SELECT 
    '7. Agents',
    COUNT(*)
FROM phtnai_ai_agent_catalog_specifications
WHERE specification_id LIKE '%agent%'

UNION ALL

SELECT 
    '8. Role Assignments',
    COUNT(*)
FROM phtnai_users_roles
WHERE status = 'ACTIVE';

\echo '';
\echo '✓ Test data load COMPLETE!';
\echo '';
\echo 'Test Users (All have password: admin123):';
\echo '  - platform.admin     (Platform Admin)';
\echo '  - org.admin          (Org Admin - Acme)';
\echo '  - techstart.admin    (Org Admin - TechStart)';
\echo '  - eng.admin          (Tenant Admin - Engineering)';
\echo '  - backend.admin      (Domain Admin - Backend)';
\echo '  - platform.lead      (Team Admin - Platform)';
\echo '  - john.doe           (Developer)';
\echo '  - jane.smith         (Developer)';
\echo '  - viewer.user        (View Only)';
\echo '  - noperm.user        (No Permissions)';
\echo '';
\echo 'Next Steps:';
\echo '  1. Review TEST_SCENARIOS_GUIDE.md for test cases';
\echo '  2. Login: curl -X POST http://localhost:8000/api/v1/auth/login -d "{\"username\":\"john.doe\",\"password\":\"admin123\"}"';
\echo '  3. Test APIs with Bearer token';
\echo '';
\echo '██████████████████████████████████████████████████████████████████████';
\echo '';

