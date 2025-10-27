-- =============================================================================
-- Pre-populate: Group Roles
-- Assign roles to groups
-- File: 012_pp_phtnai_groups_roles.sql
-- Version: 1.0 (Idempotent)
-- =============================================================================

-- Delete existing group role assignments to ensure clean insert (idempotent)
DELETE FROM phtnai_groups_roles 
WHERE group_id IN (
    SELECT id FROM phtnai_groups WHERE group_id = 'PHTN-PLATFORM-ADMIN-GROUP'
);

-- Assign PHTN-PLATFORM-ADMIN role to PHTN-PLATFORM-ADMIN-GROUP
INSERT INTO phtnai_groups_roles (
    group_id, 
    role_id,
    tenant_group_id, 
    tenant_id, 
    domain_id,
    assignment_type, 
    inherit_to_members, 
    inherit_to_subgroups,
    assignment_priority, 
    conflict_resolution,
    effective_start_date, 
    status,
    created_by
) VALUES (
    (SELECT id FROM phtnai_groups WHERE group_id = 'PHTN-PLATFORM-ADMIN-GROUP'),
    (SELECT id FROM phtnai_roles WHERE role_id = 'PHTN-PLATFORM-ADMIN'),
    '00000000-0000-0000-0000-000000000001'::uuid,  -- PHTN tenant group
    '00000000-0000-0000-0000-000000000002'::uuid,  -- PHTN AI Platform tenant
    '00000000-0000-0000-0000-000000000003'::uuid,  -- Engineering domain
    'DIRECT',
    TRUE,                                           -- Inherit to members
    FALSE,                                          -- Don't inherit to subgroups
    1,                                              -- Priority 1 (highest)
    'MERGE',
    CURRENT_DATE,
    'ACTIVE',
    '00000000-0000-0000-0000-000000000005'::uuid   -- created by superadmin
);

-- Verification
DO $$
DECLARE
    group_role_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO group_role_count 
    FROM phtnai_groups_roles gr
    JOIN phtnai_groups g ON gr.group_id = g.id
    JOIN phtnai_roles r ON gr.role_id = r.id
    WHERE g.group_id = 'PHTN-PLATFORM-ADMIN-GROUP' 
      AND r.role_id = 'PHTN-PLATFORM-ADMIN'
      AND gr.is_deleted = FALSE;
    
    IF group_role_count > 0 THEN
        RAISE NOTICE '  ✓ Group role assigned: PHTN-PLATFORM-ADMIN → PHTN-PLATFORM-ADMIN-GROUP (%)%', group_role_count, CASE WHEN group_role_count = 1 THEN '' ELSE ' - WARNING: Multiple records found!' END;
    ELSE
        RAISE EXCEPTION 'Failed to assign role to group';
    END IF;
END $$;
