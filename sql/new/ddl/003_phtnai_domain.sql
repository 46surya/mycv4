-- =============================================================================
-- PHTN AI Platform - Domain Table
-- Database: phtnai-platform-db
-- Multi-tenant architecture - Business domains within tenants
-- Created: 2025-10-09
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_domain CASCADE;

-- Create domain table
CREATE TABLE phtnai_domain (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    domain_id VARCHAR(100) NOT NULL,
    
    -- Foreign keys for multi-tenant hierarchy
    tenant_group_id UUID NOT NULL REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL REFERENCES phtnai_tenant(id) ON DELETE CASCADE,
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    
    -- Domain type and classification
    domain_type VARCHAR(50) NOT NULL DEFAULT 'BUSINESS', -- BUSINESS, TECHNICAL, FUNCTIONAL, GEOGRAPHIC
    category VARCHAR(100), -- e.g., 'Finance', 'HR', 'Engineering', 'Sales', 'Marketing'
    subcategory VARCHAR(100), -- e.g., 'Payroll', 'Recruiting', 'Frontend', 'Backend'
    
    -- Domain hierarchy and organization
    parent_domain_id UUID REFERENCES phtnai_domain(id), -- For hierarchical domains
    domain_level INTEGER DEFAULT 1, -- 1=top level, 2=sub-domain, etc.
    domain_path VARCHAR(500), -- Materialized path for hierarchy queries
    
    -- Business information
    business_owner_email VARCHAR(255),
    technical_owner_email VARCHAR(255),
    cost_center VARCHAR(50),
    budget_allocation DECIMAL(12,2),
    
    -- Configuration and limits
    max_teams INTEGER DEFAULT 10,
    max_users INTEGER DEFAULT 100,
    max_projects INTEGER DEFAULT 50,
    max_agents INTEGER DEFAULT 20,
    
    -- Domain-specific settings
    domain_settings JSONB DEFAULT '{}',
    compliance_requirements JSONB DEFAULT '[]',
    security_policies JSONB DEFAULT '{}',
    
    -- Agent and AI configuration
    allowed_agent_types JSONB DEFAULT '[]', -- Array of allowed agent types
    default_agent_config JSONB DEFAULT '{}',
    ai_model_preferences JSONB DEFAULT '{}',
    
    -- Integration and connectivity
    external_systems JSONB DEFAULT '[]', -- Connected external systems
    api_endpoints JSONB DEFAULT '{}',
    webhook_urls JSONB DEFAULT '[]',
    
    -- Workflow and process settings
    approval_workflows JSONB DEFAULT '{}',
    notification_settings JSONB DEFAULT '{}',
    escalation_rules JSONB DEFAULT '{}',
    
    -- Data and content management
    data_classification VARCHAR(50) DEFAULT 'INTERNAL', -- PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED
    retention_policy JSONB DEFAULT '{}',
    backup_settings JSONB DEFAULT '{}',
    
    -- Performance and monitoring
    sla_requirements JSONB DEFAULT '{}',
    monitoring_settings JSONB DEFAULT '{}',
    alert_thresholds JSONB DEFAULT '{}',
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, INACTIVE, SUSPENDED, ARCHIVED, DELETED
    lifecycle_stage VARCHAR(50) DEFAULT 'OPERATIONAL', -- PLANNING, DEVELOPMENT, TESTING, OPERATIONAL, SUNSET
    
    -- Audit fields
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_by UUID,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_by UUID,
    version INTEGER DEFAULT 1,
    
    -- Soft delete
    deleted_at TIMESTAMP WITH TIME ZONE,
    deleted_by UUID,
    is_deleted BOOLEAN DEFAULT FALSE,
    
    -- Constraints
    CONSTRAINT chk_domain_level CHECK (domain_level > 0 AND domain_level <= 10),
    CONSTRAINT chk_budget_allocation CHECK (budget_allocation >= 0)
);

-- Create indexes for performance
CREATE INDEX idx_phtnai_domain_domain_id ON phtnai_domain(domain_id);
CREATE INDEX idx_phtnai_domain_tenant_group_id ON phtnai_domain(tenant_group_id);
CREATE INDEX idx_phtnai_domain_tenant_id ON phtnai_domain(tenant_id);
CREATE INDEX idx_phtnai_domain_name ON phtnai_domain(name);
CREATE INDEX idx_phtnai_domain_status ON phtnai_domain(status);
CREATE INDEX idx_phtnai_domain_domain_type ON phtnai_domain(domain_type);
CREATE INDEX idx_phtnai_domain_category ON phtnai_domain(category);
CREATE INDEX idx_phtnai_domain_parent_id ON phtnai_domain(parent_domain_id);
CREATE INDEX idx_phtnai_domain_level ON phtnai_domain(domain_level);
CREATE INDEX idx_phtnai_domain_path ON phtnai_domain(domain_path);
CREATE INDEX idx_phtnai_domain_created_at ON phtnai_domain(created_at);
CREATE INDEX idx_phtnai_domain_not_deleted ON phtnai_domain(id) WHERE is_deleted = FALSE;
CREATE INDEX idx_phtnai_domain_lifecycle_stage ON phtnai_domain(lifecycle_stage);

-- Create unique constraint on tenant_group_id + tenant_id + domain_id for active records
CREATE UNIQUE INDEX idx_phtnai_domain_unique_active 
ON phtnai_domain(tenant_group_id, tenant_id, domain_id) 
WHERE is_deleted = FALSE;

-- Create composite index for hierarchy queries
CREATE INDEX idx_phtnai_domain_hierarchy 
ON phtnai_domain(tenant_id, parent_domain_id, domain_level) 
WHERE is_deleted = FALSE;

-- Create index for business owner lookups
CREATE INDEX idx_phtnai_domain_business_owner ON phtnai_domain(business_owner_email) 
WHERE business_owner_email IS NOT NULL;

-- Add comments for documentation
COMMENT ON TABLE phtnai_domain IS 'Business domains within tenants for organizing teams and projects';
COMMENT ON COLUMN phtnai_domain.domain_id IS 'Unique identifier for domain within tenant';
COMMENT ON COLUMN phtnai_domain.tenant_group_id IS 'Reference to parent tenant group for complete isolation';
COMMENT ON COLUMN phtnai_domain.tenant_id IS 'Reference to parent tenant';
COMMENT ON COLUMN phtnai_domain.domain_type IS 'Classification of domain purpose and scope';
COMMENT ON COLUMN phtnai_domain.parent_domain_id IS 'Reference to parent domain for hierarchy';
COMMENT ON COLUMN phtnai_domain.domain_path IS 'Materialized path for efficient hierarchy queries';
COMMENT ON COLUMN phtnai_domain.domain_settings IS 'JSON object containing domain-specific configuration';
COMMENT ON COLUMN phtnai_domain.allowed_agent_types IS 'Array of agent types allowed in this domain';
COMMENT ON COLUMN phtnai_domain.data_classification IS 'Security classification level for domain data';

-- Create trigger for updated_at and domain_path maintenance
CREATE OR REPLACE FUNCTION update_phtnai_domain_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    NEW.version = OLD.version + 1;
    
    -- Update domain_path for hierarchy
    IF NEW.parent_domain_id IS NULL THEN
        NEW.domain_path = NEW.domain_id;
        NEW.domain_level = 1;
    ELSE
        SELECT domain_path || '/' || NEW.domain_id, domain_level + 1
        INTO NEW.domain_path, NEW.domain_level
        FROM phtnai_domain 
        WHERE id = NEW.parent_domain_id;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_domain_updated_at
    BEFORE UPDATE ON phtnai_domain
    FOR EACH ROW
    EXECUTE FUNCTION update_phtnai_domain_updated_at();

-- Create trigger for domain_path on insert
CREATE OR REPLACE FUNCTION set_phtnai_domain_path()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.parent_domain_id IS NULL THEN
        NEW.domain_path = NEW.domain_id;
        NEW.domain_level = 1;
    ELSE
        SELECT domain_path || '/' || NEW.domain_id, domain_level + 1
        INTO NEW.domain_path, NEW.domain_level
        FROM phtnai_domain 
        WHERE id = NEW.parent_domain_id;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_domain_set_path
    BEFORE INSERT ON phtnai_domain
    FOR EACH ROW
    EXECUTE FUNCTION set_phtnai_domain_path();

\echo 'Created phtnai_domain table with indexes, triggers, and hierarchy support';
