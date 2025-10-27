-- =============================================================================
-- PHTN AI Platform - Pre-populate Default Team
-- Database: phtnai-platform-db
-- Essential system data - Default "IT" team under Product domain
-- Created: 2025-10-09
-- =============================================================================

\echo 'Creating default IT team...';

-- Insert default IT team
INSERT INTO phtnai_team (
    id,
    team_id,
    tenant_group_id,
    tenant_id,
    domain_id,
    name,
    display_name,
    description,
    team_type,
    team_size_category,
    specialty,
    parent_team_id,
    team_level,
    team_lead_user_id,
    manager_user_id,
    scrum_master_user_id,
    primary_email,
    slack_channel,
    teams_channel,
    wiki_url,
    primary_location,
    timezone,
    work_arrangement,
    max_members,
    max_projects,
    max_agents,
    team_settings,
    collaboration_tools,
    meeting_preferences,
    core_skills,
    technologies,
    certifications,
    performance_metrics,
    kpi_targets,
    success_criteria,
    allowed_agent_types,
    team_agent_config,
    ai_tool_preferences,
    project_methodology,
    sprint_duration_weeks,
    workflow_settings,
    budget_allocation,
    cost_center,
    resource_allocation,
    security_clearance_level,
    access_policies,
    data_access_rules,
    external_collaborators,
    communication_protocols,
    escalation_procedures,
    status,
    formation_date,
    created_by
) VALUES (
    '00000000-0000-0000-0000-000000000004'::uuid,  -- Fixed UUID for system team
    'IT',                                           -- Business identifier as specified
    '00000000-0000-0000-0000-000000000001'::uuid,  -- Reference to PHTN GROUP
    '00000000-0000-0000-0000-000000000002'::uuid,  -- Reference to PHTN tenant
    '00000000-0000-0000-0000-000000000003'::uuid,  -- Reference to Product domain
    'IT',                                           -- Name as specified
    'IT Team - Platform Engineering & Operations', -- Display name
    'Default IT team responsible for PHTN AI Platform infrastructure, development, operations, and technical support',
    'FUNCTIONAL',                                   -- Team type
    'MEDIUM',                                       -- Team size category (9-15 people)
    'Platform Engineering & DevOps',               -- Specialty
    NULL,                                          -- No parent team (top-level)
    1,                                             -- Top level team
    NULL,                                          -- Team lead (will be set when admin user is created)
    NULL,                                          -- Manager (will be set when admin user is created)
    NULL,                                          -- Scrum master (will be set later)
    'it-team@phtn.com',                           -- Primary email
    '#it-team',                                    -- Slack channel
    'IT Team - PHTN Platform',                    -- Teams channel
    'https://wiki.phtn.com/teams/it',             -- Wiki URL
    'San Francisco, CA',                          -- Primary location
    'UTC',                                         -- Timezone
    'HYBRID',                                      -- Work arrangement
    15,                                            -- Max members
    50,                                            -- Max projects
    25,                                            -- Max agents
    '{
        "daily_standups": true,
        "sprint_planning": true,
        "retrospectives": true,
        "code_reviews_required": true,
        "pair_programming": true,
        "documentation_required": true,
        "testing_mandatory": true,
        "deployment_automation": true,
        "monitoring_alerts": true,
        "incident_response": true
    }'::jsonb,                                     -- Team settings
    '{
        "version_control": "GitHub",
        "project_management": "Jira",
        "communication": "Slack",
        "documentation": "Confluence",
        "ci_cd": "GitHub Actions",
        "monitoring": "DataDog",
        "containerization": "Docker",
        "orchestration": "Kubernetes",
        "cloud_platform": "AWS"
    }'::jsonb,                                     -- Collaboration tools
    '{
        "daily_standup": "09:00 UTC",
        "sprint_planning": "Monday 14:00 UTC",
        "sprint_review": "Friday 15:00 UTC",
        "retrospective": "Friday 16:00 UTC",
        "team_meeting": "Wednesday 15:00 UTC",
        "office_hours": "08:00-18:00 UTC",
        "on_call_rotation": "weekly"
    }'::jsonb,                                     -- Meeting preferences
    '["software_engineering", "devops", "cloud_architecture", "system_administration", "database_management", "security", "monitoring", "automation", "ai_platform_development"]'::jsonb, -- Core skills
    '["Python", "JavaScript", "TypeScript", "Go", "Rust", "PostgreSQL", "Redis", "Docker", "Kubernetes", "AWS", "Terraform", "Ansible", "Prometheus", "Grafana", "FastAPI", "React"]'::jsonb, -- Technologies
    '["AWS Solutions Architect", "Kubernetes Administrator", "Docker Certified", "Terraform Associate", "Security+", "Agile Certified"]'::jsonb, -- Certifications
    '{
        "deployment_frequency": "daily",
        "lead_time_hours": 4,
        "mttr_minutes": 15,
        "change_failure_rate": 0.05,
        "availability_percent": 99.9,
        "code_coverage_percent": 85
    }'::jsonb,                                     -- Performance metrics
    '{
        "sprint_velocity": 50,
        "bug_resolution_days": 2,
        "feature_delivery_weeks": 2,
        "customer_satisfaction": 4.5,
        "team_satisfaction": 4.0,
        "knowledge_sharing_sessions": 4
    }'::jsonb,                                     -- KPI targets
    '{
        "platform_stability": "99.9% uptime",
        "deployment_success": "95% first-time success",
        "incident_response": "< 15 min MTTR",
        "feature_velocity": "2-week delivery cycles",
        "code_quality": "85% test coverage",
        "security_compliance": "100% security scans"
    }'::jsonb,                                     -- Success criteria
    '["development_agent", "testing_agent", "deployment_agent", "monitoring_agent", "security_agent", "documentation_agent"]'::jsonb, -- Allowed agent types
    '{
        "default_timeout": 300,
        "max_memory_gb": 16,
        "max_cpu_cores": 8,
        "auto_scaling": true,
        "logging_level": "INFO",
        "metrics_enabled": true,
        "security_scanning": true
    }'::jsonb,                                     -- Team agent config
    '{
        "code_generation": ["GitHub Copilot", "Cursor", "Tabnine"],
        "documentation": ["Notion AI", "GitBook AI"],
        "testing": ["TestGPT", "AI Test Generator"],
        "monitoring": ["AI Anomaly Detection", "Predictive Analytics"],
        "deployment": ["AI Release Notes", "Automated Rollback"]
    }'::jsonb,                                     -- AI tool preferences
    'AGILE',                                       -- Project methodology
    2,                                             -- Sprint duration (2 weeks)
    '{
        "kanban_board": true,
        "automated_workflows": true,
        "branch_protection": true,
        "pr_templates": true,
        "issue_templates": true,
        "automated_testing": true,
        "deployment_gates": true,
        "rollback_procedures": true
    }'::jsonb,                                     -- Workflow settings
    2000000.00,                                    -- Budget allocation ($2M)
    'IT-PLATFORM-001',                            -- Cost center
    '{
        "senior_engineers": 4,
        "mid_engineers": 6,
        "junior_engineers": 3,
        "devops_specialists": 2,
        "cloud_architects": 1,
        "security_engineers": 1,
        "qa_engineers": 2
    }'::jsonb,                                     -- Resource allocation
    'ELEVATED',                                    -- Security clearance level
    '{
        "production_access": "senior_only",
        "database_access": "approved_users",
        "secrets_access": "team_leads",
        "deployment_access": "certified_users",
        "monitoring_access": "all_members"
    }'::jsonb,                                     -- Access policies
    '{
        "customer_data": "restricted",
        "financial_data": "no_access",
        "system_logs": "full_access",
        "application_data": "full_access",
        "infrastructure_data": "full_access"
    }'::jsonb,                                     -- Data access rules
    '[]'::jsonb,                                   -- No external collaborators initially
    '{
        "escalation_path": ["team_lead", "domain_owner", "tenant_admin"],
        "incident_communication": "slack_first",
        "status_updates": "daily_standups",
        "documentation": "confluence_required",
        "knowledge_sharing": "weekly_tech_talks"
    }'::jsonb,                                     -- Communication protocols
    '{
        "level_1": "team_lead",
        "level_2": "domain_technical_owner",
        "level_3": "domain_business_owner",
        "level_4": "tenant_admin",
        "escalation_timeout_minutes": 30,
        "critical_escalation_minutes": 15
    }'::jsonb,                                     -- Escalation procedures
    'ACTIVE',                                      -- Status
    CURRENT_DATE,                                  -- Formation date
    '00000000-0000-0000-0000-000000000001'::uuid  -- Created by system
) ON CONFLICT (id) DO UPDATE SET
    name = EXCLUDED.name,
    display_name = EXCLUDED.display_name,
    description = EXCLUDED.description,
    primary_email = EXCLUDED.primary_email,
    team_settings = EXCLUDED.team_settings,
    collaboration_tools = EXCLUDED.collaboration_tools,
    core_skills = EXCLUDED.core_skills,
    technologies = EXCLUDED.technologies,
    updated_at = CURRENT_TIMESTAMP,
    updated_by = EXCLUDED.created_by;

-- Verify the team was created and properly associated
DO $$
DECLARE
    team_count INTEGER;
    team_name TEXT;
    domain_name TEXT;
    tenant_name TEXT;
    tenant_group_name TEXT;
    association_valid BOOLEAN;
BEGIN
    -- Check team creation
    SELECT COUNT(*), MAX(t.name) 
    INTO team_count, team_name
    FROM phtnai_team t
    WHERE t.team_id = 'IT';
    
    IF team_count = 0 THEN
        RAISE EXCEPTION 'Failed to create IT team';
    END IF;
    
    -- Verify full association chain
    SELECT 
        COUNT(*) > 0,
        MAX(d.name),
        MAX(tn.name),
        MAX(tg.name)
    INTO association_valid, domain_name, tenant_name, tenant_group_name
    FROM phtnai_team t
    JOIN phtnai_domain d ON t.domain_id = d.id
    JOIN phtnai_tenant tn ON t.tenant_id = tn.id
    JOIN phtnai_tenant_group tg ON t.tenant_group_id = tg.id
    WHERE t.team_id = 'IT' 
      AND d.domain_id = 'PRODUCT'
      AND tn.tenant_id = 'PHTN' 
      AND tg.tenant_group_id = 'PHTN-GROUP';
    
    IF NOT association_valid THEN
        RAISE EXCEPTION 'Failed to associate IT team with complete hierarchy';
    END IF;
    
    RAISE NOTICE '✅ Successfully created team: %', team_name;
    RAISE NOTICE '   Team ID: IT';
    RAISE NOTICE '   Associated with Domain: %', domain_name;
    RAISE NOTICE '   Associated with Tenant: %', tenant_name;
    RAISE NOTICE '   Associated with Tenant Group: %', tenant_group_name;
    RAISE NOTICE '   Status: ACTIVE';
    RAISE NOTICE '   Specialty: Platform Engineering & DevOps';
    RAISE NOTICE '   Budget: $2M allocated';
    RAISE NOTICE '   Capacity: 15 members, 50 projects, 25 agents';
    RAISE NOTICE '   Methodology: AGILE (2-week sprints)';
END $$;

\echo 'Default IT team created successfully!';
