-- =============================================================================
-- PHTN AI Platform - Pre-populate Role-Permission Mappings
-- Database: phtnai-platform-db
-- Essential system data - Associate PHTN-PLATFORM-ADMIN with all permissions
-- Created: 2025-10-09
-- =============================================================================

\echo 'Creating role-permission mappings for PHTN-PLATFORM-ADMIN...';

-- Associate PHTN-PLATFORM-ADMIN role with all permissions
INSERT INTO phtnai_roles_permissions (
    id,
    role_id,
    permission_id,
    tenant_group_id,
    tenant_id,
    domain_id,
    team_id,
    project_id,
    grant_type,
    grant_level,
    conditions,
    resource_filters,
    field_restrictions,
    operation_limits,
    effective_start_date,
    effective_end_date,
    time_based_restrictions,
    location_restrictions,
    requires_approval,
    approval_workflow_id,
    auto_revoke_conditions,
    is_delegated,
    delegated_by_user_id,
    delegation_expires_at,
    can_delegate,
    risk_level,
    compliance_notes,
    justification,
    review_required,
    last_reviewed_at,
    next_review_date,
    usage_tracking,
    first_used_at,
    last_used_at,
    usage_count,
    usage_statistics,
    is_exception,
    exception_reason,
    exception_expires_at,
    approved_by_user_id,
    external_grant_id,
    sync_source,
    sync_metadata,
    status,
    revocation_reason,
    revoked_at,
    revoked_by_user_id,
    created_by
) 
SELECT 
    gen_random_uuid(),                                          -- Generate unique ID for each mapping
    '10000000-0000-0000-0000-000000000001'::uuid,              -- PHTN-PLATFORM-ADMIN role ID
    p.id,                                                       -- Permission ID from permissions table
    '00000000-0000-0000-0000-000000000001'::uuid,              -- PHTN GROUP tenant_group_id
    '00000000-0000-0000-0000-000000000002'::uuid,              -- PHTN tenant_id
    '00000000-0000-0000-0000-000000000003'::uuid,              -- Product domain_id
    '00000000-0000-0000-0000-000000000004'::uuid,              -- IT team_id
    NULL,                                                       -- No specific project (platform-wide)
    'ALLOW',                                                    -- Grant type
    'FULL',                                                     -- Grant level
    '{}',                                                       -- No conditions (unrestricted)
    '{}',                                                       -- No resource filters (full access)
    '{}',                                                       -- No field restrictions
    '{}',                                                       -- No operation limits
    CURRENT_DATE,                                               -- Effective immediately
    NULL,                                                       -- No expiration (permanent)
    '{}',                                                       -- No time restrictions
    '{}',                                                       -- No location restrictions
    false,                                                      -- No approval required (platform admin)
    NULL,                                                       -- No approval workflow
    '{}',                                                       -- No auto-revoke conditions
    false,                                                      -- Not delegated
    NULL,                                                       -- No delegating user
    NULL,                                                       -- No delegation expiry
    true,                                                       -- Can delegate (platform admin privilege)
    'STANDARD',                                                 -- Standard risk level
    'Platform administrator requires full access to all system functions for operational management and security oversight',
    'PHTN Platform Administrator role requires comprehensive access to all platform functions for system administration, security management, and operational oversight',
    false,                                                      -- No periodic review required (trusted system admin)
    NULL,                                                       -- No last review
    NULL,                                                       -- No next review date
    true,                                                       -- Enable usage tracking
    NULL,                                                       -- No first use yet
    NULL,                                                       -- No last use yet
    0,                                                          -- Zero usage count initially
    '{}',                                                       -- Empty usage statistics
    false,                                                      -- Not an exception
    NULL,                                                       -- No exception reason
    NULL,                                                       -- No exception expiry
    '00000000-0000-0000-0000-000000000005'::uuid,              -- Approved by PHTN Platform Admin user
    NULL,                                                       -- No external grant ID
    'SYSTEM_INITIALIZATION',                                    -- Sync source
    '{"created_during": "system_setup", "auto_generated": true}', -- Sync metadata
    'ACTIVE',                                                   -- Status
    NULL,                                                       -- No revocation reason
    NULL,                                                       -- No revocation time
    NULL,                                                       -- No revoking user
    '00000000-0000-0000-0000-000000000001'::uuid               -- Created by system
FROM phtnai_permissions p
WHERE p.permission_type = 'SYSTEM'
  AND p.status = 'ACTIVE'
;

-- Verify all role-permission mappings were created
DO $$
DECLARE
    mapping_count INTEGER;
    role_name TEXT;
    permission_sample TEXT;
    tenant_context TEXT;
BEGIN
    -- Check mapping creation
    SELECT COUNT(*)
    INTO mapping_count
    FROM phtnai_roles_permissions rp
    JOIN phtnai_roles r ON rp.role_id = r.id
    WHERE r.role_id = 'PHTN-PLATFORM-ADMIN';
    
    IF mapping_count = 0 THEN
        RAISE EXCEPTION 'Failed to create role-permission mappings for PHTN-PLATFORM-ADMIN';
    END IF;
    
    -- Get role name
    SELECT r.name
    INTO role_name
    FROM phtnai_roles r
    WHERE r.role_id = 'PHTN-PLATFORM-ADMIN';
    
    -- Get sample permissions
    SELECT string_agg(p.permission_id, ', ' ORDER BY p.permission_id)
    INTO permission_sample
    FROM (
        SELECT p.permission_id
        FROM phtnai_roles_permissions rp
        JOIN phtnai_roles r ON rp.role_id = r.id
        JOIN phtnai_permissions p ON rp.permission_id = p.id
        WHERE r.role_id = 'PHTN-PLATFORM-ADMIN'
        ORDER BY p.permission_id
        LIMIT 10
    ) sample;
    
    -- Verify tenant context
    SELECT DISTINCT 
        'TG:' || COALESCE(tg.tenant_group_id, 'NULL') || 
        ' | T:' || COALESCE(t.tenant_id, 'NULL') || 
        ' | D:' || COALESCE(d.domain_id, 'NULL') || 
        ' | Team:' || COALESCE(tm.team_id, 'NULL')
    INTO tenant_context
    FROM phtnai_roles_permissions rp
    JOIN phtnai_roles r ON rp.role_id = r.id
    LEFT JOIN phtnai_tenant_group tg ON rp.tenant_group_id = tg.id
    LEFT JOIN phtnai_tenant t ON rp.tenant_id = t.id
    LEFT JOIN phtnai_domain d ON rp.domain_id = d.id
    LEFT JOIN phtnai_team tm ON rp.team_id = tm.id
    WHERE r.role_id = 'PHTN-PLATFORM-ADMIN'
    LIMIT 1;
    
    RAISE NOTICE '✅ Successfully created % role-permission mappings', mapping_count;
    RAISE NOTICE '   Role: %', role_name;
    RAISE NOTICE '   Context: %', tenant_context;
    RAISE NOTICE '   Sample permissions: %...', permission_sample;
    RAISE NOTICE '   Grant Type: ALLOW';
    RAISE NOTICE '   Grant Level: FULL';
    RAISE NOTICE '   Status: ACTIVE';
    RAISE NOTICE '   Risk Level: STANDARD';
    RAISE NOTICE '   Can Delegate: YES';
    RAISE NOTICE '   Usage Tracking: ENABLED';
    
    -- Verify expected permission count
    IF mapping_count != 61 THEN
        RAISE WARNING 'Expected 61 permissions, but mapped % permissions', mapping_count;
    ELSE
        RAISE NOTICE '   ✅ All 61 system permissions successfully mapped';
    END IF;
END $$;

-- Create summary view for verification
DO $$
DECLARE
    permission_categories TEXT;
BEGIN
    SELECT string_agg(DISTINCT p.category, ', ' ORDER BY p.category)
    INTO permission_categories
    FROM phtnai_roles_permissions rp
    JOIN phtnai_roles r ON rp.role_id = r.id
    JOIN phtnai_permissions p ON rp.permission_id = p.id
    WHERE r.role_id = 'PHTN-PLATFORM-ADMIN';
    
    RAISE NOTICE 'Permission Categories Mapped: %', permission_categories;
END $$;

\echo 'PHTN-PLATFORM-ADMIN role-permission mappings created successfully!';
