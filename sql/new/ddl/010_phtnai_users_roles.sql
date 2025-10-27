-- =============================================================================
-- PHTN AI Platform - User Roles Assignment Table
-- Database: phtnai-platform-db
-- Multi-tenant RBAC - Many-to-many mapping between users and roles with context
-- Created: 2025-10-09
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_users_roles CASCADE;

-- Create user roles assignment table
CREATE TABLE phtnai_users_roles (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Foreign keys
    user_id UUID NOT NULL REFERENCES phtnai_users(id) ON DELETE CASCADE,
    role_id UUID NOT NULL REFERENCES phtnai_roles(id) ON DELETE CASCADE,
    
    -- Multi-tenant context for role assignment
    tenant_group_id UUID NOT NULL REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL REFERENCES phtnai_tenant(id) ON DELETE CASCADE,
    domain_id UUID REFERENCES phtnai_domain(id) ON DELETE CASCADE, -- NULL for tenant-wide roles
    team_id UUID REFERENCES phtnai_team(id) ON DELETE CASCADE, -- NULL for broader scope roles
    project_id UUID REFERENCES phtnai_projects(id) ON DELETE CASCADE, -- NULL for non-project roles
    
    -- Assignment details
    assignment_type VARCHAR(20) DEFAULT 'DIRECT', -- DIRECT, INHERITED, DELEGATED, TEMPORARY, EMERGENCY
    assignment_reason TEXT, -- Business justification for role assignment
    assignment_source VARCHAR(50) DEFAULT 'MANUAL', -- MANUAL, AUTOMATED, SYNC, INHERITANCE, DELEGATION
    
    -- Temporal and conditional assignments
    effective_start_date DATE DEFAULT CURRENT_DATE, -- When role assignment becomes effective
    effective_end_date DATE, -- When role assignment expires (NULL for permanent)
    is_temporary BOOLEAN DEFAULT FALSE, -- Whether this is a temporary assignment
    temporary_duration_days INTEGER, -- Duration for temporary assignments
    
    -- Approval and workflow
    requires_approval BOOLEAN DEFAULT FALSE, -- Whether assignment required approval
    approval_status VARCHAR(20) DEFAULT 'APPROVED', -- PENDING, APPROVED, REJECTED, EXPIRED
    approved_by_user_id UUID REFERENCES phtnai_users(id), -- Who approved this assignment
    approved_at TIMESTAMP WITH TIME ZONE,
    approval_notes TEXT, -- Notes from approval process
    
    -- Delegation and inheritance
    is_delegated BOOLEAN DEFAULT FALSE, -- Whether this role was delegated
    delegated_by_user_id UUID REFERENCES phtnai_users(id), -- User who delegated this role
    delegation_level INTEGER DEFAULT 0, -- 0=direct, 1=first-level delegation, etc.
    can_delegate BOOLEAN DEFAULT FALSE, -- Whether user can further delegate this role
    delegation_expires_at TIMESTAMP WITH TIME ZONE, -- When delegation expires
    
    -- Emergency and exception access
    is_emergency_access BOOLEAN DEFAULT FALSE, -- Emergency access assignment
    emergency_reason TEXT, -- Reason for emergency access
    emergency_approved_by UUID REFERENCES phtnai_users(id), -- Emergency approver
    emergency_expires_at TIMESTAMP WITH TIME ZONE, -- When emergency access expires
    
    -- Conditional and contextual assignments
    conditions JSONB DEFAULT '{}', -- Conditions under which role is active
    context_restrictions JSONB DEFAULT '{}', -- Context-specific restrictions
    time_based_restrictions JSONB DEFAULT '{}', -- Time-based access rules
    location_restrictions JSONB DEFAULT '{}', -- Location-based restrictions
    
    -- Usage and activity tracking
    first_activated_at TIMESTAMP WITH TIME ZONE, -- When role was first used
    last_used_at TIMESTAMP WITH TIME ZONE, -- When role was last used
    usage_count INTEGER DEFAULT 0, -- Number of times role permissions were used
    activity_summary JSONB DEFAULT '{}', -- Summary of activities performed with this role
    
    -- Risk and compliance
    risk_assessment VARCHAR(20) DEFAULT 'STANDARD', -- LOW, STANDARD, ELEVATED, HIGH, CRITICAL
    compliance_notes TEXT, -- Compliance-related notes
    background_check_required BOOLEAN DEFAULT FALSE, -- Whether background check was required
    background_check_status VARCHAR(20), -- PENDING, COMPLETED, FAILED, EXPIRED
    background_check_date DATE, -- When background check was completed
    
    -- Review and recertification
    requires_periodic_review BOOLEAN DEFAULT FALSE, -- Whether assignment needs periodic review
    review_frequency_days INTEGER DEFAULT 90, -- Review frequency in days
    last_reviewed_at TIMESTAMP WITH TIME ZONE,
    next_review_date DATE, -- When next review is due
    reviewed_by_user_id UUID REFERENCES phtnai_users(id), -- Who performed last review
    review_notes TEXT, -- Notes from last review
    
    -- Provisioning and deprovisioning
    provisioning_status VARCHAR(20) DEFAULT 'PROVISIONED', -- PENDING, PROVISIONED, FAILED, DEPROVISIONING, DEPROVISIONED
    provisioned_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    deprovisioned_at TIMESTAMP WITH TIME ZONE,
    provisioning_metadata JSONB DEFAULT '{}', -- Provisioning system metadata
    
    -- External system integration
    external_assignment_id VARCHAR(255), -- External system assignment identifier
    sync_source VARCHAR(100), -- Source system for synchronized assignments
    sync_status VARCHAR(20) DEFAULT 'SYNCED', -- SYNCED, PENDING, FAILED, CONFLICT
    sync_metadata JSONB DEFAULT '{}', -- Synchronization metadata
    last_sync_at TIMESTAMP WITH TIME ZONE,
    
    -- Inheritance and hierarchy
    inherited_from_role_id UUID REFERENCES phtnai_roles(id), -- Parent role if inherited
    inheritance_path TEXT, -- Path showing inheritance chain
    blocks_inheritance BOOLEAN DEFAULT FALSE, -- Whether this assignment blocks further inheritance
    
    -- Violation and incident tracking
    violation_count INTEGER DEFAULT 0, -- Number of policy violations
    last_violation_at TIMESTAMP WITH TIME ZONE, -- When last violation occurred
    incident_notes JSONB DEFAULT '[]', -- Array of incident records
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, INACTIVE, SUSPENDED, REVOKED, EXPIRED, PENDING
    status_reason TEXT, -- Reason for current status
    status_changed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    status_changed_by UUID REFERENCES phtnai_users(id),
    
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
    CONSTRAINT chk_violation_count CHECK (violation_count >= 0),
    CONSTRAINT chk_delegation_level CHECK (delegation_level >= 0 AND delegation_level <= 10),
    CONSTRAINT chk_review_frequency CHECK (review_frequency_days > 0),
    CONSTRAINT chk_temporary_duration CHECK (
        NOT is_temporary OR temporary_duration_days IS NOT NULL
    ),
    CONSTRAINT chk_effective_dates CHECK (
        effective_start_date IS NULL OR effective_end_date IS NULL OR 
        effective_start_date <= effective_end_date
    ),
    CONSTRAINT chk_delegation_requirements CHECK (
        NOT is_delegated OR (delegated_by_user_id IS NOT NULL AND delegation_expires_at IS NOT NULL)
    ),
    CONSTRAINT chk_emergency_requirements CHECK (
        NOT is_emergency_access OR (emergency_reason IS NOT NULL AND emergency_expires_at IS NOT NULL)
    ),
    -- Ensure proper tenant context hierarchy
    CONSTRAINT chk_tenant_context_hierarchy CHECK (
        (tenant_id IS NOT NULL AND tenant_group_id IS NOT NULL) AND
        (domain_id IS NULL OR tenant_id IS NOT NULL) AND
        (team_id IS NULL OR domain_id IS NOT NULL) AND
        (project_id IS NULL OR (team_id IS NOT NULL OR domain_id IS NOT NULL))
    )
);

-- Create indexes for performance
CREATE INDEX idx_phtnai_users_roles_user_id ON phtnai_users_roles(user_id);
CREATE INDEX idx_phtnai_users_roles_role_id ON phtnai_users_roles(role_id);
CREATE INDEX idx_phtnai_users_roles_tenant_group_id ON phtnai_users_roles(tenant_group_id);
CREATE INDEX idx_phtnai_users_roles_tenant_id ON phtnai_users_roles(tenant_id);
CREATE INDEX idx_phtnai_users_roles_domain_id ON phtnai_users_roles(domain_id);
CREATE INDEX idx_phtnai_users_roles_team_id ON phtnai_users_roles(team_id);
CREATE INDEX idx_phtnai_users_roles_project_id ON phtnai_users_roles(project_id);
CREATE INDEX idx_phtnai_users_roles_assignment_type ON phtnai_users_roles(assignment_type);
CREATE INDEX idx_phtnai_users_roles_status ON phtnai_users_roles(status);
CREATE INDEX idx_phtnai_users_roles_effective_dates ON phtnai_users_roles(effective_start_date, effective_end_date);
CREATE INDEX idx_phtnai_users_roles_is_delegated ON phtnai_users_roles(is_delegated);
CREATE INDEX idx_phtnai_users_roles_is_temporary ON phtnai_users_roles(is_temporary);
CREATE INDEX idx_phtnai_users_roles_is_emergency ON phtnai_users_roles(is_emergency_access);
CREATE INDEX idx_phtnai_users_roles_approval_status ON phtnai_users_roles(approval_status);
CREATE INDEX idx_phtnai_users_roles_risk_assessment ON phtnai_users_roles(risk_assessment);
CREATE INDEX idx_phtnai_users_roles_next_review ON phtnai_users_roles(next_review_date) WHERE requires_periodic_review = TRUE;
CREATE INDEX idx_phtnai_users_roles_created_at ON phtnai_users_roles(created_at);
CREATE INDEX idx_phtnai_users_roles_not_deleted ON phtnai_users_roles(id) WHERE is_deleted = FALSE;
CREATE INDEX idx_phtnai_users_roles_last_used ON phtnai_users_roles(last_used_at) WHERE last_used_at IS NOT NULL;

-- Create unique constraint to prevent duplicate user-role assignments in same context
CREATE UNIQUE INDEX idx_phtnai_users_roles_unique_assignment 
ON phtnai_users_roles(
    user_id, 
    role_id, 
    tenant_group_id,
    tenant_id,
    COALESCE(domain_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(team_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(project_id, '00000000-0000-0000-0000-000000000000'::uuid)
) WHERE is_deleted = FALSE AND status = 'ACTIVE';

-- Create composite indexes for common queries
CREATE INDEX idx_phtnai_users_roles_active_assignments 
ON phtnai_users_roles(user_id, status) 
WHERE is_deleted = FALSE AND status = 'ACTIVE';

CREATE INDEX idx_phtnai_users_roles_user_context 
ON phtnai_users_roles(user_id, tenant_group_id, tenant_id, domain_id) 
WHERE is_deleted = FALSE AND status = 'ACTIVE';

CREATE INDEX idx_phtnai_users_roles_delegation_tracking 
ON phtnai_users_roles(delegated_by_user_id, delegation_expires_at) 
WHERE is_delegated = TRUE AND is_deleted = FALSE;

CREATE INDEX idx_phtnai_users_roles_emergency_tracking 
ON phtnai_users_roles(emergency_approved_by, emergency_expires_at) 
WHERE is_emergency_access = TRUE AND is_deleted = FALSE;

CREATE INDEX idx_phtnai_users_roles_approval_pending 
ON phtnai_users_roles(approved_by_user_id, approval_status) 
WHERE approval_status = 'PENDING' AND is_deleted = FALSE;

-- Create GIN indexes for JSONB fields
CREATE INDEX idx_phtnai_users_roles_conditions 
ON phtnai_users_roles USING GIN(conditions) 
WHERE conditions != '{}'::jsonb;

CREATE INDEX idx_phtnai_users_roles_context_restrictions 
ON phtnai_users_roles USING GIN(context_restrictions) 
WHERE context_restrictions != '{}'::jsonb;

-- Add comments for documentation
COMMENT ON TABLE phtnai_users_roles IS 'User role assignments with multi-tenant context and advanced RBAC features';
COMMENT ON COLUMN phtnai_users_roles.user_id IS 'Reference to the user being assigned the role';
COMMENT ON COLUMN phtnai_users_roles.role_id IS 'Reference to the role being assigned';
COMMENT ON COLUMN phtnai_users_roles.assignment_type IS 'Type of role assignment (DIRECT/INHERITED/DELEGATED/TEMPORARY/EMERGENCY)';
COMMENT ON COLUMN phtnai_users_roles.tenant_group_id IS 'Tenant group context for role assignment';
COMMENT ON COLUMN phtnai_users_roles.tenant_id IS 'Tenant context for role assignment';
COMMENT ON COLUMN phtnai_users_roles.domain_id IS 'Domain context for role assignment (NULL for tenant-wide)';
COMMENT ON COLUMN phtnai_users_roles.team_id IS 'Team context for role assignment (NULL for broader scope)';
COMMENT ON COLUMN phtnai_users_roles.project_id IS 'Project context for role assignment (NULL for non-project roles)';
COMMENT ON COLUMN phtnai_users_roles.is_delegated IS 'Whether this role assignment was delegated by another user';
COMMENT ON COLUMN phtnai_users_roles.is_emergency_access IS 'Whether this is emergency access assignment';
COMMENT ON COLUMN phtnai_users_roles.conditions IS 'JSON conditions under which role assignment is active';
COMMENT ON COLUMN phtnai_users_roles.activity_summary IS 'JSON summary of activities performed with this role';

-- Create trigger for updated_at and lifecycle management
CREATE OR REPLACE FUNCTION update_phtnai_users_roles_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    NEW.version = OLD.version + 1;
    
    -- Update usage tracking
    IF OLD.usage_count IS DISTINCT FROM NEW.usage_count AND NEW.usage_count > OLD.usage_count THEN
        NEW.last_used_at = CURRENT_TIMESTAMP;
        
        -- Set first_activated_at if this is the first usage
        IF OLD.usage_count = 0 THEN
            NEW.first_activated_at = CURRENT_TIMESTAMP;
        END IF;
    END IF;
    
    -- Handle status changes
    IF OLD.status IS DISTINCT FROM NEW.status THEN
        NEW.status_changed_at = CURRENT_TIMESTAMP;
        
        IF NEW.status = 'DEPROVISIONED' THEN
            NEW.deprovisioned_at = CURRENT_TIMESTAMP;
        END IF;
    END IF;
    
    -- Handle automatic expiry for temporary assignments
    IF NEW.is_temporary AND NEW.effective_end_date IS NOT NULL AND NEW.effective_end_date <= CURRENT_DATE THEN
        NEW.status = 'EXPIRED';
    END IF;
    
    -- Handle delegation expiry
    IF NEW.is_delegated AND NEW.delegation_expires_at IS NOT NULL AND NEW.delegation_expires_at <= CURRENT_TIMESTAMP THEN
        NEW.status = 'EXPIRED';
    END IF;
    
    -- Handle emergency access expiry
    IF NEW.is_emergency_access AND NEW.emergency_expires_at IS NOT NULL AND NEW.emergency_expires_at <= CURRENT_TIMESTAMP THEN
        NEW.status = 'EXPIRED';
    END IF;
    
    -- Update next review date if review frequency changed
    IF OLD.review_frequency_days IS DISTINCT FROM NEW.review_frequency_days AND NEW.requires_periodic_review THEN
        NEW.next_review_date = COALESCE(NEW.last_reviewed_at::date, CURRENT_DATE) + INTERVAL '1 day' * NEW.review_frequency_days;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_users_roles_updated_at
    BEFORE UPDATE ON phtnai_users_roles
    FOR EACH ROW
    EXECUTE FUNCTION update_phtnai_users_roles_updated_at();

-- Create trigger for initial setup on insert
CREATE OR REPLACE FUNCTION set_phtnai_users_roles_initial_values()
RETURNS TRIGGER AS $$
BEGIN
    -- Set effective end date for temporary assignments
    IF NEW.is_temporary AND NEW.temporary_duration_days IS NOT NULL AND NEW.effective_end_date IS NULL THEN
        NEW.effective_end_date = NEW.effective_start_date + INTERVAL '1 day' * NEW.temporary_duration_days;
    END IF;
    
    -- Set initial review date if periodic review is required
    IF NEW.requires_periodic_review AND NEW.next_review_date IS NULL THEN
        NEW.next_review_date = CURRENT_DATE + INTERVAL '1 day' * NEW.review_frequency_days;
    END IF;
    
    -- Validate delegation setup
    IF NEW.is_delegated THEN
        IF NEW.delegated_by_user_id IS NULL THEN
            RAISE EXCEPTION 'Delegated role assignments must specify delegated_by_user_id';
        END IF;
        IF NEW.delegation_expires_at IS NULL THEN
            NEW.delegation_expires_at = CURRENT_TIMESTAMP + INTERVAL '30 days'; -- Default 30-day delegation
        END IF;
    END IF;
    
    -- Validate emergency access setup
    IF NEW.is_emergency_access THEN
        IF NEW.emergency_reason IS NULL THEN
            RAISE EXCEPTION 'Emergency access assignments must specify emergency_reason';
        END IF;
        IF NEW.emergency_expires_at IS NULL THEN
            NEW.emergency_expires_at = CURRENT_TIMESTAMP + INTERVAL '24 hours'; -- Default 24-hour emergency access
        END IF;
    END IF;
    
    -- Set approval status based on requirements
    IF NEW.requires_approval AND NEW.approved_by_user_id IS NULL THEN
        NEW.approval_status = 'PENDING';
        NEW.status = 'PENDING';
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_users_roles_set_initial_values
    BEFORE INSERT ON phtnai_users_roles
    FOR EACH ROW
    EXECUTE FUNCTION set_phtnai_users_roles_initial_values();

\echo 'Created phtnai_users_roles table with comprehensive user role assignment management';
