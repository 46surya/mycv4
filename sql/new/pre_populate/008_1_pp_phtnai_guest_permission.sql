-- =============================================================================
-- Pre-populate: GUEST Permission for External Authentication
-- =============================================================================
-- Creates the CAN_VIEW_AGENT_STUDIO_ACCESS permission for GUEST users
--
-- Permission Details:
--   - permission_id: CAN_VIEW_AGENT_STUDIO_ACCESS
--   - action: VIEW (read-only)
--   - category: AGENT_STUDIO
--   - Description: View-only access, cannot create/edit/delete/execute
-- =============================================================================

\echo 'Creating GUEST permission...';

INSERT INTO phtnai_permissions (
    permission_id,
    name,
    description,
    category,
    resource_type,
    action,
    status,
    created_by
) VALUES (
    'CAN_VIEW_AGENT_STUDIO_ACCESS',
    'Can View Agent Studio Access',
    'Allows GUEST users to VIEW agent studio interface ONLY. Cannot create, edit, delete, or execute agents. Read-only access for external authenticated users.',
    'AGENT_STUDIO',
    'AGENT_STUDIO',
    'VIEW',
    'ACTIVE',
    '00000000-0000-0000-0000-000000000001'::uuid
) ON CONFLICT (permission_id) DO UPDATE SET 
    description = EXCLUDED.description,
    updated_at = CURRENT_TIMESTAMP;

\echo '  ✅ GUEST permission created';

-- Assign permission to GUEST role
\echo 'Assigning permission to GUEST role...';

INSERT INTO phtnai_roles_permissions (role_id, permission_id, status, created_by)
SELECT r.id, p.id, 'ACTIVE', '00000000-0000-0000-0000-000000000001'::uuid
FROM phtnai_roles r
CROSS JOIN phtnai_permissions p
WHERE r.role_id = 'GUEST'
  AND p.permission_id = 'CAN_VIEW_AGENT_STUDIO_ACCESS'
ON CONFLICT DO NOTHING;

\echo '  ✅ Permission assigned to GUEST role';

