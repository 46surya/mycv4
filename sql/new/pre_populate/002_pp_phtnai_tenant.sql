-- =============================================================================
-- PHTN AI Platform - Pre-populate Default Tenant
-- Database: phtnai-platform-db
-- Essential system data - Default PHTN tenant under PHTN GROUP
-- Created: 2025-10-09
-- =============================================================================

\echo 'Creating default PHTN tenant...';

-- Insert default PHTN tenant
INSERT INTO phtnai_tenant (
    id,
    tenant_id,
    tenant_group_id,
    name,
    display_name,
    description,
    tenant_type,
    environment,
    primary_email,
    primary_phone,
    website,
    address_line_1,
    city,
    state_province,
    country,
    postal_code,
    department,
    cost_center,
    budget_code,
    max_users,
    max_domains,
    max_teams,
    max_projects,
    max_agents,
    max_storage_gb,
    max_api_calls_per_day,
    max_concurrent_agents,
    features,
    settings,
    branding,
    timezone,
    locale,
    currency,
    status,
    subscription_tier,
    billing_cycle,
    subscription_start_date,
    require_mfa,
    password_policy,
    session_timeout_minutes,
    data_retention_days,
    compliance_requirements,
    created_by
) VALUES (
    '00000000-0000-0000-0000-000000000002'::uuid,  -- Fixed UUID for system tenant
    'PHTN',                                         -- Business identifier as specified
    '00000000-0000-0000-0000-000000000001'::uuid,  -- Reference to PHTN GROUP
    'PHTN',                                         -- Name as specified
    'PHTN - AI Platform Core',                     -- Display name
    'Default tenant for PHTN AI Platform core operations and system administration',
    'BUSINESS',                                     -- Tenant type
    'PRODUCTION',                                   -- Environment
    'admin@phtn.com',                              -- Primary email
    '+1-800-PHTN-AI',                              -- Primary phone
    'https://phtn.ai',                             -- Website
    '1 PHTN Plaza',                                -- Address
    'San Francisco',                               -- City
    'California',                                  -- State
    'USA',                                         -- Country
    '94105',                                       -- Postal code
    'Platform Operations',                         -- Department
    'PHTN-CORE-001',                              -- Cost center
    'BUDGET-PHTN-2025',                           -- Budget code
    500,                                           -- Max users
    20,                                            -- Max domains
    100,                                           -- Max teams
    1000,                                          -- Max projects
    200,                                           -- Max agents
    1000,                                          -- Max storage GB (1TB)
    1000000,                                       -- Max API calls per day (1M)
    50,                                            -- Max concurrent agents
    '{
        "ai_platform_core": true,
        "multi_agent_orchestration": true,
        "advanced_analytics": true,
        "custom_workflows": true,
        "api_management": true,
        "webhook_integration": true,
        "real_time_monitoring": true,
        "audit_logging": true,
        "compliance_dashboard": true,
        "backup_restore": true,
        "disaster_recovery": true,
        "high_availability": true
    }'::jsonb,                                     -- Features
    '{
        "default_agent_timeout": 300,
        "auto_scaling_enabled": true,
        "load_balancing": true,
        "cache_enabled": true,
        "compression_enabled": true,
        "encryption_at_rest": true,
        "encryption_in_transit": true,
        "ip_whitelist_enabled": false,
        "geo_restrictions": [],
        "maintenance_window": "02:00-04:00 UTC"
    }'::jsonb,                                     -- Settings
    '{
        "logo_url": "https://phtn.ai/assets/logo.png",
        "primary_color": "#2563eb",
        "secondary_color": "#64748b",
        "accent_color": "#059669",
        "theme": "professional",
        "custom_css_enabled": true,
        "white_label": false
    }'::jsonb,                                     -- Branding
    'UTC',                                         -- Timezone
    'en-US',                                       -- Locale
    'USD',                                         -- Currency
    'ACTIVE',                                      -- Status
    'ENTERPRISE',                                  -- Subscription tier
    'YEARLY',                                      -- Billing cycle
    CURRENT_DATE,                                  -- Subscription start date
    true,                                          -- Require MFA for admin operations
    '{
        "min_length": 12,
        "require_uppercase": true,
        "require_lowercase": true,
        "require_numbers": true,
        "require_symbols": true,
        "password_history": 5,
        "max_age_days": 90
    }'::jsonb,                                     -- Password policy
    480,                                           -- Session timeout (8 hours)
    2555,                                          -- Data retention (7 years)
    '["SOC2", "ISO27001", "GDPR", "CCPA"]'::jsonb, -- Compliance requirements
    '00000000-0000-0000-0000-000000000001'::uuid  -- Created by system
) ON CONFLICT (tenant_id) DO UPDATE SET
    name = EXCLUDED.name,
    display_name = EXCLUDED.display_name,
    description = EXCLUDED.description,
    primary_email = EXCLUDED.primary_email,
    website = EXCLUDED.website,
    features = EXCLUDED.features,
    settings = EXCLUDED.settings,
    branding = EXCLUDED.branding,
    updated_at = CURRENT_TIMESTAMP,
    updated_by = EXCLUDED.created_by;

-- Verify the tenant was created and properly associated
DO $$
DECLARE
    tenant_count INTEGER;
    tenant_name TEXT;
    tenant_group_name TEXT;
    association_valid BOOLEAN;
BEGIN
    -- Check tenant creation
    SELECT COUNT(*), MAX(t.name) 
    INTO tenant_count, tenant_name
    FROM phtnai_tenant t
    WHERE t.tenant_id = 'PHTN';
    
    IF tenant_count = 0 THEN
        RAISE EXCEPTION 'Failed to create PHTN tenant';
    END IF;
    
    -- Verify tenant group association
    SELECT 
        COUNT(*) > 0,
        MAX(tg.name)
    INTO association_valid, tenant_group_name
    FROM phtnai_tenant t
    JOIN phtnai_tenant_group tg ON t.tenant_group_id = tg.id
    WHERE t.tenant_id = 'PHTN' AND tg.tenant_group_id = 'PHTN-GROUP';
    
    IF NOT association_valid THEN
        RAISE EXCEPTION 'Failed to associate PHTN tenant with PHTN-GROUP';
    END IF;
    
    RAISE NOTICE '✅ Successfully created tenant: %', tenant_name;
    RAISE NOTICE '   Tenant ID: PHTN';
    RAISE NOTICE '   Associated with Tenant Group: %', tenant_group_name;
    RAISE NOTICE '   Status: ACTIVE';
    RAISE NOTICE '   Environment: PRODUCTION';
    RAISE NOTICE '   Subscription: ENTERPRISE (YEARLY)';
END $$;

\echo 'Default PHTN tenant created successfully!';
