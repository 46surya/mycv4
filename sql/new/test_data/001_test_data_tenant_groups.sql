-- ============================================================================
-- TEST DATA: LEVEL 1 - TENANT GROUPS (Organizations)
-- ============================================================================
-- Purpose: Create test tenant groups for all organizational scenarios
-- Load Order: 1 (First - Top of hierarchy)
-- Dependencies: None (top level)
-- ============================================================================

\echo '========================================';
\echo 'Loading Level 1: Tenant Groups';
\echo '========================================';

-- ============================================================================
-- CLEANUP (Optional - uncomment to reset)
-- ============================================================================
/*
DELETE FROM phtnai_tenant_group WHERE tenant_group_id IN (
    'acme-corp', 'techstart-ventures', 'small-biz'
);
*/

-- ============================================================================
-- TENANT GROUP: Acme Corporation (Large Enterprise)
-- ============================================================================
-- Use Case: Test large-scale enterprise with high limits
-- Testing: Resource management, multi-tenant scenarios
-- ============================================================================

INSERT INTO phtnai_tenant_group (
    id, tenant_group_id, name, display_name, description,
    group_type, industry, size_category,
    primary_email, primary_phone, website,
    max_tenants, max_users_per_tenant, max_agents_per_tenant,
    features, settings, status, subscription_tier,
    created_by, created_at
) VALUES (
    '00000000-0000-0001-0000-000000000001'::uuid,
    'acme-corp',
    'Acme Corporation',
    'ACME Corp',
    'Global technology and services company',
    'ENTERPRISE',
    'TECHNOLOGY',
    'ENTERPRISE',
    'admin@acme-corp.com',
    '+1-555-0100',
    'https://acme-corp.com',
    100,    -- max_tenants (high limit for testing)
    1000,   -- max_users_per_tenant
    500,    -- max_agents_per_tenant
    '{"ai_agents": true, "analytics": true, "custom_workflows": true, "sso": true}'::jsonb,
    '{"sso_enabled": true, "mfa_required": true, "audit_logging": "enhanced"}'::jsonb,
    'ACTIVE',
    'ENTERPRISE',
    '00000000-0000-0000-0000-000000000001'::uuid, -- Platform admin
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- TENANT GROUP: TechStart Ventures (Medium Business)
-- ============================================================================
-- Use Case: Test mid-sized organization with moderate limits
-- Testing: Growth scenarios, medium-scale operations
-- ============================================================================

INSERT INTO phtnai_tenant_group (
    id, tenant_group_id, name, display_name, description,
    group_type, industry, size_category,
    primary_email, primary_phone, website,
    max_tenants, max_users_per_tenant, max_agents_per_tenant,
    features, settings, status, subscription_tier,
    created_by, created_at
) VALUES (
    '00000000-0000-0001-0000-000000000002'::uuid,
    'techstart-ventures',
    'TechStart Ventures',
    'TechStart',
    'Technology startup accelerator',
    'BUSINESS',
    'TECHNOLOGY',
    'MEDIUM',
    'admin@techstart.io',
    '+1-555-0200',
    'https://techstart.io',
    20,     -- max_tenants (moderate limit)
    200,    -- max_users_per_tenant
    100,    -- max_agents_per_tenant
    '{"ai_agents": true, "analytics": false, "sso": false}'::jsonb,
    '{"sso_enabled": false, "startup_tier": true}'::jsonb,
    'ACTIVE',
    'PRO',
    '00000000-0000-0000-0000-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- TENANT GROUP: Small Business Inc (Small Business)
-- ============================================================================
-- Use Case: Test resource limit enforcement
-- Testing: Boundary testing, limit violations, small-scale operations
-- ============================================================================

INSERT INTO phtnai_tenant_group (
    id, tenant_group_id, name, display_name, description,
    group_type, industry, size_category,
    primary_email, primary_phone, website,
    max_tenants, max_users_per_tenant, max_agents_per_tenant,
    features, settings, status, subscription_tier,
    created_by, created_at
) VALUES (
    '00000000-0000-0001-0000-000000000003'::uuid,
    'small-biz',
    'Small Business Inc',
    'Small Biz',
    'Small business for testing resource limits',
    'SMALL_BUSINESS',
    'RETAIL',
    'SMALL',
    'admin@smallbiz.com',
    '+1-555-0300',
    'https://smallbiz.com',
    5,      -- max_tenants (LOW LIMIT - for testing violations)
    50,     -- max_users_per_tenant (LOW LIMIT)
    10,     -- max_agents_per_tenant (LOW LIMIT)
    '{}'::jsonb,
    '{"basic_features_only": true}'::jsonb,
    'ACTIVE',
    'BASIC',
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
    SELECT COUNT(*) INTO count_result FROM phtnai_tenant_group
    WHERE tenant_group_id IN ('acme-corp', 'techstart-ventures', 'small-biz');
    
    RAISE NOTICE '✓ Tenant Groups created: %', count_result;
    
    IF count_result < 3 THEN
        RAISE WARNING '⚠ Expected 3 tenant groups, found %', count_result;
    END IF;
END $$;

-- Show created tenant groups
SELECT 
    tenant_group_id,
    name,
    subscription_tier,
    max_tenants,
    max_users_per_tenant,
    status
FROM phtnai_tenant_group
WHERE tenant_group_id IN ('acme-corp', 'techstart-ventures', 'small-biz')
ORDER BY tenant_group_id;

\echo '✓ Level 1: Tenant Groups - COMPLETE';
\echo '';

