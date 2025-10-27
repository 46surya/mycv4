-- =============================================================================
-- PHTN AI Platform - AI Agent Specification Sharing Tables
-- Database: phtnai-platform-db
-- Multi-tenant architecture - Agent specification sharing and collaboration
-- Created: 2025-10-09
-- =============================================================================

-- =============================================================================
-- 1. PHTNAI_AI_AGENT_SPECIFICATION_SHARING - Core Sharing Mechanism
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_agent_specification_sharing CASCADE;

-- Create AI agent specification sharing table
CREATE TABLE phtnai_ai_agent_specification_sharing (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sharing_id VARCHAR(100) NOT NULL,
    
    -- Source specification being shared
    specification_id UUID NOT NULL REFERENCES phtnai_ai_agent_catalog_specifications(id) ON DELETE CASCADE,
    
    -- Multi-tenant context of the source specification
    source_tenant_group_id UUID NOT NULL REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE,
    source_tenant_id UUID NOT NULL REFERENCES phtnai_tenant(id) ON DELETE CASCADE,
    source_domain_id UUID NOT NULL REFERENCES phtnai_domain(id) ON DELETE CASCADE,
    source_team_id UUID NOT NULL REFERENCES phtnai_team(id) ON DELETE CASCADE,
    source_project_id UUID NOT NULL REFERENCES phtnai_projects(id) ON DELETE CASCADE,
    
    -- Target sharing context
    shared_with_type VARCHAR(20) NOT NULL, -- PROJECT, TEAM, DOMAIN, TENANT, TENANT_GROUP, GLOBAL, GROUP
    shared_with_id UUID NOT NULL, -- ID of target (project_id, team_id, domain_id, tenant_id, tenant_group_id, or group_id)
    
    -- Target multi-tenant context (for validation and security)
    target_tenant_group_id UUID REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE,
    target_tenant_id UUID REFERENCES phtnai_tenant(id) ON DELETE CASCADE,
    target_domain_id UUID REFERENCES phtnai_domain(id) ON DELETE CASCADE,
    target_team_id UUID REFERENCES phtnai_team(id) ON DELETE CASCADE,
    target_project_id UUID REFERENCES phtnai_projects(id) ON DELETE CASCADE,
    target_group_id UUID REFERENCES phtnai_groups(id) ON DELETE CASCADE,
    
    -- Sharing details
    sharing_type VARCHAR(20) DEFAULT 'READ_ONLY', -- READ_ONLY, COLLABORATIVE, FORK_ALLOWED, FULL_ACCESS
    sharing_scope VARCHAR(20) DEFAULT 'SPECIFICATION', -- SPECIFICATION, TEMPLATE, INSTANCE, ALL
    
    -- Permissions and access control
    permissions JSONB DEFAULT '{}', -- Detailed permissions (view, copy, modify, deploy, comment)
    access_conditions JSONB DEFAULT '{}', -- Conditions for accessing shared specification
    restrictions JSONB DEFAULT '{}', -- Restrictions on usage and modification
    
    -- Sharing lifecycle
    shared_by_user_id UUID NOT NULL REFERENCES phtnai_users(id), -- Who initiated the sharing
    shared_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP, -- When sharing was created
    sharing_reason TEXT, -- Business reason for sharing
    sharing_notes TEXT, -- Additional notes about the sharing
    
    -- Approval and workflow
    requires_approval BOOLEAN DEFAULT FALSE, -- Whether sharing requires approval
    approval_status VARCHAR(20) DEFAULT 'APPROVED', -- PENDING, APPROVED, REJECTED, EXPIRED
    approved_by_user_id UUID REFERENCES phtnai_users(id), -- Who approved the sharing
    approved_at TIMESTAMP WITH TIME ZONE, -- When sharing was approved
    approval_notes TEXT, -- Notes from approval process
    rejection_reason TEXT, -- Reason for rejection if applicable
    
    -- Temporal access control
    effective_start_date DATE DEFAULT CURRENT_DATE, -- When sharing becomes effective
    effective_end_date DATE, -- When sharing expires (NULL for permanent)
    is_temporary BOOLEAN DEFAULT FALSE, -- Whether this is temporary sharing
    temporary_duration_days INTEGER, -- Duration for temporary sharing
    
    -- Usage tracking and analytics
    access_count INTEGER DEFAULT 0, -- Number of times specification was accessed
    copy_count INTEGER DEFAULT 0, -- Number of times specification was copied
    deployment_count INTEGER DEFAULT 0, -- Number of deployments from shared spec
    first_accessed_at TIMESTAMP WITH TIME ZONE, -- First access timestamp
    last_accessed_at TIMESTAMP WITH TIME ZONE, -- Last access timestamp
    
    -- Collaboration and feedback
    allow_comments BOOLEAN DEFAULT TRUE, -- Whether comments are allowed
    allow_feedback BOOLEAN DEFAULT TRUE, -- Whether feedback is allowed
    allow_suggestions BOOLEAN DEFAULT FALSE, -- Whether suggestions are allowed
    collaboration_settings JSONB DEFAULT '{}', -- Collaboration configuration
    
    -- Security and compliance
    security_classification VARCHAR(20) DEFAULT 'INTERNAL', -- PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED
    data_sensitivity VARCHAR(20) DEFAULT 'STANDARD', -- LOW, STANDARD, HIGH, CRITICAL
    compliance_requirements JSONB DEFAULT '[]', -- Array of compliance requirements
    audit_level VARCHAR(20) DEFAULT 'STANDARD', -- MINIMAL, STANDARD, DETAILED, COMPREHENSIVE
    
    -- Notification and communication
    notification_settings JSONB DEFAULT '{}', -- Notification preferences for sharing events
    communication_channels JSONB DEFAULT '[]', -- Communication channels for sharing updates
    
    -- External integration
    external_sharing_id VARCHAR(255), -- External system sharing identifier
    sync_settings JSONB DEFAULT '{}', -- Synchronization settings
    integration_metadata JSONB DEFAULT '{}', -- Integration-specific metadata
    
    -- Performance and analytics
    performance_metrics JSONB DEFAULT '{}', -- Performance metrics for shared specification
    usage_analytics JSONB DEFAULT '{}', -- Usage analytics and patterns
    success_metrics JSONB DEFAULT '{}', -- Success metrics and outcomes
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, SUSPENDED, REVOKED, EXPIRED, ARCHIVED
    lifecycle_stage VARCHAR(20) DEFAULT 'SHARED', -- SHARED, COLLABORATIVE, ARCHIVED, DEPRECATED
    
    -- Revocation and termination
    revoked_at TIMESTAMP WITH TIME ZONE, -- When sharing was revoked
    revoked_by_user_id UUID REFERENCES phtnai_users(id), -- Who revoked the sharing
    revocation_reason TEXT, -- Reason for revocation
    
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
    CONSTRAINT chk_access_count CHECK (access_count >= 0),
    CONSTRAINT chk_copy_count CHECK (copy_count >= 0),
    CONSTRAINT chk_deployment_count CHECK (deployment_count >= 0),
    CONSTRAINT chk_temporary_duration CHECK (
        NOT is_temporary OR temporary_duration_days IS NOT NULL
    ),
    CONSTRAINT chk_effective_dates CHECK (
        effective_start_date IS NULL OR effective_end_date IS NULL OR 
        effective_start_date <= effective_end_date
    ),
    -- Ensure proper target context based on sharing type
    CONSTRAINT chk_sharing_target_context CHECK (
        (shared_with_type = 'PROJECT' AND target_project_id IS NOT NULL) OR
        (shared_with_type = 'TEAM' AND target_team_id IS NOT NULL) OR
        (shared_with_type = 'DOMAIN' AND target_domain_id IS NOT NULL) OR
        (shared_with_type = 'TENANT' AND target_tenant_id IS NOT NULL) OR
        (shared_with_type = 'TENANT_GROUP' AND target_tenant_group_id IS NOT NULL) OR
        (shared_with_type = 'GROUP' AND target_group_id IS NOT NULL) OR
        (shared_with_type = 'GLOBAL')
    ),
    -- Unique constraint for sharing_id within tenant context
    CONSTRAINT chk_sharing_id_unique UNIQUE (source_tenant_group_id, source_tenant_id, sharing_id)
);

-- =============================================================================
-- 2. PHTNAI_AI_AGENT_SPECIFICATION_PERMISSIONS - Granular Sharing Permissions
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_agent_specification_permissions CASCADE;

-- Create AI agent specification permissions table
CREATE TABLE phtnai_ai_agent_specification_permissions (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Foreign keys
    sharing_id UUID NOT NULL REFERENCES phtnai_ai_agent_specification_sharing(id) ON DELETE CASCADE,
    user_id UUID REFERENCES phtnai_users(id) ON DELETE CASCADE, -- NULL for role-based permissions
    role_id UUID REFERENCES phtnai_roles(id) ON DELETE CASCADE, -- NULL for user-specific permissions
    group_id UUID REFERENCES phtnai_groups(id) ON DELETE CASCADE, -- NULL for non-group permissions
    
    -- Permission details
    permission_type VARCHAR(20) NOT NULL, -- VIEW, COPY, MODIFY, DEPLOY, COMMENT, RATE, REPORT
    permission_level VARCHAR(20) DEFAULT 'STANDARD', -- BASIC, STANDARD, ADVANCED, FULL
    
    -- Access conditions and restrictions
    access_conditions JSONB DEFAULT '{}', -- Conditions for permission usage
    usage_restrictions JSONB DEFAULT '{}', -- Restrictions on how permission can be used
    time_restrictions JSONB DEFAULT '{}', -- Time-based restrictions
    context_restrictions JSONB DEFAULT '{}', -- Context-specific restrictions
    
    -- Temporal permission control
    effective_start_date DATE DEFAULT CURRENT_DATE,
    effective_end_date DATE,
    is_temporary BOOLEAN DEFAULT FALSE,
    
    -- Usage tracking
    usage_count INTEGER DEFAULT 0,
    last_used_at TIMESTAMP WITH TIME ZONE,
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, SUSPENDED, REVOKED, EXPIRED
    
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
    CONSTRAINT chk_permission_target CHECK (
        (user_id IS NOT NULL AND role_id IS NULL AND group_id IS NULL) OR
        (user_id IS NULL AND role_id IS NOT NULL AND group_id IS NULL) OR
        (user_id IS NULL AND role_id IS NULL AND group_id IS NOT NULL)
    )
);

-- Create unique index for permission assignment (using COALESCE for nullable fields)
CREATE UNIQUE INDEX idx_permission_unique ON phtnai_ai_agent_specification_permissions (
    sharing_id, 
    permission_type, 
    COALESCE(user_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(role_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(group_id, '00000000-0000-0000-0000-000000000000'::uuid)
);

-- =============================================================================
-- 3. PHTNAI_AI_AGENT_SPECIFICATION_ACCESS_LOG - Audit and Usage Tracking
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_agent_specification_access_log CASCADE;

-- Create AI agent specification access log table
CREATE TABLE phtnai_ai_agent_specification_access_log (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    
    -- Foreign keys
    sharing_id UUID NOT NULL REFERENCES phtnai_ai_agent_specification_sharing(id) ON DELETE CASCADE,
    specification_id UUID NOT NULL REFERENCES phtnai_ai_agent_catalog_specifications(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES phtnai_users(id) ON DELETE CASCADE,
    
    -- Access details
    access_type VARCHAR(20) NOT NULL, -- VIEW, COPY, MODIFY, DEPLOY, COMMENT, DOWNLOAD, EXPORT
    access_method VARCHAR(20) DEFAULT 'UI', -- UI, API, CLI, SYNC, AUTOMATED
    access_source VARCHAR(100), -- Source application or system
    
    -- Request and response details
    request_details JSONB DEFAULT '{}', -- Details of the access request
    response_details JSONB DEFAULT '{}', -- Details of the access response
    operation_details JSONB DEFAULT '{}', -- Details of the operation performed
    
    -- Context information
    session_id VARCHAR(255), -- Session identifier
    ip_address INET, -- IP address of the accessor
    user_agent TEXT, -- User agent string
    geolocation JSONB DEFAULT '{}', -- Geographic location information
    
    -- Security and authentication
    authentication_method VARCHAR(20), -- PASSWORD, MFA, SSO, API_KEY, CERTIFICATE
    authorization_context JSONB DEFAULT '{}', -- Authorization context and tokens
    security_context JSONB DEFAULT '{}', -- Security context and clearance
    
    -- Timing and performance
    access_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    operation_duration_ms INTEGER, -- Duration of operation in milliseconds
    response_time_ms INTEGER, -- Response time in milliseconds
    
    -- Success and error tracking
    success BOOLEAN NOT NULL, -- Whether access was successful
    error_code VARCHAR(50), -- Error code if access failed
    error_message TEXT, -- Error message if access failed
    warning_messages JSONB DEFAULT '[]', -- Array of warning messages
    
    -- Data and resource access
    data_accessed JSONB DEFAULT '{}', -- Details of data accessed
    resources_consumed JSONB DEFAULT '{}', -- Resources consumed during access
    modifications_made JSONB DEFAULT '{}', -- Modifications made (if any)
    
    -- Compliance and audit
    compliance_status VARCHAR(20) DEFAULT 'COMPLIANT', -- COMPLIANT, NON_COMPLIANT, UNDER_REVIEW
    audit_level VARCHAR(20) DEFAULT 'STANDARD', -- MINIMAL, STANDARD, DETAILED, COMPREHENSIVE
    regulatory_context JSONB DEFAULT '[]', -- Regulatory frameworks applicable
    
    -- Risk and security assessment
    risk_level VARCHAR(20) DEFAULT 'LOW', -- LOW, MEDIUM, HIGH, CRITICAL
    security_events JSONB DEFAULT '[]', -- Array of security events during access
    anomaly_detected BOOLEAN DEFAULT FALSE, -- Whether any anomalies were detected
    threat_indicators JSONB DEFAULT '[]', -- Array of threat indicators
    
    -- Business context
    business_purpose TEXT, -- Business purpose of the access
    project_context JSONB DEFAULT '{}', -- Project context information
    cost_impact DECIMAL(10,2), -- Cost impact of the access
    
    -- Follow-up and outcomes
    follow_up_required BOOLEAN DEFAULT FALSE, -- Whether follow-up is required
    follow_up_notes TEXT, -- Follow-up notes and actions
    outcome_summary JSONB DEFAULT '{}', -- Summary of access outcomes
    
    -- Related records
    related_access_logs JSONB DEFAULT '[]', -- Array of related access log IDs
    incident_id UUID, -- Related incident ID if applicable
    support_ticket_id UUID, -- Related support ticket ID if applicable
    
    -- Metadata and extensibility
    metadata JSONB DEFAULT '{}', -- Additional metadata
    custom_fields JSONB DEFAULT '{}', -- Custom fields for extensibility
    tags JSONB DEFAULT '[]', -- Array of tags for categorization
    
    -- Constraints
    CONSTRAINT chk_operation_duration CHECK (operation_duration_ms IS NULL OR operation_duration_ms >= 0),
    CONSTRAINT chk_response_time CHECK (response_time_ms IS NULL OR response_time_ms >= 0),
    CONSTRAINT chk_cost_impact CHECK (cost_impact IS NULL OR cost_impact >= 0)
);

-- =============================================================================
-- CREATE INDEXES FOR ALL SHARING TABLES
-- =============================================================================

-- Indexes for phtnai_ai_agent_specification_sharing
CREATE INDEX idx_phtnai_ai_agent_specification_sharing_sharing_id ON phtnai_ai_agent_specification_sharing(sharing_id);
CREATE INDEX idx_phtnai_ai_agent_specification_sharing_specification_id ON phtnai_ai_agent_specification_sharing(specification_id);
CREATE INDEX idx_phtnai_ai_agent_specification_sharing_shared_by ON phtnai_ai_agent_specification_sharing(shared_by_user_id);
CREATE INDEX idx_phtnai_ai_agent_specification_sharing_shared_with_type ON phtnai_ai_agent_specification_sharing(shared_with_type);
CREATE INDEX idx_phtnai_ai_agent_specification_sharing_shared_with_id ON phtnai_ai_agent_specification_sharing(shared_with_id);
CREATE INDEX idx_phtnai_ai_agent_specification_sharing_source_context ON phtnai_ai_agent_specification_sharing(source_tenant_group_id, source_tenant_id, source_domain_id, source_team_id, source_project_id);
CREATE INDEX idx_phtnai_ai_agent_specification_sharing_target_context ON phtnai_ai_agent_specification_sharing(target_tenant_group_id, target_tenant_id, target_domain_id, target_team_id, target_project_id);
CREATE INDEX idx_phtnai_ai_agent_specification_sharing_status ON phtnai_ai_agent_specification_sharing(status);
CREATE INDEX idx_phtnai_ai_agent_specification_sharing_approval_status ON phtnai_ai_agent_specification_sharing(approval_status);
CREATE INDEX idx_phtnai_ai_agent_specification_sharing_effective_dates ON phtnai_ai_agent_specification_sharing(effective_start_date, effective_end_date);
CREATE INDEX idx_phtnai_ai_agent_specification_sharing_shared_at ON phtnai_ai_agent_specification_sharing(shared_at);
CREATE INDEX idx_phtnai_ai_agent_specification_sharing_not_deleted ON phtnai_ai_agent_specification_sharing(id) WHERE is_deleted = FALSE;

-- Indexes for phtnai_ai_agent_specification_permissions
CREATE INDEX idx_phtnai_ai_agent_specification_permissions_sharing_id ON phtnai_ai_agent_specification_permissions(sharing_id);
CREATE INDEX idx_phtnai_ai_agent_specification_permissions_user_id ON phtnai_ai_agent_specification_permissions(user_id);
CREATE INDEX idx_phtnai_ai_agent_specification_permissions_role_id ON phtnai_ai_agent_specification_permissions(role_id);
CREATE INDEX idx_phtnai_ai_agent_specification_permissions_group_id ON phtnai_ai_agent_specification_permissions(group_id);
CREATE INDEX idx_phtnai_ai_agent_specification_permissions_permission_type ON phtnai_ai_agent_specification_permissions(permission_type);
CREATE INDEX idx_phtnai_ai_agent_specification_permissions_status ON phtnai_ai_agent_specification_permissions(status);
CREATE INDEX idx_phtnai_ai_agent_specification_permissions_effective_dates ON phtnai_ai_agent_specification_permissions(effective_start_date, effective_end_date);
CREATE INDEX idx_phtnai_ai_agent_specification_permissions_not_deleted ON phtnai_ai_agent_specification_permissions(id) WHERE is_deleted = FALSE;

-- Indexes for phtnai_ai_agent_specification_access_log
CREATE INDEX idx_phtnai_ai_agent_specification_access_log_sharing_id ON phtnai_ai_agent_specification_access_log(sharing_id);
CREATE INDEX idx_phtnai_ai_agent_specification_access_log_specification_id ON phtnai_ai_agent_specification_access_log(specification_id);
CREATE INDEX idx_phtnai_ai_agent_specification_access_log_user_id ON phtnai_ai_agent_specification_access_log(user_id);
CREATE INDEX idx_phtnai_ai_agent_specification_access_log_access_type ON phtnai_ai_agent_specification_access_log(access_type);
CREATE INDEX idx_phtnai_ai_agent_specification_access_log_access_timestamp ON phtnai_ai_agent_specification_access_log(access_timestamp);
CREATE INDEX idx_phtnai_ai_agent_specification_access_log_success ON phtnai_ai_agent_specification_access_log(success);
CREATE INDEX idx_phtnai_ai_agent_specification_access_log_ip_address ON phtnai_ai_agent_specification_access_log(ip_address);
CREATE INDEX idx_phtnai_ai_agent_specification_access_log_risk_level ON phtnai_ai_agent_specification_access_log(risk_level);
CREATE INDEX idx_phtnai_ai_agent_specification_access_log_anomaly_detected ON phtnai_ai_agent_specification_access_log(anomaly_detected);

-- Composite indexes for common queries
CREATE INDEX idx_sharing_active_by_target ON phtnai_ai_agent_specification_sharing(shared_with_type, shared_with_id, status) WHERE is_deleted = FALSE AND status = 'ACTIVE';
CREATE INDEX idx_sharing_by_user_and_type ON phtnai_ai_agent_specification_sharing(shared_by_user_id, shared_with_type, status) WHERE is_deleted = FALSE;
CREATE INDEX idx_permissions_by_sharing_and_type ON phtnai_ai_agent_specification_permissions(sharing_id, permission_type, status) WHERE is_deleted = FALSE;
CREATE INDEX idx_access_log_by_user_and_time ON phtnai_ai_agent_specification_access_log(user_id, access_timestamp) WHERE success = TRUE;

-- GIN indexes for JSONB fields
CREATE INDEX idx_sharing_permissions_gin ON phtnai_ai_agent_specification_sharing USING GIN(permissions) WHERE permissions != '{}'::jsonb;
CREATE INDEX idx_sharing_access_conditions_gin ON phtnai_ai_agent_specification_sharing USING GIN(access_conditions) WHERE access_conditions != '{}'::jsonb;
CREATE INDEX idx_permissions_access_conditions_gin ON phtnai_ai_agent_specification_permissions USING GIN(access_conditions) WHERE access_conditions != '{}'::jsonb;
CREATE INDEX idx_access_log_security_events_gin ON phtnai_ai_agent_specification_access_log USING GIN(security_events) WHERE security_events != '[]'::jsonb;

-- Add comments for documentation
COMMENT ON TABLE phtnai_ai_agent_specification_sharing IS 'Sharing mechanism for AI agent specifications across projects, teams, and domains';
COMMENT ON TABLE phtnai_ai_agent_specification_permissions IS 'Granular permissions for shared AI agent specifications';
COMMENT ON TABLE phtnai_ai_agent_specification_access_log IS 'Comprehensive audit log for AI agent specification access and usage';

-- Create triggers for all tables
CREATE OR REPLACE FUNCTION update_ai_agent_sharing_tables_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    NEW.version = OLD.version + 1;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply triggers to all sharing tables
CREATE TRIGGER trigger_phtnai_ai_agent_specification_sharing_updated_at
    BEFORE UPDATE ON phtnai_ai_agent_specification_sharing
    FOR EACH ROW EXECUTE FUNCTION update_ai_agent_sharing_tables_updated_at();

CREATE TRIGGER trigger_phtnai_ai_agent_specification_permissions_updated_at
    BEFORE UPDATE ON phtnai_ai_agent_specification_permissions
    FOR EACH ROW EXECUTE FUNCTION update_ai_agent_sharing_tables_updated_at();

-- Create trigger for usage tracking in access log
CREATE OR REPLACE FUNCTION update_sharing_usage_statistics()
RETURNS TRIGGER AS $$
BEGIN
    -- Update sharing table usage statistics
    UPDATE phtnai_ai_agent_specification_sharing
    SET 
        access_count = access_count + 1,
        last_accessed_at = NEW.access_timestamp,
        updated_at = CURRENT_TIMESTAMP
    WHERE id = NEW.sharing_id;
    
    -- Set first_accessed_at if this is the first access
    UPDATE phtnai_ai_agent_specification_sharing
    SET first_accessed_at = NEW.access_timestamp
    WHERE id = NEW.sharing_id AND first_accessed_at IS NULL;
    
    -- Update copy count if this was a copy operation
    IF NEW.access_type = 'COPY' AND NEW.success = TRUE THEN
        UPDATE phtnai_ai_agent_specification_sharing
        SET copy_count = copy_count + 1
        WHERE id = NEW.sharing_id;
    END IF;
    
    -- Update deployment count if this was a deploy operation
    IF NEW.access_type = 'DEPLOY' AND NEW.success = TRUE THEN
        UPDATE phtnai_ai_agent_specification_sharing
        SET deployment_count = deployment_count + 1
        WHERE id = NEW.sharing_id;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_update_sharing_usage_statistics
    AFTER INSERT ON phtnai_ai_agent_specification_access_log
    FOR EACH ROW
    EXECUTE FUNCTION update_sharing_usage_statistics();

\echo 'Created AI agent specification sharing system with granular permissions and comprehensive audit logging';
