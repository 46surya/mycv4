-- =============================================================================
-- Pre-populate: GUEST Role for External Authentication
-- =============================================================================
-- Creates the GUEST role for users authenticating via external providers
-- (Okta, Azure AD, Google)
--
-- Role Details:
--   - role_id: GUEST
--   - scope_level: GLOBAL (no tenant/domain binding)
--   - is_system_role: TRUE
--   - Grants view-only access to Agent Studio
-- =============================================================================

\echo 'Creating GUEST role for external authentication...';

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM phtnai_roles WHERE role_id = 'GUEST') THEN
        INSERT INTO phtnai_roles (
            role_id,
            name,
            description,
            role_type,
            role_category,
            scope_level,
            is_system_role,
            is_assignable,
            status,
            created_by
        ) VALUES (
            'GUEST',
            'Guest User',
            'Default role for external authentication users (Okta, Azure AD, Google). Grants view-only access to Agent Studio.',
            'SYSTEM',
            'EXTERNAL_AUTH',
            'GLOBAL',
            TRUE,
            TRUE,
            'ACTIVE',
            '00000000-0000-0000-0000-000000000001'::uuid
        );
    ELSE
        UPDATE phtnai_roles
        SET description = 'Default role for external authentication users (Okta, Azure AD, Google). Grants view-only access to Agent Studio.',
            role_category = 'EXTERNAL_AUTH',
            updated_at = CURRENT_TIMESTAMP
        WHERE role_id = 'GUEST';
    END IF;
END $$;

\echo '  ✅ GUEST role created';
