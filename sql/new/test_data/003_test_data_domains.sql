-- ============================================================================
-- TEST DATA: LEVEL 3 - DOMAINS (Departments)
-- ============================================================================
-- Purpose: Create test domains for department-level scenarios
-- Load Order: 3
-- Dependencies: 002_test_data_tenants.sql
-- ============================================================================

\echo '========================================';
\echo 'Loading Level 3: Domains';
\echo '========================================';

-- ============================================================================
-- CLEANUP (Optional - uncomment to reset)
-- ============================================================================
/*
DELETE FROM phtnai_domain WHERE domain_id IN (
    'backend-engineering', 'frontend-engineering', 'enterprise-sales', 'product-management'
);
*/

-- ============================================================================
-- DOMAIN: Backend Engineering
-- ============================================================================
-- Parent: Acme Engineering Division
-- Use Case: Backend development department
-- Testing: Technical teams, API development, infrastructure
-- ============================================================================

INSERT INTO phtnai_domain (
    id, domain_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_type, category, subcategory,
    max_teams, max_users, max_projects, max_agents,
    domain_settings, status,
    created_by, created_at
) VALUES (
    '00000000-0000-0003-0001-000000000001'::uuid,
    'backend-engineering',
    'Backend Engineering',
    'Backend',
    'Backend systems, APIs, and infrastructure development',
    '00000000-0000-0001-0000-000000000001'::uuid,  -- Acme Corp
    '00000000-0000-0002-0001-000000000001'::uuid,  -- Acme Engineering
    'TECHNOLOGY',
    'SOFTWARE_DEVELOPMENT',
    'BACKEND',
    20,     -- max_teams
    200,    -- max_users
    100,    -- max_projects
    50,     -- max_agents
    '{"tech_stack": ["Python", "FastAPI", "PostgreSQL", "Redis"], "focus": "API Development"}'::jsonb,
    'ACTIVE',
    '00000000-0000-0000-0000-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- DOMAIN: Frontend Engineering
-- ============================================================================
-- Parent: Acme Engineering Division
-- Use Case: Frontend development department
-- Testing: UI/UX teams, web applications
-- ============================================================================

INSERT INTO phtnai_domain (
    id, domain_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_type, category, subcategory,
    max_teams, max_users, max_projects, max_agents,
    domain_settings, status,
    created_by, created_at
) VALUES (
    '00000000-0000-0003-0001-000000000002'::uuid,
    'frontend-engineering',
    'Frontend Engineering',
    'Frontend',
    'UI/UX, web applications, and frontend development',
    '00000000-0000-0001-0000-000000000001'::uuid,  -- Acme Corp
    '00000000-0000-0002-0001-000000000001'::uuid,  -- Acme Engineering
    'TECHNOLOGY',
    'SOFTWARE_DEVELOPMENT',
    'FRONTEND',
    15,     -- max_teams
    150,    -- max_users
    75,     -- max_projects
    30,     -- max_agents
    '{"tech_stack": ["React", "TypeScript", "Next.js", "Tailwind"], "focus": "User Experience"}'::jsonb,
    'ACTIVE',
    '00000000-0000-0000-0000-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- DOMAIN: Enterprise Sales
-- ============================================================================
-- Parent: Acme Sales Division
-- Use Case: Enterprise customer sales department
-- Testing: Sales teams, customer relations
-- ============================================================================

INSERT INTO phtnai_domain (
    id, domain_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_type, category, subcategory,
    max_teams, max_users, max_projects, max_agents,
    domain_settings, status,
    created_by, created_at
) VALUES (
    '00000000-0000-0003-0002-000000000001'::uuid,
    'enterprise-sales',
    'Enterprise Sales',
    'Enterprise',
    'Enterprise customer acquisition and account management',
    '00000000-0000-0001-0000-000000000001'::uuid,  -- Acme Corp
    '00000000-0000-0002-0001-000000000002'::uuid,  -- Acme Sales
    'SALES',
    'ENTERPRISE',
    'B2B',
    10,     -- max_teams
    80,     -- max_users
    30,     -- max_projects
    15,     -- max_agents
    '{"crm": "Salesforce", "focus": "Fortune 500", "deal_size": "enterprise"}'::jsonb,
    'ACTIVE',
    '00000000-0000-0000-0000-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- DOMAIN: Product Management
-- ============================================================================
-- Parent: TechStart Product Team
-- Use Case: Product strategy and management
-- Testing: Lean startup, product development
-- ============================================================================

INSERT INTO phtnai_domain (
    id, domain_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_type, category, subcategory,
    max_teams, max_users, max_projects, max_agents,
    domain_settings, status,
    created_by, created_at
) VALUES (
    '00000000-0000-0003-0003-000000000001'::uuid,
    'product-management',
    'Product Management',
    'Product',
    'Product strategy, roadmap, and management',
    '00000000-0000-0001-0000-000000000002'::uuid,  -- TechStart
    '00000000-0000-0002-0002-000000000001'::uuid,  -- TechStart Product
    'PRODUCT',
    'MANAGEMENT',
    'PRODUCT_STRATEGY',
    8,      -- max_teams
    50,     -- max_users
    30,     -- max_projects
    20,     -- max_agents
    '{"methodology": "Lean", "focus": "MVP", "cycle": "weekly"}'::jsonb,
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
    eng_domains INTEGER;
    sales_domains INTEGER;
BEGIN
    -- Total count
    SELECT COUNT(*) INTO count_result FROM phtnai_domain
    WHERE domain_id IN ('backend-engineering', 'frontend-engineering', 'enterprise-sales', 'product-management');
    
    RAISE NOTICE '✓ Domains created: %', count_result;
    
    -- Count by tenant
    SELECT COUNT(*) INTO eng_domains FROM phtnai_domain
    WHERE tenant_id = '00000000-0000-0002-0001-000000000001'::uuid;
    
    SELECT COUNT(*) INTO sales_domains FROM phtnai_domain
    WHERE tenant_id = '00000000-0000-0002-0001-000000000002'::uuid;
    
    RAISE NOTICE '  - Engineering domains: %', eng_domains;
    RAISE NOTICE '  - Sales domains: %', sales_domains;
    
    IF count_result < 4 THEN
        RAISE WARNING '⚠ Expected 4 domains, found %', count_result;
    END IF;
END $$;

-- Show created domains with parent hierarchy
SELECT 
    d.domain_id,
    d.name,
    t.tenant_id as parent_tenant,
    tg.tenant_group_id as parent_group,
    d.domain_type,
    d.max_teams,
    d.max_users,
    d.status
FROM phtnai_domain d
JOIN phtnai_tenant t ON d.tenant_id = t.id
JOIN phtnai_tenant_group tg ON d.tenant_group_id = tg.id
WHERE d.domain_id IN ('backend-engineering', 'frontend-engineering', 'enterprise-sales', 'product-management')
ORDER BY tg.tenant_group_id, t.tenant_id, d.domain_id;

\echo '✓ Level 3: Domains - COMPLETE';
\echo '';

