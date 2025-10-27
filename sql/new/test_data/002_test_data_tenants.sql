-- ============================================================================
-- TEST DATA: LEVEL 2 - TENANTS (Business Divisions)
-- ============================================================================
-- Purpose: Create test tenants for business division scenarios
-- Load Order: 2
-- Dependencies: 001_test_data_tenant_groups.sql
-- ============================================================================

\echo '========================================';
\echo 'Loading Level 2: Tenants';
\echo '========================================';

-- ============================================================================
-- CLEANUP (Optional - uncomment to reset)
-- ============================================================================
/*
DELETE FROM phtnai_tenant WHERE tenant_id IN (
    'acme-engineering', 'acme-sales', 'techstart-product'
);
*/

-- ============================================================================
-- TENANT: Acme Engineering Division
-- ============================================================================
-- Parent: Acme Corporation
-- Use Case: Large engineering organization with multiple departments
-- Testing: Technical organization structure, developer workflows
-- ============================================================================

INSERT INTO phtnai_tenant (
    id, tenant_id, name, display_name, description,
    tenant_group_id, tenant_type, environment,
    primary_email, primary_phone,
    max_users, max_domains, max_teams, max_projects, max_agents,
    features, settings, status, subscription_tier,
    created_by, created_at
) VALUES (
    '00000000-0000-0002-0001-000000000001'::uuid,
    'acme-engineering',
    'Acme Engineering Division',
    'Engineering',
    'Software development and engineering division',
    '00000000-0000-0001-0000-000000000001'::uuid,  -- Acme Corp
    'BUSINESS_UNIT',
    'PRODUCTION',
    'engineering@acme-corp.com',
    '+1-555-0101',
    500,    -- max_users
    20,     -- max_domains
    50,     -- max_teams
    200,    -- max_projects
    100,    -- max_agents
    '{"ai_agents": true, "code_review": true, "ci_cd": true}'::jsonb,
    '{"tech_stack": ["Python", "React", "PostgreSQL"], "methodology": "Agile"}'::jsonb,
    'ACTIVE',
    'ENTERPRISE',
    '00000000-0000-0000-0000-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- TENANT: Acme Sales Division
-- ============================================================================
-- Parent: Acme Corporation
-- Use Case: Sales organization with customer-facing teams
-- Testing: Business user workflows, CRM integration
-- ============================================================================

INSERT INTO phtnai_tenant (
    id, tenant_id, name, display_name, description,
    tenant_group_id, tenant_type, environment,
    primary_email, primary_phone,
    max_users, max_domains, max_teams, max_projects, max_agents,
    features, settings, status, subscription_tier,
    created_by, created_at
) VALUES (
    '00000000-0000-0002-0001-000000000002'::uuid,
    'acme-sales',
    'Acme Sales Division',
    'Sales',
    'Sales and customer relations division',
    '00000000-0000-0001-0000-000000000001'::uuid,  -- Acme Corp
    'BUSINESS_UNIT',
    'PRODUCTION',
    'sales@acme-corp.com',
    '+1-555-0102',
    200,    -- max_users
    10,     -- max_domains
    30,     -- max_teams
    50,     -- max_projects
    25,     -- max_agents
    '{"crm_integration": true, "analytics": true}'::jsonb,
    '{"crm_system": "Salesforce", "territory_management": true}'::jsonb,
    'ACTIVE',
    'ENTERPRISE',
    '00000000-0000-0000-0000-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- TENANT: TechStart Product Team
-- ============================================================================
-- Parent: TechStart Ventures
-- Use Case: Startup product development team
-- Testing: Lean operations, rapid iteration
-- ============================================================================

INSERT INTO phtnai_tenant (
    id, tenant_id, name, display_name, description,
    tenant_group_id, tenant_type, environment,
    primary_email, primary_phone,
    max_users, max_domains, max_teams, max_projects, max_agents,
    features, settings, status, subscription_tier,
    created_by, created_at
) VALUES (
    '00000000-0000-0002-0002-000000000001'::uuid,
    'techstart-product',
    'TechStart Product Team',
    'Product',
    'Product development and innovation team',
    '00000000-0000-0001-0000-000000000002'::uuid,  -- TechStart
    'BUSINESS_UNIT',
    'PRODUCTION',
    'product@techstart.io',
    '+1-555-0201',
    100,    -- max_users
    5,      -- max_domains
    15,     -- max_teams
    50,     -- max_projects
    30,     -- max_agents
    '{"rapid_prototyping": true, "lean_startup": true}'::jsonb,
    '{"methodology": "Lean", "sprint_duration": 1}'::jsonb,
    'ACTIVE',
    'PRO',
    '00000000-0000-0000-0000-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- VERIFICATION
-- ============================================================================

DO $$
DECLARE
    count_result INTEGER;
    acme_count INTEGER;
    techstart_count INTEGER;
BEGIN
    -- Total count
    SELECT COUNT(*) INTO count_result FROM phtnai_tenant
    WHERE tenant_id IN ('acme-engineering', 'acme-sales', 'techstart-product');
    
    RAISE NOTICE '✓ Tenants created: %', count_result;
    
    -- Count by tenant group
    SELECT COUNT(*) INTO acme_count FROM phtnai_tenant
    WHERE tenant_group_id = '00000000-0000-0001-0000-000000000001'::uuid;
    
    SELECT COUNT(*) INTO techstart_count FROM phtnai_tenant
    WHERE tenant_group_id = '00000000-0000-0001-0000-000000000002'::uuid;
    
    RAISE NOTICE '  - Acme Corp tenants: %', acme_count;
    RAISE NOTICE '  - TechStart tenants: %', techstart_count;
    
    IF count_result < 3 THEN
        RAISE WARNING '⚠ Expected 3 tenants, found %', count_result;
    END IF;
END $$;

-- Show created tenants with parent info
SELECT 
    t.tenant_id,
    t.name,
    tg.tenant_group_id as parent_group,
    t.environment,
    t.max_users,
    t.max_domains,
    t.status
FROM phtnai_tenant t
JOIN phtnai_tenant_group tg ON t.tenant_group_id = tg.id
WHERE t.tenant_id IN ('acme-engineering', 'acme-sales', 'techstart-product')
ORDER BY tg.tenant_group_id, t.tenant_id;

\echo '✓ Level 2: Tenants - COMPLETE';
\echo '';

