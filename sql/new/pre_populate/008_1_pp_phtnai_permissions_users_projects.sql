-- =============================================================================
-- PHTN AI Platform - Pre-populate User and Project Permissions
-- Database: phtnai-platform-db
-- Essential system data - User and Project permissions for multi-tenant RBAC
-- Created: 2025-10-13
-- =============================================================================

\echo 'Creating USER and PROJECT permissions...';

-- Insert USER and PROJECT permissions
INSERT INTO phtnai_permissions (
    id,
    permission_id,
    name,
    display_name,
    description,
    permission_type,
    category,
    subcategory,
    resource_type,
    action,
    scope_level,
    is_system_permission,
    is_dangerous,
    requires_mfa,
    requires_approval,
    allowed_conditions,
    denied_conditions,
    time_restrictions,
    ip_restrictions,
    resource_filters,
    field_level_permissions,
    operation_limits,
    api_endpoints,
    http_methods,
    api_rate_limits,
    ui_components,
    menu_items,
    page_access,
    ai_model_access,
    agent_operations,
    training_data_access,
    data_classification_levels,
    pii_access_level,
    encryption_requirements,
    compliance_frameworks,
    regulatory_requirements,
    audit_requirements,
    prerequisite_permissions,
    conflicting_permissions,
    implied_permissions,
    usage_tracking,
    usage_statistics,
    status,
    permission_version,
    created_by
) VALUES
-- USER PERMISSIONS
('20000000-0000-0000-0000-000000000062'::uuid, 'CAN_VIEW_USER', 'Can View User', 'View User', 'Permission to view user information and basic details', 'SYSTEM', 'USER_MANAGEMENT', 'READ', 'USER', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/users"]', '["GET"]', '{}', '["user_viewer"]', '["users"]', '["/users"]', '[]', '[]', '{}', '["INTERNAL"]', 'PARTIAL', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000063'::uuid, 'CAN_EDIT_USER', 'Can Edit User', 'Edit User', 'Permission to edit user information and settings', 'SYSTEM', 'USER_MANAGEMENT', 'UPDATE', 'USER', 'EDIT', 'GLOBAL', true, false, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/users"]', '["PUT", "PATCH"]', '{}', '["user_editor"]', '["users"]', '["/users/edit"]', '[]', '[]', '{}', '["INTERNAL"]', 'PARTIAL', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_USER"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000064'::uuid, 'CAN_MANAGE_USER', 'Can Manage User', 'Manage User', 'Permission to fully manage users including creation, deletion, and role assignment', 'SYSTEM', 'USER_MANAGEMENT', 'MANAGE', 'USER', 'MANAGE', 'GLOBAL', true, true, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/users"]', '["POST", "DELETE"]', '{}', '["user_manager"]', '["users", "admin"]', '["/users/manage"]', '[]', '[]', '{}', '["INTERNAL", "CONFIDENTIAL"]', 'FULL', '{}', '["SOC2", "ISO27001"]', '{}', '["COMPREHENSIVE"]', '["CAN_VIEW_USER", "CAN_EDIT_USER"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- PROJECT PERMISSIONS
('20000000-0000-0000-0000-000000000065'::uuid, 'CAN_VIEW_PROJECT', 'Can View Project', 'View Project', 'Permission to view project information and basic details', 'SYSTEM', 'PROJECT_MANAGEMENT', 'READ', 'PROJECT', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/projects"]', '["GET"]', '{}', '["project_viewer"]', '["projects"]', '["/projects"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000066'::uuid, 'CAN_EDIT_PROJECT', 'Can Edit Project', 'Edit Project', 'Permission to edit project information and configuration', 'SYSTEM', 'PROJECT_MANAGEMENT', 'UPDATE', 'PROJECT', 'EDIT', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/projects"]', '["PUT", "PATCH"]', '{}', '["project_editor"]', '["projects"]', '["/projects/edit"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_PROJECT"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000067'::uuid, 'CAN_MANAGE_PROJECT', 'Can Manage Project', 'Manage Project', 'Permission to fully manage projects including creation, deletion, and team assignment', 'SYSTEM', 'PROJECT_MANAGEMENT', 'MANAGE', 'PROJECT', 'MANAGE', 'GLOBAL', true, false, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/projects"]', '["POST", "DELETE"]', '{}', '["project_manager"]', '["projects", "admin"]', '["/projects/manage"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_PROJECT", "CAN_EDIT_PROJECT"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- AGENT SPECIFICATION PERMISSIONS (renamed from generic AGENT to be more specific)
('20000000-0000-0000-0000-000000000068'::uuid, 'CAN_VIEW_AGENT', 'Can View Agent Specification', 'View Agent Specification', 'Permission to view AI agent specifications and configurations', 'SYSTEM', 'AGENT_SPECIFICATION_MANAGEMENT', 'READ', 'AGENT_SPECIFICATION', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/agents"]', '["GET"]', '{}', '["agent_spec_viewer"]', '["agents"]', '["/agents"]', '[]', '["view_agents"]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000069'::uuid, 'CAN_EDIT_AGENT', 'Can Edit Agent Specification', 'Edit Agent Specification', 'Permission to edit AI agent specifications and configurations', 'SYSTEM', 'AGENT_SPECIFICATION_MANAGEMENT', 'UPDATE', 'AGENT_SPECIFICATION', 'EDIT', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/agents"]', '["PUT", "PATCH"]', '{}', '["agent_spec_editor"]', '["agents"]', '["/agents/edit"]', '[]', '["edit_agents"]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_AGENT"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000070'::uuid, 'CAN_MANAGE_AGENT', 'Can Manage Agent Specification', 'Manage Agent Specification', 'Permission to fully manage AI agent specifications including creation and deletion', 'SYSTEM', 'AGENT_SPECIFICATION_MANAGEMENT', 'MANAGE', 'AGENT_SPECIFICATION', 'MANAGE', 'GLOBAL', true, false, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/agents"]', '["POST", "DELETE"]', '{}', '["agent_spec_manager"]', '["agents", "admin"]', '["/agents/manage"]', '[]', '["create_agents", "delete_agents", "manage_agents"]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_AGENT", "CAN_EDIT_AGENT"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid);

-- Verify permissions were created
DO $$
DECLARE
    user_permission_count INTEGER;
    project_permission_count INTEGER;
    agent_spec_permission_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO user_permission_count
    FROM phtnai_permissions
    WHERE category = 'USER_MANAGEMENT';
    
    SELECT COUNT(*) INTO project_permission_count
    FROM phtnai_permissions
    WHERE category = 'PROJECT_MANAGEMENT';
    
    SELECT COUNT(*) INTO agent_spec_permission_count
    FROM phtnai_permissions
    WHERE category = 'AGENT_SPECIFICATION_MANAGEMENT';
    
    IF user_permission_count != 3 THEN
        RAISE EXCEPTION 'Expected 3 USER permissions, but found %', user_permission_count;
    END IF;
    
    IF project_permission_count != 3 THEN
        RAISE EXCEPTION 'Expected 3 PROJECT permissions, but found %', project_permission_count;
    END IF;
    
    IF agent_spec_permission_count != 3 THEN
        RAISE EXCEPTION 'Expected 3 AGENT SPECIFICATION permissions, but found %', agent_spec_permission_count;
    END IF;
    
    RAISE NOTICE '✅ Successfully created % USER permissions', user_permission_count;
    RAISE NOTICE '✅ Successfully created % PROJECT permissions', project_permission_count;
    RAISE NOTICE '✅ Successfully created % AGENT SPECIFICATION permissions', agent_spec_permission_count;
    RAISE NOTICE '   Total new permissions: %', user_permission_count + project_permission_count + agent_spec_permission_count;
    RAISE NOTICE '   Categories: USER_MANAGEMENT, PROJECT_MANAGEMENT, AGENT_SPECIFICATION_MANAGEMENT';
END $$;

\echo 'USER and PROJECT permissions created successfully!';

