-- =============================================================================
-- PHTN AI Platform - Pre-populate AI Agent Specification Sharing
-- Database: phtnai-platform-db
-- Essential system data - Default sharing configurations and permissions
-- Created: 2025-10-09
-- =============================================================================

\echo 'Creating default AI agent specification sharing configurations...';

-- Note: This file sets up default sharing policies and configurations
-- Actual sharing records will be created when users share specifications

-- Create default sharing permission templates for different sharing types
-- These will be used as templates when creating new sharing arrangements

-- Example sharing configuration (commented out as no specifications exist yet)
/*
-- Example: Share a specification from PHTN Platform Core project to IT team
INSERT INTO phtnai_ai_agent_specification_sharing (
    id,
    sharing_id,
    specification_id, -- Will reference actual specification when created
    source_tenant_group_id,
    source_tenant_id,
    source_domain_id,
    source_team_id,
    source_project_id,
    shared_with_type,
    shared_with_id,
    target_tenant_group_id,
    target_tenant_id,
    target_domain_id,
    target_team_id,
    sharing_type,
    sharing_scope,
    permissions,
    access_conditions,
    restrictions,
    shared_by_user_id,
    sharing_reason,
    sharing_notes,
    requires_approval,
    approval_status,
    effective_start_date,
    effective_end_date,
    is_temporary,
    allow_comments,
    allow_feedback,
    allow_suggestions,
    security_classification,
    data_sensitivity,
    compliance_requirements,
    audit_level,
    notification_settings,
    status,
    created_by
) VALUES (
    gen_random_uuid(),
    'SHARE-EXAMPLE-001',
    'specification-uuid-here', -- Reference to actual specification
    '00000000-0000-0000-0000-000000000001'::uuid, -- PHTN GROUP
    '00000000-0000-0000-0000-000000000002'::uuid, -- PHTN
    '00000000-0000-0000-0000-000000000003'::uuid, -- Product
    '00000000-0000-0000-0000-000000000004'::uuid, -- IT
    '00000000-0000-0000-0000-000000000006'::uuid, -- PHTN Platform Core
    'TEAM', -- Share with team
    '00000000-0000-0000-0000-000000000004'::uuid, -- IT team ID
    '00000000-0000-0000-0000-000000000001'::uuid, -- Target PHTN GROUP
    '00000000-0000-0000-0000-000000000002'::uuid, -- Target PHTN
    '00000000-0000-0000-0000-000000000003'::uuid, -- Target Product
    '00000000-0000-0000-0000-000000000004'::uuid, -- Target IT
    'COLLABORATIVE', -- Sharing type
    'SPECIFICATION', -- Sharing scope
    '{
        "view": true,
        "copy": true,
        "modify": false,
        "deploy": true,
        "comment": true,
        "rate": true
    }', -- Permissions
    '{
        "role_required": ["AGENT_BUILDER", "AGENT_ARCHITECT"],
        "clearance_level": "STANDARD"
    }', -- Access conditions
    '{
        "no_external_sharing": true,
        "attribution_required": true,
        "usage_reporting": true
    }', -- Restrictions
    '00000000-0000-0000-0000-000000000005'::uuid, -- Shared by Platform Admin
    'Enable team collaboration on AI agent development',
    'Sharing specification for team collaboration and knowledge transfer',
    false, -- No approval required for internal team sharing
    'APPROVED',
    CURRENT_DATE,
    NULL, -- No expiration (permanent)
    false, -- Not temporary
    true, -- Allow comments
    true, -- Allow feedback
    true, -- Allow suggestions
    'INTERNAL', -- Security classification
    'STANDARD', -- Data sensitivity
    '["SOC2"]', -- Compliance requirements
    'STANDARD', -- Audit level
    '{
        "access_notifications": true,
        "modification_alerts": true,
        "usage_summaries": "weekly"
    }', -- Notification settings
    'ACTIVE',
    '00000000-0000-0000-0000-000000000001'::uuid
);
*/

-- Create default permission templates for different roles
INSERT INTO phtnai_ai_agent_specification_permissions (
    id,
    sharing_id,
    user_id,
    role_id,
    group_id,
    permission_type,
    permission_level,
    access_conditions,
    usage_restrictions,
    time_restrictions,
    context_restrictions,
    effective_start_date,
    effective_end_date,
    is_temporary,
    status,
    created_by
) VALUES
-- Note: These are template permission configurations
-- Actual permissions will be created when sharing is established
-- For now, we'll create placeholder entries that demonstrate the structure

-- Default VIEW permission for AGENT_BUILDER role (when sharing exists)
('90000000-0000-0000-0000-000000000001'::uuid, NULL, NULL, NULL, NULL, 'VIEW', 'STANDARD', '{"role_required": ["AGENT_BUILDER", "AGENT_ARCHITECT"]}', '{"read_only": true}', '{}', '{}', CURRENT_DATE, NULL, false, 'TEMPLATE', '00000000-0000-0000-0000-000000000001'::uuid),

-- Default COPY permission for AGENT_ARCHITECT role (when sharing exists)
('90000000-0000-0000-0000-000000000002'::uuid, NULL, NULL, NULL, NULL, 'COPY', 'ADVANCED', '{"role_required": ["AGENT_ARCHITECT"], "clearance_level": "STANDARD"}', '{"attribution_required": true, "usage_tracking": true}', '{}', '{}', CURRENT_DATE, NULL, false, 'TEMPLATE', '00000000-0000-0000-0000-000000000001'::uuid),

-- Default DEPLOY permission for senior roles (when sharing exists)
('90000000-0000-0000-0000-000000000003'::uuid, NULL, NULL, NULL, NULL, 'DEPLOY', 'FULL', '{"role_required": ["PHTN-PLATFORM-ADMIN", "DOMAIN-ADMIN"], "approval_required": true}', '{"environment_restrictions": ["dev", "qa"], "production_approval": true}', '{}', '{}', CURRENT_DATE, NULL, false, 'TEMPLATE', '00000000-0000-0000-0000-000000000001'::uuid);

-- Verify the sharing system structure is ready
DO $$
DECLARE
    sharing_table_exists BOOLEAN;
    permissions_table_exists BOOLEAN;
    access_log_table_exists BOOLEAN;
    permission_template_count INTEGER;
BEGIN
    -- Check if sharing tables exist
    SELECT EXISTS (
        SELECT 1 FROM information_schema.tables 
        WHERE table_name = 'phtnai_ai_agent_specification_sharing'
    ) INTO sharing_table_exists;
    
    SELECT EXISTS (
        SELECT 1 FROM information_schema.tables 
        WHERE table_name = 'phtnai_ai_agent_specification_permissions'
    ) INTO permissions_table_exists;
    
    SELECT EXISTS (
        SELECT 1 FROM information_schema.tables 
        WHERE table_name = 'phtnai_ai_agent_specification_access_log'
    ) INTO access_log_table_exists;
    
    -- Count permission templates
    SELECT COUNT(*) INTO permission_template_count 
    FROM phtnai_ai_agent_specification_permissions 
    WHERE status = 'TEMPLATE';
    
    IF NOT sharing_table_exists THEN
        RAISE EXCEPTION 'phtnai_ai_agent_specification_sharing table not found - ensure DDL is executed first';
    END IF;
    
    IF NOT permissions_table_exists THEN
        RAISE EXCEPTION 'phtnai_ai_agent_specification_permissions table not found - ensure DDL is executed first';
    END IF;
    
    IF NOT access_log_table_exists THEN
        RAISE EXCEPTION 'phtnai_ai_agent_specification_access_log table not found - ensure DDL is executed first';
    END IF;
    
    RAISE NOTICE '✅ AI Agent Specification Sharing System Ready';
    RAISE NOTICE '   Sharing Table: Available';
    RAISE NOTICE '   Permissions Table: Available';
    RAISE NOTICE '   Access Log Table: Available';
    RAISE NOTICE '   Permission Templates: % configured', permission_template_count;
    RAISE NOTICE '   Sharing Levels: PROJECT, TEAM, DOMAIN, TENANT, TENANT_GROUP, GLOBAL, GROUP';
    RAISE NOTICE '   Permission Types: VIEW, COPY, MODIFY, DEPLOY, COMMENT, RATE, REPORT';
    RAISE NOTICE '   Security: Multi-tenant isolation, audit trails, compliance tracking';
    RAISE NOTICE '   Ready for: Agent specification sharing and collaboration';
END $$;

\echo 'AI agent specification sharing system pre-populated successfully!';
