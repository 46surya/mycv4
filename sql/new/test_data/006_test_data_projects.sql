-- ============================================================================
-- TEST DATA: LEVEL 6 - PROJECTS
-- ============================================================================
-- Purpose: Create test projects for workflow testing
-- Load Order: 6
-- Dependencies: 005_test_data_users.sql
-- ============================================================================

\echo '========================================';
\echo 'Loading Level 6: Projects';
\echo '========================================';

-- ============================================================================
-- CLEANUP (Optional - uncomment to reset)
-- ============================================================================
/*
DELETE FROM phtnai_projects WHERE project_id LIKE '%project%';
*/

-- ============================================================================
-- Platform Team Projects
-- ============================================================================

-- PROJECT: Core Platform
INSERT INTO phtnai_projects (
    id, project_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id,
    project_type, status, priority,
    start_date, end_date,
    max_agents, budget,
    project_settings, tags,
    created_by, created_at
) VALUES (
    '20000000-0000-0001-0001-000000000001'::uuid,
    'core-platform-project',
    'Core Platform Development',
    'Core Platform',
    'Development and maintenance of core platform infrastructure',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000001'::uuid,  -- Platform Team
    'DEVELOPMENT',
    'IN_PROGRESS',
    'HIGH',
    NOW() - INTERVAL '30 days',
    NOW() + INTERVAL '180 days',
    20,
    500000.00,
    '{"tech_stack": ["Python", "FastAPI", "PostgreSQL", "Redis"], "ci_cd": true}'::jsonb,
    '["infrastructure", "backend", "platform"]'::jsonb,
    '10000000-0000-0000-0005-000000000001'::uuid,  -- platform.lead
    NOW() - INTERVAL '30 days'
) ON CONFLICT (id) DO NOTHING;

-- PROJECT: Authentication System
INSERT INTO phtnai_projects (
    id, project_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id,
    project_type, status, priority,
    start_date, end_date,
    max_agents, budget,
    project_settings, tags,
    created_by, created_at
) VALUES (
    '20000000-0000-0001-0001-000000000002'::uuid,
    'auth-system-project',
    'Authentication System',
    'Auth System',
    'JWT-based authentication and RBAC implementation',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000001'::uuid,
    'DEVELOPMENT',
    'IN_PROGRESS',
    'CRITICAL',
    NOW() - INTERVAL '15 days',
    NOW() + INTERVAL '45 days',
    5,
    100000.00,
    '{"security": "JWT", "mfa": true, "oauth": ["Google", "GitHub"]}'::jsonb,
    '["security", "authentication", "rbac"]'::jsonb,
    '10000000-0000-0000-0006-000000000001'::uuid,  -- john.doe
    NOW() - INTERVAL '15 days'
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- API Team Projects
-- ============================================================================

-- PROJECT: REST API V2
INSERT INTO phtnai_projects (
    id, project_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id,
    project_type, status, priority,
    start_date, end_date,
    max_agents, budget,
    project_settings, tags,
    created_by, created_at
) VALUES (
    '20000000-0000-0001-0002-000000000001'::uuid,
    'rest-api-v2-project',
    'REST API V2',
    'API V2',
    'Next generation REST API with GraphQL support',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000002'::uuid,  -- API Team
    'DEVELOPMENT',
    'IN_PROGRESS',
    'HIGH',
    NOW() - INTERVAL '20 days',
    NOW() + INTERVAL '90 days',
    10,
    200000.00,
    '{"api_type": "REST + GraphQL", "versioning": "semantic", "documentation": "OpenAPI 3.0"}'::jsonb,
    '["api", "rest", "graphql"]'::jsonb,
    '10000000-0000-0000-0005-000000000002'::uuid,  -- api.lead
    NOW() - INTERVAL '20 days'
) ON CONFLICT (id) DO NOTHING;

-- PROJECT: Microservices Migration
INSERT INTO phtnai_projects (
    id, project_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id,
    project_type, status, priority,
    start_date, end_date,
    max_agents, budget,
    project_settings, tags,
    created_by, created_at
) VALUES (
    '20000000-0000-0001-0002-000000000002'::uuid,
    'microservices-migration',
    'Microservices Migration',
    'Microservices',
    'Migration from monolith to microservices architecture',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000002'::uuid,
    'ARCHITECTURE',
    'PLANNING',
    'MEDIUM',
    NOW() + INTERVAL '30 days',
    NOW() + INTERVAL '365 days',
    15,
    750000.00,
    '{"architecture": "microservices", "containerization": "Docker", "orchestration": "Kubernetes"}'::jsonb,
    '["architecture", "microservices", "migration"]'::jsonb,
    '10000000-0000-0000-0006-000000000002'::uuid,  -- jane.smith
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- UI Team Projects
-- ============================================================================

-- PROJECT: Design System
INSERT INTO phtnai_projects (
    id, project_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id,
    project_type, status, priority,
    start_date, end_date,
    max_agents, budget,
    project_settings, tags,
    created_by, created_at
) VALUES (
    '20000000-0000-0001-0003-000000000001'::uuid,
    'design-system-project',
    'Design System',
    'Design System',
    'Comprehensive design system and component library',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000002'::uuid,  -- Frontend Domain
    '00000000-0000-0004-0002-000000000001'::uuid,  -- UI Team
    'UI_UX',
    'IN_PROGRESS',
    'HIGH',
    NOW() - INTERVAL '10 days',
    NOW() + INTERVAL '60 days',
    8,
    150000.00,
    '{"framework": "React", "library": "Tailwind + Shadcn", "a11y": "WCAG 2.1 AA"}'::jsonb,
    '["design", "ui", "components"]'::jsonb,
    '10000000-0000-0000-0006-000000000003'::uuid,  -- alice.johnson
    NOW() - INTERVAL '10 days'
) ON CONFLICT (id) DO NOTHING;

-- PROJECT: Dashboard Redesign
INSERT INTO phtnai_projects (
    id, project_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id,
    project_type, status, priority,
    start_date, end_date,
    max_agents, budget,
    project_settings, tags,
    created_by, created_at
) VALUES (
    '20000000-0000-0001-0003-000000000002'::uuid,
    'dashboard-redesign',
    'Dashboard Redesign',
    'Dashboard',
    'Modern dashboard with real-time analytics',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000002'::uuid,
    '00000000-0000-0004-0002-000000000001'::uuid,
    'UI_UX',
    'PLANNING',
    'MEDIUM',
    NOW() + INTERVAL '15 days',
    NOW() + INTERVAL '90 days',
    5,
    80000.00,
    '{"features": ["real-time", "analytics", "customizable"], "charting": "D3.js"}'::jsonb,
    '["dashboard", "analytics", "visualization"]'::jsonb,
    '10000000-0000-0000-0006-000000000003'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- Sales Team Projects
-- ============================================================================

-- PROJECT: CRM Integration
INSERT INTO phtnai_projects (
    id, project_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id,
    project_type, status, priority,
    start_date, end_date,
    max_agents, budget,
    project_settings, tags,
    created_by, created_at
) VALUES (
    '20000000-0000-0001-0004-000000000001'::uuid,
    'crm-integration-project',
    'CRM Integration',
    'CRM',
    'Salesforce integration for enterprise sales',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000002'::uuid,  -- Sales Division
    '00000000-0000-0003-0002-000000000001'::uuid,  -- Enterprise Sales
    '00000000-0000-0004-0003-000000000001'::uuid,  -- Enterprise Sales Team
    'INTEGRATION',
    'IN_PROGRESS',
    'HIGH',
    NOW() - INTERVAL '25 days',
    NOW() + INTERVAL '60 days',
    3,
    120000.00,
    '{"crm": "Salesforce", "sync": "bidirectional", "api": "REST"}'::jsonb,
    '["crm", "salesforce", "integration"]'::jsonb,
    '10000000-0000-0000-0006-000000000005'::uuid,  -- sales.rep
    NOW() - INTERVAL '25 days'
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- Product Team Projects (TechStart)
-- ============================================================================

-- PROJECT: MVP Development
INSERT INTO phtnai_projects (
    id, project_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id,
    project_type, status, priority,
    start_date, end_date,
    max_agents, budget,
    project_settings, tags,
    created_by, created_at
) VALUES (
    '20000000-0000-0002-0004-000000000001'::uuid,
    'mvp-development',
    'MVP Development',
    'MVP',
    'Minimum viable product for market validation',
    '00000000-0000-0001-0000-000000000002'::uuid,  -- TechStart
    '00000000-0000-0002-0002-000000000001'::uuid,  -- TechStart Product
    '00000000-0000-0003-0003-000000000001'::uuid,  -- Product Management
    '00000000-0000-0004-0004-000000000001'::uuid,  -- Product Team
    'PRODUCT',
    'IN_PROGRESS',
    'CRITICAL',
    NOW() - INTERVAL '7 days',
    NOW() + INTERVAL '45 days',
    10,
    200000.00,
    '{"methodology": "Lean Startup", "target": "early_adopters", "metrics": ["retention", "engagement"]}'::jsonb,
    '["mvp", "startup", "product"]'::jsonb,
    '10000000-0000-0000-0002-000000000002'::uuid,  -- techstart.admin
    NOW() - INTERVAL '7 days'
) ON CONFLICT (id) DO NOTHING;

-- PROJECT: Market Research (Completed)
INSERT INTO phtnai_projects (
    id, project_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id,
    project_type, status, priority,
    start_date, end_date,
    max_agents, budget,
    project_settings, tags,
    created_by, created_at, updated_at
) VALUES (
    '20000000-0000-0002-0004-000000000002'::uuid,
    'market-research',
    'Market Research',
    'Research',
    'Market analysis and competitor research',
    '00000000-0000-0001-0000-000000000002'::uuid,
    '00000000-0000-0002-0002-000000000001'::uuid,
    '00000000-0000-0003-0003-000000000001'::uuid,
    '00000000-0000-0004-0004-000000000001'::uuid,
    'RESEARCH',
    'COMPLETED',
    'HIGH',
    NOW() - INTERVAL '60 days',
    NOW() - INTERVAL '10 days',
    2,
    50000.00,
    '{"scope": "competitive_analysis", "regions": ["North America", "Europe"]}'::jsonb,
    '["research", "market", "analysis"]'::jsonb,
    '10000000-0000-0000-0002-000000000002'::uuid,
    NOW() - INTERVAL '60 days',
    NOW() - INTERVAL '10 days'
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- VERIFICATION
-- ============================================================================

DO $$
DECLARE
    count_result INTEGER;
    status_counts RECORD;
BEGIN
    SELECT COUNT(*) INTO count_result FROM phtnai_projects
    WHERE project_id LIKE '%project%' OR project_id LIKE '%mvp%' OR project_id LIKE '%research%';
    
    RAISE NOTICE '✓ Projects created: %', count_result;
    
    -- Count by status
    FOR status_counts IN 
        SELECT status, COUNT(*) as cnt 
        FROM phtnai_projects 
        WHERE project_id LIKE '%project%' OR project_id LIKE '%mvp%' OR project_id LIKE '%research%'
        GROUP BY status
    LOOP
        RAISE NOTICE '  - % projects: %', status_counts.status, status_counts.cnt;
    END LOOP;
END $$;

-- Show created projects with hierarchy
SELECT 
    p.project_id,
    p.name,
    tm.team_id as team,
    d.domain_id as domain,
    p.project_type,
    p.status,
    p.priority
FROM phtnai_projects p
JOIN phtnai_team tm ON p.team_id = tm.id
JOIN phtnai_domain d ON p.domain_id = d.id
WHERE p.project_id LIKE '%project%' OR p.project_id LIKE '%mvp%' OR p.project_id LIKE '%research%'
ORDER BY p.status, p.priority DESC;

\echo '✓ Level 6: Projects - COMPLETE';
\echo '';

