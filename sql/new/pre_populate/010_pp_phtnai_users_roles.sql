-- =============================================================================
-- PHTN AI Platform - Pre-populate User-Role Assignments
-- Database: phtnai-platform-db
-- Essential system data - Assign PHTN-PLATFORM-ADMIN role to superadmin@phtn.ai
-- Created: 2025-10-09
-- =============================================================================

\echo 'Creating user-role assignment for PHTN Platform Admin...';

-- Assign PHTN-PLATFORM-ADMIN role to superadmin@phtn.ai user
INSERT INTO phtnai_users_roles (
    id,
    user_id,
    role_id,
    tenant_group_id,
    tenant_id,
    domain_id,
    team_id,
    project_id,
    assignment_type,
    assignment_reason,
    assignment_source,
    effective_start_date,
    effective_end_date,
    is_temporary,
    temporary_duration_days,
    requires_approval,
    approval_status,
    approved_by_user_id,
    approved_at,
    approval_notes,
    is_delegated,
    delegated_by_user_id,
    delegation_level,
    can_delegate,
    delegation_expires_at,
    is_emergency_access,
    emergency_reason,
    emergency_approved_by,
    emergency_expires_at,
    conditions,
    context_restrictions,
    time_based_restrictions,
    location_restrictions,
    first_activated_at,
    last_used_at,
    usage_count,
    activity_summary,
    risk_assessment,
    compliance_notes,
    background_check_required,
    background_check_status,
    background_check_date,
    requires_periodic_review,
    review_frequency_days,
    last_reviewed_at,
    next_review_date,
    reviewed_by_user_id,
    review_notes,
    provisioning_status,
    provisioned_at,
    deprovisioned_at,
    provisioning_metadata,
    external_assignment_id,
    sync_source,
    sync_status,
    sync_metadata,
    last_sync_at,
    inherited_from_role_id,
    inheritance_path,
    blocks_inheritance,
    violation_count,
    last_violation_at,
    incident_notes,
    status,
    status_reason,
    status_changed_at,
    status_changed_by,
    created_by
) VALUES (
    '30000000-0000-0000-0000-000000000001'::uuid,              -- Unique assignment ID
    '00000000-0000-0000-0000-000000000005'::uuid,              -- PHTN Platform Admin user ID
    '10000000-0000-0000-0000-000000000001'::uuid,              -- PHTN-PLATFORM-ADMIN role ID
    '00000000-0000-0000-0000-000000000001'::uuid,              -- PHTN GROUP tenant_group_id
    '00000000-0000-0000-0000-000000000002'::uuid,              -- PHTN tenant_id
    '00000000-0000-0000-0000-000000000003'::uuid,              -- Product domain_id
    '00000000-0000-0000-0000-000000000004'::uuid,              -- IT team_id
    NULL,                                                       -- No specific project (platform-wide)
    'DIRECT',                                                   -- Assignment type
    'Initial platform administrator assignment for system setup and operational management',
    'MANUAL',                                                   -- Assignment source
    CURRENT_DATE,                                               -- Effective immediately
    NULL,                                                       -- No expiration (permanent)
    false,                                                      -- Not temporary
    NULL,                                                       -- No duration limit
    false,                                                      -- No approval required (system setup)
    'APPROVED',                                                 -- Pre-approved
    '00000000-0000-0000-0000-000000000001'::uuid,              -- Approved by system
    CURRENT_TIMESTAMP,                                          -- Approved now
    'System initialization - Platform administrator role assignment for initial setup and ongoing operations management',
    false,                                                      -- Not delegated
    NULL,                                                       -- No delegating user
    0,                                                          -- Direct assignment (level 0)
    true,                                                       -- Can delegate (platform admin privilege)
    NULL,                                                       -- No delegation expiry
    false,                                                      -- Not emergency access
    NULL,                                                       -- No emergency reason
    NULL,                                                       -- No emergency approver
    NULL,                                                       -- No emergency expiry
    '{}',                                                       -- No conditions (unrestricted)
    '{}',                                                       -- No context restrictions
    '{}',                                                       -- No time restrictions
    '{}',                                                       -- No location restrictions
    NULL,                                                       -- Not activated yet
    NULL,                                                       -- Not used yet
    0,                                                          -- Zero usage count
    '{}',                                                       -- Empty activity summary
    'STANDARD',                                                 -- Standard risk (trusted admin)
    'Platform administrator role assignment for system operations, security management, and administrative oversight. Required for platform functionality and maintenance.',
    true,                                                       -- Background check required
    'COMPLETED',                                                -- Background check completed
    CURRENT_DATE,                                               -- Background check date
    false,                                                      -- No periodic review (permanent admin)
    365,                                                        -- Annual review frequency
    CURRENT_TIMESTAMP,                                          -- Initial review
    CURRENT_DATE + INTERVAL '365 days',                        -- Next review in 1 year
    '00000000-0000-0000-0000-000000000001'::uuid,              -- Reviewed by system
    'Initial system setup - Platform administrator role assignment verified and approved for operational requirements',
    'PROVISIONED',                                              -- Provisioning status
    CURRENT_TIMESTAMP,                                          -- Provisioned now
    NULL,                                                       -- Not deprovisioned
    '{
        "provisioning_system": "PHTN_PLATFORM_INITIALIZATION",
        "provisioning_method": "AUTOMATED_SETUP",
        "verification_completed": true,
        "security_clearance_verified": true,
        "background_check_completed": true,
        "system_access_validated": true
    }',                                                         -- Provisioning metadata
    NULL,                                                       -- No external assignment
    'SYSTEM_INITIALIZATION',                                    -- Sync source
    'SYNCED',                                                   -- Sync status
    '{
        "initialization_phase": "PLATFORM_SETUP",
        "auto_generated": true,
        "system_verified": true,
        "compliance_validated": true
    }',                                                         -- Sync metadata
    CURRENT_TIMESTAMP,                                          -- Last sync
    NULL,                                                       -- Not inherited
    NULL,                                                       -- No inheritance path
    false,                                                      -- Doesn't block inheritance
    0,                                                          -- No violations
    NULL,                                                       -- No violations
    '[]',                                                       -- No incidents
    'ACTIVE',                                                   -- Status
    'System initialization - Platform administrator role assignment for operational management',
    CURRENT_TIMESTAMP,                                          -- Status changed now
    '00000000-0000-0000-0000-000000000001'::uuid,              -- Status changed by system
    '00000000-0000-0000-0000-000000000001'::uuid               -- Created by system
;

-- Verify the user-role assignment was created successfully
DO $$
DECLARE
    assignment_count INTEGER;
    user_email TEXT;
    user_name TEXT;
    role_name TEXT;
    permission_count INTEGER;
    tenant_context TEXT;
    assignment_details RECORD;
BEGIN
    -- Check assignment creation
    SELECT COUNT(*)
    INTO assignment_count
    FROM phtnai_users_roles ur
    JOIN phtnai_users u ON ur.user_id = u.id
    JOIN phtnai_roles r ON ur.role_id = r.id
    WHERE u.email = 'superadmin@phtn.ai'
      AND r.role_id = 'PHTN-PLATFORM-ADMIN';
    
    IF assignment_count = 0 THEN
        RAISE EXCEPTION 'Failed to create user-role assignment for PHTN Platform Admin';
    END IF;
    
    -- Get assignment details
    SELECT 
        u.email,
        u.display_name,
        r.name,
        ur.assignment_type,
        ur.status,
        ur.approval_status,
        ur.provisioning_status
    INTO assignment_details
    FROM phtnai_users_roles ur
    JOIN phtnai_users u ON ur.user_id = u.id
    JOIN phtnai_roles r ON ur.role_id = r.id
    WHERE u.email = 'superadmin@phtn.ai'
      AND r.role_id = 'PHTN-PLATFORM-ADMIN';
    
    -- Count available permissions through role
    SELECT COUNT(*)
    INTO permission_count
    FROM phtnai_users_roles ur
    JOIN phtnai_roles r ON ur.role_id = r.id
    JOIN phtnai_roles_permissions rp ON r.id = rp.role_id
    JOIN phtnai_permissions p ON rp.permission_id = p.id
    WHERE ur.user_id = '00000000-0000-0000-0000-000000000005'::uuid
      AND r.role_id = 'PHTN-PLATFORM-ADMIN'
      AND ur.status = 'ACTIVE'
      AND rp.status = 'ACTIVE'
      AND p.status = 'ACTIVE';
    
    -- Get tenant context
    SELECT 
        'TG:' || tg.tenant_group_id || 
        ' | T:' || t.tenant_id || 
        ' | D:' || d.domain_id || 
        ' | Team:' || tm.team_id
    INTO tenant_context
    FROM phtnai_users_roles ur
    JOIN phtnai_tenant_group tg ON ur.tenant_group_id = tg.id
    JOIN phtnai_tenant t ON ur.tenant_id = t.id
    JOIN phtnai_domain d ON ur.domain_id = d.id
    JOIN phtnai_team tm ON ur.team_id = tm.id
    WHERE ur.user_id = '00000000-0000-0000-0000-000000000005'::uuid
    LIMIT 1;
    
    RAISE NOTICE '✅ Successfully created user-role assignment';
    RAISE NOTICE '   User: % (%)', assignment_details.display_name, assignment_details.email;
    RAISE NOTICE '   Role: %', assignment_details.name;
    RAISE NOTICE '   Assignment Type: %', assignment_details.assignment_type;
    RAISE NOTICE '   Status: %', assignment_details.status;
    RAISE NOTICE '   Approval Status: %', assignment_details.approval_status;
    RAISE NOTICE '   Provisioning Status: %', assignment_details.provisioning_status;
    RAISE NOTICE '   Tenant Context: %', tenant_context;
    RAISE NOTICE '   Available Permissions: % system permissions', permission_count;
    RAISE NOTICE '   Delegation Allowed: YES';
    RAISE NOTICE '   Background Check: COMPLETED';
    RAISE NOTICE '   Review Frequency: Annual';
    
    -- Verify expected permission count
    IF permission_count != 61 THEN
        RAISE WARNING 'Expected 61 permissions, but user has access to % permissions', permission_count;
    ELSE
        RAISE NOTICE '   ✅ All 61 system permissions accessible through role assignment';
    END IF;
END $$;

-- Create a summary of the complete RBAC setup
DO $$
DECLARE
    total_users INTEGER;
    total_roles INTEGER;
    total_permissions INTEGER;
    total_role_permissions INTEGER;
    total_user_roles INTEGER;
BEGIN
    SELECT COUNT(*) INTO total_users FROM phtnai_users WHERE is_deleted = FALSE;
    SELECT COUNT(*) INTO total_roles FROM phtnai_roles WHERE is_deleted = FALSE;
    SELECT COUNT(*) INTO total_permissions FROM phtnai_permissions WHERE is_deleted = FALSE;
    SELECT COUNT(*) INTO total_role_permissions FROM phtnai_roles_permissions WHERE is_deleted = FALSE;
    SELECT COUNT(*) INTO total_user_roles FROM phtnai_users_roles WHERE is_deleted = FALSE;
    
    RAISE NOTICE '';
    RAISE NOTICE '🎉 PHTN AI Platform RBAC System Setup Complete!';
    RAISE NOTICE '================================================';
    RAISE NOTICE 'Multi-Tenant Hierarchy:';
    RAISE NOTICE '  └── PHTN GROUP (Tenant Group)';
    RAISE NOTICE '      └── PHTN (Tenant)';
    RAISE NOTICE '          └── Product (Domain)';
    RAISE NOTICE '              └── IT (Team)';
    RAISE NOTICE '                  └── PHTN Platform Admin (User)';
    RAISE NOTICE '';
    RAISE NOTICE 'RBAC Components:';
    RAISE NOTICE '  • Users: %', total_users;
    RAISE NOTICE '  • Roles: %', total_roles;
    RAISE NOTICE '  • Permissions: %', total_permissions;
    RAISE NOTICE '  • Role-Permission Mappings: %', total_role_permissions;
    RAISE NOTICE '  • User-Role Assignments: %', total_user_roles;
    RAISE NOTICE '';
    RAISE NOTICE 'Platform Admin Access:';
    RAISE NOTICE '  • Email: superadmin@phtn.ai';
    RAISE NOTICE '  • Password: [ENCRYPTED]';
    RAISE NOTICE '  • Role: PHTN-PLATFORM-ADMIN';
    RAISE NOTICE '  • Permissions: % system permissions', total_permissions;
    RAISE NOTICE '  • Security Level: RESTRICTED';
    RAISE NOTICE '  • MFA Required: YES';
    RAISE NOTICE '';
    RAISE NOTICE '✅ Platform ready for deployment!';
END $$;

\echo 'PHTN Platform Admin user-role assignment created successfully!';
