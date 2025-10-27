-- =============================================================================
-- Pre-populate: Groups
-- Administrative group for platform administrators
-- File: 011_pp_phtnai_groups.sql
-- Version: 1.0 (Idempotent)
-- =============================================================================

-- Delete existing group to ensure clean insert (idempotent)
DELETE FROM phtnai_groups 
WHERE group_id = 'PHTN-PLATFORM-ADMIN-GROUP';

-- Insert PHTN Platform Admin Group
INSERT INTO phtnai_groups (
    id, 
    group_id,
    tenant_group_id, 
    tenant_id, 
    domain_id,
    name, 
    display_name, 
    description,
    group_type, 
    group_category, 
    group_purpose,
    scope_level, 
    visibility, 
    membership_type,
    max_members, 
    owner_user_id,
    security_level, 
    status,
    created_by
) VALUES (
    gen_random_uuid(),
    'PHTN-PLATFORM-ADMIN-GROUP',
    '00000000-0000-0000-0000-000000000001'::uuid,  -- PHTN tenant group
    '00000000-0000-0000-0000-000000000002'::uuid,  -- PHTN AI Platform tenant
    '00000000-0000-0000-0000-000000000003'::uuid,  -- Engineering domain
    'PHTN Platform Administrators',
    'PHTN Platform Admin Group',
    'System administrators with full platform access',
    'ADMINISTRATIVE',
    'USER_GROUPS',
    'ACCESS_CONTROL',
    'DOMAIN',
    'INTERNAL',
    'CLOSED',
    10,                                             -- Max 10 members
    '00000000-0000-0000-0000-000000000005'::uuid,  -- superadmin as owner
    'RESTRICTED',
    'ACTIVE',
    '00000000-0000-0000-0000-000000000005'::uuid   -- created by superadmin
);

-- Verification
DO $$
DECLARE
    group_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO group_count 
    FROM phtnai_groups 
    WHERE group_id = 'PHTN-PLATFORM-ADMIN-GROUP' AND is_deleted = FALSE;
    
    IF group_count > 0 THEN
        RAISE NOTICE '  ✓ Group created: PHTN Platform Administrators (%)%', group_count, CASE WHEN group_count = 1 THEN '' ELSE ' - WARNING: Multiple records found!' END;
    ELSE
        RAISE EXCEPTION 'Failed to create group: PHTN-PLATFORM-ADMIN-GROUP';
    END IF;
END $$;
