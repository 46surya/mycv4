-- =============================================================================
-- PHTN AI Platform - Pre-populate Global Permissions
-- Database: phtnai-platform-db
-- Essential system data - Global permissions for multi-tenant RBAC
-- Created: 2025-10-09
-- =============================================================================

\echo 'Creating global PHTN platform permissions...';

-- Insert all global permissions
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
-- TENANT GROUP PERMISSIONS
('20000000-0000-0000-0000-000000000001'::uuid, 'CAN_VIEW_TENANT_GROUP', 'Can View Tenant Group', 'View Tenant Group', 'Permission to view tenant group information and basic details', 'SYSTEM', 'TENANT_GROUP_MANAGEMENT', 'READ', 'TENANT_GROUP', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/tenant-groups"]', '["GET"]', '{}', '["tenant_group_viewer"]', '["tenant_groups"]', '["/tenant-groups"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000002'::uuid, 'CAN_EDIT_TENANT_GROUP', 'Can Edit Tenant Group', 'Edit Tenant Group', 'Permission to edit tenant group information and configuration', 'SYSTEM', 'TENANT_GROUP_MANAGEMENT', 'UPDATE', 'TENANT_GROUP', 'EDIT', 'GLOBAL', true, false, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/tenant-groups"]', '["PUT", "PATCH"]', '{}', '["tenant_group_editor"]', '["tenant_groups"]', '["/tenant-groups/edit"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_TENANT_GROUP"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000003'::uuid, 'CAN_MANAGE_TENANT_GROUP', 'Can Manage Tenant Group', 'Manage Tenant Group', 'Permission to fully manage tenant group including creation, deletion, and advanced configuration', 'SYSTEM', 'TENANT_GROUP_MANAGEMENT', 'MANAGE', 'TENANT_GROUP', 'MANAGE', 'GLOBAL', true, true, true, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/tenant-groups"]', '["POST", "DELETE"]', '{}', '["tenant_group_manager"]', '["tenant_groups", "admin"]', '["/tenant-groups/manage"]', '[]', '[]', '{}', '["INTERNAL", "CONFIDENTIAL"]', 'PARTIAL', '{}', '["SOC2", "ISO27001"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_TENANT_GROUP", "CAN_EDIT_TENANT_GROUP"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- TENANT PERMISSIONS
('20000000-0000-0000-0000-000000000004'::uuid, 'CAN_VIEW_TENANT', 'Can View Tenant', 'View Tenant', 'Permission to view tenant information and basic configuration', 'SYSTEM', 'TENANT_MANAGEMENT', 'READ', 'TENANT', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/tenants"]', '["GET"]', '{}', '["tenant_viewer"]', '["tenants"]', '["/tenants"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000005'::uuid, 'CAN_EDIT_TENANT', 'Can Edit Tenant', 'Edit Tenant', 'Permission to edit tenant information and configuration settings', 'SYSTEM', 'TENANT_MANAGEMENT', 'UPDATE', 'TENANT', 'EDIT', 'GLOBAL', true, false, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/tenants"]', '["PUT", "PATCH"]', '{}', '["tenant_editor"]', '["tenants"]', '["/tenants/edit"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_TENANT"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000006'::uuid, 'CAN_MANAGE_TENANT', 'Can Manage Tenant', 'Manage Tenant', 'Permission to fully manage tenant including creation, deletion, and advanced configuration', 'SYSTEM', 'TENANT_MANAGEMENT', 'MANAGE', 'TENANT', 'MANAGE', 'GLOBAL', true, true, true, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/tenants"]', '["POST", "DELETE"]', '{}', '["tenant_manager"]', '["tenants", "admin"]', '["/tenants/manage"]', '[]', '[]', '{}', '["INTERNAL", "CONFIDENTIAL"]', 'PARTIAL', '{}', '["SOC2", "ISO27001"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_TENANT", "CAN_EDIT_TENANT"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- DOMAIN PERMISSIONS
('20000000-0000-0000-0000-000000000007'::uuid, 'CAN_VIEW_DOMAINS', 'Can View Domains', 'View Domains', 'Permission to view domain information and organizational structure', 'SYSTEM', 'DOMAIN_MANAGEMENT', 'READ', 'DOMAIN', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/domains"]', '["GET"]', '{}', '["domain_viewer"]', '["domains"]', '["/domains"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000008'::uuid, 'CAN_EDIT_DOMAINS', 'Can Edit Domains', 'Edit Domains', 'Permission to edit domain information and configuration', 'SYSTEM', 'DOMAIN_MANAGEMENT', 'UPDATE', 'DOMAIN', 'EDIT', 'GLOBAL', true, false, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/domains"]', '["PUT", "PATCH"]', '{}', '["domain_editor"]', '["domains"]', '["/domains/edit"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_DOMAINS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000009'::uuid, 'CAN_MANAGE_DOMAINS', 'Can Manage Domains', 'Manage Domains', 'Permission to fully manage domains including creation, deletion, and hierarchy management', 'SYSTEM', 'DOMAIN_MANAGEMENT', 'MANAGE', 'DOMAIN', 'MANAGE', 'GLOBAL', true, true, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/domains"]', '["POST", "DELETE"]', '{}', '["domain_manager"]', '["domains", "admin"]', '["/domains/manage"]', '[]', '[]', '{}', '["INTERNAL", "CONFIDENTIAL"]', 'PARTIAL', '{}', '["SOC2", "ISO27001"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_DOMAINS", "CAN_EDIT_DOMAINS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- TEAM PERMISSIONS
('20000000-0000-0000-0000-000000000010'::uuid, 'CAN_VIEW_TEAMS', 'Can View Teams', 'View Teams', 'Permission to view team information and member lists', 'SYSTEM', 'TEAM_MANAGEMENT', 'READ', 'TEAM', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/teams"]', '["GET"]', '{}', '["team_viewer"]', '["teams"]', '["/teams"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000011'::uuid, 'CAN_EDIT_TEAMS', 'Can Edit Teams', 'Edit Teams', 'Permission to edit team information and configuration', 'SYSTEM', 'TEAM_MANAGEMENT', 'UPDATE', 'TEAM', 'EDIT', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/teams"]', '["PUT", "PATCH"]', '{}', '["team_editor"]', '["teams"]', '["/teams/edit"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_TEAMS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000012'::uuid, 'CAN_MANAGE_TEAMS', 'Can Manage Teams', 'Manage Teams', 'Permission to fully manage teams including creation, deletion, and member management', 'SYSTEM', 'TEAM_MANAGEMENT', 'MANAGE', 'TEAM', 'MANAGE', 'GLOBAL', true, false, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/teams"]', '["POST", "DELETE"]', '{}', '["team_manager"]', '["teams", "admin"]', '["/teams/manage"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_TEAMS", "CAN_EDIT_TEAMS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- AGENT STUDIO PERMISSIONS
('20000000-0000-0000-0000-000000000013'::uuid, 'CAN_VIEW_AGENT_STUDIO_ACCESS', 'Can View Agent Studio Access', 'View Agent Studio Access', 'Permission to view agent studio interface and basic agent information', 'SYSTEM', 'AGENT_STUDIO', 'READ', 'AGENT_STUDIO', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/agent-studio"]', '["GET"]', '{}', '["agent_studio_viewer"]', '["agent_studio"]', '["/agent-studio"]', '["gpt-4", "claude-3"]', '["view_agents"]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000014'::uuid, 'CAN_EDIT_AGENT_STUDIO_ACCESS', 'Can Edit Agent Studio Access', 'Edit Agent Studio Access', 'Permission to edit agent configurations and studio settings', 'SYSTEM', 'AGENT_STUDIO', 'UPDATE', 'AGENT_STUDIO', 'EDIT', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/agent-studio"]', '["PUT", "PATCH"]', '{}', '["agent_studio_editor"]', '["agent_studio"]', '["/agent-studio/edit"]', '["gpt-4", "claude-3"]', '["edit_agents"]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_AGENT_STUDIO_ACCESS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000015'::uuid, 'CAN_MANAGE_AGENT_STUDIO_ACCESS', 'Can Manage Agent Studio Access', 'Manage Agent Studio Access', 'Permission to fully manage agent studio including creation, deployment, and advanced configurations', 'SYSTEM', 'AGENT_STUDIO', 'MANAGE', 'AGENT_STUDIO', 'MANAGE', 'GLOBAL', true, true, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/agent-studio"]', '["POST", "DELETE"]', '{}', '["agent_studio_manager"]', '["agent_studio", "admin"]', '["/agent-studio/manage"]', '["all"]', '["create_agents", "deploy_agents", "manage_agents"]', '{}', '["INTERNAL", "CONFIDENTIAL"]', 'PARTIAL', '{}', '["SOC2", "ISO27001"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_AGENT_STUDIO_ACCESS", "CAN_EDIT_AGENT_STUDIO_ACCESS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- AGENT ORCHESTRATION PERMISSIONS
('20000000-0000-0000-0000-000000000016'::uuid, 'CAN_VIEW_AGENT_ORCHESTRATION', 'Can View Agent Orchestration', 'View Agent Orchestration', 'Permission to view agent orchestration workflows and execution status', 'SYSTEM', 'AGENT_ORCHESTRATION', 'READ', 'AGENT_ORCHESTRATION', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/orchestration"]', '["GET"]', '{}', '["orchestration_viewer"]', '["orchestration"]', '["/orchestration"]', '[]', '["view_workflows"]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000017'::uuid, 'CAN_EDIT_AGENT_ORCHESTRATION', 'Can Edit Agent Orchestration', 'Edit Agent Orchestration', 'Permission to edit agent orchestration workflows and configurations', 'SYSTEM', 'AGENT_ORCHESTRATION', 'UPDATE', 'AGENT_ORCHESTRATION', 'EDIT', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/orchestration"]', '["PUT", "PATCH"]', '{}', '["orchestration_editor"]', '["orchestration"]', '["/orchestration/edit"]', '[]', '["edit_workflows"]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_AGENT_ORCHESTRATION"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000018'::uuid, 'CAN_MANAGE_AGENT_ORCHESTRATION', 'Can Manage Agent Orchestration', 'Manage Agent Orchestration', 'Permission to fully manage agent orchestration including workflow creation and execution control', 'SYSTEM', 'AGENT_ORCHESTRATION', 'MANAGE', 'AGENT_ORCHESTRATION', 'MANAGE', 'GLOBAL', true, true, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/orchestration"]', '["POST", "DELETE"]', '{}', '["orchestration_manager"]', '["orchestration", "admin"]', '["/orchestration/manage"]', '[]', '["create_workflows", "execute_workflows", "manage_workflows"]', '{}', '["INTERNAL", "CONFIDENTIAL"]', 'PARTIAL', '{}', '["SOC2", "ISO27001"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_AGENT_ORCHESTRATION", "CAN_EDIT_AGENT_ORCHESTRATION"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- AGENT PERMISSIONS
('20000000-0000-0000-0000-000000000019'::uuid, 'CAN_VIEW_AGENTS', 'Can View Agents', 'View Agents', 'Permission to view agent information and basic status', 'SYSTEM', 'AGENT_MANAGEMENT', 'READ', 'AGENT', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/agents"]', '["GET"]', '{}', '["agent_viewer"]', '["agents"]', '["/agents"]', '[]', '["view_agents"]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000020'::uuid, 'CAN_EDIT_AGENTS', 'Can Edit Agents', 'Edit Agents', 'Permission to edit agent configurations and settings', 'SYSTEM', 'AGENT_MANAGEMENT', 'UPDATE', 'AGENT', 'EDIT', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/agents"]', '["PUT", "PATCH"]', '{}', '["agent_editor"]', '["agents"]', '["/agents/edit"]', '[]', '["edit_agents"]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_AGENTS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000021'::uuid, 'CAN_MANAGE_AGENTS', 'Can Manage Agents', 'Manage Agents', 'Permission to fully manage agents including creation, deletion, and lifecycle management', 'SYSTEM', 'AGENT_MANAGEMENT', 'MANAGE', 'AGENT', 'MANAGE', 'GLOBAL', true, true, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/agents"]', '["POST", "DELETE"]', '{}', '["agent_manager"]', '["agents", "admin"]', '["/agents/manage"]', '[]', '["create_agents", "delete_agents", "manage_agents"]', '{}', '["INTERNAL", "CONFIDENTIAL"]', 'PARTIAL', '{}', '["SOC2", "ISO27001"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_AGENTS", "CAN_EDIT_AGENTS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- AGENT DEPLOYMENT PERMISSIONS
('20000000-0000-0000-0000-000000000022'::uuid, 'CAN_VIEW_AGENTS_DEPLOYMENT', 'Can View Agents Deployment', 'View Agents Deployment', 'Permission to view agent deployment status and configurations', 'SYSTEM', 'AGENT_DEPLOYMENT', 'READ', 'AGENT_DEPLOYMENT', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/deployments"]', '["GET"]', '{}', '["deployment_viewer"]', '["deployments"]', '["/deployments"]', '[]', '["view_deployments"]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000023'::uuid, 'CAN_EDIT_AGENTS_DEPLOYMENT', 'Can Edit Agents Deployment', 'Edit Agents Deployment', 'Permission to edit agent deployment configurations and settings', 'SYSTEM', 'AGENT_DEPLOYMENT', 'UPDATE', 'AGENT_DEPLOYMENT', 'EDIT', 'GLOBAL', true, false, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/deployments"]', '["PUT", "PATCH"]', '{}', '["deployment_editor"]', '["deployments"]', '["/deployments/edit"]', '[]', '["edit_deployments"]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_AGENTS_DEPLOYMENT"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000024'::uuid, 'CAN_MANAGE_AGENTS_DEPLOYMENT', 'Can Manage Agents Deployment', 'Manage Agents Deployment', 'Permission to fully manage agent deployments including creation, scaling, and lifecycle control', 'SYSTEM', 'AGENT_DEPLOYMENT', 'MANAGE', 'AGENT_DEPLOYMENT', 'MANAGE', 'GLOBAL', true, true, true, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/deployments"]', '["POST", "DELETE"]', '{}', '["deployment_manager"]', '["deployments", "admin"]', '["/deployments/manage"]', '[]', '["deploy_agents", "scale_agents", "manage_deployments"]', '{}', '["INTERNAL", "CONFIDENTIAL"]', 'PARTIAL', '{}', '["SOC2", "ISO27001"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_AGENTS_DEPLOYMENT", "CAN_EDIT_AGENTS_DEPLOYMENT"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- FINOPS PERMISSIONS
('20000000-0000-0000-0000-000000000025'::uuid, 'CAN_VIEW_FINOPS', 'Can View FinOps', 'View FinOps', 'Permission to view financial operations data and cost analytics', 'SYSTEM', 'FINOPS', 'READ', 'FINOPS', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/finops"]', '["GET"]', '{}', '["finops_viewer"]', '["finops"]', '["/finops"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000026'::uuid, 'CAN_EDIT_FINOPS', 'Can Edit FinOps', 'Edit FinOps', 'Permission to edit financial operations configurations and budgets', 'SYSTEM', 'FINOPS', 'UPDATE', 'FINOPS', 'EDIT', 'GLOBAL', true, false, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/finops"]', '["PUT", "PATCH"]', '{}', '["finops_editor"]', '["finops"]', '["/finops/edit"]', '[]', '[]', '{}', '["INTERNAL", "CONFIDENTIAL"]', 'PARTIAL', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_FINOPS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000027'::uuid, 'CAN_MANAGE_FINOPS', 'Can Manage FinOps', 'Manage FinOps', 'Permission to fully manage financial operations including budget control and cost optimization', 'SYSTEM', 'FINOPS', 'MANAGE', 'FINOPS', 'MANAGE', 'GLOBAL', true, true, true, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/finops"]', '["POST", "DELETE"]', '{}', '["finops_manager"]', '["finops", "admin"]', '["/finops/manage"]', '[]', '[]', '{}', '["CONFIDENTIAL"]', 'FULL', '{}', '["SOC2", "ISO27001"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_FINOPS", "CAN_EDIT_FINOPS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- TECHOPS PERMISSIONS
('20000000-0000-0000-0000-000000000028'::uuid, 'CAN_VIEW_TECHOPS', 'Can View TechOps', 'View TechOps', 'Permission to view technical operations data and system metrics', 'SYSTEM', 'TECHOPS', 'READ', 'TECHOPS', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/techops"]', '["GET"]', '{}', '["techops_viewer"]', '["techops"]', '["/techops"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000029'::uuid, 'CAN_EDIT_TECHOPS', 'Can Edit TechOps', 'Edit TechOps', 'Permission to edit technical operations configurations and monitoring settings', 'SYSTEM', 'TECHOPS', 'UPDATE', 'TECHOPS', 'EDIT', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/techops"]', '["PUT", "PATCH"]', '{}', '["techops_editor"]', '["techops"]', '["/techops/edit"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_TECHOPS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000030'::uuid, 'CAN_MANAGE_TECHOPS', 'Can Manage TechOps', 'Manage TechOps', 'Permission to fully manage technical operations including system administration and infrastructure control', 'SYSTEM', 'TECHOPS', 'MANAGE', 'TECHOPS', 'MANAGE', 'GLOBAL', true, true, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/techops"]', '["POST", "DELETE"]', '{}', '["techops_manager"]', '["techops", "admin"]', '["/techops/manage"]', '[]', '[]', '{}', '["INTERNAL", "CONFIDENTIAL"]', 'PARTIAL', '{}', '["SOC2", "ISO27001"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_TECHOPS", "CAN_EDIT_TECHOPS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- AIOPS PERMISSIONS
('20000000-0000-0000-0000-000000000031'::uuid, 'CAN_VIEW_AIOPS', 'Can View AIOps', 'View AIOps', 'Permission to view AI operations data and automated system insights', 'SYSTEM', 'AIOPS', 'READ', 'AIOPS', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/aiops"]', '["GET"]', '{}', '["aiops_viewer"]', '["aiops"]', '["/aiops"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000032'::uuid, 'CAN_EDIT_AIOPS', 'Can Edit AIOps', 'Edit AIOps', 'Permission to edit AI operations configurations and automation rules', 'SYSTEM', 'AIOPS', 'UPDATE', 'AIOPS', 'EDIT', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/aiops"]', '["PUT", "PATCH"]', '{}', '["aiops_editor"]', '["aiops"]', '["/aiops/edit"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_AIOPS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000033'::uuid, 'CAN_MANAGE_AIOPS', 'Can Manage AIOps', 'Manage AIOps', 'Permission to fully manage AI operations including model deployment and automated decision making', 'SYSTEM', 'AIOPS', 'MANAGE', 'AIOPS', 'MANAGE', 'GLOBAL', true, true, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/aiops"]', '["POST", "DELETE"]', '{}', '["aiops_manager"]', '["aiops", "admin"]', '["/aiops/manage"]', '["all"]', '[]', '{}', '["INTERNAL", "CONFIDENTIAL"]', 'PARTIAL', '{}', '["SOC2", "ISO27001"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_AIOPS", "CAN_EDIT_AIOPS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- DASHBOARD PERMISSIONS
('20000000-0000-0000-0000-000000000034'::uuid, 'CAN_VIEW_DASHBOARD', 'Can View Dashboard', 'View Dashboard', 'Permission to view system dashboards and analytics', 'SYSTEM', 'DASHBOARD', 'READ', 'DASHBOARD', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/dashboard"]', '["GET"]', '{}', '["dashboard_viewer"]', '["dashboard"]', '["/dashboard"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000035'::uuid, 'CAN_EDIT_DASHBOARD', 'Can Edit Dashboard', 'Edit Dashboard', 'Permission to edit dashboard configurations and layouts', 'SYSTEM', 'DASHBOARD', 'UPDATE', 'DASHBOARD', 'EDIT', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/dashboard"]', '["PUT", "PATCH"]', '{}', '["dashboard_editor"]', '["dashboard"]', '["/dashboard/edit"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_DASHBOARD"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000036'::uuid, 'CAN_MANAGE_DASHBOARD', 'Can Manage Dashboard', 'Manage Dashboard', 'Permission to fully manage dashboards including creation and advanced configuration', 'SYSTEM', 'DASHBOARD', 'MANAGE', 'DASHBOARD', 'MANAGE', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/dashboard"]', '["POST", "DELETE"]', '{}', '["dashboard_manager"]', '["dashboard", "admin"]', '["/dashboard/manage"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_DASHBOARD", "CAN_EDIT_DASHBOARD"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- COMPLIANCE POLICIES PERMISSIONS
('20000000-0000-0000-0000-000000000037'::uuid, 'CAN_VIEW_TENANT_COMPLIANCE_POLICIES', 'Can View Tenant Compliance Policies', 'View Tenant Compliance Policies', 'Permission to view tenant-level compliance policies and requirements', 'SYSTEM', 'COMPLIANCE_POLICIES', 'READ', 'TENANT_COMPLIANCE_POLICIES', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/compliance/tenant"]', '["GET"]', '{}', '["compliance_viewer"]', '["compliance"]', '["/compliance/tenant"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000038'::uuid, 'CAN_EDIT_TENANT_COMPLIANCE_POLICIES', 'Can Edit Tenant Compliance Policies', 'Edit Tenant Compliance Policies', 'Permission to edit tenant-level compliance policies', 'SYSTEM', 'COMPLIANCE_POLICIES', 'UPDATE', 'TENANT_COMPLIANCE_POLICIES', 'EDIT', 'GLOBAL', true, false, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/compliance/tenant"]', '["PUT", "PATCH"]', '{}', '["compliance_editor"]', '["compliance"]', '["/compliance/tenant/edit"]', '[]', '[]', '{}', '["CONFIDENTIAL"]', 'PARTIAL', '{}', '["SOC2", "ISO27001"]', '{}', 'DETAILED', '["CAN_VIEW_TENANT_COMPLIANCE_POLICIES"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000039'::uuid, 'CAN_MANAGE_TENANT_COMPLIANCE_POLICIES', 'Can Manage Tenant Compliance Policies', 'Manage Tenant Compliance Policies', 'Permission to fully manage tenant-level compliance policies including creation and enforcement', 'SYSTEM', 'COMPLIANCE_POLICIES', 'MANAGE', 'TENANT_COMPLIANCE_POLICIES', 'MANAGE', 'GLOBAL', true, true, true, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/compliance/tenant"]', '["POST", "DELETE"]', '{}', '["compliance_manager"]', '["compliance", "admin"]', '["/compliance/tenant/manage"]', '[]', '[]', '{}', '["CONFIDENTIAL"]', 'FULL', '{}', '["SOC2", "ISO27001", "GDPR"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_TENANT_COMPLIANCE_POLICIES", "CAN_EDIT_TENANT_COMPLIANCE_POLICIES"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000040'::uuid, 'CAN_VIEW_DOMAIN_COMPLIANCE_POLICIES', 'Can View Domain Compliance Policies', 'View Domain Compliance Policies', 'Permission to view domain-level compliance policies and requirements', 'SYSTEM', 'COMPLIANCE_POLICIES', 'READ', 'DOMAIN_COMPLIANCE_POLICIES', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/compliance/domain"]', '["GET"]', '{}', '["compliance_viewer"]', '["compliance"]', '["/compliance/domain"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000041'::uuid, 'CAN_EDIT_DOMAIN_COMPLIANCE_POLICIES', 'Can Edit Domain Compliance Policies', 'Edit Domain Compliance Policies', 'Permission to edit domain-level compliance policies', 'SYSTEM', 'COMPLIANCE_POLICIES', 'UPDATE', 'DOMAIN_COMPLIANCE_POLICIES', 'EDIT', 'GLOBAL', true, false, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/compliance/domain"]', '["PUT", "PATCH"]', '{}', '["compliance_editor"]', '["compliance"]', '["/compliance/domain/edit"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_DOMAIN_COMPLIANCE_POLICIES"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000042'::uuid, 'CAN_MANAGE_DOMAIN_COMPLIANCE_POLICIES', 'Can Manage Domain Compliance Policies', 'Manage Domain Compliance Policies', 'Permission to fully manage domain-level compliance policies', 'SYSTEM', 'COMPLIANCE_POLICIES', 'MANAGE', 'DOMAIN_COMPLIANCE_POLICIES', 'MANAGE', 'GLOBAL', true, false, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/compliance/domain"]', '["POST", "DELETE"]', '{}', '["compliance_manager"]', '["compliance", "admin"]', '["/compliance/domain/manage"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_DOMAIN_COMPLIANCE_POLICIES", "CAN_EDIT_DOMAIN_COMPLIANCE_POLICIES"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000043'::uuid, 'CAN_VIEW_TEAM_COMPLIANCE_POLICIES', 'Can View Team Compliance Policies', 'View Team Compliance Policies', 'Permission to view team-level compliance policies and requirements', 'SYSTEM', 'COMPLIANCE_POLICIES', 'READ', 'TEAM_COMPLIANCE_POLICIES', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/compliance/team"]', '["GET"]', '{}', '["compliance_viewer"]', '["compliance"]', '["/compliance/team"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000044'::uuid, 'CAN_EDIT_TEAM_COMPLIANCE_POLICIES', 'Can Edit Team Compliance Policies', 'Edit Team Compliance Policies', 'Permission to edit team-level compliance policies', 'SYSTEM', 'COMPLIANCE_POLICIES', 'UPDATE', 'TEAM_COMPLIANCE_POLICIES', 'EDIT', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/compliance/team"]', '["PUT", "PATCH"]', '{}', '["compliance_editor"]', '["compliance"]', '["/compliance/team/edit"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_TEAM_COMPLIANCE_POLICIES"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000045'::uuid, 'CAN_MANAGE_TEAM_COMPLIANCE_POLICIES', 'Can Manage Team Compliance Policies', 'Manage Team Compliance Policies', 'Permission to fully manage team-level compliance policies', 'SYSTEM', 'COMPLIANCE_POLICIES', 'MANAGE', 'TEAM_COMPLIANCE_POLICIES', 'MANAGE', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/compliance/team"]', '["POST", "DELETE"]', '{}', '["compliance_manager"]', '["compliance", "admin"]', '["/compliance/team/manage"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_TEAM_COMPLIANCE_POLICIES", "CAN_EDIT_TEAM_COMPLIANCE_POLICIES"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- GLOBAL AGENT POLICIES PERMISSIONS
('20000000-0000-0000-0000-000000000046'::uuid, 'CAN_VIEW_GLOBAL_AGENT_POLICIES', 'Can View Global Agent Policies', 'View Global Agent Policies', 'Permission to view global agent policies and governance rules', 'SYSTEM', 'AGENT_POLICIES', 'READ', 'GLOBAL_AGENT_POLICIES', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/policies/agents"]', '["GET"]', '{}', '["policy_viewer"]', '["policies"]', '["/policies/agents"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000047'::uuid, 'CAN_EDIT_GLOBAL_AGENT_POLICIES', 'Can Edit Global Agent Policies', 'Edit Global Agent Policies', 'Permission to edit global agent policies and governance rules', 'SYSTEM', 'AGENT_POLICIES', 'UPDATE', 'GLOBAL_AGENT_POLICIES', 'EDIT', 'GLOBAL', true, true, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/policies/agents"]', '["PUT", "PATCH"]', '{}', '["policy_editor"]', '["policies"]', '["/policies/agents/edit"]', '[]', '[]', '{}', '["CONFIDENTIAL"]', 'PARTIAL', '{}', '["SOC2", "ISO27001"]', '{}', 'DETAILED', '["CAN_VIEW_GLOBAL_AGENT_POLICIES"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000048'::uuid, 'CAN_MANAGE_GLOBAL_AGENT_POLICIES', 'Can Manage Global Agent Policies', 'Manage Global Agent Policies', 'Permission to fully manage global agent policies including creation and enforcement', 'SYSTEM', 'AGENT_POLICIES', 'MANAGE', 'GLOBAL_AGENT_POLICIES', 'MANAGE', 'GLOBAL', true, true, true, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/policies/agents"]', '["POST", "DELETE"]', '{}', '["policy_manager"]', '["policies", "admin"]', '["/policies/agents/manage"]', '[]', '[]', '{}', '["CONFIDENTIAL"]', 'FULL', '{}', '["SOC2", "ISO27001", "GDPR"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_GLOBAL_AGENT_POLICIES", "CAN_EDIT_GLOBAL_AGENT_POLICIES"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- ANOMALY ALERTS PERMISSIONS
('20000000-0000-0000-0000-000000000049'::uuid, 'CAN_VIEW_ANOMALY_ALERTS', 'Can View Anomaly Alerts', 'View Anomaly Alerts', 'Permission to view anomaly detection alerts and notifications', 'SYSTEM', 'ANOMALY_DETECTION', 'READ', 'ANOMALY_ALERTS', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/alerts/anomaly"]', '["GET"]', '{}', '["alert_viewer"]', '["alerts"]', '["/alerts/anomaly"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000050'::uuid, 'CAN_EDIT_ANOMALY_ALERTS', 'Can Edit Anomaly Alerts', 'Edit Anomaly Alerts', 'Permission to edit anomaly detection alert configurations and thresholds', 'SYSTEM', 'ANOMALY_DETECTION', 'UPDATE', 'ANOMALY_ALERTS', 'EDIT', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/alerts/anomaly"]', '["PUT", "PATCH"]', '{}', '["alert_editor"]', '["alerts"]', '["/alerts/anomaly/edit"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_ANOMALY_ALERTS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000051'::uuid, 'CAN_MANAGE_ANOMALY_ALERTS', 'Can Manage Anomaly Alerts', 'Manage Anomaly Alerts', 'Permission to fully manage anomaly detection alerts including creation and response automation', 'SYSTEM', 'ANOMALY_DETECTION', 'MANAGE', 'ANOMALY_ALERTS', 'MANAGE', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/alerts/anomaly"]', '["POST", "DELETE"]', '{}', '["alert_manager"]', '["alerts", "admin"]', '["/alerts/anomaly/manage"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_ANOMALY_ALERTS", "CAN_EDIT_ANOMALY_ALERTS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- AUDIT TRAILS PERMISSIONS
('20000000-0000-0000-0000-000000000052'::uuid, 'CAN_VIEW_AUDIT_TRAILS', 'Can View Audit Trails', 'View Audit Trails', 'Permission to view system audit trails and activity logs', 'SYSTEM', 'AUDIT_MANAGEMENT', 'READ', 'AUDIT_TRAILS', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/audit"]', '["GET"]', '{}', '["audit_viewer"]', '["audit"]', '["/audit"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000053'::uuid, 'CAN_EDIT_AUDIT_TRAILS', 'Can Edit Audit Trails', 'Edit Audit Trails', 'Permission to edit audit trail configurations and retention policies', 'SYSTEM', 'AUDIT_MANAGEMENT', 'UPDATE', 'AUDIT_TRAILS', 'EDIT', 'GLOBAL', true, true, true, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/audit"]', '["PUT", "PATCH"]', '{}', '["audit_editor"]', '["audit"]', '["/audit/edit"]', '[]', '[]', '{}', '["CONFIDENTIAL"]', 'FULL', '{}', '["SOC2", "ISO27001"]', '{}', 'DETAILED', '["CAN_VIEW_AUDIT_TRAILS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000054'::uuid, 'CAN_MANAGE_AUDIT_TRAILS', 'Can Manage Audit Trails', 'Manage Audit Trails', 'Permission to fully manage audit trails including configuration and compliance reporting', 'SYSTEM', 'AUDIT_MANAGEMENT', 'MANAGE', 'AUDIT_TRAILS', 'MANAGE', 'GLOBAL', true, true, true, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/audit"]', '["POST", "DELETE"]', '{}', '["audit_manager"]', '["audit", "admin"]', '["/audit/manage"]', '[]', '[]', '{}', '["CONFIDENTIAL"]', 'FULL', '{}', '["SOC2", "ISO27001", "GDPR"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_AUDIT_TRAILS", "CAN_EDIT_AUDIT_TRAILS"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- AGENTS SANDBOX PERMISSIONS
('20000000-0000-0000-0000-000000000055'::uuid, 'CAN_VIEW_AGENTS_SANDBOX', 'Can View Agents Sandbox', 'View Agents Sandbox', 'Permission to view agent sandbox environments and testing configurations', 'SYSTEM', 'AGENT_SANDBOX', 'READ', 'AGENTS_SANDBOX', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/sandbox"]', '["GET"]', '{}', '["sandbox_viewer"]', '["sandbox"]', '["/sandbox"]', '[]', '["view_sandbox"]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000056'::uuid, 'CAN_EDIT_AGENTS_SANDBOX', 'Can Edit Agents Sandbox', 'Edit Agents Sandbox', 'Permission to edit agent sandbox configurations and testing environments', 'SYSTEM', 'AGENT_SANDBOX', 'UPDATE', 'AGENTS_SANDBOX', 'EDIT', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/sandbox"]', '["PUT", "PATCH"]', '{}', '["sandbox_editor"]', '["sandbox"]', '["/sandbox/edit"]', '[]', '["edit_sandbox"]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'DETAILED', '["CAN_VIEW_AGENTS_SANDBOX"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

('20000000-0000-0000-0000-000000000057'::uuid, 'CAN_MANAGE_AGENTS_SANDBOX', 'Can Manage Agents Sandbox', 'Manage Agents Sandbox', 'Permission to fully manage agent sandbox environments including creation and resource allocation', 'SYSTEM', 'AGENT_SANDBOX', 'MANAGE', 'AGENTS_SANDBOX', 'MANAGE', 'GLOBAL', true, false, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/sandbox"]', '["POST", "DELETE"]', '{}', '["sandbox_manager"]', '["sandbox", "admin"]', '["/sandbox/manage"]', '[]', '["create_sandbox", "manage_sandbox"]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'COMPREHENSIVE', '["CAN_VIEW_AGENTS_SANDBOX", "CAN_EDIT_AGENTS_SANDBOX"]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- POLICY ENFORCEMENT LOGS PERMISSIONS
('20000000-0000-0000-0000-000000000058'::uuid, 'CAN_VIEW_POLICY_ENFORCEMENT_LOGS', 'Can View Policy Enforcement Logs', 'View Policy Enforcement Logs', 'Permission to view policy enforcement logs and compliance violations', 'SYSTEM', 'POLICY_ENFORCEMENT', 'READ', 'POLICY_ENFORCEMENT_LOGS', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/policies/enforcement"]', '["GET"]', '{}', '["policy_log_viewer"]', '["policies"]', '["/policies/enforcement"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- OBSERVABILITY AUDIT LOGS PERMISSIONS
('20000000-0000-0000-0000-000000000059'::uuid, 'CAN_MANAGE_OBSERVABILITY_AUDIT_LOGS', 'Can Manage Observability Audit Logs', 'Manage Observability Audit Logs', 'Permission to manage observability audit logs and monitoring compliance', 'SYSTEM', 'OBSERVABILITY_AUDIT', 'MANAGE', 'OBSERVABILITY_AUDIT_LOGS', 'MANAGE', 'GLOBAL', true, false, false, true, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/observability/audit"]', '["GET", "POST", "PUT", "DELETE"]', '{}', '["observability_manager"]', '["observability", "admin"]', '["/observability/audit"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'COMPREHENSIVE', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- SIMULATION PERMISSIONS
('20000000-0000-0000-0000-000000000060'::uuid, 'CAN_SIMULATE_ORCHESTRATION', 'Can Simulate Orchestration', 'Simulate Orchestration', 'Permission to run orchestration simulations and test workflows', 'SYSTEM', 'SIMULATION', 'EXECUTE', 'ORCHESTRATION_SIMULATION', 'SIMULATE', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/simulate/orchestration"]', '["POST"]', '{}', '["simulation_runner"]', '["simulation"]', '["/simulation/orchestration"]', '[]', '["simulate_workflows"]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid),

-- COST OPTIMIZATION PERMISSIONS
('20000000-0000-0000-0000-000000000061'::uuid, 'CAN_VIEW_COST_OPTIMIZATION_INSIGHTS', 'Can View Cost Optimization Insights', 'View Cost Optimization Insights', 'Permission to view cost optimization insights and recommendations', 'SYSTEM', 'COST_OPTIMIZATION', 'READ', 'COST_OPTIMIZATION_INSIGHTS', 'VIEW', 'GLOBAL', true, false, false, false, '{}', '{}', '{}', '[]', '{}', '{}', '{}', '["/api/v1/cost/optimization"]', '["GET"]', '{}', '["cost_insights_viewer"]', '["cost_optimization"]', '["/cost/optimization"]', '[]', '[]', '{}', '["INTERNAL"]', 'NONE', '{}', '["SOC2"]', '{}', 'STANDARD', '[]', '[]', '[]', true, '{}', 'ACTIVE', '1.0.0', '00000000-0000-0000-0000-000000000001'::uuid);

-- Verify all permissions were created
DO $$
DECLARE
    permission_count INTEGER;
    permissions_sample TEXT;
BEGIN
    SELECT COUNT(*)
    INTO permission_count
    FROM phtnai_permissions
    WHERE permission_type = 'SYSTEM';
    
    IF permission_count != 61 THEN
        RAISE EXCEPTION 'Expected 61 global permissions, but created %', permission_count;
    END IF;
    
    SELECT string_agg(permission_id, ', ' ORDER BY permission_id) 
    INTO permissions_sample
    FROM (
        SELECT permission_id 
        FROM phtnai_permissions 
        WHERE permission_type = 'SYSTEM' 
        ORDER BY permission_id 
        LIMIT 10
    ) sample;
    
    RAISE NOTICE '✅ Successfully created % global permissions', permission_count;
    RAISE NOTICE '   Sample permissions: %...', permissions_sample;
    RAISE NOTICE '   All permissions are GLOBAL type as specified';
    RAISE NOTICE '   Categories: Tenant Group, Tenant, Domain, Team, Agent Studio, Agent Orchestration, Agents, Agent Deployment, FinOps, TechOps, AIOps, Dashboard, Compliance Policies, Agent Policies, Anomaly Alerts, Audit Trails, Agent Sandbox, Policy Enforcement, Observability Audit, Simulation, Cost Optimization';
END $$;

\echo 'Global PHTN platform permissions created successfully!';
