-- =============================================================================
-- Pre-populate: GUEST Context Hierarchy
-- =============================================================================
-- Creates the organizational context hierarchy for GUEST users from external
-- authentication providers (Okta, Azure AD, Google)
--
-- Hierarchy:
--   Tenant Group: GUEST-GROUP
--     └─ Tenant: GUEST-TENANT
--        └─ Domain: GUEST-DOMAIN
--
-- All external auth users are automatically assigned to this context
-- =============================================================================

\echo 'Creating GUEST context hierarchy for external authentication...';

-- -----------------------------------------------------------------------------
-- Step 1: Create GUEST Tenant Group
-- -----------------------------------------------------------------------------
DO $$
DECLARE
    v_tg_id UUID;
BEGIN
    INSERT INTO phtnai_tenant_group (
        id, 
        tenant_group_id, 
        name, 
        display_name, 
        description,
        group_type, 
        primary_email,
        status, 
        is_deleted, 
        created_at, 
        created_by
    ) VALUES (
        gen_random_uuid(),
        'GUEST-GROUP',
        'Guest Users Group',
        'Guest Users Group',
        'Default group for guest users from external authentication (Okta, Azure AD, Google)',
        'SYSTEM',
        'guest@phtnai.com',
        'ACTIVE',
        FALSE,
        CURRENT_TIMESTAMP,
        '00000000-0000-0000-0000-000000000001'::uuid
    )
    ON CONFLICT (tenant_group_id) DO UPDATE SET 
        updated_at = CURRENT_TIMESTAMP
    RETURNING id INTO v_tg_id;
    
    RAISE NOTICE '  ✅ GUEST Tenant Group created: %', v_tg_id;
END $$;

-- -----------------------------------------------------------------------------
-- Step 2: Create GUEST Tenant
-- -----------------------------------------------------------------------------
INSERT INTO phtnai_tenant (
    id, 
    tenant_id, 
    tenant_group_id, 
    name, 
    display_name, 
    description,
    tenant_type, 
    primary_email,
    status, 
    is_deleted, 
    created_at, 
    created_by
)
SELECT 
    gen_random_uuid(),
    'GUEST-TENANT',
    tg.id,
    'Guest Users Tenant',
    'Guest Users Tenant',
    'Default tenant for guest users from external authentication',
    'SYSTEM',
    'guest@phtnai.com',
    'ACTIVE',
    FALSE,
    CURRENT_TIMESTAMP,
    '00000000-0000-0000-0000-000000000001'::uuid
FROM phtnai_tenant_group tg
WHERE tg.tenant_group_id = 'GUEST-GROUP'
ON CONFLICT (tenant_id) DO UPDATE SET 
    updated_at = CURRENT_TIMESTAMP;

\echo '  ✅ GUEST Tenant created';

-- -----------------------------------------------------------------------------
-- Step 3: Create GUEST Domain
-- -----------------------------------------------------------------------------
INSERT INTO phtnai_domain (
    id, 
    domain_id, 
    tenant_group_id, 
    tenant_id, 
    name, 
    display_name, 
    description,
    domain_type,
    status, 
    is_deleted, 
    created_at, 
    created_by
)
SELECT 
    gen_random_uuid(),
    'GUEST-DOMAIN',
    tg.id,
    t.id,
    'Guest Users Domain',
    'Guest Users Domain',
    'Default domain for guest users from external authentication',
    'SYSTEM',
    'ACTIVE',
    FALSE,
    CURRENT_TIMESTAMP,
    '00000000-0000-0000-0000-000000000001'::uuid
FROM phtnai_tenant_group tg
JOIN phtnai_tenant t ON t.tenant_group_id = tg.id
WHERE tg.tenant_group_id = 'GUEST-GROUP'
  AND t.tenant_id = 'GUEST-TENANT'
  AND NOT EXISTS (SELECT 1 FROM phtnai_domain WHERE domain_id = 'GUEST-DOMAIN');

\echo '  ✅ GUEST Domain created';
\echo '  ✅ GUEST context hierarchy complete';

