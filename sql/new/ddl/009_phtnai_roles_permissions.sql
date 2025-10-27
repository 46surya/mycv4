-- =============================================================================
-- PHTN AI Platform - Role Permissions Mapping Table
-- Database: phtnai-platform-db
-- Multi-tenant RBAC - Many-to-many mapping between roles and permissions
-- Created: 2025-10-09
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_roles_permissions CASCADE;

-- Create role permissions mapping table
CREATE TABLE phtnai_roles_permissions (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Foreign keys
    role_id UUID NOT NULL REFERENCES phtnai_roles(id) ON DELETE CASCADE,
    permission_id UUID NOT NULL REFERENCES phtnai_permissions(id) ON DELETE CASCADE,
    
    -- Multi-tenant context for scoped permissions
    tenant_group_id UUID REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE, -- Inherited from role or explicit
    tenant_id UUID REFERENCES phtnai_tenant(id) ON DELETE CASCADE, -- Inherited from role or explicit
    domain_id UUID REFERENCES phtnai_domain(id) ON DELETE CASCADE, -- Inherited from role or explicit
    team_id UUID REFERENCES phtnai_team(id) ON DELETE CASCADE, -- For team-specific permissions
    project_id UUID REFERENCES phtnai_projects(id) ON DELETE CASCADE, -- For project-specific permissions
    
    -- Permission grant details
    grant_type VARCHAR(20) DEFAULT 'ALLOW', -- ALLOW, DENY, CONDITIONAL
    grant_level VARCHAR(20) DEFAULT 'FULL', -- FULL, PARTIAL, READ_ONLY, LIMITED
    
    -- Conditional and contextual access
    conditions JSONB DEFAULT '{}', -- Conditions under which permission is granted
    resource_filters JSONB DEFAULT '{}', -- Filters limiting resource access
    field_restrictions JSONB DEFAULT '{}', -- Field-level access restrictions
    operation_limits JSONB DEFAULT '{}', -- Operational limits and quotas
    
    -- Time-based and situational constraints
    effective_start_date DATE, -- When this permission grant becomes effective
    effective_end_date DATE, -- When this permission grant expires
    time_based_restrictions JSONB DEFAULT '{}', -- Time-based access rules
    location_restrictions JSONB DEFAULT '{}', -- Location-based restrictions
    
    -- Approval and workflow
    requires_approval BOOLEAN DEFAULT FALSE, -- Override requiring approval for this permission
    approval_workflow_id UUID, -- Specific approval workflow for this grant
    auto_revoke_conditions JSONB DEFAULT '{}', -- Conditions for automatic revocation
    
    -- Delegation and inheritance
    is_delegated BOOLEAN DEFAULT FALSE, -- Whether this is a delegated permission
    delegated_by_user_id UUID REFERENCES phtnai_users(id), -- User who delegated this permission
    delegation_expires_at TIMESTAMP WITH TIME ZONE, -- When delegation expires
    can_delegate BOOLEAN DEFAULT FALSE, -- Whether holder can further delegate
    
    -- Risk and compliance
    risk_level VARCHAR(20) DEFAULT 'STANDARD', -- LOW, STANDARD, ELEVATED, HIGH, CRITICAL
    compliance_notes TEXT, -- Compliance-related notes for this grant
    justification TEXT, -- Business justification for this permission grant
    review_required BOOLEAN DEFAULT FALSE, -- Whether this grant requires periodic review
    last_reviewed_at TIMESTAMP WITH TIME ZONE,
    next_review_date DATE,
    
    -- Usage tracking and analytics
    usage_tracking BOOLEAN DEFAULT TRUE, -- Whether to track usage of this permission
    first_used_at TIMESTAMP WITH TIME ZONE,
    last_used_at TIMESTAMP WITH TIME ZONE,
    usage_count INTEGER DEFAULT 0,
    usage_statistics JSONB DEFAULT '{}', -- Usage patterns and analytics
    
    -- Exception and override handling
    is_exception BOOLEAN DEFAULT FALSE, -- Whether this is an exceptional grant
    exception_reason TEXT, -- Reason for exceptional access
    exception_expires_at TIMESTAMP WITH TIME ZONE, -- When exception expires
    approved_by_user_id UUID REFERENCES phtnai_users(id), -- Who approved the exception
    
    -- Integration and external systems
    external_grant_id VARCHAR(255), -- External system grant identifier
    sync_source VARCHAR(100), -- Source system for synchronized permissions
    sync_metadata JSONB DEFAULT '{}', -- Synchronization metadata
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, SUSPENDED, REVOKED, EXPIRED, PENDING
    revocation_reason TEXT, -- Reason for revocation if status is REVOKED
    revoked_at TIMESTAMP WITH TIME ZONE,
    revoked_by_user_id UUID REFERENCES phtnai_users(id),
    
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
    CONSTRAINT chk_effective_dates CHECK (
        effective_start_date IS NULL OR effective_end_date IS NULL OR 
        effective_start_date <= effective_end_date
    ),
    CONSTRAINT chk_delegation_expiry CHECK (
        NOT is_delegated OR delegation_expires_at IS NOT NULL
    ),
    CONSTRAINT chk_exception_expiry CHECK (
        NOT is_exception OR exception_expires_at IS NOT NULL
    ),
    -- Ensure proper tenant context consistency
    CONSTRAINT chk_tenant_context_consistency CHECK (
        (tenant_id IS NULL OR tenant_group_id IS NOT NULL) AND
        (domain_id IS NULL OR tenant_id IS NOT NULL) AND
        (team_id IS NULL OR domain_id IS NOT NULL) AND
        (project_id IS NULL OR team_id IS NOT NULL OR domain_id IS NOT NULL)
    )
);

-- Create indexes for performance
CREATE INDEX idx_phtnai_roles_permissions_role_id ON phtnai_roles_permissions(role_id);
CREATE INDEX idx_phtnai_roles_permissions_permission_id ON phtnai_roles_permissions(permission_id);
CREATE INDEX idx_phtnai_roles_permissions_tenant_group_id ON phtnai_roles_permissions(tenant_group_id);
CREATE INDEX idx_phtnai_roles_permissions_tenant_id ON phtnai_roles_permissions(tenant_id);
CREATE INDEX idx_phtnai_roles_permissions_domain_id ON phtnai_roles_permissions(domain_id);
CREATE INDEX idx_phtnai_roles_permissions_team_id ON phtnai_roles_permissions(team_id);
CREATE INDEX idx_phtnai_roles_permissions_project_id ON phtnai_roles_permissions(project_id);
CREATE INDEX idx_phtnai_roles_permissions_grant_type ON phtnai_roles_permissions(grant_type);
CREATE INDEX idx_phtnai_roles_permissions_status ON phtnai_roles_permissions(status);
CREATE INDEX idx_phtnai_roles_permissions_effective_dates ON phtnai_roles_permissions(effective_start_date, effective_end_date);
CREATE INDEX idx_phtnai_roles_permissions_is_delegated ON phtnai_roles_permissions(is_delegated);
CREATE INDEX idx_phtnai_roles_permissions_is_exception ON phtnai_roles_permissions(is_exception);
CREATE INDEX idx_phtnai_roles_permissions_risk_level ON phtnai_roles_permissions(risk_level);
CREATE INDEX idx_phtnai_roles_permissions_review_required ON phtnai_roles_permissions(review_required);
CREATE INDEX idx_phtnai_roles_permissions_next_review ON phtnai_roles_permissions(next_review_date) WHERE review_required = TRUE;
CREATE INDEX idx_phtnai_roles_permissions_created_at ON phtnai_roles_permissions(created_at);
CREATE INDEX idx_phtnai_roles_permissions_not_deleted ON phtnai_roles_permissions(id) WHERE is_deleted = FALSE;
CREATE INDEX idx_phtnai_roles_permissions_last_used ON phtnai_roles_permissions(last_used_at) WHERE last_used_at IS NOT NULL;

-- Create unique constraint to prevent duplicate role-permission assignments
CREATE UNIQUE INDEX idx_phtnai_roles_permissions_unique_assignment 
ON phtnai_roles_permissions(
    role_id, 
    permission_id, 
    COALESCE(tenant_group_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(tenant_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(domain_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(team_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(project_id, '00000000-0000-0000-0000-000000000000'::uuid)
) WHERE is_deleted = FALSE AND status = 'ACTIVE';

-- Create composite indexes for common queries
CREATE INDEX idx_phtnai_roles_permissions_active_grants 
ON phtnai_roles_permissions(role_id, status) 
WHERE is_deleted = FALSE AND status = 'ACTIVE';

CREATE INDEX idx_phtnai_roles_permissions_tenant_context 
ON phtnai_roles_permissions(tenant_group_id, tenant_id, domain_id, role_id) 
WHERE is_deleted = FALSE AND status = 'ACTIVE';

CREATE INDEX idx_phtnai_roles_permissions_delegation_tracking 
ON phtnai_roles_permissions(delegated_by_user_id, delegation_expires_at) 
WHERE is_delegated = TRUE AND is_deleted = FALSE;

CREATE INDEX idx_phtnai_roles_permissions_exception_tracking 
ON phtnai_roles_permissions(approved_by_user_id, exception_expires_at) 
WHERE is_exception = TRUE AND is_deleted = FALSE;

-- Create GIN indexes for JSONB fields
CREATE INDEX idx_phtnai_roles_permissions_conditions 
ON phtnai_roles_permissions USING GIN(conditions) 
WHERE conditions != '{}'::jsonb;

CREATE INDEX idx_phtnai_roles_permissions_resource_filters 
ON phtnai_roles_permissions USING GIN(resource_filters) 
WHERE resource_filters != '{}'::jsonb;

-- Add comments for documentation
COMMENT ON TABLE phtnai_roles_permissions IS 'Many-to-many mapping between roles and permissions with contextual scoping';
COMMENT ON COLUMN phtnai_roles_permissions.role_id IS 'Reference to the role being granted permissions';
COMMENT ON COLUMN phtnai_roles_permissions.permission_id IS 'Reference to the permission being granted';
COMMENT ON COLUMN phtnai_roles_permissions.grant_type IS 'Type of permission grant (ALLOW/DENY/CONDITIONAL)';
COMMENT ON COLUMN phtnai_roles_permissions.grant_level IS 'Level of access granted (FULL/PARTIAL/READ_ONLY/LIMITED)';
COMMENT ON COLUMN phtnai_roles_permissions.conditions IS 'JSON conditions under which permission is granted';
COMMENT ON COLUMN phtnai_roles_permissions.resource_filters IS 'JSON filters limiting which resources can be accessed';
COMMENT ON COLUMN phtnai_roles_permissions.is_delegated IS 'Whether this permission was delegated by another user';
COMMENT ON COLUMN phtnai_roles_permissions.is_exception IS 'Whether this is an exceptional permission grant';
COMMENT ON COLUMN phtnai_roles_permissions.risk_level IS 'Risk assessment level for this permission grant';
COMMENT ON COLUMN phtnai_roles_permissions.usage_statistics IS 'JSON analytics data for permission usage';

-- Create trigger for updated_at and usage tracking
CREATE OR REPLACE FUNCTION update_phtnai_roles_permissions_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    NEW.version = OLD.version + 1;
    
    -- Update usage tracking
    IF OLD.usage_count IS DISTINCT FROM NEW.usage_count AND NEW.usage_count > OLD.usage_count THEN
        NEW.last_used_at = CURRENT_TIMESTAMP;
        
        -- Set first_used_at if this is the first usage
        IF OLD.usage_count = 0 THEN
            NEW.first_used_at = CURRENT_TIMESTAMP;
        END IF;
    END IF;
    
    -- Handle status changes
    IF OLD.status IS DISTINCT FROM NEW.status THEN
        IF NEW.status = 'REVOKED' THEN
            NEW.revoked_at = CURRENT_TIMESTAMP;
        END IF;
    END IF;
    
    -- Handle delegation expiry
    IF NEW.is_delegated AND NEW.delegation_expires_at IS NOT NULL AND NEW.delegation_expires_at <= CURRENT_TIMESTAMP THEN
        NEW.status = 'EXPIRED';
    END IF;
    
    -- Handle exception expiry
    IF NEW.is_exception AND NEW.exception_expires_at IS NOT NULL AND NEW.exception_expires_at <= CURRENT_TIMESTAMP THEN
        NEW.status = 'EXPIRED';
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_roles_permissions_updated_at
    BEFORE UPDATE ON phtnai_roles_permissions
    FOR EACH ROW
    EXECUTE FUNCTION update_phtnai_roles_permissions_updated_at();

-- Create trigger for initial setup on insert
CREATE OR REPLACE FUNCTION set_phtnai_roles_permissions_initial_values()
RETURNS TRIGGER AS $$
BEGIN
    -- Set initial review date if review is required
    IF NEW.review_required AND NEW.next_review_date IS NULL THEN
        NEW.next_review_date = CURRENT_DATE + INTERVAL '90 days'; -- Default 90-day review cycle
    END IF;
    
    -- Validate delegation setup
    IF NEW.is_delegated THEN
        IF NEW.delegated_by_user_id IS NULL THEN
            RAISE EXCEPTION 'Delegated permissions must specify delegated_by_user_id';
        END IF;
        IF NEW.delegation_expires_at IS NULL THEN
            NEW.delegation_expires_at = CURRENT_TIMESTAMP + INTERVAL '30 days'; -- Default 30-day delegation
        END IF;
    END IF;
    
    -- Validate exception setup
    IF NEW.is_exception THEN
        IF NEW.approved_by_user_id IS NULL THEN
            RAISE EXCEPTION 'Exception permissions must specify approved_by_user_id';
        END IF;
        IF NEW.exception_expires_at IS NULL THEN
            NEW.exception_expires_at = CURRENT_TIMESTAMP + INTERVAL '7 days'; -- Default 7-day exception
        END IF;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_roles_permissions_set_initial_values
    BEFORE INSERT ON phtnai_roles_permissions
    FOR EACH ROW
    EXECUTE FUNCTION set_phtnai_roles_permissions_initial_values();

\echo 'Created phtnai_roles_permissions table with advanced RBAC mapping and contextual scoping';
