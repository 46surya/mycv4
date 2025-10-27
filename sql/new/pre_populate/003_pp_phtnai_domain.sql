-- =============================================================================
-- PHTN AI Platform - Pre-populate Default Domain
-- Database: phtnai-platform-db
-- Essential system data - Default "Product" domain under PHTN tenant
-- Created: 2025-10-09
-- =============================================================================

\echo 'Creating default Product domain...';

-- Insert default Product domain
INSERT INTO phtnai_domain (
    id,
    domain_id,
    tenant_group_id,
    tenant_id,
    name,
    display_name,
    description,
    domain_type,
    category,
    subcategory,
    parent_domain_id,
    domain_level,
    domain_path,
    business_owner_email,
    technical_owner_email,
    cost_center,
    budget_allocation,
    max_teams,
    max_users,
    max_projects,
    max_agents,
    domain_settings,
    compliance_requirements,
    security_policies,
    allowed_agent_types,
    default_agent_config,
    ai_model_preferences,
    external_systems,
    api_endpoints,
    webhook_urls,
    approval_workflows,
    notification_settings,
    escalation_rules,
    data_classification,
    retention_policy,
    backup_settings,
    sla_requirements,
    monitoring_settings,
    alert_thresholds,
    status,
    lifecycle_stage,
    created_by
) VALUES (
    '00000000-0000-0000-0000-000000000003'::uuid,  -- Fixed UUID for system domain
    'PRODUCT',                                      -- Business identifier as specified
    '00000000-0000-0000-0000-000000000001'::uuid,  -- Reference to PHTN GROUP
    '00000000-0000-0000-0000-000000000002'::uuid,  -- Reference to PHTN tenant
    'Product',                                      -- Name as specified
    'Product Domain - AI Platform Development',    -- Display name
    'Default domain for PHTN AI Platform product development, engineering, and innovation activities',
    'BUSINESS',                                     -- Domain type
    'Product Development',                          -- Category
    'AI Platform Engineering',                     -- Subcategory
    NULL,                                          -- No parent domain (top-level)
    1,                                             -- Top level domain
    'PRODUCT',                                     -- Domain path
    'product-owner@phtn.com',                      -- Business owner
    'engineering@phtn.com',                        -- Technical owner
    'PRODUCT-ENG-001',                            -- Cost center
    5000000.00,                                    -- Budget allocation ($5M)
    50,                                            -- Max teams
    200,                                           -- Max users
    500,                                           -- Max projects
    100,                                           -- Max agents
    '{
        "development_methodology": "Agile",
        "sprint_duration_weeks": 2,
        "code_review_required": true,
        "automated_testing": true,
        "ci_cd_enabled": true,
        "deployment_approval_required": true,
        "security_scanning": true,
        "performance_monitoring": true,
        "feature_flags_enabled": true,
        "a_b_testing_enabled": true
    }'::jsonb,                                     -- Domain settings
    '["SOC2", "ISO27001", "GDPR", "CCPA", "PCI-DSS"]'::jsonb, -- Compliance requirements
    '{
        "data_encryption": "AES-256",
        "access_control": "RBAC",
        "network_security": "VPN_required",
        "code_signing": true,
        "vulnerability_scanning": "weekly",
        "penetration_testing": "quarterly"
    }'::jsonb,                                     -- Security policies
    '["development_agent", "testing_agent", "deployment_agent", "monitoring_agent", "analytics_agent"]'::jsonb, -- Allowed agent types
    '{
        "default_timeout": 300,
        "max_memory_gb": 8,
        "max_cpu_cores": 4,
        "auto_scaling": true,
        "logging_level": "INFO",
        "metrics_enabled": true
    }'::jsonb,                                     -- Default agent config
    '{
        "preferred_models": ["gpt-4", "claude-3", "gemini-pro"],
        "fallback_models": ["gpt-3.5-turbo"],
        "max_tokens": 4000,
        "temperature": 0.7,
        "top_p": 0.9
    }'::jsonb,                                     -- AI model preferences
    '["github", "jira", "confluence", "slack", "datadog", "prometheus"]'::jsonb, -- External systems
    '{
        "api_gateway": "https://api.phtn.com/product",
        "webhook_endpoint": "https://webhooks.phtn.com/product",
        "health_check": "https://health.phtn.com/product"
    }'::jsonb,                                     -- API endpoints
    '["https://webhooks.phtn.com/product/events", "https://webhooks.phtn.com/product/alerts"]'::jsonb, -- Webhook URLs
    '{
        "code_review": {
            "required_approvers": 2,
            "auto_merge": false,
            "branch_protection": true
        },
        "deployment": {
            "staging_approval": "team_lead",
            "production_approval": "domain_owner",
            "rollback_approval": "any_approver"
        }
    }'::jsonb,                                     -- Approval workflows
    '{
        "email_notifications": true,
        "slack_notifications": true,
        "teams_notifications": false,
        "sms_critical_only": true,
        "notification_channels": ["#product-alerts", "#engineering-team"]
    }'::jsonb,                                     -- Notification settings
    '{
        "level_1": "team_lead",
        "level_2": "domain_owner",
        "level_3": "tenant_admin",
        "escalation_timeout_minutes": 30
    }'::jsonb,                                     -- Escalation rules
    'INTERNAL',                                    -- Data classification
    '{
        "code_retention_years": 7,
        "log_retention_days": 90,
        "metrics_retention_days": 365,
        "backup_retention_days": 30
    }'::jsonb,                                     -- Retention policy
    '{
        "daily_backup": true,
        "weekly_full_backup": true,
        "backup_encryption": true,
        "cross_region_backup": true,
        "backup_testing": "monthly"
    }'::jsonb,                                     -- Backup settings
    '{
        "availability": "99.9%",
        "response_time_ms": 200,
        "error_rate": "< 0.1%",
        "deployment_frequency": "daily",
        "recovery_time_minutes": 15
    }'::jsonb,                                     -- SLA requirements
    '{
        "application_monitoring": true,
        "infrastructure_monitoring": true,
        "user_experience_monitoring": true,
        "security_monitoring": true,
        "cost_monitoring": true
    }'::jsonb,                                     -- Monitoring settings
    '{
        "cpu_usage_percent": 80,
        "memory_usage_percent": 85,
        "disk_usage_percent": 90,
        "error_rate_percent": 1,
        "response_time_ms": 500
    }'::jsonb,                                     -- Alert thresholds
    'ACTIVE',                                      -- Status
    'OPERATIONAL',                                 -- Lifecycle stage
    '00000000-0000-0000-0000-000000000001'::uuid  -- Created by system
) ON CONFLICT (id) DO UPDATE SET
    name = EXCLUDED.name,
    display_name = EXCLUDED.display_name,
    description = EXCLUDED.description,
    business_owner_email = EXCLUDED.business_owner_email,
    technical_owner_email = EXCLUDED.technical_owner_email,
    domain_settings = EXCLUDED.domain_settings,
    security_policies = EXCLUDED.security_policies,
    updated_at = CURRENT_TIMESTAMP,
    updated_by = EXCLUDED.created_by;

-- Verify the domain was created and properly associated
DO $$
DECLARE
    domain_count INTEGER;
    domain_name TEXT;
    tenant_name TEXT;
    tenant_group_name TEXT;
    association_valid BOOLEAN;
BEGIN
    -- Check domain creation
    SELECT COUNT(*), MAX(d.name) 
    INTO domain_count, domain_name
    FROM phtnai_domain d
    WHERE d.domain_id = 'PRODUCT';
    
    IF domain_count = 0 THEN
        RAISE EXCEPTION 'Failed to create Product domain';
    END IF;
    
    -- Verify full association chain
    SELECT 
        COUNT(*) > 0,
        MAX(t.name),
        MAX(tg.name)
    INTO association_valid, tenant_name, tenant_group_name
    FROM phtnai_domain d
    JOIN phtnai_tenant t ON d.tenant_id = t.id
    JOIN phtnai_tenant_group tg ON d.tenant_group_id = tg.id
    WHERE d.domain_id = 'PRODUCT' 
      AND t.tenant_id = 'PHTN' 
      AND tg.tenant_group_id = 'PHTN-GROUP';
    
    IF NOT association_valid THEN
        RAISE EXCEPTION 'Failed to associate Product domain with PHTN tenant and PHTN-GROUP';
    END IF;
    
    RAISE NOTICE '✅ Successfully created domain: %', domain_name;
    RAISE NOTICE '   Domain ID: PRODUCT';
    RAISE NOTICE '   Associated with Tenant: %', tenant_name;
    RAISE NOTICE '   Associated with Tenant Group: %', tenant_group_name;
    RAISE NOTICE '   Status: ACTIVE';
    RAISE NOTICE '   Lifecycle: OPERATIONAL';
    RAISE NOTICE '   Budget: $5M allocated';
    RAISE NOTICE '   Capacity: 50 teams, 200 users, 500 projects, 100 agents';
END $$;

\echo 'Default Product domain created successfully!';
