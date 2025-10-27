-- =============================================================================
-- PHTN AI Platform - Group Users Membership Table
-- Database: phtnai-platform-db
-- Multi-tenant RBAC - Many-to-many mapping between groups and users
-- Created: 2025-10-09
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_groups_users CASCADE;

-- Create group users membership table
CREATE TABLE phtnai_groups_users (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Foreign keys
    group_id UUID NOT NULL REFERENCES phtnai_groups(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES phtnai_users(id) ON DELETE CASCADE,
    
    -- Multi-tenant context for membership
    tenant_group_id UUID NOT NULL REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL REFERENCES phtnai_tenant(id) ON DELETE CASCADE,
    domain_id UUID REFERENCES phtnai_domain(id) ON DELETE CASCADE, -- NULL for tenant-wide memberships
    team_id UUID REFERENCES phtnai_team(id) ON DELETE CASCADE, -- NULL for broader scope memberships
    project_id UUID REFERENCES phtnai_projects(id) ON DELETE CASCADE, -- NULL for non-project memberships
    
    -- Membership details
    membership_type VARCHAR(20) DEFAULT 'MEMBER', -- OWNER, ADMIN, MODERATOR, MEMBER, OBSERVER, GUEST
    membership_role VARCHAR(50) DEFAULT 'STANDARD', -- STANDARD, ELEVATED, RESTRICTED, CUSTOM
    membership_level INTEGER DEFAULT 1, -- 1=basic member, 2=senior member, etc.
    
    -- Membership status and lifecycle
    membership_status VARCHAR(20) DEFAULT 'ACTIVE', -- PENDING, ACTIVE, SUSPENDED, INACTIVE, REVOKED, EXPIRED
    join_method VARCHAR(20) DEFAULT 'MANUAL', -- MANUAL, INVITATION, AUTO_JOIN, APPROVAL, INHERITANCE, SYNC
    join_reason TEXT, -- Reason for joining the group
    
    -- Temporal membership
    joined_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    effective_start_date DATE DEFAULT CURRENT_DATE,
    effective_end_date DATE, -- NULL for permanent membership
    is_temporary BOOLEAN DEFAULT FALSE, -- Whether this is a temporary membership
    temporary_duration_days INTEGER, -- Duration for temporary memberships
    
    -- Invitation and approval workflow
    invited_by_user_id UUID REFERENCES phtnai_users(id), -- Who invited this user
    invited_at TIMESTAMP WITH TIME ZONE, -- When invitation was sent
    invitation_message TEXT, -- Custom invitation message
    invitation_expires_at TIMESTAMP WITH TIME ZONE, -- When invitation expires
    
    approved_by_user_id UUID REFERENCES phtnai_users(id), -- Who approved membership
    approved_at TIMESTAMP WITH TIME ZONE, -- When membership was approved
    approval_notes TEXT, -- Notes from approval process
    rejection_reason TEXT, -- Reason for rejection if applicable
    
    -- Role inheritance from group
    inherits_group_roles BOOLEAN DEFAULT TRUE, -- Whether user inherits roles from group
    inherited_roles JSONB DEFAULT '[]', -- Array of role IDs inherited from group
    role_inheritance_conditions JSONB DEFAULT '{}', -- Conditions for role inheritance
    blocks_role_inheritance BOOLEAN DEFAULT FALSE, -- Whether to block inheritance from this group
    
    -- Membership privileges and restrictions
    can_invite_members BOOLEAN DEFAULT FALSE, -- Whether member can invite others
    can_approve_members BOOLEAN DEFAULT FALSE, -- Whether member can approve new members
    can_modify_group BOOLEAN DEFAULT FALSE, -- Whether member can modify group settings
    can_view_member_list BOOLEAN DEFAULT TRUE, -- Whether member can see other members
    
    -- Activity and participation
    participation_level VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, PASSIVE, INACTIVE, LURKER
    activity_score DECIMAL(5,2) DEFAULT 0.00, -- Activity score (0.00-100.00)
    last_activity_at TIMESTAMP WITH TIME ZONE, -- Last group activity
    contribution_metrics JSONB DEFAULT '{}', -- Contribution metrics and statistics
    
    -- Communication and notification preferences
    notification_preferences JSONB DEFAULT '{}', -- Group notification preferences
    communication_channels JSONB DEFAULT '{}', -- Preferred communication channels
    mention_preferences JSONB DEFAULT '{}', -- How user wants to be mentioned in group
    
    -- Access and security
    access_level VARCHAR(20) DEFAULT 'STANDARD', -- BASIC, STANDARD, ELEVATED, RESTRICTED
    security_clearance_override VARCHAR(20), -- Override for group-specific clearance
    data_access_restrictions JSONB DEFAULT '{}', -- Member-specific data access restrictions
    ip_restrictions JSONB DEFAULT '[]', -- IP restrictions for this membership
    
    -- AI and automation integration
    ai_agent_access_override JSONB DEFAULT '{}', -- Override AI agent access for this member
    automation_preferences JSONB DEFAULT '{}', -- Member automation preferences
    ai_collaboration_settings JSONB DEFAULT '{}', -- AI collaboration preferences
    
    -- External system integration
    external_membership_id VARCHAR(255), -- External system membership identifier
    sync_source VARCHAR(100), -- Source system for synchronized memberships
    sync_status VARCHAR(20) DEFAULT 'SYNCED', -- SYNCED, PENDING, FAILED, CONFLICT
    sync_metadata JSONB DEFAULT '{}', -- Synchronization metadata
    last_sync_at TIMESTAMP WITH TIME ZONE,
    
    -- Delegation and proxy
    is_proxy_member BOOLEAN DEFAULT FALSE, -- Whether this is a proxy membership
    proxy_for_user_id UUID REFERENCES phtnai_users(id), -- User this membership proxies for
    proxy_permissions JSONB DEFAULT '{}', -- Proxy-specific permissions
    proxy_expires_at TIMESTAMP WITH TIME ZONE, -- When proxy expires
    
    -- Performance and contribution tracking
    performance_metrics JSONB DEFAULT '{}', -- Individual performance metrics in group
    goal_alignment JSONB DEFAULT '{}', -- How member aligns with group goals
    skill_contribution JSONB DEFAULT '{}', -- Skills contributed to group
    leadership_activities JSONB DEFAULT '[]', -- Leadership activities within group
    
    -- Compliance and governance
    compliance_status VARCHAR(20) DEFAULT 'COMPLIANT', -- COMPLIANT, NON_COMPLIANT, UNDER_REVIEW, EXEMPTED
    compliance_notes TEXT, -- Compliance-related notes
    background_check_required BOOLEAN DEFAULT FALSE, -- Whether background check required for group
    background_check_status VARCHAR(20), -- PENDING, COMPLETED, FAILED, EXPIRED
    background_check_date DATE, -- When background check was completed
    
    -- Review and recertification
    requires_periodic_review BOOLEAN DEFAULT FALSE, -- Whether membership needs periodic review
    review_frequency_days INTEGER DEFAULT 180, -- Review frequency in days (6 months default)
    last_reviewed_at TIMESTAMP WITH TIME ZONE,
    next_review_date DATE, -- When next review is due
    reviewed_by_user_id UUID REFERENCES phtnai_users(id), -- Who performed last review
    review_notes TEXT, -- Notes from last review
    
    -- Exit and offboarding
    left_at TIMESTAMP WITH TIME ZONE, -- When user left the group
    left_reason TEXT, -- Reason for leaving
    exit_interview_completed BOOLEAN DEFAULT FALSE, -- Whether exit interview was done
    exit_interview_notes TEXT, -- Notes from exit interview
    can_rejoin BOOLEAN DEFAULT TRUE, -- Whether user can rejoin the group
    
    -- Violation and incident tracking
    violation_count INTEGER DEFAULT 0, -- Number of group policy violations
    last_violation_at TIMESTAMP WITH TIME ZONE, -- When last violation occurred
    incident_notes JSONB DEFAULT '[]', -- Array of incident records
    warning_count INTEGER DEFAULT 0, -- Number of warnings issued
    last_warning_at TIMESTAMP WITH TIME ZONE, -- When last warning was issued
    
    -- Custom fields and extensibility
    custom_fields JSONB DEFAULT '{}', -- Custom fields for specific group types
    tags JSONB DEFAULT '[]', -- Member-specific tags within group
    labels JSONB DEFAULT '{}', -- Key-value labels for organization
    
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
    CONSTRAINT chk_membership_level CHECK (membership_level > 0 AND membership_level <= 10),
    CONSTRAINT chk_activity_score CHECK (activity_score >= 0.00 AND activity_score <= 100.00),
    CONSTRAINT chk_violation_count CHECK (violation_count >= 0),
    CONSTRAINT chk_warning_count CHECK (warning_count >= 0),
    CONSTRAINT chk_temporary_duration CHECK (
        NOT is_temporary OR temporary_duration_days IS NOT NULL
    ),
    CONSTRAINT chk_effective_dates CHECK (
        effective_start_date IS NULL OR effective_end_date IS NULL OR 
        effective_start_date <= effective_end_date
    ),
    CONSTRAINT chk_proxy_requirements CHECK (
        NOT is_proxy_member OR (proxy_for_user_id IS NOT NULL AND proxy_expires_at IS NOT NULL)
    ),
    CONSTRAINT chk_invitation_expiry CHECK (
        invited_by_user_id IS NULL OR invitation_expires_at IS NOT NULL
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
CREATE INDEX idx_phtnai_groups_users_group_id ON phtnai_groups_users(group_id);
CREATE INDEX idx_phtnai_groups_users_user_id ON phtnai_groups_users(user_id);
CREATE INDEX idx_phtnai_groups_users_tenant_group_id ON phtnai_groups_users(tenant_group_id);
CREATE INDEX idx_phtnai_groups_users_tenant_id ON phtnai_groups_users(tenant_id);
CREATE INDEX idx_phtnai_groups_users_domain_id ON phtnai_groups_users(domain_id);
CREATE INDEX idx_phtnai_groups_users_team_id ON phtnai_groups_users(team_id);
CREATE INDEX idx_phtnai_groups_users_project_id ON phtnai_groups_users(project_id);
CREATE INDEX idx_phtnai_groups_users_membership_type ON phtnai_groups_users(membership_type);
CREATE INDEX idx_phtnai_groups_users_membership_status ON phtnai_groups_users(membership_status);
CREATE INDEX idx_phtnai_groups_users_join_method ON phtnai_groups_users(join_method);
CREATE INDEX idx_phtnai_groups_users_participation_level ON phtnai_groups_users(participation_level);
CREATE INDEX idx_phtnai_groups_users_access_level ON phtnai_groups_users(access_level);
CREATE INDEX idx_phtnai_groups_users_effective_dates ON phtnai_groups_users(effective_start_date, effective_end_date);
CREATE INDEX idx_phtnai_groups_users_is_temporary ON phtnai_groups_users(is_temporary);
CREATE INDEX idx_phtnai_groups_users_inherits_roles ON phtnai_groups_users(inherits_group_roles);
CREATE INDEX idx_phtnai_groups_users_invited_by ON phtnai_groups_users(invited_by_user_id);
CREATE INDEX idx_phtnai_groups_users_approved_by ON phtnai_groups_users(approved_by_user_id);
CREATE INDEX idx_phtnai_groups_users_is_proxy ON phtnai_groups_users(is_proxy_member);
CREATE INDEX idx_phtnai_groups_users_compliance_status ON phtnai_groups_users(compliance_status);
CREATE INDEX idx_phtnai_groups_users_next_review ON phtnai_groups_users(next_review_date) WHERE requires_periodic_review = TRUE;
CREATE INDEX idx_phtnai_groups_users_joined_at ON phtnai_groups_users(joined_at);
CREATE INDEX idx_phtnai_groups_users_last_activity ON phtnai_groups_users(last_activity_at) WHERE last_activity_at IS NOT NULL;
CREATE INDEX idx_phtnai_groups_users_created_at ON phtnai_groups_users(created_at);
CREATE INDEX idx_phtnai_groups_users_not_deleted ON phtnai_groups_users(id) WHERE is_deleted = FALSE;

-- Create unique constraint to prevent duplicate group-user memberships
CREATE UNIQUE INDEX idx_phtnai_groups_users_unique_membership 
ON phtnai_groups_users(
    group_id, 
    user_id, 
    tenant_group_id,
    tenant_id,
    COALESCE(domain_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(team_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(project_id, '00000000-0000-0000-0000-000000000000'::uuid)
) WHERE is_deleted = FALSE AND membership_status = 'ACTIVE';

-- Create composite indexes for common queries
CREATE INDEX idx_phtnai_groups_users_active_memberships 
ON phtnai_groups_users(user_id, membership_status) 
WHERE is_deleted = FALSE AND membership_status = 'ACTIVE';

CREATE INDEX idx_phtnai_groups_users_group_members 
ON phtnai_groups_users(group_id, membership_type, membership_status) 
WHERE is_deleted = FALSE AND membership_status = 'ACTIVE';

CREATE INDEX idx_phtnai_groups_users_user_context 
ON phtnai_groups_users(user_id, tenant_group_id, tenant_id, domain_id) 
WHERE is_deleted = FALSE AND membership_status = 'ACTIVE';

CREATE INDEX idx_phtnai_groups_users_invitation_tracking 
ON phtnai_groups_users(invited_by_user_id, invitation_expires_at) 
WHERE invited_by_user_id IS NOT NULL AND is_deleted = FALSE;

CREATE INDEX idx_phtnai_groups_users_approval_pending 
ON phtnai_groups_users(approved_by_user_id, membership_status) 
WHERE membership_status = 'PENDING' AND is_deleted = FALSE;

CREATE INDEX idx_phtnai_groups_users_proxy_tracking 
ON phtnai_groups_users(proxy_for_user_id, proxy_expires_at) 
WHERE is_proxy_member = TRUE AND is_deleted = FALSE;

CREATE INDEX idx_phtnai_groups_users_role_inheritance 
ON phtnai_groups_users(group_id, inherits_group_roles, blocks_role_inheritance) 
WHERE is_deleted = FALSE AND membership_status = 'ACTIVE';

-- Create GIN indexes for JSONB fields
CREATE INDEX idx_phtnai_groups_users_inherited_roles 
ON phtnai_groups_users USING GIN(inherited_roles) 
WHERE inherited_roles != '[]'::jsonb;

CREATE INDEX idx_phtnai_groups_users_contribution_metrics 
ON phtnai_groups_users USING GIN(contribution_metrics) 
WHERE contribution_metrics != '{}'::jsonb;

CREATE INDEX idx_phtnai_groups_users_custom_fields 
ON phtnai_groups_users USING GIN(custom_fields) 
WHERE custom_fields != '{}'::jsonb;

CREATE INDEX idx_phtnai_groups_users_tags 
ON phtnai_groups_users USING GIN(tags) 
WHERE tags != '[]'::jsonb;

-- Add comments for documentation
COMMENT ON TABLE phtnai_groups_users IS 'User membership in groups with role inheritance and multi-tenant context';
COMMENT ON COLUMN phtnai_groups_users.group_id IS 'Reference to the group';
COMMENT ON COLUMN phtnai_groups_users.user_id IS 'Reference to the user';
COMMENT ON COLUMN phtnai_groups_users.membership_type IS 'Type of membership (OWNER/ADMIN/MODERATOR/MEMBER/OBSERVER/GUEST)';
COMMENT ON COLUMN phtnai_groups_users.membership_status IS 'Current status of membership';
COMMENT ON COLUMN phtnai_groups_users.join_method IS 'How the user joined the group';
COMMENT ON COLUMN phtnai_groups_users.tenant_group_id IS 'Tenant group context for membership';
COMMENT ON COLUMN phtnai_groups_users.tenant_id IS 'Tenant context for membership';
COMMENT ON COLUMN phtnai_groups_users.domain_id IS 'Domain context for membership (NULL for tenant-wide)';
COMMENT ON COLUMN phtnai_groups_users.team_id IS 'Team context for membership (NULL for broader scope)';
COMMENT ON COLUMN phtnai_groups_users.project_id IS 'Project context for membership (NULL for non-project)';
COMMENT ON COLUMN phtnai_groups_users.inherits_group_roles IS 'Whether user inherits roles from this group';
COMMENT ON COLUMN phtnai_groups_users.inherited_roles IS 'Array of role IDs inherited from group';
COMMENT ON COLUMN phtnai_groups_users.is_proxy_member IS 'Whether this is a proxy membership for another user';
COMMENT ON COLUMN phtnai_groups_users.activity_score IS 'Activity score within group (0.00-100.00)';
COMMENT ON COLUMN phtnai_groups_users.contribution_metrics IS 'JSON metrics of member contributions to group';

-- Create trigger for updated_at and group member count maintenance
CREATE OR REPLACE FUNCTION update_phtnai_groups_users_updated_at()
RETURNS TRIGGER AS $$
DECLARE
    group_member_count INTEGER;
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    NEW.version = OLD.version + 1;
    
    -- Handle status changes
    IF OLD.membership_status IS DISTINCT FROM NEW.membership_status THEN
        -- Update group member count when status changes
        SELECT COUNT(*)
        INTO group_member_count
        FROM phtnai_groups_users
        WHERE group_id = NEW.group_id 
          AND membership_status = 'ACTIVE' 
          AND is_deleted = FALSE;
        
        UPDATE phtnai_groups 
        SET current_member_count = group_member_count,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = NEW.group_id;
        
        -- Handle leaving the group
        IF NEW.membership_status IN ('INACTIVE', 'REVOKED', 'EXPIRED') AND OLD.membership_status = 'ACTIVE' THEN
            NEW.left_at = CURRENT_TIMESTAMP;
        END IF;
    END IF;
    
    -- Update activity tracking
    IF OLD.activity_score IS DISTINCT FROM NEW.activity_score OR 
       OLD.last_activity_at IS DISTINCT FROM NEW.last_activity_at THEN
        -- Update participation level based on activity
        IF NEW.activity_score >= 80 THEN
            NEW.participation_level = 'ACTIVE';
        ELSIF NEW.activity_score >= 40 THEN
            NEW.participation_level = 'PASSIVE';
        ELSIF NEW.activity_score >= 10 THEN
            NEW.participation_level = 'INACTIVE';
        ELSE
            NEW.participation_level = 'LURKER';
        END IF;
    END IF;
    
    -- Handle automatic expiry for temporary memberships
    IF NEW.is_temporary AND NEW.effective_end_date IS NOT NULL AND NEW.effective_end_date <= CURRENT_DATE THEN
        NEW.membership_status = 'EXPIRED';
    END IF;
    
    -- Handle proxy expiry
    IF NEW.is_proxy_member AND NEW.proxy_expires_at IS NOT NULL AND NEW.proxy_expires_at <= CURRENT_TIMESTAMP THEN
        NEW.membership_status = 'EXPIRED';
    END IF;
    
    -- Handle invitation expiry
    IF NEW.membership_status = 'PENDING' AND NEW.invitation_expires_at IS NOT NULL AND NEW.invitation_expires_at <= CURRENT_TIMESTAMP THEN
        NEW.membership_status = 'EXPIRED';
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_groups_users_updated_at
    BEFORE UPDATE ON phtnai_groups_users
    FOR EACH ROW
    EXECUTE FUNCTION update_phtnai_groups_users_updated_at();

-- Create trigger for initial setup and group member count on insert
CREATE OR REPLACE FUNCTION set_phtnai_groups_users_initial_values()
RETURNS TRIGGER AS $$
DECLARE
    group_member_count INTEGER;
    group_max_members INTEGER;
BEGIN
    -- Check group member capacity
    SELECT max_members, current_member_count
    INTO group_max_members, group_member_count
    FROM phtnai_groups
    WHERE id = NEW.group_id;
    
    IF group_member_count >= group_max_members THEN
        RAISE EXCEPTION 'Group has reached maximum capacity (% members)', group_max_members;
    END IF;
    
    -- Set effective end date for temporary memberships
    IF NEW.is_temporary AND NEW.temporary_duration_days IS NOT NULL AND NEW.effective_end_date IS NULL THEN
        NEW.effective_end_date = NEW.effective_start_date + INTERVAL '1 day' * NEW.temporary_duration_days;
    END IF;
    
    -- Set initial review date if periodic review is required
    IF NEW.requires_periodic_review AND NEW.next_review_date IS NULL THEN
        NEW.next_review_date = CURRENT_DATE + INTERVAL '1 day' * NEW.review_frequency_days;
    END IF;
    
    -- Set invitation expiry if invited
    IF NEW.invited_by_user_id IS NOT NULL AND NEW.invitation_expires_at IS NULL THEN
        NEW.invitation_expires_at = CURRENT_TIMESTAMP + INTERVAL '7 days'; -- Default 7-day invitation expiry
    END IF;
    
    -- Validate proxy setup
    IF NEW.is_proxy_member THEN
        IF NEW.proxy_for_user_id IS NULL THEN
            RAISE EXCEPTION 'Proxy memberships must specify proxy_for_user_id';
        END IF;
        IF NEW.proxy_expires_at IS NULL THEN
            NEW.proxy_expires_at = CURRENT_TIMESTAMP + INTERVAL '30 days'; -- Default 30-day proxy
        END IF;
    END IF;
    
    -- Update group member count for active memberships
    IF NEW.membership_status = 'ACTIVE' THEN
        UPDATE phtnai_groups 
        SET current_member_count = current_member_count + 1,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = NEW.group_id;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_groups_users_set_initial_values
    BEFORE INSERT ON phtnai_groups_users
    FOR EACH ROW
    EXECUTE FUNCTION set_phtnai_groups_users_initial_values();

-- Create trigger for group member count maintenance on delete
CREATE OR REPLACE FUNCTION maintain_group_member_count_on_delete()
RETURNS TRIGGER AS $$
BEGIN
    -- Decrease group member count when active member is deleted
    IF OLD.membership_status = 'ACTIVE' THEN
        UPDATE phtnai_groups 
        SET current_member_count = GREATEST(0, current_member_count - 1),
            updated_at = CURRENT_TIMESTAMP
        WHERE id = OLD.group_id;
    END IF;
    
    RETURN OLD;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_groups_users_maintain_count_on_delete
    AFTER DELETE ON phtnai_groups_users
    FOR EACH ROW
    EXECUTE FUNCTION maintain_group_member_count_on_delete();

\echo 'Created phtnai_groups_users table with comprehensive user-group membership management and role inheritance';
