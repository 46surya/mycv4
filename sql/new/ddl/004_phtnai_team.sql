-- =============================================================================
-- PHTN AI Platform - Team Table
-- Database: phtnai-platform-db
-- Multi-tenant architecture - Teams within domains
-- Created: 2025-10-09
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_team CASCADE;

-- Create team table
CREATE TABLE phtnai_team (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    team_id VARCHAR(100) NOT NULL,
    
    -- Foreign keys for multi-tenant hierarchy
    tenant_group_id UUID NOT NULL REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL REFERENCES phtnai_tenant(id) ON DELETE CASCADE,
    domain_id UUID NOT NULL REFERENCES phtnai_domain(id) ON DELETE CASCADE,
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    
    -- Team type and classification
    team_type VARCHAR(50) NOT NULL DEFAULT 'FUNCTIONAL', -- FUNCTIONAL, CROSS_FUNCTIONAL, PROJECT, TEMPORARY, VIRTUAL
    team_size_category VARCHAR(20) DEFAULT 'SMALL', -- SMALL (2-8), MEDIUM (9-15), LARGE (16+)
    specialty VARCHAR(100), -- e.g., 'Frontend Development', 'Data Science', 'DevOps'
    
    -- Team hierarchy and organization
    parent_team_id UUID REFERENCES phtnai_team(id), -- For nested teams
    team_level INTEGER DEFAULT 1, -- 1=top level, 2=sub-team, etc.
    
    -- Leadership and management
    team_lead_user_id UUID, -- Will reference phtnai_users(id) when created
    manager_user_id UUID, -- Will reference phtnai_users(id) when created
    scrum_master_user_id UUID, -- Will reference phtnai_users(id) when created
    
    -- Contact and communication
    primary_email VARCHAR(255),
    slack_channel VARCHAR(100),
    teams_channel VARCHAR(100),
    wiki_url VARCHAR(500),
    
    -- Location and work arrangements
    primary_location VARCHAR(255),
    timezone VARCHAR(50) DEFAULT 'UTC',
    work_arrangement VARCHAR(20) DEFAULT 'HYBRID', -- REMOTE, HYBRID, ONSITE
    
    -- Configuration and limits
    max_members INTEGER DEFAULT 20,
    max_projects INTEGER DEFAULT 10,
    max_agents INTEGER DEFAULT 5,
    
    -- Team-specific settings
    team_settings JSONB DEFAULT '{}',
    collaboration_tools JSONB DEFAULT '{}', -- Preferred tools and integrations
    meeting_preferences JSONB DEFAULT '{}', -- Meeting schedules and preferences
    
    -- Skills and capabilities
    core_skills JSONB DEFAULT '[]', -- Array of team's core skills
    technologies JSONB DEFAULT '[]', -- Array of technologies used
    certifications JSONB DEFAULT '[]', -- Array of team certifications
    
    -- Performance and metrics
    performance_metrics JSONB DEFAULT '{}',
    kpi_targets JSONB DEFAULT '{}',
    success_criteria JSONB DEFAULT '{}',
    
    -- Agent and AI configuration
    allowed_agent_types JSONB DEFAULT '[]', -- Agent types this team can use
    team_agent_config JSONB DEFAULT '{}', -- Team-specific agent configurations
    ai_tool_preferences JSONB DEFAULT '{}', -- Preferred AI tools and models
    
    -- Project and workflow management
    project_methodology VARCHAR(50) DEFAULT 'AGILE', -- AGILE, WATERFALL, KANBAN, SCRUM
    sprint_duration_weeks INTEGER DEFAULT 2,
    workflow_settings JSONB DEFAULT '{}',
    
    -- Budget and resources
    budget_allocation DECIMAL(12,2),
    cost_center VARCHAR(50),
    resource_allocation JSONB DEFAULT '{}',
    
    -- Security and access
    security_clearance_level VARCHAR(50) DEFAULT 'STANDARD', -- STANDARD, ELEVATED, RESTRICTED
    access_policies JSONB DEFAULT '{}',
    data_access_rules JSONB DEFAULT '{}',
    
    -- Collaboration and communication
    external_collaborators JSONB DEFAULT '[]', -- External team members or partners
    communication_protocols JSONB DEFAULT '{}',
    escalation_procedures JSONB DEFAULT '{}',
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, INACTIVE, SUSPENDED, DISBANDED, ARCHIVED
    formation_date DATE,
    target_dissolution_date DATE,
    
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
    CONSTRAINT chk_team_level CHECK (team_level > 0 AND team_level <= 5),
    CONSTRAINT chk_max_members CHECK (max_members > 0 AND max_members <= 100),
    CONSTRAINT chk_sprint_duration CHECK (sprint_duration_weeks > 0 AND sprint_duration_weeks <= 8),
    CONSTRAINT chk_budget_allocation CHECK (budget_allocation >= 0)
);

-- Create indexes for performance
CREATE INDEX idx_phtnai_team_team_id ON phtnai_team(team_id);
CREATE INDEX idx_phtnai_team_tenant_group_id ON phtnai_team(tenant_group_id);
CREATE INDEX idx_phtnai_team_tenant_id ON phtnai_team(tenant_id);
CREATE INDEX idx_phtnai_team_domain_id ON phtnai_team(domain_id);
CREATE INDEX idx_phtnai_team_name ON phtnai_team(name);
CREATE INDEX idx_phtnai_team_status ON phtnai_team(status);
CREATE INDEX idx_phtnai_team_team_type ON phtnai_team(team_type);
CREATE INDEX idx_phtnai_team_specialty ON phtnai_team(specialty);
CREATE INDEX idx_phtnai_team_parent_id ON phtnai_team(parent_team_id);
CREATE INDEX idx_phtnai_team_level ON phtnai_team(team_level);
CREATE INDEX idx_phtnai_team_lead ON phtnai_team(team_lead_user_id);
CREATE INDEX idx_phtnai_team_manager ON phtnai_team(manager_user_id);
CREATE INDEX idx_phtnai_team_created_at ON phtnai_team(created_at);
CREATE INDEX idx_phtnai_team_not_deleted ON phtnai_team(id) WHERE is_deleted = FALSE;
CREATE INDEX idx_phtnai_team_formation_date ON phtnai_team(formation_date);

-- Create unique constraint on tenant_group_id + tenant_id + domain_id + team_id for active records
CREATE UNIQUE INDEX idx_phtnai_team_unique_active 
ON phtnai_team(tenant_group_id, tenant_id, domain_id, team_id) 
WHERE is_deleted = FALSE;

-- Create composite index for domain + team lookups
CREATE INDEX idx_phtnai_team_domain_lookup 
ON phtnai_team(domain_id, team_id) 
WHERE is_deleted = FALSE;

-- Create index for hierarchy queries
CREATE INDEX idx_phtnai_team_hierarchy 
ON phtnai_team(domain_id, parent_team_id, team_level) 
WHERE is_deleted = FALSE;

-- Add comments for documentation
COMMENT ON TABLE phtnai_team IS 'Teams within domains for organizing users and projects';
COMMENT ON COLUMN phtnai_team.team_id IS 'Unique identifier for team within domain';
COMMENT ON COLUMN phtnai_team.tenant_group_id IS 'Reference to parent tenant group for complete isolation';
COMMENT ON COLUMN phtnai_team.tenant_id IS 'Reference to parent tenant';
COMMENT ON COLUMN phtnai_team.domain_id IS 'Reference to parent domain';
COMMENT ON COLUMN phtnai_team.team_type IS 'Classification of team purpose and structure';
COMMENT ON COLUMN phtnai_team.parent_team_id IS 'Reference to parent team for nested structures';
COMMENT ON COLUMN phtnai_team.team_settings IS 'JSON object containing team-specific configuration';
COMMENT ON COLUMN phtnai_team.core_skills IS 'Array of team core competencies and skills';
COMMENT ON COLUMN phtnai_team.allowed_agent_types IS 'Array of agent types this team can utilize';
COMMENT ON COLUMN phtnai_team.project_methodology IS 'Project management methodology used by team';

-- Create trigger for updated_at
CREATE OR REPLACE FUNCTION update_phtnai_team_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    NEW.version = OLD.version + 1;
    
    -- Auto-set team_level based on parent
    IF NEW.parent_team_id IS NULL THEN
        NEW.team_level = 1;
    ELSE
        SELECT team_level + 1
        INTO NEW.team_level
        FROM phtnai_team 
        WHERE id = NEW.parent_team_id;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_team_updated_at
    BEFORE UPDATE ON phtnai_team
    FOR EACH ROW
    EXECUTE FUNCTION update_phtnai_team_updated_at();

-- Create trigger for team_level on insert
CREATE OR REPLACE FUNCTION set_phtnai_team_level()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.parent_team_id IS NULL THEN
        NEW.team_level = 1;
    ELSE
        SELECT team_level + 1
        INTO NEW.team_level
        FROM phtnai_team 
        WHERE id = NEW.parent_team_id;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_team_set_level
    BEFORE INSERT ON phtnai_team
    FOR EACH ROW
    EXECUTE FUNCTION set_phtnai_team_level();

\echo 'Created phtnai_team table with indexes, triggers, and hierarchy support';
