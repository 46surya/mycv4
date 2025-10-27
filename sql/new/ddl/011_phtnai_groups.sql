-- =============================================================================
-- PHTN AI Platform - Groups Table
-- Database: phtnai-platform-db
-- Multi-tenant architecture - General groups for organizing entities
-- Created: 2025-10-09
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_groups CASCADE;

-- Create groups table
CREATE TABLE phtnai_groups (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    group_id VARCHAR(100) NOT NULL,
    
    -- Foreign keys for multi-tenant hierarchy
    tenant_group_id UUID NOT NULL REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL REFERENCES phtnai_tenant(id) ON DELETE CASCADE,
    domain_id UUID REFERENCES phtnai_domain(id) ON DELETE CASCADE, -- NULL for tenant-wide groups
    team_id UUID REFERENCES phtnai_team(id) ON DELETE CASCADE, -- NULL for broader scope groups
    project_id UUID REFERENCES phtnai_projects(id) ON DELETE CASCADE, -- NULL for non-project groups
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    
    -- Group classification and type
    group_type VARCHAR(50) NOT NULL DEFAULT 'FUNCTIONAL', -- FUNCTIONAL, SECURITY, ADMINISTRATIVE, PROJECT, TEMPORARY, VIRTUAL
    group_category VARCHAR(100), -- e.g., 'USER_GROUPS', 'RESOURCE_GROUPS', 'ACCESS_GROUPS', 'WORKFLOW_GROUPS'
    group_purpose VARCHAR(100), -- e.g., 'COLLABORATION', 'ACCESS_CONTROL', 'RESOURCE_SHARING', 'NOTIFICATION'
    
    -- Group hierarchy and organization
    parent_group_id UUID REFERENCES phtnai_groups(id), -- For nested group structures
    group_level INTEGER DEFAULT 1, -- 1=top level, 2=sub-group, etc.
    group_path VARCHAR(500), -- Materialized path for hierarchy queries
    
    -- Group scope and context
    scope_level VARCHAR(20) DEFAULT 'TENANT', -- TENANT, DOMAIN, TEAM, PROJECT, CUSTOM
    visibility VARCHAR(20) DEFAULT 'INTERNAL', -- PUBLIC, INTERNAL, PRIVATE, RESTRICTED
    
    -- Membership and access control
    membership_type VARCHAR(20) DEFAULT 'OPEN', -- OPEN, INVITATION_ONLY, APPROVAL_REQUIRED, CLOSED
    max_members INTEGER DEFAULT 100,
    current_member_count INTEGER DEFAULT 0,
    auto_join_conditions JSONB DEFAULT '{}', -- Conditions for automatic membership
    
    -- Group ownership and management
    owner_user_id UUID REFERENCES phtnai_users(id), -- Group owner
    admin_user_ids JSONB DEFAULT '[]', -- Array of group administrator user IDs
    moderator_user_ids JSONB DEFAULT '[]', -- Array of group moderator user IDs
    
    -- Group settings and configuration
    group_settings JSONB DEFAULT '{}', -- General group configuration
    access_policies JSONB DEFAULT '{}', -- Access control policies
    notification_settings JSONB DEFAULT '{}', -- Group notification preferences
    collaboration_settings JSONB DEFAULT '{}', -- Collaboration tools and preferences
    
    -- Communication and interaction
    communication_channels JSONB DEFAULT '{}', -- Associated communication channels
    meeting_settings JSONB DEFAULT '{}', -- Group meeting preferences and schedules
    shared_resources JSONB DEFAULT '[]', -- Shared resources and assets
    
    -- Workflow and process integration
    workflow_integration JSONB DEFAULT '{}', -- Integrated workflows and processes
    approval_workflows JSONB DEFAULT '{}', -- Group-specific approval workflows
    escalation_procedures JSONB DEFAULT '{}', -- Escalation procedures for group issues
    
    -- AI and automation integration
    ai_agent_access JSONB DEFAULT '{}', -- AI agents accessible to group members
    automation_rules JSONB DEFAULT '[]', -- Automated rules and triggers for group
    ai_collaboration_tools JSONB DEFAULT '[]', -- AI tools for group collaboration
    
    -- Security and compliance
    security_level VARCHAR(20) DEFAULT 'STANDARD', -- BASIC, STANDARD, ELEVATED, RESTRICTED
    data_access_rules JSONB DEFAULT '{}', -- Data access rules for group members
    compliance_requirements JSONB DEFAULT '[]', -- Compliance requirements for group
    audit_settings JSONB DEFAULT '{}', -- Audit and logging settings
    
    -- Privacy and data handling
    privacy_settings JSONB DEFAULT '{}', -- Group privacy settings
    data_sharing_policies JSONB DEFAULT '{}', -- Data sharing rules within group
    retention_policies JSONB DEFAULT '{}', -- Data retention policies
    
    -- External integration
    external_integrations JSONB DEFAULT '[]', -- External system integrations
    sync_settings JSONB DEFAULT '{}', -- Synchronization settings
    api_access_keys JSONB DEFAULT '{}', -- API access configurations
    
    -- Performance and analytics
    performance_metrics JSONB DEFAULT '{}', -- Group performance indicators
    usage_analytics JSONB DEFAULT '{}', -- Group usage analytics
    engagement_metrics JSONB DEFAULT '{}', -- Member engagement metrics
    
    -- Lifecycle and temporal settings
    formation_date DATE DEFAULT CURRENT_DATE, -- When group was formed
    target_dissolution_date DATE, -- Planned dissolution date (for temporary groups)
    auto_archive_conditions JSONB DEFAULT '{}', -- Conditions for automatic archiving
    
    -- Resource allocation and limits
    resource_quotas JSONB DEFAULT '{}', -- Resource quotas for group
    storage_quota_gb INTEGER DEFAULT 10, -- Storage quota in GB
    api_rate_limits JSONB DEFAULT '{}', -- API rate limits for group
    
    -- Tagging and categorization
    tags JSONB DEFAULT '[]', -- Array of tags for categorization
    labels JSONB DEFAULT '{}', -- Key-value labels for organization
    custom_fields JSONB DEFAULT '{}', -- Custom fields for extensibility
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, INACTIVE, SUSPENDED, ARCHIVED, DISSOLVED
    lifecycle_stage VARCHAR(20) DEFAULT 'OPERATIONAL', -- FORMING, STORMING, NORMING, PERFORMING, ADJOURNING
    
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
    CONSTRAINT chk_group_level CHECK (group_level > 0 AND group_level <= 10),
    CONSTRAINT chk_max_members CHECK (max_members > 0 AND max_members <= 10000),
    CONSTRAINT chk_current_member_count CHECK (current_member_count >= 0),
    CONSTRAINT chk_member_count_limit CHECK (current_member_count <= max_members),
    CONSTRAINT chk_storage_quota CHECK (storage_quota_gb >= 0),
    CONSTRAINT chk_dissolution_date CHECK (
        target_dissolution_date IS NULL OR target_dissolution_date >= formation_date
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
CREATE INDEX idx_phtnai_groups_group_id ON phtnai_groups(group_id);
CREATE INDEX idx_phtnai_groups_tenant_group_id ON phtnai_groups(tenant_group_id);
CREATE INDEX idx_phtnai_groups_tenant_id ON phtnai_groups(tenant_id);
CREATE INDEX idx_phtnai_groups_domain_id ON phtnai_groups(domain_id);
CREATE INDEX idx_phtnai_groups_team_id ON phtnai_groups(team_id);
CREATE INDEX idx_phtnai_groups_project_id ON phtnai_groups(project_id);
CREATE INDEX idx_phtnai_groups_name ON phtnai_groups(name);
CREATE INDEX idx_phtnai_groups_group_type ON phtnai_groups(group_type);
CREATE INDEX idx_phtnai_groups_group_category ON phtnai_groups(group_category);
CREATE INDEX idx_phtnai_groups_scope_level ON phtnai_groups(scope_level);
CREATE INDEX idx_phtnai_groups_visibility ON phtnai_groups(visibility);
CREATE INDEX idx_phtnai_groups_membership_type ON phtnai_groups(membership_type);
CREATE INDEX idx_phtnai_groups_status ON phtnai_groups(status);
CREATE INDEX idx_phtnai_groups_lifecycle_stage ON phtnai_groups(lifecycle_stage);
CREATE INDEX idx_phtnai_groups_parent_id ON phtnai_groups(parent_group_id);
CREATE INDEX idx_phtnai_groups_group_level ON phtnai_groups(group_level);
CREATE INDEX idx_phtnai_groups_owner ON phtnai_groups(owner_user_id);
CREATE INDEX idx_phtnai_groups_formation_date ON phtnai_groups(formation_date);
CREATE INDEX idx_phtnai_groups_dissolution_date ON phtnai_groups(target_dissolution_date) WHERE target_dissolution_date IS NOT NULL;
CREATE INDEX idx_phtnai_groups_created_at ON phtnai_groups(created_at);
CREATE INDEX idx_phtnai_groups_not_deleted ON phtnai_groups(id) WHERE is_deleted = FALSE;
CREATE INDEX idx_phtnai_groups_security_level ON phtnai_groups(security_level);

-- Create unique constraint on tenant context + group_id for active records
CREATE UNIQUE INDEX idx_phtnai_groups_unique_active 
ON phtnai_groups(
    tenant_group_id, 
    tenant_id, 
    COALESCE(domain_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(team_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(project_id, '00000000-0000-0000-0000-000000000000'::uuid),
    group_id
) WHERE is_deleted = FALSE;

-- Create composite indexes for common queries
CREATE INDEX idx_phtnai_groups_tenant_context 
ON phtnai_groups(tenant_group_id, tenant_id, domain_id) 
WHERE is_deleted = FALSE AND status = 'ACTIVE';

CREATE INDEX idx_phtnai_groups_hierarchy 
ON phtnai_groups(parent_group_id, group_level) 
WHERE is_deleted = FALSE;

CREATE INDEX idx_phtnai_groups_membership 
ON phtnai_groups(membership_type, max_members, current_member_count) 
WHERE is_deleted = FALSE AND status = 'ACTIVE';

CREATE INDEX idx_phtnai_groups_ownership 
ON phtnai_groups(owner_user_id, status) 
WHERE is_deleted = FALSE;

-- Create GIN indexes for JSONB fields
CREATE INDEX idx_phtnai_groups_admin_users 
ON phtnai_groups USING GIN(admin_user_ids) 
WHERE admin_user_ids != '[]'::jsonb;

CREATE INDEX idx_phtnai_groups_tags 
ON phtnai_groups USING GIN(tags) 
WHERE tags != '[]'::jsonb;

CREATE INDEX idx_phtnai_groups_labels 
ON phtnai_groups USING GIN(labels) 
WHERE labels != '{}'::jsonb;

-- Add comments for documentation
COMMENT ON TABLE phtnai_groups IS 'General purpose groups for organizing users, resources, and workflows within multi-tenant context';
COMMENT ON COLUMN phtnai_groups.group_id IS 'Unique business identifier for group within tenant context';
COMMENT ON COLUMN phtnai_groups.tenant_group_id IS 'Reference to parent tenant group for complete isolation';
COMMENT ON COLUMN phtnai_groups.tenant_id IS 'Reference to parent tenant';
COMMENT ON COLUMN phtnai_groups.domain_id IS 'Reference to parent domain (NULL for tenant-wide groups)';
COMMENT ON COLUMN phtnai_groups.team_id IS 'Reference to parent team (NULL for broader scope groups)';
COMMENT ON COLUMN phtnai_groups.project_id IS 'Reference to parent project (NULL for non-project groups)';
COMMENT ON COLUMN phtnai_groups.group_type IS 'Classification of group purpose and functionality';
COMMENT ON COLUMN phtnai_groups.scope_level IS 'Hierarchical scope level for group operations';
COMMENT ON COLUMN phtnai_groups.membership_type IS 'Rules governing how users can join the group';
COMMENT ON COLUMN phtnai_groups.parent_group_id IS 'Reference to parent group for nested structures';
COMMENT ON COLUMN phtnai_groups.group_path IS 'Materialized path for efficient hierarchy queries';
COMMENT ON COLUMN phtnai_groups.group_settings IS 'JSON configuration settings for group behavior';
COMMENT ON COLUMN phtnai_groups.ai_agent_access IS 'AI agents and capabilities available to group members';
COMMENT ON COLUMN phtnai_groups.admin_user_ids IS 'Array of user IDs with group administration privileges';

-- Create trigger for updated_at and calculated fields
CREATE OR REPLACE FUNCTION update_phtnai_groups_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    NEW.version = OLD.version + 1;
    
    -- Auto-set group_level and path based on parent
    IF NEW.parent_group_id IS NULL THEN
        NEW.group_level = 1;
        NEW.group_path = NEW.group_id;
    ELSE
        SELECT group_level + 1, group_path || '/' || NEW.group_id
        INTO NEW.group_level, NEW.group_path
        FROM phtnai_groups 
        WHERE id = NEW.parent_group_id;
    END IF;
    
    -- Auto-generate display_name if not provided
    IF NEW.display_name IS NULL OR NEW.display_name = '' THEN
        NEW.display_name = NEW.name;
    END IF;
    
    -- Validate member count doesn't exceed maximum
    IF NEW.current_member_count > NEW.max_members THEN
        RAISE EXCEPTION 'Current member count (%) exceeds maximum allowed (%)', NEW.current_member_count, NEW.max_members;
    END IF;
    
    -- Auto-archive if dissolution date reached
    IF NEW.target_dissolution_date IS NOT NULL AND NEW.target_dissolution_date <= CURRENT_DATE AND NEW.status = 'ACTIVE' THEN
        NEW.status = 'ARCHIVED';
        NEW.lifecycle_stage = 'ADJOURNING';
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_groups_updated_at
    BEFORE UPDATE ON phtnai_groups
    FOR EACH ROW
    EXECUTE FUNCTION update_phtnai_groups_updated_at();

-- Create trigger for calculated fields on insert
CREATE OR REPLACE FUNCTION set_phtnai_groups_calculated_fields()
RETURNS TRIGGER AS $$
BEGIN
    -- Auto-set group_level and path based on parent
    IF NEW.parent_group_id IS NULL THEN
        NEW.group_level = 1;
        NEW.group_path = NEW.group_id;
    ELSE
        SELECT group_level + 1, group_path || '/' || NEW.group_id
        INTO NEW.group_level, NEW.group_path
        FROM phtnai_groups 
        WHERE id = NEW.parent_group_id;
    END IF;
    
    -- Auto-generate display_name if not provided
    IF NEW.display_name IS NULL OR NEW.display_name = '' THEN
        NEW.display_name = NEW.name;
    END IF;
    
    -- Set initial lifecycle stage based on group type
    IF NEW.lifecycle_stage = 'OPERATIONAL' AND NEW.group_type = 'TEMPORARY' THEN
        NEW.lifecycle_stage = 'FORMING';
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_groups_set_calculated_fields
    BEFORE INSERT ON phtnai_groups
    FOR EACH ROW
    EXECUTE FUNCTION set_phtnai_groups_calculated_fields();

-- Create function to update member count
CREATE OR REPLACE FUNCTION update_group_member_count()
RETURNS TRIGGER AS $$
BEGIN
    -- This function would be called by a group_members table trigger
    -- For now, it's a placeholder for future group membership functionality
    RETURN COALESCE(NEW, OLD);
END;
$$ language 'plpgsql';

\echo 'Created phtnai_groups table with multi-tenant hierarchy and advanced group management features';
