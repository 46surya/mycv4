-- =============================================================================
-- PHTN AI Platform - Tenant Table
-- Database: phtnai-platform-db
-- Multi-tenant architecture - Individual tenant within tenant group
-- Created: 2025-10-09
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_tenant CASCADE;

-- Create tenant table
CREATE TABLE phtnai_tenant (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id VARCHAR(100) UNIQUE NOT NULL,
    
    -- Foreign key to tenant group
    tenant_group_id UUID NOT NULL REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE,
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    
    -- Tenant type and classification
    tenant_type VARCHAR(50) NOT NULL DEFAULT 'BUSINESS', -- BUSINESS, DEPARTMENT, PROJECT, PERSONAL
    environment VARCHAR(20) DEFAULT 'PRODUCTION', -- PRODUCTION, STAGING, DEVELOPMENT, SANDBOX
    
    -- Contact information
    primary_email VARCHAR(255) NOT NULL,
    primary_phone VARCHAR(50),
    website VARCHAR(255),
    
    -- Address information (can inherit from tenant group)
    address_line_1 VARCHAR(255),
    address_line_2 VARCHAR(255),
    city VARCHAR(100),
    state_province VARCHAR(100),
    country VARCHAR(100) DEFAULT 'USA',
    postal_code VARCHAR(20),
    
    -- Business information
    department VARCHAR(100),
    cost_center VARCHAR(50),
    budget_code VARCHAR(50),
    
    -- Configuration and limits
    max_users INTEGER DEFAULT 50,
    max_domains INTEGER DEFAULT 5,
    max_teams INTEGER DEFAULT 20,
    max_projects INTEGER DEFAULT 100,
    max_agents INTEGER DEFAULT 25,
    
    -- Storage and resource limits
    max_storage_gb INTEGER DEFAULT 10,
    max_api_calls_per_day INTEGER DEFAULT 10000,
    max_concurrent_agents INTEGER DEFAULT 5,
    
    -- Feature flags and settings
    features JSONB DEFAULT '{}',
    settings JSONB DEFAULT '{}',
    branding JSONB DEFAULT '{}', -- Custom branding settings
    
    -- Time zone and localization
    timezone VARCHAR(50) DEFAULT 'UTC',
    locale VARCHAR(10) DEFAULT 'en-US',
    currency VARCHAR(3) DEFAULT 'USD',
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, INACTIVE, SUSPENDED, DELETED
    subscription_tier VARCHAR(50) DEFAULT 'BASIC', -- BASIC, PROFESSIONAL, ENTERPRISE, CUSTOM
    
    -- Billing and subscription
    billing_cycle VARCHAR(20) DEFAULT 'MONTHLY', -- MONTHLY, QUARTERLY, YEARLY
    subscription_start_date DATE,
    subscription_end_date DATE,
    
    -- Security settings
    require_mfa BOOLEAN DEFAULT FALSE,
    password_policy JSONB DEFAULT '{}',
    session_timeout_minutes INTEGER DEFAULT 480, -- 8 hours
    
    -- Data retention and compliance
    data_retention_days INTEGER DEFAULT 365,
    compliance_requirements JSONB DEFAULT '[]',
    
    -- Audit fields
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_by UUID,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_by UUID,
    version INTEGER DEFAULT 1,
    
    -- Soft delete
    deleted_at TIMESTAMP WITH TIME ZONE,
    deleted_by UUID,
    is_deleted BOOLEAN DEFAULT FALSE
);

-- Create indexes for performance
CREATE INDEX idx_phtnai_tenant_tenant_id ON phtnai_tenant(tenant_id);
CREATE INDEX idx_phtnai_tenant_tenant_group_id ON phtnai_tenant(tenant_group_id);
CREATE INDEX idx_phtnai_tenant_name ON phtnai_tenant(name);
CREATE INDEX idx_phtnai_tenant_status ON phtnai_tenant(status);
CREATE INDEX idx_phtnai_tenant_tenant_type ON phtnai_tenant(tenant_type);
CREATE INDEX idx_phtnai_tenant_environment ON phtnai_tenant(environment);
CREATE INDEX idx_phtnai_tenant_created_at ON phtnai_tenant(created_at);
CREATE INDEX idx_phtnai_tenant_not_deleted ON phtnai_tenant(id) WHERE is_deleted = FALSE;
CREATE INDEX idx_phtnai_tenant_subscription_dates ON phtnai_tenant(subscription_start_date, subscription_end_date);

-- Create unique constraint on tenant_id for active records
CREATE UNIQUE INDEX idx_phtnai_tenant_unique_active 
ON phtnai_tenant(tenant_id) 
WHERE is_deleted = FALSE;

-- Create composite index for tenant group + tenant lookups
CREATE INDEX idx_phtnai_tenant_group_tenant_lookup 
ON phtnai_tenant(tenant_group_id, tenant_id) 
WHERE is_deleted = FALSE;

-- Add comments for documentation
COMMENT ON TABLE phtnai_tenant IS 'Individual tenant within a tenant group for multi-tenant architecture';
COMMENT ON COLUMN phtnai_tenant.tenant_id IS 'Unique business identifier for tenant';
COMMENT ON COLUMN phtnai_tenant.tenant_group_id IS 'Reference to parent tenant group';
COMMENT ON COLUMN phtnai_tenant.tenant_type IS 'Classification of tenant purpose and scope';
COMMENT ON COLUMN phtnai_tenant.environment IS 'Environment type for this tenant';
COMMENT ON COLUMN phtnai_tenant.features IS 'JSON object containing enabled features for this tenant';
COMMENT ON COLUMN phtnai_tenant.settings IS 'JSON object containing tenant-specific configuration';
COMMENT ON COLUMN phtnai_tenant.branding IS 'JSON object containing custom branding settings';

-- Create trigger for updated_at
CREATE OR REPLACE FUNCTION update_phtnai_tenant_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    NEW.version = OLD.version + 1;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_tenant_updated_at
    BEFORE UPDATE ON phtnai_tenant
    FOR EACH ROW
    EXECUTE FUNCTION update_phtnai_tenant_updated_at();

\echo 'Created phtnai_tenant table with indexes and triggers';
