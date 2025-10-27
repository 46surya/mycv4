-- =============================================================================
-- PHTN AI Platform - Roles Table
-- Database: phtnai-platform-db
-- Multi-tenant RBAC - Roles with hierarchical and contextual assignments
-- Created: 2025-10-09
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_roles CASCADE;

-- Create roles table
CREATE TABLE phtnai_roles (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    role_id VARCHAR(100) NOT NULL,
    
    -- Multi-tenant context (roles can be global or tenant-specific)
    tenant_group_id UUID REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE, -- NULL for global roles
    tenant_id UUID REFERENCES phtnai_tenant(id) ON DELETE CASCADE, -- NULL for global/tenant-group roles
    domain_id UUID REFERENCES phtnai_domain(id) ON DELETE CASCADE, -- NULL for broader scope roles
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    
    -- Role classification and scope
    role_type VARCHAR(50) NOT NULL DEFAULT 'CUSTOM', -- SYSTEM, GLOBAL, TENANT, DOMAIN, TEAM, CUSTOM
    role_category VARCHAR(100), -- ADMINISTRATIVE, FUNCTIONAL, TECHNICAL, BUSINESS
    scope_level VARCHAR(20) NOT NULL DEFAULT 'TENANT', -- GLOBAL, TENANT_GROUP, TENANT, DOMAIN, TEAM, PROJECT
    
    -- Role hierarchy and inheritance
    parent_role_id UUID REFERENCES phtnai_roles(id), -- For role inheritance
    role_level INTEGER DEFAULT 1, -- 1=top level, 2=sub-role, etc.
    inherits_permissions BOOLEAN DEFAULT TRUE, -- Whether to inherit parent permissions
    
    -- Role characteristics
    is_system_role BOOLEAN DEFAULT FALSE, -- System-defined vs user-defined
    is_default_role BOOLEAN DEFAULT FALSE, -- Default role for new users
    is_assignable BOOLEAN DEFAULT TRUE, -- Can be assigned to users
    requires_approval BOOLEAN DEFAULT FALSE, -- Requires approval for assignment
    
    -- Access and security
    max_concurrent_sessions INTEGER DEFAULT 5, -- Max concurrent sessions for users with this role
    session_timeout_minutes INTEGER DEFAULT 480, -- 8 hours default
    allowed_ip_ranges JSONB DEFAULT '[]', -- IP restrictions for this role
    
    -- Role-specific settings and configurations
    role_settings JSONB DEFAULT '{}', -- Role-specific configuration
    ui_permissions JSONB DEFAULT '{}', -- UI/UX permissions and restrictions
    api_rate_limits JSONB DEFAULT '{}', -- API rate limiting per role
    
    -- Feature access and capabilities
    feature_flags JSONB DEFAULT '{}', -- Role-specific feature access
    resource_limits JSONB DEFAULT '{}', -- Resource usage limits
    data_access_policies JSONB DEFAULT '{}', -- Data access restrictions
    
    -- Agent and AI permissions
    ai_agent_permissions JSONB DEFAULT '{}', -- AI agent usage permissions
    max_agents_allowed INTEGER DEFAULT 5, -- Maximum AI agents this role can create/use
    agent_types_allowed JSONB DEFAULT '[]', -- Array of allowed agent types
    
    -- Workflow and approval permissions
    approval_workflows JSONB DEFAULT '{}', -- What this role can approve
    delegation_permissions JSONB DEFAULT '{}', -- What can be delegated
    escalation_rules JSONB DEFAULT '{}', -- Escalation rules for this role
    
    -- Time-based and conditional access
    effective_start_date DATE, -- When role becomes effective
    effective_end_date DATE, -- When role expires
    time_based_restrictions JSONB DEFAULT '{}', -- Time-based access rules
    conditional_access_rules JSONB DEFAULT '{}', -- Conditional access policies
    
    -- Compliance and audit
    compliance_level VARCHAR(50) DEFAULT 'STANDARD', -- BASIC, STANDARD, ELEVATED, RESTRICTED
    audit_level VARCHAR(20) DEFAULT 'STANDARD', -- MINIMAL, STANDARD, DETAILED, COMPREHENSIVE
    requires_background_check BOOLEAN DEFAULT FALSE,
    certification_requirements JSONB DEFAULT '[]', -- Required certifications
    
    -- Integration and external systems
    external_role_mappings JSONB DEFAULT '{}', -- Mappings to external systems (AD, LDAP, etc.)
    sso_role_claims JSONB DEFAULT '[]', -- SSO role claims and mappings
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, INACTIVE, DEPRECATED, ARCHIVED
    deprecation_date DATE, -- When role will be deprecated
    replacement_role_id UUID REFERENCES phtnai_roles(id), -- Replacement role if deprecated
    
    -- Usage and analytics
    usage_statistics JSONB DEFAULT '{}', -- Role usage analytics
    last_assigned_at TIMESTAMP WITH TIME ZONE,
    assignment_count INTEGER DEFAULT 0,
    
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
    CONSTRAINT chk_role_level CHECK (role_level > 0 AND role_level <= 10),
    CONSTRAINT chk_max_agents_allowed CHECK (max_agents_allowed >= 0),
    CONSTRAINT chk_assignment_count CHECK (assignment_count >= 0),
    CONSTRAINT chk_session_timeout CHECK (session_timeout_minutes > 0),
    CONSTRAINT chk_effective_dates CHECK (
        effective_start_date IS NULL OR effective_end_date IS NULL OR 
        effective_start_date <= effective_end_date
    ),
    -- Ensure proper scope hierarchy
    CONSTRAINT chk_scope_hierarchy CHECK (
        (scope_level = 'GLOBAL' AND tenant_group_id IS NULL AND tenant_id IS NULL AND domain_id IS NULL) OR
        (scope_level = 'TENANT_GROUP' AND tenant_group_id IS NOT NULL AND tenant_id IS NULL AND domain_id IS NULL) OR
        (scope_level = 'TENANT' AND tenant_group_id IS NOT NULL AND tenant_id IS NOT NULL AND domain_id IS NULL) OR
        (scope_level = 'DOMAIN' AND tenant_group_id IS NOT NULL AND tenant_id IS NOT NULL AND domain_id IS NOT NULL) OR
        (scope_level IN ('TEAM', 'PROJECT'))
    )
);

-- Create indexes for performance
CREATE INDEX idx_phtnai_roles_role_id ON phtnai_roles(role_id);
CREATE INDEX idx_phtnai_roles_name ON phtnai_roles(name);
CREATE INDEX idx_phtnai_roles_tenant_group_id ON phtnai_roles(tenant_group_id);
CREATE INDEX idx_phtnai_roles_tenant_id ON phtnai_roles(tenant_id);
CREATE INDEX idx_phtnai_roles_domain_id ON phtnai_roles(domain_id);
CREATE INDEX idx_phtnai_roles_role_type ON phtnai_roles(role_type);
CREATE INDEX idx_phtnai_roles_role_category ON phtnai_roles(role_category);
CREATE INDEX idx_phtnai_roles_scope_level ON phtnai_roles(scope_level);
CREATE INDEX idx_phtnai_roles_parent_id ON phtnai_roles(parent_role_id);
CREATE INDEX idx_phtnai_roles_status ON phtnai_roles(status);
CREATE INDEX idx_phtnai_roles_is_system_role ON phtnai_roles(is_system_role);
CREATE INDEX idx_phtnai_roles_is_default_role ON phtnai_roles(is_default_role);
CREATE INDEX idx_phtnai_roles_is_assignable ON phtnai_roles(is_assignable);
CREATE INDEX idx_phtnai_roles_effective_dates ON phtnai_roles(effective_start_date, effective_end_date);
CREATE INDEX idx_phtnai_roles_created_at ON phtnai_roles(created_at);
CREATE INDEX idx_phtnai_roles_not_deleted ON phtnai_roles(id) WHERE is_deleted = FALSE;

-- Create unique constraint for role_id within scope
CREATE UNIQUE INDEX idx_phtnai_roles_unique_global 
ON phtnai_roles(role_id) 
WHERE is_deleted = FALSE AND scope_level = 'GLOBAL';

CREATE UNIQUE INDEX idx_phtnai_roles_unique_tenant_group 
ON phtnai_roles(tenant_group_id, role_id) 
WHERE is_deleted = FALSE AND scope_level = 'TENANT_GROUP';

CREATE UNIQUE INDEX idx_phtnai_roles_unique_tenant 
ON phtnai_roles(tenant_group_id, tenant_id, role_id) 
WHERE is_deleted = FALSE AND scope_level = 'TENANT';

CREATE UNIQUE INDEX idx_phtnai_roles_unique_domain 
ON phtnai_roles(tenant_group_id, tenant_id, domain_id, role_id) 
WHERE is_deleted = FALSE AND scope_level = 'DOMAIN';

-- Create index for role hierarchy queries
CREATE INDEX idx_phtnai_roles_hierarchy 
ON phtnai_roles(parent_role_id, role_level) 
WHERE is_deleted = FALSE;

-- Create index for active assignable roles
CREATE INDEX idx_phtnai_roles_assignable 
ON phtnai_roles(tenant_group_id, tenant_id, domain_id) 
WHERE is_deleted = FALSE AND status = 'ACTIVE' AND is_assignable = TRUE;

-- Add comments for documentation
COMMENT ON TABLE phtnai_roles IS 'Multi-tenant roles with hierarchical and contextual scope';
COMMENT ON COLUMN phtnai_roles.role_id IS 'Unique business identifier for role within scope';
COMMENT ON COLUMN phtnai_roles.tenant_group_id IS 'Tenant group scope (NULL for global roles)';
COMMENT ON COLUMN phtnai_roles.tenant_id IS 'Tenant scope (NULL for broader scope roles)';
COMMENT ON COLUMN phtnai_roles.domain_id IS 'Domain scope (NULL for broader scope roles)';
COMMENT ON COLUMN phtnai_roles.role_type IS 'Classification of role origin and management';
COMMENT ON COLUMN phtnai_roles.scope_level IS 'Hierarchical scope level for role application';
COMMENT ON COLUMN phtnai_roles.parent_role_id IS 'Parent role for inheritance hierarchy';
COMMENT ON COLUMN phtnai_roles.role_settings IS 'Role-specific configuration and settings';
COMMENT ON COLUMN phtnai_roles.ai_agent_permissions IS 'AI agent usage and management permissions';
COMMENT ON COLUMN phtnai_roles.external_role_mappings IS 'Mappings to external identity systems';

-- Create trigger for updated_at and calculated fields
CREATE OR REPLACE FUNCTION update_phtnai_roles_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    NEW.version = OLD.version + 1;
    
    -- Auto-set role_level based on parent
    IF NEW.parent_role_id IS NULL THEN
        NEW.role_level = 1;
    ELSE
        SELECT role_level + 1
        INTO NEW.role_level
        FROM phtnai_roles 
        WHERE id = NEW.parent_role_id;
    END IF;
    
    -- Auto-generate display_name if not provided
    IF NEW.display_name IS NULL OR NEW.display_name = '' THEN
        NEW.display_name = NEW.name;
    END IF;
    
    -- Update assignment tracking
    IF OLD.assignment_count IS DISTINCT FROM NEW.assignment_count AND NEW.assignment_count > 0 THEN
        NEW.last_assigned_at = CURRENT_TIMESTAMP;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_roles_updated_at
    BEFORE UPDATE ON phtnai_roles
    FOR EACH ROW
    EXECUTE FUNCTION update_phtnai_roles_updated_at();

-- Create trigger for calculated fields on insert
CREATE OR REPLACE FUNCTION set_phtnai_roles_calculated_fields()
RETURNS TRIGGER AS $$
BEGIN
    -- Auto-set role_level based on parent
    IF NEW.parent_role_id IS NULL THEN
        NEW.role_level = 1;
    ELSE
        SELECT role_level + 1
        INTO NEW.role_level
        FROM phtnai_roles 
        WHERE id = NEW.parent_role_id;
    END IF;
    
    -- Auto-generate display_name if not provided
    IF NEW.display_name IS NULL OR NEW.display_name = '' THEN
        NEW.display_name = NEW.name;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_roles_set_calculated_fields
    BEFORE INSERT ON phtnai_roles
    FOR EACH ROW
    EXECUTE FUNCTION set_phtnai_roles_calculated_fields();

\echo 'Created phtnai_roles table with multi-tenant RBAC and hierarchy support';
