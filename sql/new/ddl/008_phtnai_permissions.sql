-- =============================================================================
-- PHTN AI Platform - Permissions Table
-- Database: phtnai-platform-db
-- Multi-tenant RBAC - Granular permissions for system resources
-- Created: 2025-10-09
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_permissions CASCADE;

-- Create permissions table
CREATE TABLE phtnai_permissions (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    permission_id VARCHAR(100) UNIQUE NOT NULL,
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    
    -- Permission classification
    permission_type VARCHAR(50) NOT NULL DEFAULT 'FUNCTIONAL', -- SYSTEM, ADMINISTRATIVE, FUNCTIONAL, DATA, API, UI
    category VARCHAR(100) NOT NULL, -- e.g., 'USER_MANAGEMENT', 'AGENT_MANAGEMENT', 'PROJECT_MANAGEMENT'
    subcategory VARCHAR(100), -- e.g., 'CREATE', 'READ', 'UPDATE', 'DELETE', 'EXECUTE'
    
    -- Permission scope and context
    resource_type VARCHAR(100) NOT NULL, -- e.g., 'USER', 'PROJECT', 'AGENT', 'DOMAIN', 'TEAM'
    action VARCHAR(50) NOT NULL, -- e.g., 'CREATE', 'READ', 'UPDATE', 'DELETE', 'EXECUTE', 'MANAGE'
    scope_level VARCHAR(20) DEFAULT 'RESOURCE', -- GLOBAL, TENANT_GROUP, TENANT, DOMAIN, TEAM, PROJECT, RESOURCE
    
    -- Permission characteristics
    is_system_permission BOOLEAN DEFAULT FALSE, -- System vs custom permission
    is_dangerous BOOLEAN DEFAULT FALSE, -- High-risk permission requiring extra validation
    requires_mfa BOOLEAN DEFAULT FALSE, -- Requires multi-factor authentication
    requires_approval BOOLEAN DEFAULT FALSE, -- Requires approval workflow
    
    -- Access patterns and constraints
    allowed_conditions JSONB DEFAULT '{}', -- Conditions under which permission applies
    denied_conditions JSONB DEFAULT '{}', -- Conditions that block permission
    time_restrictions JSONB DEFAULT '{}', -- Time-based restrictions
    ip_restrictions JSONB DEFAULT '[]', -- IP-based restrictions
    
    -- Resource-specific settings
    resource_filters JSONB DEFAULT '{}', -- Filters for resource access
    field_level_permissions JSONB DEFAULT '{}', -- Field-level access control
    operation_limits JSONB DEFAULT '{}', -- Rate limits and quotas
    
    -- API and integration permissions
    api_endpoints JSONB DEFAULT '[]', -- Specific API endpoints this permission covers
    http_methods JSONB DEFAULT '[]', -- HTTP methods allowed (GET, POST, PUT, DELETE)
    api_rate_limits JSONB DEFAULT '{}', -- API-specific rate limits
    
    -- UI and interface permissions
    ui_components JSONB DEFAULT '[]', -- UI components this permission controls
    menu_items JSONB DEFAULT '[]', -- Menu items accessible with this permission
    page_access JSONB DEFAULT '[]', -- Pages/routes accessible
    
    -- Agent and AI specific permissions
    ai_model_access JSONB DEFAULT '[]', -- AI models this permission grants access to
    agent_operations JSONB DEFAULT '[]', -- Agent operations allowed
    training_data_access JSONB DEFAULT '{}', -- Training data access levels
    
    -- Data access and privacy
    data_classification_levels JSONB DEFAULT '[]', -- Data classification levels accessible
    pii_access_level VARCHAR(20) DEFAULT 'NONE', -- NONE, MASKED, PARTIAL, FULL
    encryption_requirements JSONB DEFAULT '{}', -- Encryption requirements
    
    -- Compliance and regulatory
    compliance_frameworks JSONB DEFAULT '[]', -- Compliance frameworks this permission relates to
    regulatory_requirements JSONB DEFAULT '{}', -- Regulatory requirements
    audit_requirements VARCHAR(20) DEFAULT 'STANDARD', -- MINIMAL, STANDARD, DETAILED, COMPREHENSIVE
    
    -- Permission dependencies and relationships
    prerequisite_permissions JSONB DEFAULT '[]', -- Permissions required before granting this one
    conflicting_permissions JSONB DEFAULT '[]', -- Permissions that conflict with this one
    implied_permissions JSONB DEFAULT '[]', -- Permissions automatically granted with this one
    
    -- Usage and analytics
    usage_tracking BOOLEAN DEFAULT TRUE, -- Whether to track usage of this permission
    usage_statistics JSONB DEFAULT '{}', -- Usage analytics and patterns
    last_used_at TIMESTAMP WITH TIME ZONE,
    usage_count INTEGER DEFAULT 0,
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, DEPRECATED, ARCHIVED, DISABLED
    deprecation_date DATE, -- When permission will be deprecated
    replacement_permission_id UUID REFERENCES phtnai_permissions(id), -- Replacement if deprecated
    
    -- Version and change management
    permission_version VARCHAR(20) DEFAULT '1.0.0', -- Permission version for API compatibility
    breaking_changes JSONB DEFAULT '[]', -- Breaking changes in permission behavior
    migration_notes TEXT, -- Notes for permission migration
    
    -- External system integration
    external_permission_mappings JSONB DEFAULT '{}', -- Mappings to external systems
    ldap_groups JSONB DEFAULT '[]', -- LDAP groups that map to this permission
    oauth_scopes JSONB DEFAULT '[]', -- OAuth scopes related to this permission
    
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
    CONSTRAINT chk_usage_count CHECK (usage_count >= 0),
    CONSTRAINT chk_permission_id_format CHECK (
        permission_id ~ '^[A-Z][A-Z0-9_]*[A-Z0-9]$' -- Enforce naming convention
    )
);

-- Create indexes for performance
CREATE INDEX idx_phtnai_permissions_permission_id ON phtnai_permissions(permission_id);
CREATE INDEX idx_phtnai_permissions_name ON phtnai_permissions(name);
CREATE INDEX idx_phtnai_permissions_permission_type ON phtnai_permissions(permission_type);
CREATE INDEX idx_phtnai_permissions_category ON phtnai_permissions(category);
CREATE INDEX idx_phtnai_permissions_subcategory ON phtnai_permissions(subcategory);
CREATE INDEX idx_phtnai_permissions_resource_type ON phtnai_permissions(resource_type);
CREATE INDEX idx_phtnai_permissions_action ON phtnai_permissions(action);
CREATE INDEX idx_phtnai_permissions_scope_level ON phtnai_permissions(scope_level);
CREATE INDEX idx_phtnai_permissions_status ON phtnai_permissions(status);
CREATE INDEX idx_phtnai_permissions_is_system ON phtnai_permissions(is_system_permission);
CREATE INDEX idx_phtnai_permissions_is_dangerous ON phtnai_permissions(is_dangerous);
CREATE INDEX idx_phtnai_permissions_requires_mfa ON phtnai_permissions(requires_mfa);
CREATE INDEX idx_phtnai_permissions_created_at ON phtnai_permissions(created_at);
CREATE INDEX idx_phtnai_permissions_not_deleted ON phtnai_permissions(id) WHERE is_deleted = FALSE;
CREATE INDEX idx_phtnai_permissions_last_used ON phtnai_permissions(last_used_at) WHERE last_used_at IS NOT NULL;

-- Create composite indexes for common queries
CREATE INDEX idx_phtnai_permissions_resource_action 
ON phtnai_permissions(resource_type, action) 
WHERE is_deleted = FALSE AND status = 'ACTIVE';

CREATE INDEX idx_phtnai_permissions_category_type 
ON phtnai_permissions(category, permission_type) 
WHERE is_deleted = FALSE AND status = 'ACTIVE';

-- Create unique constraint on permission_id for active records
CREATE UNIQUE INDEX idx_phtnai_permissions_unique_active 
ON phtnai_permissions(permission_id) 
WHERE is_deleted = FALSE;

-- Create index for permission hierarchy and dependencies
CREATE INDEX idx_phtnai_permissions_prerequisites 
ON phtnai_permissions USING GIN(prerequisite_permissions) 
WHERE prerequisite_permissions != '[]'::jsonb;

CREATE INDEX idx_phtnai_permissions_conflicts 
ON phtnai_permissions USING GIN(conflicting_permissions) 
WHERE conflicting_permissions != '[]'::jsonb;

-- Add comments for documentation
COMMENT ON TABLE phtnai_permissions IS 'Granular permissions for multi-tenant RBAC system';
COMMENT ON COLUMN phtnai_permissions.permission_id IS 'Unique system identifier for permission (e.g., USER_CREATE, PROJECT_DELETE)';
COMMENT ON COLUMN phtnai_permissions.permission_type IS 'High-level classification of permission purpose';
COMMENT ON COLUMN phtnai_permissions.category IS 'Functional area or module this permission belongs to';
COMMENT ON COLUMN phtnai_permissions.resource_type IS 'Type of resource this permission controls access to';
COMMENT ON COLUMN phtnai_permissions.action IS 'Specific action or operation permitted';
COMMENT ON COLUMN phtnai_permissions.scope_level IS 'Hierarchical scope where permission can be applied';
COMMENT ON COLUMN phtnai_permissions.is_dangerous IS 'High-risk permission requiring extra validation';
COMMENT ON COLUMN phtnai_permissions.resource_filters IS 'JSON filters for fine-grained resource access control';
COMMENT ON COLUMN phtnai_permissions.prerequisite_permissions IS 'Array of permissions required before granting this one';
COMMENT ON COLUMN phtnai_permissions.ai_model_access IS 'AI models and capabilities this permission grants access to';

-- Create trigger for updated_at and usage tracking
CREATE OR REPLACE FUNCTION update_phtnai_permissions_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    NEW.version = OLD.version + 1;
    
    -- Auto-generate display_name if not provided
    IF NEW.display_name IS NULL OR NEW.display_name = '' THEN
        NEW.display_name = REPLACE(REPLACE(NEW.permission_id, '_', ' '), 'PHTNAI ', '');
        NEW.display_name = INITCAP(LOWER(NEW.display_name));
    END IF;
    
    -- Update usage tracking
    IF OLD.usage_count IS DISTINCT FROM NEW.usage_count AND NEW.usage_count > OLD.usage_count THEN
        NEW.last_used_at = CURRENT_TIMESTAMP;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_permissions_updated_at
    BEFORE UPDATE ON phtnai_permissions
    FOR EACH ROW
    EXECUTE FUNCTION update_phtnai_permissions_updated_at();

-- Create trigger for display_name on insert
CREATE OR REPLACE FUNCTION set_phtnai_permissions_display_name()
RETURNS TRIGGER AS $$
BEGIN
    -- Auto-generate display_name if not provided
    IF NEW.display_name IS NULL OR NEW.display_name = '' THEN
        NEW.display_name = REPLACE(REPLACE(NEW.permission_id, '_', ' '), 'PHTNAI ', '');
        NEW.display_name = INITCAP(LOWER(NEW.display_name));
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_permissions_set_display_name
    BEFORE INSERT ON phtnai_permissions
    FOR EACH ROW
    EXECUTE FUNCTION set_phtnai_permissions_display_name();

\echo 'Created phtnai_permissions table with granular RBAC and compliance features';
