-- =============================================================================
-- Pre-populate: Projects
-- Single development project for PHTN Platform
-- File: 006_pp_phtnai_projects.sql
-- Version: 1.0 (Idempotent)
-- =============================================================================

-- Delete existing project to ensure clean insert (idempotent)
DELETE FROM phtnai_projects 
WHERE id = '00000000-0000-0000-0000-000000000006'::uuid;

-- Insert PHTN Platform Core Development Project
INSERT INTO phtnai_projects (
    id, 
    project_id, 
    tenant_group_id, 
    tenant_id, 
    domain_id, 
    primary_team_id,
    project_manager_id, 
    project_owner_id, 
    tech_lead_id,
    name, 
    display_name, 
    description, 
    project_code,
    project_type, 
    category, 
    subcategory, 
    priority,
    methodology, 
    sprint_duration_weeks, 
    status, 
    progress_percentage, 
    health_status,
    created_by
) VALUES (
    '00000000-0000-0000-0000-000000000006'::uuid,
    'PHTN-PLATFORM-CORE',
    '00000000-0000-0000-0000-000000000001'::uuid,  -- PHTN tenant group
    '00000000-0000-0000-0000-000000000002'::uuid,  -- PHTN AI Platform tenant
    '00000000-0000-0000-0000-000000000003'::uuid,  -- Engineering domain
    '00000000-0000-0000-0000-000000000004'::uuid,  -- AI/ML Team
    '00000000-0000-0000-0000-000000000005'::uuid,  -- superadmin as PM
    '00000000-0000-0000-0000-000000000005'::uuid,  -- superadmin as owner
    '00000000-0000-0000-0000-000000000005'::uuid,  -- superadmin as tech lead
    'PHTN Platform Core',
    'PHTN AI Platform Core Development',
    'Core development project for PHTN AI Platform',
    'PHTN-CORE',
    'DEVELOPMENT',
    'AI Platform',
    'Core Platform Development',
    'CRITICAL',
    'AGILE',
    2,                                              -- 2-week sprints
    'ACTIVE',
    15.00,                                          -- 15% progress
    'GREEN',
    '00000000-0000-0000-0000-000000000005'::uuid   -- created by superadmin
);

-- Verification
DO $$
DECLARE
    project_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO project_count 
    FROM phtnai_projects 
    WHERE project_id = 'PHTN-PLATFORM-CORE' AND is_deleted = FALSE;
    
    IF project_count > 0 THEN
        RAISE NOTICE '  ✓ Project created: PHTN Platform Core (%)%', project_count, CASE WHEN project_count = 1 THEN '' ELSE ' - WARNING: Multiple records found!' END;
    ELSE
        RAISE EXCEPTION 'Failed to create project: PHTN-PLATFORM-CORE';
    END IF;
END $$;
