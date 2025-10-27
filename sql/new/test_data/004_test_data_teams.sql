-- ============================================================================
-- TEST DATA: LEVEL 4 - TEAMS (Working Units)
-- ============================================================================
-- Purpose: Create test teams for team-level scenarios
-- Load Order: 4
-- Dependencies: 003_test_data_domains.sql
-- ============================================================================

\echo '========================================';
\echo 'Loading Level 4: Teams';
\echo '========================================';

-- ============================================================================
-- CLEANUP (Optional - uncomment to reset)
-- ============================================================================
/*
DELETE FROM phtnai_team WHERE team_id IN (
    'platform-team', 'api-team', 'ui-team', 'enterprise-sales-team', 'product-team'
);
*/

-- ============================================================================
-- Backend Engineering Teams
-- ============================================================================

-- TEAM: Platform Team
INSERT INTO phtnai_team (
    id, team_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id,
    team_type, focus_area, methodology,
    max_members, max_projects, max_agents,
    team_settings, status,
    created_by, created_at
) VALUES (
    '00000000-0000-0004-0001-000000000001'::uuid,
    'platform-team',
    'Platform Team',
    'Platform',
    'Core platform infrastructure and architecture',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,  -- Backend Engineering
    'DEVELOPMENT',
    'INFRASTRUCTURE',
    'AGILE',
    15,     -- max_members
    20,     -- max_projects
    10,     -- max_agents
    '{"sprint_duration": 2, "code_review_required": true, "pair_programming": true}'::jsonb,
    'ACTIVE',
    '00000000-0000-0000-0000-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- TEAM: API Team
INSERT INTO phtnai_team (
    id, team_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id,
    team_type, focus_area, methodology,
    max_members, max_projects, max_agents,
    team_settings, status,
    created_by, created_at
) VALUES (
    '00000000-0000-0004-0001-000000000002'::uuid,
    'api-team',
    'API Development Team',
    'API',
    'REST and GraphQL API development',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,  -- Backend Engineering
    'DEVELOPMENT',
    'API_DEVELOPMENT',
    'AGILE',
    12,     -- max_members
    15,     -- max_projects
    8,      -- max_agents
    '{"api_standards": "REST", "versioning": "semantic", "documentation": "OpenAPI"}'::jsonb,
    'ACTIVE',
    '00000000-0000-0000-0000-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- Frontend Engineering Teams
-- ============================================================================

-- TEAM: UI Team
INSERT INTO phtnai_team (
    id, team_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id,
    team_type, focus_area, methodology,
    max_members, max_projects, max_agents,
    team_settings, status,
    created_by, created_at
) VALUES (
    '00000000-0000-0004-0002-000000000001'::uuid,
    'ui-team',
    'UI Development Team',
    'UI',
    'User interface and experience development',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000002'::uuid,  -- Frontend Engineering
    'DEVELOPMENT',
    'UI_DEVELOPMENT',
    'AGILE',
    10,     -- max_members
    12,     -- max_projects
    5,      -- max_agents
    '{"design_system": "Material UI", "testing": "Jest + RTL", "a11y_required": true}'::jsonb,
    'ACTIVE',
    '00000000-0000-0000-0000-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- Sales Teams
-- ============================================================================

-- TEAM: Enterprise Sales Team
INSERT INTO phtnai_team (
    id, team_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id,
    team_type, focus_area, methodology,
    max_members, max_projects, max_agents,
    team_settings, status,
    created_by, created_at
) VALUES (
    '00000000-0000-0004-0003-000000000001'::uuid,
    'enterprise-sales-team',
    'Enterprise Sales Team',
    'Enterprise Sales',
    'Enterprise customer acquisition and account management',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000002'::uuid,
    '00000000-0000-0003-0002-000000000001'::uuid,  -- Enterprise Sales
    'SALES',
    'ENTERPRISE_SALES',
    'CONSULTATIVE',
    20,     -- max_members
    10,     -- max_projects
    5,      -- max_agents
    '{"crm": "Salesforce", "quota_model": "team", "territory": "North America"}'::jsonb,
    'ACTIVE',
    '00000000-0000-0000-0000-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- Product Teams
-- ============================================================================

-- TEAM: Product Strategy Team
INSERT INTO phtnai_team (
    id, team_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id,
    team_type, focus_area, methodology,
    max_members, max_projects, max_agents,
    team_settings, status,
    created_by, created_at
) VALUES (
    '00000000-0000-0004-0004-000000000001'::uuid,
    'product-team',
    'Product Strategy Team',
    'Product',
    'Product roadmap, strategy, and innovation',
    '00000000-0000-0001-0000-000000000002'::uuid,
    '00000000-0000-0002-0002-000000000001'::uuid,
    '00000000-0000-0003-0003-000000000001'::uuid,  -- Product Management
    'PRODUCT',
    'STRATEGY',
    'LEAN',
    8,      -- max_members
    15,     -- max_projects
    8,      -- max_agents
    '{"methodology": "Lean Startup", "cycle": "weekly", "okr_driven": true}'::jsonb,
    'ACTIVE',
    '00000000-0000-0000-0000-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- VERIFICATION
-- ============================================================================

DO $$
DECLARE
    count_result INTEGER;
BEGIN
    SELECT COUNT(*) INTO count_result FROM phtnai_team
    WHERE team_id IN ('platform-team', 'api-team', 'ui-team', 'enterprise-sales-team', 'product-team');
    
    RAISE NOTICE '✓ Teams created: %', count_result;
    
    IF count_result < 5 THEN
        RAISE WARNING '⚠ Expected 5 teams, found %', count_result;
    END IF;
END $$;

-- Show created teams with full hierarchy
SELECT 
    tm.team_id,
    tm.name,
    d.domain_id as parent_domain,
    t.tenant_id as parent_tenant,
    tg.tenant_group_id as parent_group,
    tm.team_type,
    tm.max_members,
    tm.status
FROM phtnai_team tm
JOIN phtnai_domain d ON tm.domain_id = d.id
JOIN phtnai_tenant t ON tm.tenant_id = t.id
JOIN phtnai_tenant_group tg ON tm.tenant_group_id = tg.id
WHERE tm.team_id IN ('platform-team', 'api-team', 'ui-team', 'enterprise-sales-team', 'product-team')
ORDER BY tg.tenant_group_id, t.tenant_id, d.domain_id, tm.team_id;

\echo '✓ Level 4: Teams - COMPLETE';
\echo '';

