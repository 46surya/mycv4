-- =============================================================================
-- PHTN AI Platform - Complete Hierarchical User & Permission Population
-- Database: phtnai-platform-db
-- 
-- This script creates:
-- 1. Additional domains (Engineering, Sales, Finance)
-- 2. Teams under each domain
-- 3. Users at all hierarchy levels with multiple roles
-- 4. Complete role-permission mappings for all 13 roles
--
-- Created: 2025-10-16
-- Version: 2.0 (Consolidated)
-- =============================================================================

\echo '========================================';
\echo 'PHTN AI Platform - Complete Population';
\echo '========================================';
\echo '';

-- =============================================================================
-- PART 1: ROLE-PERMISSION MAPPINGS
-- =============================================================================

\echo '========================================';
\echo 'PART 1: Populating Role-Permission Mappings';
\echo '========================================';

-- Clear existing mappings (except PHTN-PLATFORM-ADMIN and GUEST which are correct)
DELETE FROM phtnai_roles_permissions 
WHERE role_id NOT IN (
    SELECT id FROM phtnai_roles WHERE role_id IN ('PHTN-PLATFORM-ADMIN', 'GUEST')
);

\echo '✓ Cleared existing incorrect mappings';

-- Helper Function to Map Permissions to Role
CREATE OR REPLACE FUNCTION map_permissions_to_role(
    p_role_id UUID,
    p_permission_ids TEXT[]
) RETURNS INTEGER AS $$
DECLARE
    v_count INTEGER := 0;
    v_perm_id TEXT;
BEGIN
    FOREACH v_perm_id IN ARRAY p_permission_ids
    LOOP
        INSERT INTO phtnai_roles_permissions (
            id, role_id, permission_id,
            tenant_group_id, tenant_id, domain_id, team_id, project_id,
            grant_type, grant_level,
            conditions, resource_filters, field_restrictions, operation_limits,
            effective_start_date, effective_end_date,
            time_based_restrictions, location_restrictions,
            requires_approval, approval_workflow_id, auto_revoke_conditions,
            is_delegated, delegated_by_user_id, delegation_expires_at, can_delegate,
            risk_level, compliance_notes, justification,
            review_required, last_reviewed_at, next_review_date,
            usage_tracking, first_used_at, last_used_at, usage_count, usage_statistics,
            is_exception, exception_reason, exception_expires_at, approved_by_user_id,
            external_grant_id, sync_source, sync_metadata,
            status, revocation_reason, revoked_at, revoked_by_user_id,
            created_by
        )
        SELECT 
            gen_random_uuid(), p_role_id, p.id,
            '00000000-0000-0000-0000-000000000001'::uuid,
            '00000000-0000-0000-0000-000000000002'::uuid,
            '00000000-0000-0000-0000-000000000003'::uuid,
            '00000000-0000-0000-0000-000000000004'::uuid,
            NULL, 'ALLOW', 'FULL',
            '{}', '{}', '{}', '{}',
            CURRENT_DATE, NULL, '{}', '{}',
            false, NULL, '{}',
            false, NULL, NULL, true,
            'STANDARD', 'Role-based permission grant', 'Standard role permission assignment',
            false, NULL, NULL,
            true, NULL, NULL, 0, '{}',
            false, NULL, NULL, NULL,
            NULL, NULL, '{}',
            'ACTIVE', NULL, NULL, NULL,
            '00000000-0000-0000-0000-000000000005'::uuid
        FROM phtnai_permissions p
        WHERE p.permission_id = v_perm_id
        ON CONFLICT DO NOTHING;
        
        v_count := v_count + 1;
    END LOOP;
    RETURN v_count;
END;
$$ LANGUAGE plpgsql;

-- TENANT-PLATFORM-ADMIN (57 permissions)
DO $$
DECLARE v_role_id UUID; v_count INTEGER;
BEGIN
    SELECT id INTO v_role_id FROM phtnai_roles WHERE role_id = 'TENANT-PLATFORM-ADMIN';
    v_count := map_permissions_to_role(v_role_id, ARRAY[
        'CAN_VIEW_TENANT', 'CAN_EDIT_TENANT', 'CAN_MANAGE_TENANT',
        'CAN_VIEW_DOMAINS', 'CAN_EDIT_DOMAINS', 'CAN_MANAGE_DOMAINS',
        'CAN_VIEW_TEAMS', 'CAN_EDIT_TEAMS', 'CAN_MANAGE_TEAMS',
        'CAN_VIEW_AGENTS', 'CAN_EDIT_AGENTS', 'CAN_MANAGE_AGENTS',
        'CAN_VIEW_AGENTS_DEPLOYMENT', 'CAN_EDIT_AGENTS_DEPLOYMENT', 'CAN_MANAGE_AGENTS_DEPLOYMENT',
        'CAN_VIEW_AGENTS_SANDBOX', 'CAN_EDIT_AGENTS_SANDBOX', 'CAN_MANAGE_AGENTS_SANDBOX',
        'CAN_VIEW_AGENT_ORCHESTRATION', 'CAN_EDIT_AGENT_ORCHESTRATION', 'CAN_MANAGE_AGENT_ORCHESTRATION', 'CAN_SIMULATE_ORCHESTRATION',
        'CAN_VIEW_AGENT_STUDIO_ACCESS', 'CAN_EDIT_AGENT_STUDIO_ACCESS', 'CAN_MANAGE_AGENT_STUDIO_ACCESS',
        'CAN_VIEW_GLOBAL_AGENT_POLICIES', 'CAN_EDIT_GLOBAL_AGENT_POLICIES', 'CAN_MANAGE_GLOBAL_AGENT_POLICIES',
        'CAN_VIEW_DASHBOARD', 'CAN_EDIT_DASHBOARD', 'CAN_MANAGE_DASHBOARD',
        'CAN_VIEW_TENANT_COMPLIANCE_POLICIES', 'CAN_EDIT_TENANT_COMPLIANCE_POLICIES', 'CAN_MANAGE_TENANT_COMPLIANCE_POLICIES',
        'CAN_VIEW_DOMAIN_COMPLIANCE_POLICIES', 'CAN_EDIT_DOMAIN_COMPLIANCE_POLICIES', 'CAN_MANAGE_DOMAIN_COMPLIANCE_POLICIES',
        'CAN_VIEW_TEAM_COMPLIANCE_POLICIES', 'CAN_EDIT_TEAM_COMPLIANCE_POLICIES', 'CAN_MANAGE_TEAM_COMPLIANCE_POLICIES',
        'CAN_VIEW_POLICY_ENFORCEMENT_LOGS', 'CAN_VIEW_AUDIT_TRAILS', 'CAN_EDIT_AUDIT_TRAILS',
        'CAN_VIEW_FINOPS', 'CAN_EDIT_FINOPS', 'CAN_MANAGE_FINOPS',
        'CAN_VIEW_TECHOPS', 'CAN_EDIT_TECHOPS', 'CAN_MANAGE_TECHOPS',
        'CAN_VIEW_AIOPS', 'CAN_EDIT_AIOPS', 'CAN_MANAGE_AIOPS',
        'CAN_VIEW_ANOMALY_ALERTS', 'CAN_EDIT_ANOMALY_ALERTS', 'CAN_MANAGE_ANOMALY_ALERTS',
        'CAN_VIEW_COST_OPTIMIZATION_INSIGHTS', 'CAN_MANAGE_OBSERVABILITY_AUDIT_LOGS'
    ]);
    RAISE NOTICE '✅ TENANT-PLATFORM-ADMIN: % permissions', v_count;
END $$;

-- TENANT-ADMIN (51 permissions)
DO $$
DECLARE v_role_id UUID; v_count INTEGER;
BEGIN
    SELECT id INTO v_role_id FROM phtnai_roles WHERE role_id = 'TENANT-ADMIN';
    v_count := map_permissions_to_role(v_role_id, ARRAY[
        'CAN_VIEW_TENANT',
        'CAN_VIEW_DOMAINS', 'CAN_EDIT_DOMAINS', 'CAN_MANAGE_DOMAINS',
        'CAN_VIEW_TEAMS', 'CAN_EDIT_TEAMS', 'CAN_MANAGE_TEAMS',
        'CAN_VIEW_AGENTS', 'CAN_EDIT_AGENTS', 'CAN_MANAGE_AGENTS',
        'CAN_VIEW_AGENTS_DEPLOYMENT', 'CAN_EDIT_AGENTS_DEPLOYMENT', 'CAN_MANAGE_AGENTS_DEPLOYMENT',
        'CAN_VIEW_AGENTS_SANDBOX', 'CAN_EDIT_AGENTS_SANDBOX', 'CAN_MANAGE_AGENTS_SANDBOX',
        'CAN_VIEW_AGENT_ORCHESTRATION', 'CAN_EDIT_AGENT_ORCHESTRATION', 'CAN_MANAGE_AGENT_ORCHESTRATION', 'CAN_SIMULATE_ORCHESTRATION',
        'CAN_VIEW_AGENT_STUDIO_ACCESS', 'CAN_EDIT_AGENT_STUDIO_ACCESS', 'CAN_MANAGE_AGENT_STUDIO_ACCESS',
        'CAN_VIEW_GLOBAL_AGENT_POLICIES', 'CAN_EDIT_GLOBAL_AGENT_POLICIES', 'CAN_MANAGE_GLOBAL_AGENT_POLICIES',
        'CAN_VIEW_DASHBOARD', 'CAN_EDIT_DASHBOARD', 'CAN_MANAGE_DASHBOARD',
        'CAN_VIEW_TENANT_COMPLIANCE_POLICIES', 'CAN_EDIT_TENANT_COMPLIANCE_POLICIES', 'CAN_MANAGE_TENANT_COMPLIANCE_POLICIES',
        'CAN_VIEW_DOMAIN_COMPLIANCE_POLICIES', 'CAN_EDIT_DOMAIN_COMPLIANCE_POLICIES', 'CAN_MANAGE_DOMAIN_COMPLIANCE_POLICIES',
        'CAN_VIEW_TEAM_COMPLIANCE_POLICIES', 'CAN_EDIT_TEAM_COMPLIANCE_POLICIES', 'CAN_MANAGE_TEAM_COMPLIANCE_POLICIES',
        'CAN_VIEW_POLICY_ENFORCEMENT_LOGS', 'CAN_VIEW_AUDIT_TRAILS', 'CAN_EDIT_AUDIT_TRAILS',
        'CAN_VIEW_FINOPS', 'CAN_EDIT_FINOPS',
        'CAN_VIEW_TECHOPS', 'CAN_EDIT_TECHOPS',
        'CAN_VIEW_AIOPS', 'CAN_EDIT_AIOPS',
        'CAN_VIEW_ANOMALY_ALERTS', 'CAN_EDIT_ANOMALY_ALERTS',
        'CAN_VIEW_COST_OPTIMIZATION_INSIGHTS', 'CAN_MANAGE_OBSERVABILITY_AUDIT_LOGS'
    ]);
    RAISE NOTICE '✅ TENANT-ADMIN: % permissions', v_count;
END $$;

-- DOMAIN-ADMIN (45 permissions)
DO $$
DECLARE v_role_id UUID; v_count INTEGER;
BEGIN
    SELECT id INTO v_role_id FROM phtnai_roles WHERE role_id = 'DOMAIN-ADMIN';
    v_count := map_permissions_to_role(v_role_id, ARRAY[
        'CAN_VIEW_DOMAINS',
        'CAN_VIEW_TEAMS', 'CAN_EDIT_TEAMS', 'CAN_MANAGE_TEAMS',
        'CAN_VIEW_AGENTS', 'CAN_EDIT_AGENTS', 'CAN_MANAGE_AGENTS',
        'CAN_VIEW_AGENTS_DEPLOYMENT', 'CAN_EDIT_AGENTS_DEPLOYMENT', 'CAN_MANAGE_AGENTS_DEPLOYMENT',
        'CAN_VIEW_AGENTS_SANDBOX', 'CAN_EDIT_AGENTS_SANDBOX', 'CAN_MANAGE_AGENTS_SANDBOX',
        'CAN_VIEW_AGENT_ORCHESTRATION', 'CAN_EDIT_AGENT_ORCHESTRATION', 'CAN_MANAGE_AGENT_ORCHESTRATION', 'CAN_SIMULATE_ORCHESTRATION',
        'CAN_VIEW_AGENT_STUDIO_ACCESS', 'CAN_EDIT_AGENT_STUDIO_ACCESS', 'CAN_MANAGE_AGENT_STUDIO_ACCESS',
        'CAN_VIEW_GLOBAL_AGENT_POLICIES', 'CAN_EDIT_GLOBAL_AGENT_POLICIES',
        'CAN_VIEW_DASHBOARD', 'CAN_EDIT_DASHBOARD', 'CAN_MANAGE_DASHBOARD',
        'CAN_VIEW_DOMAIN_COMPLIANCE_POLICIES', 'CAN_EDIT_DOMAIN_COMPLIANCE_POLICIES', 'CAN_MANAGE_DOMAIN_COMPLIANCE_POLICIES',
        'CAN_VIEW_TEAM_COMPLIANCE_POLICIES', 'CAN_EDIT_TEAM_COMPLIANCE_POLICIES', 'CAN_MANAGE_TEAM_COMPLIANCE_POLICIES',
        'CAN_VIEW_POLICY_ENFORCEMENT_LOGS', 'CAN_VIEW_AUDIT_TRAILS', 'CAN_EDIT_AUDIT_TRAILS', 'CAN_VIEW_TENANT_COMPLIANCE_POLICIES',
        'CAN_VIEW_FINOPS', 'CAN_EDIT_FINOPS',
        'CAN_VIEW_TECHOPS', 'CAN_EDIT_TECHOPS',
        'CAN_VIEW_AIOPS', 'CAN_EDIT_AIOPS',
        'CAN_VIEW_ANOMALY_ALERTS', 'CAN_EDIT_ANOMALY_ALERTS',
        'CAN_VIEW_COST_OPTIMIZATION_INSIGHTS', 'CAN_MANAGE_OBSERVABILITY_AUDIT_LOGS'
    ]);
    RAISE NOTICE '✅ DOMAIN-ADMIN: % permissions', v_count;
END $$;

-- TEAM-ADMIN (37 permissions)
DO $$
DECLARE v_role_id UUID; v_count INTEGER;
BEGIN
    SELECT id INTO v_role_id FROM phtnai_roles WHERE role_id = 'TEAM-ADMIN';
    v_count := map_permissions_to_role(v_role_id, ARRAY[
        'CAN_VIEW_TEAMS',
        'CAN_VIEW_AGENTS', 'CAN_EDIT_AGENTS', 'CAN_MANAGE_AGENTS',
        'CAN_VIEW_AGENTS_DEPLOYMENT', 'CAN_EDIT_AGENTS_DEPLOYMENT', 'CAN_MANAGE_AGENTS_DEPLOYMENT',
        'CAN_VIEW_AGENTS_SANDBOX', 'CAN_EDIT_AGENTS_SANDBOX', 'CAN_MANAGE_AGENTS_SANDBOX',
        'CAN_VIEW_AGENT_ORCHESTRATION', 'CAN_EDIT_AGENT_ORCHESTRATION', 'CAN_MANAGE_AGENT_ORCHESTRATION', 'CAN_SIMULATE_ORCHESTRATION',
        'CAN_VIEW_AGENT_STUDIO_ACCESS', 'CAN_EDIT_AGENT_STUDIO_ACCESS', 'CAN_MANAGE_AGENT_STUDIO_ACCESS',
        'CAN_VIEW_DASHBOARD', 'CAN_EDIT_DASHBOARD', 'CAN_MANAGE_DASHBOARD',
        'CAN_VIEW_TEAM_COMPLIANCE_POLICIES', 'CAN_EDIT_TEAM_COMPLIANCE_POLICIES', 'CAN_MANAGE_TEAM_COMPLIANCE_POLICIES',
        'CAN_VIEW_DOMAIN_COMPLIANCE_POLICIES', 'CAN_VIEW_POLICY_ENFORCEMENT_LOGS', 'CAN_VIEW_AUDIT_TRAILS', 'CAN_EDIT_AUDIT_TRAILS', 'CAN_VIEW_TENANT_COMPLIANCE_POLICIES',
        'CAN_VIEW_FINOPS', 'CAN_EDIT_FINOPS',
        'CAN_VIEW_TECHOPS', 'CAN_EDIT_TECHOPS',
        'CAN_VIEW_AIOPS', 'CAN_EDIT_AIOPS',
        'CAN_VIEW_ANOMALY_ALERTS', 'CAN_EDIT_ANOMALY_ALERTS', 'CAN_VIEW_COST_OPTIMIZATION_INSIGHTS'
    ]);
    RAISE NOTICE '✅ TEAM-ADMIN: % permissions', v_count;
END $$;

-- PROJECT-ADMIN (12 permissions)
DO $$
DECLARE v_role_id UUID; v_count INTEGER;
BEGIN
    SELECT id INTO v_role_id FROM phtnai_roles WHERE role_id = 'PROJECT-ADMIN';
    v_count := map_permissions_to_role(v_role_id, ARRAY[
        'CAN_VIEW_DASHBOARD', 'CAN_EDIT_DASHBOARD', 'CAN_MANAGE_DASHBOARD',
        'CAN_VIEW_AGENTS', 'CAN_EDIT_AGENTS', 'CAN_MANAGE_AGENTS',
        'CAN_VIEW_AGENTS_DEPLOYMENT', 'CAN_EDIT_AGENTS_DEPLOYMENT', 'CAN_MANAGE_AGENTS_DEPLOYMENT',
        'CAN_VIEW_FINOPS', 'CAN_VIEW_COST_OPTIMIZATION_INSIGHTS', 'CAN_VIEW_AUDIT_TRAILS'
    ]);
    RAISE NOTICE '✅ PROJECT-ADMIN: % permissions', v_count;
END $$;

-- AGENT-ARCHITECT (17 permissions)
DO $$
DECLARE v_role_id UUID; v_count INTEGER;
BEGIN
    SELECT id INTO v_role_id FROM phtnai_roles WHERE role_id = 'AGENT-ARCHITECT';
    v_count := map_permissions_to_role(v_role_id, ARRAY[
        'CAN_VIEW_DASHBOARD',
        'CAN_VIEW_AGENT_STUDIO_ACCESS', 'CAN_EDIT_AGENT_STUDIO_ACCESS', 'CAN_MANAGE_AGENT_STUDIO_ACCESS',
        'CAN_VIEW_AGENT_ORCHESTRATION', 'CAN_EDIT_AGENT_ORCHESTRATION', 'CAN_MANAGE_AGENT_ORCHESTRATION', 'CAN_SIMULATE_ORCHESTRATION',
        'CAN_VIEW_AGENTS_SANDBOX', 'CAN_EDIT_AGENTS_SANDBOX', 'CAN_MANAGE_AGENTS_SANDBOX',
        'CAN_VIEW_GLOBAL_AGENT_POLICIES', 'CAN_EDIT_GLOBAL_AGENT_POLICIES', 'CAN_MANAGE_GLOBAL_AGENT_POLICIES',
        'CAN_VIEW_AGENTS', 'CAN_VIEW_AGENTS_DEPLOYMENT', 'CAN_VIEW_AUDIT_TRAILS'
    ]);
    RAISE NOTICE '✅ AGENT-ARCHITECT: % permissions', v_count;
END $$;

-- AGENT-BUILDER (14 permissions)
DO $$
DECLARE v_role_id UUID; v_count INTEGER;
BEGIN
    SELECT id INTO v_role_id FROM phtnai_roles WHERE role_id = 'AGENT-BUILDER';
    v_count := map_permissions_to_role(v_role_id, ARRAY[
        'CAN_VIEW_DASHBOARD', 'CAN_EDIT_DASHBOARD',
        'CAN_VIEW_AGENTS', 'CAN_EDIT_AGENTS', 'CAN_MANAGE_AGENTS',
        'CAN_VIEW_AGENTS_DEPLOYMENT', 'CAN_EDIT_AGENTS_DEPLOYMENT', 'CAN_MANAGE_AGENTS_DEPLOYMENT',
        'CAN_VIEW_AGENTS_SANDBOX', 'CAN_EDIT_AGENTS_SANDBOX',
        'CAN_VIEW_AGENT_STUDIO_ACCESS',
        'CAN_VIEW_AGENT_ORCHESTRATION', 'CAN_SIMULATE_ORCHESTRATION',
        'CAN_VIEW_AUDIT_TRAILS'
    ]);
    RAISE NOTICE '✅ AGENT-BUILDER: % permissions', v_count;
END $$;

-- FINOPS-ACCOUNT-ADMIN (4 permissions)
DO $$
DECLARE v_role_id UUID; v_count INTEGER;
BEGIN
    SELECT id INTO v_role_id FROM phtnai_roles WHERE role_id = 'FINOPS-ACCOUNT-ADMIN';
    v_count := map_permissions_to_role(v_role_id, ARRAY[
        'CAN_VIEW_FINOPS', 'CAN_EDIT_FINOPS', 'CAN_MANAGE_FINOPS', 'CAN_VIEW_COST_OPTIMIZATION_INSIGHTS'
    ]);
    RAISE NOTICE '✅ FINOPS-ACCOUNT-ADMIN: % permissions', v_count;
END $$;

-- TECHOPS-OBSERVER-ADMIN (4 permissions)
DO $$
DECLARE v_role_id UUID; v_count INTEGER;
BEGIN
    SELECT id INTO v_role_id FROM phtnai_roles WHERE role_id = 'TECHOPS-OBSERVER-ADMIN';
    v_count := map_permissions_to_role(v_role_id, ARRAY[
        'CAN_VIEW_TECHOPS', 'CAN_EDIT_TECHOPS', 'CAN_MANAGE_TECHOPS', 'CAN_MANAGE_OBSERVABILITY_AUDIT_LOGS'
    ]);
    RAISE NOTICE '✅ TECHOPS-OBSERVER-ADMIN: % permissions', v_count;
END $$;

-- AIOPS-ADMIN (6 permissions)
DO $$
DECLARE v_role_id UUID; v_count INTEGER;
BEGIN
    SELECT id INTO v_role_id FROM phtnai_roles WHERE role_id = 'AIOPS-ADMIN';
    v_count := map_permissions_to_role(v_role_id, ARRAY[
        'CAN_VIEW_AIOPS', 'CAN_EDIT_AIOPS', 'CAN_MANAGE_AIOPS',
        'CAN_VIEW_ANOMALY_ALERTS', 'CAN_EDIT_ANOMALY_ALERTS', 'CAN_MANAGE_ANOMALY_ALERTS'
    ]);
    RAISE NOTICE '✅ AIOPS-ADMIN: % permissions', v_count;
END $$;

-- COMPLIANCE_OFFICER (7 permissions)
DO $$
DECLARE v_role_id UUID; v_count INTEGER;
BEGIN
    SELECT id INTO v_role_id FROM phtnai_roles WHERE role_id = 'COMPLIANCE_OFFICER';
    v_count := map_permissions_to_role(v_role_id, ARRAY[
        'CAN_VIEW_TENANT_COMPLIANCE_POLICIES', 'CAN_EDIT_TENANT_COMPLIANCE_POLICIES', 'CAN_MANAGE_TENANT_COMPLIANCE_POLICIES',
        'CAN_VIEW_DOMAIN_COMPLIANCE_POLICIES', 'CAN_VIEW_TEAM_COMPLIANCE_POLICIES',
        'CAN_VIEW_POLICY_ENFORCEMENT_LOGS', 'CAN_VIEW_AUDIT_TRAILS'
    ]);
    RAISE NOTICE '✅ COMPLIANCE_OFFICER: % permissions', v_count;
END $$;

-- PRODUCT_OWNER (5 permissions)
DO $$
DECLARE v_role_id UUID; v_count INTEGER;
BEGIN
    SELECT id INTO v_role_id FROM phtnai_roles WHERE role_id = 'PRODUCT_OWNER';
    v_count := map_permissions_to_role(v_role_id, ARRAY[
        'CAN_VIEW_DASHBOARD', 'CAN_EDIT_DASHBOARD',
        'CAN_VIEW_AGENTS', 'CAN_VIEW_AGENTS_DEPLOYMENT',
        'CAN_VIEW_AUDIT_TRAILS'
    ]);
    RAISE NOTICE '✅ PRODUCT_OWNER: % permissions', v_count;
END $$;

-- Cleanup helper function
DROP FUNCTION IF EXISTS map_permissions_to_role(UUID, TEXT[]);

\echo '✅ Part 1 Complete: All role-permission mappings created';
\echo '';

-- =============================================================================
-- PART 2: CREATE DOMAINS
-- =============================================================================

\echo '========================================';
\echo 'PART 2: Creating Additional Domains';
\echo '========================================';

-- Engineering Domain
INSERT INTO phtnai_domain (
    id, domain_id, tenant_group_id, tenant_id,
    name, display_name, description,
    domain_type, category, subcategory,
    max_teams, max_users, max_projects,
    budget_allocation, status, lifecycle_stage,
    created_by
) VALUES (
    gen_random_uuid(), 'ENGINEERING',
    '00000000-0000-0000-0000-000000000001'::uuid,
    '00000000-0000-0000-0000-000000000002'::uuid,
    'Engineering', 'Engineering Department',
    'Software development and engineering operations',
    'TECHNICAL', 'Engineering', 'Software Development',
    20, 150, 100, 5000000.00, 'ACTIVE', 'OPERATIONAL',
    '00000000-0000-0000-0000-000000000005'::uuid
);

-- Sales Domain
INSERT INTO phtnai_domain (
    id, domain_id, tenant_group_id, tenant_id,
    name, display_name, description,
    domain_type, category, subcategory,
    max_teams, max_users, max_projects,
    budget_allocation, status, lifecycle_stage,
    created_by
) VALUES (
    gen_random_uuid(), 'SALES',
    '00000000-0000-0000-0000-000000000001'::uuid,
    '00000000-0000-0000-0000-000000000002'::uuid,
    'Sales', 'Sales Department',
    'Sales and business development operations',
    'BUSINESS', 'Sales', 'Business Development',
    10, 80, 50, 3000000.00, 'ACTIVE', 'OPERATIONAL',
    '00000000-0000-0000-0000-000000000005'::uuid
);

-- Finance Domain
INSERT INTO phtnai_domain (
    id, domain_id, tenant_group_id, tenant_id,
    name, display_name, description,
    domain_type, category, subcategory,
    max_teams, max_users, max_projects,
    budget_allocation, status, lifecycle_stage,
    created_by
) VALUES (
    gen_random_uuid(), 'FINANCE',
    '00000000-0000-0000-0000-000000000001'::uuid,
    '00000000-0000-0000-0000-000000000002'::uuid,
    'Finance', 'Finance Department',
    'Financial operations and accounting',
    'BUSINESS', 'Finance', 'Accounting & Financial Planning',
    5, 40, 30, 2000000.00, 'ACTIVE', 'OPERATIONAL',
    '00000000-0000-0000-0000-000000000005'::uuid
);

\echo '✅ Part 2 Complete: 3 domains created (Engineering, Sales, Finance)';
\echo '';

-- =============================================================================
-- PART 3: CREATE TEAMS
-- =============================================================================

\echo '========================================';
\echo 'PART 3: Creating Teams';
\echo '========================================';

-- Engineering Teams
INSERT INTO phtnai_team (id, team_id, tenant_group_id, tenant_id, domain_id, name, display_name, description, team_type, specialty, max_members, max_projects, project_methodology, budget_allocation, status, created_by)
VALUES
(gen_random_uuid(), 'ENG-BACKEND', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'Backend Engineering', 'Backend Development Team', 'Backend API and microservices development', 'FUNCTIONAL', 'Backend Development', 15, 25, 'AGILE', 1500000.00, 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid),
(gen_random_uuid(), 'ENG-FRONTEND', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'Frontend Engineering', 'Frontend Development Team', 'Frontend UI/UX development', 'FUNCTIONAL', 'Frontend Development', 12, 20, 'AGILE', 1200000.00, 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid),
(gen_random_uuid(), 'ENG-DEVOPS', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DevOps', 'DevOps & Infrastructure Team', 'Infrastructure, deployment, and operations', 'FUNCTIONAL', 'DevOps & SRE', 10, 15, 'KANBAN', 1000000.00, 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid),
(gen_random_uuid(), 'ENG-AIML', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'AI/ML Engineering', 'AI & Machine Learning Team', 'AI agent development and ML operations', 'FUNCTIONAL', 'AI & Machine Learning', 15, 30, 'SCRUM', 2000000.00, 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- Sales Teams
INSERT INTO phtnai_team (id, team_id, tenant_group_id, tenant_id, domain_id, name, display_name, description, team_type, specialty, max_members, max_projects, project_methodology, budget_allocation, status, created_by)
VALUES
(gen_random_uuid(), 'SALES-ENTERPRISE', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'SALES'), 'Enterprise Sales', 'Enterprise Sales Team', 'Enterprise and strategic accounts', 'FUNCTIONAL', 'Enterprise Sales', 20, 40, 'KANBAN', 1500000.00, 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid),
(gen_random_uuid(), 'SALES-SMB', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'SALES'), 'SMB Sales', 'Small & Medium Business Sales Team', 'SMB and mid-market sales', 'FUNCTIONAL', 'SMB Sales', 15, 30, 'KANBAN', 1000000.00, 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- Finance Teams
INSERT INTO phtnai_team (id, team_id, tenant_group_id, tenant_id, domain_id, name, display_name, description, team_type, specialty, max_members, max_projects, project_methodology, budget_allocation, status, created_by)
VALUES
(gen_random_uuid(), 'FIN-ACCOUNTING', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'FINANCE'), 'Accounting', 'Accounting Team', 'Financial accounting and reporting', 'FUNCTIONAL', 'Accounting', 10, 15, 'WATERFALL', 800000.00, 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid),
(gen_random_uuid(), 'FIN-FINOPS', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'FINANCE'), 'FinOps', 'Financial Operations Team', 'Cloud cost optimization and financial operations', 'FUNCTIONAL', 'FinOps & Cost Management', 8, 20, 'AGILE', 600000.00, 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

\echo '✅ Part 3 Complete: 8 teams created';
\echo '';

-- =============================================================================
-- PART 4: CREATE USERS WITH ROLE ASSIGNMENTS
-- =============================================================================

\echo '========================================';
\echo 'PART 4: Creating Users and Role Assignments';
\echo '========================================';

-- Tenant Group Admin
INSERT INTO phtnai_users (id, user_id, username, email, password_hash, first_name, last_name, display_name, job_title, tenant_group_id, tenant_id, domain_id, primary_team_id, employee_id, employment_type, user_type, status, created_by)
VALUES (gen_random_uuid(), 'TG-ADMIN-001', 'tg_admin', 'tg.admin@phtn.ai', '$2b$12$a4IiqPHUbdGCKzeBIpS24.IZQU03n70GDR3CP2YtSayqgsdc24LGW', 'Thomas', 'Group', 'Thomas Group', 'Tenant Group Administrator', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, '00000000-0000-0000-0000-000000000003'::uuid, '00000000-0000-0000-0000-000000000004'::uuid, 'EMP-TG-001', 'FULL_TIME', 'ADMIN', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);
INSERT INTO phtnai_users_roles (user_id, role_id, tenant_group_id, tenant_id, domain_id, assignment_type, status, created_by) VALUES ((SELECT id FROM phtnai_users WHERE username = 'tg_admin'), (SELECT id FROM phtnai_roles WHERE role_id = 'TENANT-PLATFORM-ADMIN'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, '00000000-0000-0000-0000-000000000003'::uuid, 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- Tenant Admin
INSERT INTO phtnai_users (id, user_id, username, email, password_hash, first_name, last_name, display_name, job_title, tenant_group_id, tenant_id, domain_id, primary_team_id, employee_id, employment_type, user_type, status, created_by)
VALUES (gen_random_uuid(), 'T-ADMIN-001', 'tenant_admin', 'tenant.admin@phtn.ai', '$2b$12$oQAo5fn.Xh9JZbj.ecrvgezHafxvgYX5VSdZ3lnuAOdPHI1CKw7rG', 'Teresa', 'Nguyen', 'Teresa Nguyen', 'Tenant Administrator', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, '00000000-0000-0000-0000-000000000003'::uuid, '00000000-0000-0000-0000-000000000004'::uuid, 'EMP-T-001', 'FULL_TIME', 'ADMIN', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);
INSERT INTO phtnai_users_roles (user_id, role_id, tenant_group_id, tenant_id, domain_id, assignment_type, status, created_by) VALUES ((SELECT id FROM phtnai_users WHERE username = 'tenant_admin'), (SELECT id FROM phtnai_roles WHERE role_id = 'TENANT-ADMIN'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, '00000000-0000-0000-0000-000000000003'::uuid, 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- Engineering Domain Admin
INSERT INTO phtnai_users (id, user_id, username, email, password_hash, first_name, last_name, display_name, job_title, tenant_group_id, tenant_id, domain_id, primary_team_id, employee_id, employment_type, user_type, status, created_by)
VALUES (gen_random_uuid(), 'ENG-ADMIN-001', 'eng_admin', 'eng.admin@phtn.ai', '$2b$12$kR.Uk8Lngzkleosi0h3xCe5nWCp6vxWRmweToSIcGaYHNgKij4x6G', 'Emma', 'Johnson', 'Emma Johnson', 'VP Engineering', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), (SELECT id FROM phtnai_team WHERE team_id = 'ENG-BACKEND'), 'EMP-ENG-001', 'FULL_TIME', 'EMPLOYEE', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);
INSERT INTO phtnai_users_roles (user_id, role_id, tenant_group_id, tenant_id, domain_id, assignment_type, status, created_by) VALUES ((SELECT id FROM phtnai_users WHERE username = 'eng_admin'), (SELECT id FROM phtnai_roles WHERE role_id = 'DOMAIN-ADMIN'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- Sales Domain Admin
INSERT INTO phtnai_users (id, user_id, username, email, password_hash, first_name, last_name, display_name, job_title, tenant_group_id, tenant_id, domain_id, primary_team_id, employee_id, employment_type, user_type, status, created_by)
VALUES (gen_random_uuid(), 'SALES-ADMIN-001', 'sales_admin', 'sales.admin@phtn.ai', '$2b$12$LlFXbkD0kjDvLJfH5h39Ieqvw5Kmq/X3QJLiLgDyyi2VhGw49KJTa', 'Sarah', 'Martinez', 'Sarah Martinez', 'VP Sales', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'SALES'), (SELECT id FROM phtnai_team WHERE team_id = 'SALES-ENTERPRISE'), 'EMP-SALES-001', 'FULL_TIME', 'EMPLOYEE', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);
INSERT INTO phtnai_users_roles (user_id, role_id, tenant_group_id, tenant_id, domain_id, assignment_type, status, created_by) VALUES ((SELECT id FROM phtnai_users WHERE username = 'sales_admin'), (SELECT id FROM phtnai_roles WHERE role_id = 'DOMAIN-ADMIN'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'SALES'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- Finance Domain Admin (2 roles)
INSERT INTO phtnai_users (id, user_id, username, email, password_hash, first_name, last_name, display_name, job_title, tenant_group_id, tenant_id, domain_id, primary_team_id, employee_id, employment_type, user_type, status, created_by)
VALUES (gen_random_uuid(), 'FIN-ADMIN-001', 'fin_admin', 'fin.admin@phtn.ai', '$2b$12$Fz0lcnvGs.E4LMgtWPSh9ONLoSF3rq1W7lpBjitwpVaxksbP.wIAW', 'Frank', 'Chen', 'Frank Chen', 'VP Finance & CFO', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'FINANCE'), (SELECT id FROM phtnai_team WHERE team_id = 'FIN-ACCOUNTING'), 'EMP-FIN-001', 'FULL_TIME', 'EMPLOYEE', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);
INSERT INTO phtnai_users_roles (user_id, role_id, tenant_group_id, tenant_id, domain_id, assignment_type, status, created_by) VALUES 
    ((SELECT id FROM phtnai_users WHERE username = 'fin_admin'), (SELECT id FROM phtnai_roles WHERE role_id = 'DOMAIN-ADMIN'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'FINANCE'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid),
    ((SELECT id FROM phtnai_users WHERE username = 'fin_admin'), (SELECT id FROM phtnai_roles WHERE role_id = 'FINOPS-ACCOUNT-ADMIN'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'FINANCE'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- Backend Team Lead
INSERT INTO phtnai_users (id, user_id, username, email, password_hash, first_name, last_name, display_name, job_title, tenant_group_id, tenant_id, domain_id, primary_team_id, employee_id, employment_type, user_type, status, created_by)
VALUES (gen_random_uuid(), 'BACKEND-LEAD-001', 'backend_lead', 'backend.lead@phtn.ai', '$2b$12$rYcRphSq00ZRkQ/r.13EtumUW169s43yMCl9sgwlUyZzsqgobKSli', 'Brian', 'Kumar', 'Brian Kumar', 'Backend Team Lead', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), (SELECT id FROM phtnai_team WHERE team_id = 'ENG-BACKEND'), 'EMP-BACK-001', 'FULL_TIME', 'EMPLOYEE', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);
INSERT INTO phtnai_users_roles (user_id, role_id, tenant_group_id, tenant_id, domain_id, assignment_type, status, created_by) VALUES ((SELECT id FROM phtnai_users WHERE username = 'backend_lead'), (SELECT id FROM phtnai_roles WHERE role_id = 'TEAM-ADMIN'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- Frontend Team Lead
INSERT INTO phtnai_users (id, user_id, username, email, password_hash, first_name, last_name, display_name, job_title, tenant_group_id, tenant_id, domain_id, primary_team_id, employee_id, employment_type, user_type, status, created_by)
VALUES (gen_random_uuid(), 'FRONTEND-LEAD-001', 'frontend_lead', 'frontend.lead@phtn.ai', '$2b$12$GlkJ/KTbc.sH37hPjhB0HOBaZMxuRlLA8ToxKsGnX7lDTk1EZVpXC', 'Fiona', 'Williams', 'Fiona Williams', 'Frontend Team Lead', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), (SELECT id FROM phtnai_team WHERE team_id = 'ENG-FRONTEND'), 'EMP-FRONT-001', 'FULL_TIME', 'EMPLOYEE', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);
INSERT INTO phtnai_users_roles (user_id, role_id, tenant_group_id, tenant_id, domain_id, assignment_type, status, created_by) VALUES ((SELECT id FROM phtnai_users WHERE username = 'frontend_lead'), (SELECT id FROM phtnai_roles WHERE role_id = 'TEAM-ADMIN'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- AI/ML Team Lead (2 roles)
INSERT INTO phtnai_users (id, user_id, username, email, password_hash, first_name, last_name, display_name, job_title, tenant_group_id, tenant_id, domain_id, primary_team_id, employee_id, employment_type, user_type, status, created_by)
VALUES (gen_random_uuid(), 'AIML-LEAD-001', 'aiml_lead', 'aiml.lead@phtn.ai', '$2b$12$MKtHQNCfuWG1zksIXnV97u7hLMr8tSRxIOdcXT6RGBdKhhp2NZbmC', 'Alice', 'Zhang', 'Alice Zhang', 'AI/ML Team Lead & Chief AI Architect', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), (SELECT id FROM phtnai_team WHERE team_id = 'ENG-AIML'), 'EMP-AIML-001', 'FULL_TIME', 'EMPLOYEE', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);
INSERT INTO phtnai_users_roles (user_id, role_id, tenant_group_id, tenant_id, domain_id, assignment_type, status, created_by) VALUES 
    ((SELECT id FROM phtnai_users WHERE username = 'aiml_lead'), (SELECT id FROM phtnai_roles WHERE role_id = 'TEAM-ADMIN'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid),
    ((SELECT id FROM phtnai_users WHERE username = 'aiml_lead'), (SELECT id FROM phtnai_roles WHERE role_id = 'AGENT-ARCHITECT'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- Backend Developer 1
INSERT INTO phtnai_users (id, user_id, username, email, password_hash, first_name, last_name, display_name, job_title, tenant_group_id, tenant_id, domain_id, primary_team_id, employee_id, employment_type, user_type, status, created_by)
VALUES (gen_random_uuid(), 'BACKEND-DEV-001', 'backend_dev1', 'john.developer@phtn.ai', '$2b$12$iVOsiM50gEPViHmrP7N6kOzERHr9odQLK7CKlDl56NEnWpvUt5x9e', 'John', 'Smith', 'John Smith', 'Senior Backend Developer', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), (SELECT id FROM phtnai_team WHERE team_id = 'ENG-BACKEND'), 'EMP-BACK-002', 'FULL_TIME', 'EMPLOYEE', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);
INSERT INTO phtnai_users_roles (user_id, role_id, tenant_group_id, tenant_id, domain_id, assignment_type, status, created_by) VALUES ((SELECT id FROM phtnai_users WHERE username = 'backend_dev1'), (SELECT id FROM phtnai_roles WHERE role_id = 'AGENT-BUILDER'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- Backend Developer 2 (2 roles)
INSERT INTO phtnai_users (id, user_id, username, email, password_hash, first_name, last_name, display_name, job_title, tenant_group_id, tenant_id, domain_id, primary_team_id, employee_id, employment_type, user_type, status, created_by)
VALUES (gen_random_uuid(), 'BACKEND-DEV-002', 'backend_dev2', 'jane.developer@phtn.ai', '$2b$12$.rDoqIvBls6vfVSPUQ7aluaRY4Q6BFdoIli3k/PJg7R.NvdxcigqK', 'Jane', 'Doe', 'Jane Doe', 'Backend Developer & Project Manager', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), (SELECT id FROM phtnai_team WHERE team_id = 'ENG-BACKEND'), 'EMP-BACK-003', 'FULL_TIME', 'EMPLOYEE', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);
INSERT INTO phtnai_users_roles (user_id, role_id, tenant_group_id, tenant_id, domain_id, assignment_type, status, created_by) VALUES 
    ((SELECT id FROM phtnai_users WHERE username = 'backend_dev2'), (SELECT id FROM phtnai_roles WHERE role_id = 'PROJECT-ADMIN'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid),
    ((SELECT id FROM phtnai_users WHERE username = 'backend_dev2'), (SELECT id FROM phtnai_roles WHERE role_id = 'AGENT-BUILDER'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- Frontend Developer
INSERT INTO phtnai_users (id, user_id, username, email, password_hash, first_name, last_name, display_name, job_title, tenant_group_id, tenant_id, domain_id, primary_team_id, employee_id, employment_type, user_type, status, created_by)
VALUES (gen_random_uuid(), 'FRONTEND-DEV-001', 'frontend_dev1', 'mike.frontend@phtn.ai', '$2b$12$SIj2vMJMXiQnBfUOMH1MP.w7SbwItycwst5/7nYukBiTW52dkDcLG', 'Mike', 'Wilson', 'Mike Wilson', 'Senior Frontend Developer', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), (SELECT id FROM phtnai_team WHERE team_id = 'ENG-FRONTEND'), 'EMP-FRONT-002', 'FULL_TIME', 'EMPLOYEE', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);
INSERT INTO phtnai_users_roles (user_id, role_id, tenant_group_id, tenant_id, domain_id, assignment_type, status, created_by) VALUES ((SELECT id FROM phtnai_users WHERE username = 'frontend_dev1'), (SELECT id FROM phtnai_roles WHERE role_id = 'AGENT-BUILDER'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- DevOps Engineer (2 roles)
INSERT INTO phtnai_users (id, user_id, username, email, password_hash, first_name, last_name, display_name, job_title, tenant_group_id, tenant_id, domain_id, primary_team_id, employee_id, employment_type, user_type, status, created_by)
VALUES (gen_random_uuid(), 'DEVOPS-ENG-001', 'devops_eng1', 'david.devops@phtn.ai', '$2b$12$3mrxrzd4vpPgE47VJCQ3KOo6nV8tI3u80KV0GDNhMGn7MEELsvuSq', 'David', 'Garcia', 'David Garcia', 'Senior DevOps Engineer', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), (SELECT id FROM phtnai_team WHERE team_id = 'ENG-DEVOPS'), 'EMP-DEVOPS-001', 'FULL_TIME', 'EMPLOYEE', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);
INSERT INTO phtnai_users_roles (user_id, role_id, tenant_group_id, tenant_id, domain_id, assignment_type, status, created_by) VALUES 
    ((SELECT id FROM phtnai_users WHERE username = 'devops_eng1'), (SELECT id FROM phtnai_roles WHERE role_id = 'TECHOPS-OBSERVER-ADMIN'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid),
    ((SELECT id FROM phtnai_users WHERE username = 'devops_eng1'), (SELECT id FROM phtnai_roles WHERE role_id = 'AIOPS-ADMIN'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- AI/ML Engineer (2 roles)
INSERT INTO phtnai_users (id, user_id, username, email, password_hash, first_name, last_name, display_name, job_title, tenant_group_id, tenant_id, domain_id, primary_team_id, employee_id, employment_type, user_type, status, created_by)
VALUES (gen_random_uuid(), 'AIML-ENG-001', 'aiml_engineer1', 'sophia.aiml@phtn.ai', '$2b$12$Qq4C62D4U6AAwA4.xH3O5uk/nfqByFoSrpueuqK7TBMQRUT6eeeOi', 'Sophia', 'Lee', 'Sophia Lee', 'Senior AI/ML Engineer', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), (SELECT id FROM phtnai_team WHERE team_id = 'ENG-AIML'), 'EMP-AIML-002', 'FULL_TIME', 'EMPLOYEE', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);
INSERT INTO phtnai_users_roles (user_id, role_id, tenant_group_id, tenant_id, domain_id, assignment_type, status, created_by) VALUES 
    ((SELECT id FROM phtnai_users WHERE username = 'aiml_engineer1'), (SELECT id FROM phtnai_roles WHERE role_id = 'AGENT-ARCHITECT'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid),
    ((SELECT id FROM phtnai_users WHERE username = 'aiml_engineer1'), (SELECT id FROM phtnai_roles WHERE role_id = 'AGENT-BUILDER'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- Product Owner (2 roles)
INSERT INTO phtnai_users (id, user_id, username, email, password_hash, first_name, last_name, display_name, job_title, tenant_group_id, tenant_id, domain_id, primary_team_id, employee_id, employment_type, user_type, status, created_by)
VALUES (gen_random_uuid(), 'PRODUCT-OWNER-001', 'product_owner1', 'rachel.product@phtn.ai', '$2b$12$VUBRYl1pdVV0uV9mMzDVFu9ot5MQ4/6Mo1QBSCAqDPEWPP5t/LqMm', 'Rachel', 'Brown', 'Rachel Brown', 'Product Owner', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), (SELECT id FROM phtnai_team WHERE team_id = 'ENG-BACKEND'), 'EMP-PROD-001', 'FULL_TIME', 'EMPLOYEE', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);
INSERT INTO phtnai_users_roles (user_id, role_id, tenant_group_id, tenant_id, domain_id, assignment_type, status, created_by) VALUES 
    ((SELECT id FROM phtnai_users WHERE username = 'product_owner1'), (SELECT id FROM phtnai_roles WHERE role_id = 'PRODUCT_OWNER'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid),
    ((SELECT id FROM phtnai_users WHERE username = 'product_owner1'), (SELECT id FROM phtnai_roles WHERE role_id = 'PROJECT-ADMIN'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, (SELECT id FROM phtnai_domain WHERE domain_id = 'ENGINEERING'), 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

-- Compliance Officer
INSERT INTO phtnai_users (id, user_id, username, email, password_hash, first_name, last_name, display_name, job_title, tenant_group_id, tenant_id, domain_id, primary_team_id, employee_id, employment_type, user_type, status, created_by)
VALUES (gen_random_uuid(), 'COMPLIANCE-001', 'compliance_officer', 'chris.compliance@phtn.ai', '$2b$12$LlFXbkD0kjDvLJfH5h39Ieqvw5Kmq/X3QJLiLgDyyi2VhGw49KJTa', 'Chris', 'Thompson', 'Chris Thompson', 'Chief Compliance Officer', '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, '00000000-0000-0000-0000-000000000003'::uuid, '00000000-0000-0000-0000-000000000004'::uuid, 'EMP-COMP-001', 'FULL_TIME', 'EMPLOYEE', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);
INSERT INTO phtnai_users_roles (user_id, role_id, tenant_group_id, tenant_id, domain_id, assignment_type, status, created_by) VALUES ((SELECT id FROM phtnai_users WHERE username = 'compliance_officer'), (SELECT id FROM phtnai_roles WHERE role_id = 'COMPLIANCE_OFFICER'), '00000000-0000-0000-0000-000000000001'::uuid, '00000000-0000-0000-0000-000000000002'::uuid, '00000000-0000-0000-0000-000000000003'::uuid, 'DIRECT', 'ACTIVE', '00000000-0000-0000-0000-000000000005'::uuid);

\echo '✅ Part 4 Complete: All users and role assignments created';
\echo '';

-- =============================================================================
-- FINAL VERIFICATION
-- =============================================================================

\echo '========================================';
\echo 'FINAL VERIFICATION';
\echo '========================================';

DO $$
DECLARE
    v_total_domains INTEGER;
    v_total_teams INTEGER;
    v_total_users INTEGER;
    v_total_role_assignments INTEGER;
    v_total_role_perm_mappings INTEGER;
BEGIN
    SELECT COUNT(*) INTO v_total_domains FROM phtnai_domain WHERE is_deleted = FALSE;
    SELECT COUNT(*) INTO v_total_teams FROM phtnai_team WHERE is_deleted = FALSE;
    SELECT COUNT(*) INTO v_total_users FROM phtnai_users WHERE is_deleted = FALSE;
    SELECT COUNT(*) INTO v_total_role_assignments FROM phtnai_users_roles WHERE is_deleted = FALSE AND status = 'ACTIVE';
    SELECT COUNT(*) INTO v_total_role_perm_mappings FROM phtnai_roles_permissions WHERE is_deleted = FALSE AND status = 'ACTIVE';
    
    RAISE NOTICE '';
    RAISE NOTICE '📊 COMPLETE POPULATION SUMMARY';
    RAISE NOTICE '===============================';
    RAISE NOTICE '✓ Total Domains:              %', v_total_domains;
    RAISE NOTICE '✓ Total Teams:                %', v_total_teams;
    RAISE NOTICE '✓ Total Users:                %', v_total_users;
    RAISE NOTICE '✓ Total User-Role Assignments: %', v_total_role_assignments;
    RAISE NOTICE '✓ Total Role-Perm Mappings:   %', v_total_role_perm_mappings;
    RAISE NOTICE '';
    RAISE NOTICE '========================================';
    RAISE NOTICE '✅ COMPLETE HIERARCHICAL POPULATION SUCCESS!';
    RAISE NOTICE '========================================';
    RAISE NOTICE '';
    RAISE NOTICE '📝 Next Steps:';
    RAISE NOTICE '1. Review credentials in HIERARCHICAL_USERS_GUIDE.md';
    RAISE NOTICE '2. Test login for each user type';
    RAISE NOTICE '3. Verify permissions at API endpoints';
    RAISE NOTICE '';
END $$;

