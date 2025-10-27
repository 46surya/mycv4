-- =============================================================================
-- PHTN AI Platform - Tenant Group Table
-- Database: phtnai-platform-db
-- Multi-tenant architecture - Top level tenant grouping
-- Created: 2025-10-09
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_tenant_group CASCADE;

-- Create tenant group table
CREATE TABLE phtnai_tenant_group (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_group_id VARCHAR(100) UNIQUE NOT NULL,
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    
    -- Tenant group type and classification
    group_type VARCHAR(50) NOT NULL DEFAULT 'ENTERPRISE', -- ENTERPRISE, SMB, STARTUP, INDIVIDUAL
    industry VARCHAR(100),
    size_category VARCHAR(50), -- SMALL, MEDIUM, LARGE, ENTERPRISE
    
    -- Contact information
    primary_email VARCHAR(255) NOT NULL,
    primary_phone VARCHAR(50),
    website VARCHAR(255),
    
    -- Address information
    address_line_1 VARCHAR(255),
    address_line_2 VARCHAR(255),
    city VARCHAR(100),
    state_province VARCHAR(100),
    country VARCHAR(100) DEFAULT 'USA',
    postal_code VARCHAR(20),
    
    -- Business information
    tax_id VARCHAR(50),
    billing_contact_email VARCHAR(255),
    support_contact_email VARCHAR(255),
    
    -- Configuration and limits
    max_tenants INTEGER DEFAULT 10,
    max_users_per_tenant INTEGER DEFAULT 100,
    max_agents_per_tenant INTEGER DEFAULT 50,
    
    -- Feature flags and settings
    features JSONB DEFAULT '{}',
    settings JSONB DEFAULT '{}',
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, INACTIVE, SUSPENDED, DELETED
    subscription_tier VARCHAR(50) DEFAULT 'BASIC', -- BASIC, PROFESSIONAL, ENTERPRISE, CUSTOM
    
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
CREATE INDEX idx_phtnai_tenant_group_tenant_group_id ON phtnai_tenant_group(tenant_group_id);
CREATE INDEX idx_phtnai_tenant_group_name ON phtnai_tenant_group(name);
CREATE INDEX idx_phtnai_tenant_group_status ON phtnai_tenant_group(status);
CREATE INDEX idx_phtnai_tenant_group_group_type ON phtnai_tenant_group(group_type);
CREATE INDEX idx_phtnai_tenant_group_created_at ON phtnai_tenant_group(created_at);
CREATE INDEX idx_phtnai_tenant_group_not_deleted ON phtnai_tenant_group(id) WHERE is_deleted = FALSE;

-- Create unique constraint on tenant_group_id for active records
CREATE UNIQUE INDEX idx_phtnai_tenant_group_unique_active 
ON phtnai_tenant_group(tenant_group_id) 
WHERE is_deleted = FALSE;

-- Add comments for documentation
COMMENT ON TABLE phtnai_tenant_group IS 'Top-level tenant grouping for multi-tenant architecture';
COMMENT ON COLUMN phtnai_tenant_group.tenant_group_id IS 'Unique business identifier for tenant group';
COMMENT ON COLUMN phtnai_tenant_group.group_type IS 'Classification of tenant group size and type';
COMMENT ON COLUMN phtnai_tenant_group.max_tenants IS 'Maximum number of tenants allowed in this group';
COMMENT ON COLUMN phtnai_tenant_group.features IS 'JSON object containing enabled features for this tenant group';
COMMENT ON COLUMN phtnai_tenant_group.settings IS 'JSON object containing configuration settings';

-- Create trigger for updated_at
CREATE OR REPLACE FUNCTION update_phtnai_tenant_group_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    NEW.version = OLD.version + 1;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_tenant_group_updated_at
    BEFORE UPDATE ON phtnai_tenant_group
    FOR EACH ROW
    EXECUTE FUNCTION update_phtnai_tenant_group_updated_at();

\echo 'Created phtnai_tenant_group table with indexes and triggers';
