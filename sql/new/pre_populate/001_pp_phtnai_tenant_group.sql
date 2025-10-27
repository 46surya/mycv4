-- =============================================================================
-- PHTN AI Platform - Pre-populate Default Tenant Group
-- Database: phtnai-platform-db
-- Essential system data - Default PHTN GROUP tenant group
-- Created: 2025-10-09
-- =============================================================================

\echo 'Creating default PHTN GROUP tenant group...';

-- Insert default PHTN GROUP tenant group
INSERT INTO phtnai_tenant_group (
    id,
    tenant_group_id,
    name,
    display_name,
    description,
    group_type,
    industry,
    size_category,
    primary_email,
    primary_phone,
    website,
    address_line_1,
    city,
    state_province,
    country,
    postal_code,
    max_tenants,
    max_users_per_tenant,
    max_agents_per_tenant,
    features,
    settings,
    status,
    subscription_tier,
    created_by
) VALUES (
    '00000000-0000-0000-0000-000000000001'::uuid,  -- Fixed UUID for system tenant group
    'PHTN-GROUP',                                   -- Business identifier
    'PHTN GROUP',                                   -- Name as specified
    'PHTN Group - AI Platform Provider',           -- Display name
    'Default tenant group for PHTN AI Platform system administration and core operations',
    'ENTERPRISE',                                   -- Group type
    'Technology',                                   -- Industry
    'ENTERPRISE',                                   -- Size category
    'admin@phtn.com',                              -- Primary email
    '+1-800-PHTN-AI',                              -- Primary phone
    'https://phtn.ai',                             -- Website
    '1 PHTN Plaza',                                -- Address
    'San Francisco',                               -- City
    'California',                                  -- State
    'USA',                                         -- Country
    '94105',                                       -- Postal code
    100,                                           -- Max tenants (generous for enterprise)
    1000,                                          -- Max users per tenant
    500,                                           -- Max agents per tenant
    '{
        "ai_platform": true,
        "multi_tenant": true,
        "enterprise_features": true,
        "advanced_analytics": true,
        "custom_branding": true,
        "api_access": true,
        "webhook_support": true,
        "sso_integration": true,
        "audit_logging": true,
        "compliance_tools": true
    }'::jsonb,                                     -- Features
    '{
        "default_timezone": "UTC",
        "default_locale": "en-US",
        "default_currency": "USD",
        "security_policy": "strict",
        "data_retention_days": 2555,
        "backup_enabled": true,
        "monitoring_enabled": true,
        "notifications_enabled": true
    }'::jsonb,                                     -- Settings
    'ACTIVE',                                      -- Status
    'ENTERPRISE',                                  -- Subscription tier
    '00000000-0000-0000-0000-000000000001'::uuid  -- Created by system
) ON CONFLICT (tenant_group_id) DO UPDATE SET
    name = EXCLUDED.name,
    display_name = EXCLUDED.display_name,
    description = EXCLUDED.description,
    primary_email = EXCLUDED.primary_email,
    website = EXCLUDED.website,
    features = EXCLUDED.features,
    settings = EXCLUDED.settings,
    updated_at = CURRENT_TIMESTAMP,
    updated_by = EXCLUDED.created_by;

-- Verify the tenant group was created
DO $$
DECLARE
    tenant_group_count INTEGER;
    tenant_group_name TEXT;
BEGIN
    SELECT COUNT(*), MAX(name) 
    INTO tenant_group_count, tenant_group_name
    FROM phtnai_tenant_group 
    WHERE tenant_group_id = 'PHTN-GROUP';
    
    IF tenant_group_count = 0 THEN
        RAISE EXCEPTION 'Failed to create PHTN GROUP tenant group';
    END IF;
    
    RAISE NOTICE '✅ Successfully created tenant group: %', tenant_group_name;
    RAISE NOTICE '   Tenant Group ID: PHTN-GROUP';
    RAISE NOTICE '   Status: ACTIVE';
    RAISE NOTICE '   Type: ENTERPRISE';
END $$;

\echo 'Default PHTN GROUP tenant group created successfully!';
