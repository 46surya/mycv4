-- =============================================================================
-- Pre-populate: Group Users (Group Memberships)
-- Assign users to groups
-- File: 013_pp_phtnai_groups_users.sql
-- Version: 1.0 (Idempotent)
-- =============================================================================

-- Delete existing group memberships to ensure clean insert (idempotent)
DELETE FROM phtnai_groups_users 
WHERE group_id IN (
    SELECT id FROM phtnai_groups WHERE group_id = 'PHTN-PLATFORM-ADMIN-GROUP'
)
AND user_id = '00000000-0000-0000-0000-000000000005'::uuid;

-- Add superadmin to PHTN-PLATFORM-ADMIN-GROUP as owner
INSERT INTO phtnai_groups_users (
    group_id, 
    user_id,
    tenant_group_id, 
    tenant_id, 
    domain_id,
    membership_type, 
    membership_status,
    join_method, 
    joined_at,
    effective_start_date, 
    inherits_group_roles,
    participation_level, 
    activity_score,
    created_by
) VALUES (
    (SELECT id FROM phtnai_groups WHERE group_id = 'PHTN-PLATFORM-ADMIN-GROUP'),
    '00000000-0000-0000-0000-000000000005'::uuid,  -- superadmin
    '00000000-0000-0000-0000-000000000001'::uuid,  -- PHTN tenant group
    '00000000-0000-0000-0000-000000000002'::uuid,  -- PHTN AI Platform tenant
    '00000000-0000-0000-0000-000000000003'::uuid,  -- Engineering domain
    'OWNER',
    'ACTIVE',
    'SYSTEM',
    CURRENT_TIMESTAMP,
    CURRENT_DATE,
    TRUE,                                           -- Inherit group roles
    'ACTIVE',
    100.00,                                         -- 100% activity score
    '00000000-0000-0000-0000-000000000005'::uuid   -- created by superadmin
);

-- Verification
DO $$
DECLARE
    group_user_count INTEGER;
    user_email TEXT;
BEGIN
    SELECT COUNT(*) INTO group_user_count 
    FROM phtnai_groups_users gu
    JOIN phtnai_groups g ON gu.group_id = g.id
    WHERE g.group_id = 'PHTN-PLATFORM-ADMIN-GROUP' 
      AND gu.user_id = '00000000-0000-0000-0000-000000000005'::uuid
      AND gu.is_deleted = FALSE;
    
    SELECT email INTO user_email
    FROM phtnai_users
    WHERE id = '00000000-0000-0000-0000-000000000005'::uuid;
    
    IF group_user_count > 0 THEN
        RAISE NOTICE '  ✓ User added to group: % → PHTN-PLATFORM-ADMIN-GROUP (%)%', user_email, group_user_count, CASE WHEN group_user_count = 1 THEN '' ELSE ' - WARNING: Multiple records found!' END;
    ELSE
        RAISE EXCEPTION 'Failed to add user to group';
    END IF;
END $$;
