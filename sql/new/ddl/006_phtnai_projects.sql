-- =============================================================================
-- PHTN AI Platform - Projects Table
-- Database: phtnai-platform-db
-- Multi-tenant architecture - Projects within teams and domains
-- Created: 2025-10-09
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_projects CASCADE;

-- Create projects table
CREATE TABLE phtnai_projects (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id VARCHAR(100) NOT NULL,
    
    -- Foreign keys for multi-tenant hierarchy
    tenant_group_id UUID NOT NULL REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL REFERENCES phtnai_tenant(id) ON DELETE CASCADE,
    domain_id UUID NOT NULL REFERENCES phtnai_domain(id) ON DELETE CASCADE,
    primary_team_id UUID NOT NULL REFERENCES phtnai_team(id) ON DELETE CASCADE,
    
    -- Project leadership
    project_manager_id UUID REFERENCES phtnai_users(id), -- Project manager
    project_owner_id UUID REFERENCES phtnai_users(id), -- Business owner
    tech_lead_id UUID REFERENCES phtnai_users(id), -- Technical lead
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    project_code VARCHAR(50), -- Short code for project identification
    
    -- Project classification
    project_type VARCHAR(50) NOT NULL DEFAULT 'DEVELOPMENT', -- DEVELOPMENT, RESEARCH, MAINTENANCE, INTEGRATION
    category VARCHAR(100), -- e.g., 'Web Application', 'AI/ML', 'Infrastructure'
    subcategory VARCHAR(100), -- e.g., 'Frontend', 'Backend', 'Data Pipeline'
    priority VARCHAR(20) DEFAULT 'MEDIUM', -- LOW, MEDIUM, HIGH, CRITICAL
    
    -- Project hierarchy and relationships
    parent_project_id UUID REFERENCES phtnai_projects(id), -- For project hierarchies
    project_level INTEGER DEFAULT 1, -- 1=main project, 2=sub-project, etc.
    related_projects JSONB DEFAULT '[]', -- Array of related project IDs
    
    -- Timeline and scheduling
    planned_start_date DATE,
    planned_end_date DATE,
    actual_start_date DATE,
    actual_end_date DATE,
    estimated_duration_days INTEGER,
    
    -- Budget and resources
    budget_allocated DECIMAL(12,2),
    budget_spent DECIMAL(12,2) DEFAULT 0,
    cost_center VARCHAR(50),
    billing_code VARCHAR(50),
    
    -- Resource allocation
    estimated_effort_hours DECIMAL(10,2),
    actual_effort_hours DECIMAL(10,2) DEFAULT 0,
    max_team_size INTEGER DEFAULT 10,
    current_team_size INTEGER DEFAULT 0,
    
    -- Project methodology and workflow
    methodology VARCHAR(50) DEFAULT 'AGILE', -- AGILE, WATERFALL, KANBAN, SCRUM, HYBRID
    sprint_duration_weeks INTEGER DEFAULT 2,
    workflow_settings JSONB DEFAULT '{}',
    
    -- Status and progress
    status VARCHAR(20) DEFAULT 'PLANNING', -- PLANNING, ACTIVE, ON_HOLD, COMPLETED, CANCELLED, ARCHIVED
    progress_percentage DECIMAL(5,2) DEFAULT 0.00,
    health_status VARCHAR(20) DEFAULT 'GREEN', -- GREEN, YELLOW, RED
    
    -- Milestones and deliverables
    milestones JSONB DEFAULT '[]', -- Array of project milestones
    deliverables JSONB DEFAULT '[]', -- Array of project deliverables
    success_criteria JSONB DEFAULT '{}', -- Success criteria and KPIs
    
    -- Technology and tools
    tech_stack JSONB DEFAULT '[]', -- Array of technologies used
    tools_used JSONB DEFAULT '[]', -- Array of tools and platforms
    repositories JSONB DEFAULT '[]', -- Code repositories
    
    -- AI and automation
    ai_agents_used JSONB DEFAULT '[]', -- AI agents utilized in project
    automation_tools JSONB DEFAULT '[]', -- Automation tools and scripts
    ai_assistance_level VARCHAR(20) DEFAULT 'MODERATE', -- LOW, MODERATE, HIGH, EXTENSIVE
    
    -- Quality and compliance
    quality_gates JSONB DEFAULT '[]', -- Quality checkpoints
    compliance_requirements JSONB DEFAULT '[]', -- Regulatory compliance needs
    security_requirements JSONB DEFAULT '{}', -- Security requirements and standards
    
    -- Communication and documentation
    communication_plan JSONB DEFAULT '{}', -- Communication strategy
    documentation_links JSONB DEFAULT '[]', -- Links to project documentation
    meeting_schedule JSONB DEFAULT '{}', -- Regular meeting schedule
    
    -- Risk and issue management
    risks JSONB DEFAULT '[]', -- Project risks and mitigation plans
    issues JSONB DEFAULT '[]', -- Current issues and blockers
    dependencies JSONB DEFAULT '[]', -- Project dependencies
    
    -- Stakeholders and approvals
    stakeholders JSONB DEFAULT '[]', -- Project stakeholders
    approval_workflow JSONB DEFAULT '{}', -- Approval process and gates
    sign_off_required BOOLEAN DEFAULT FALSE,
    
    -- Performance metrics
    performance_metrics JSONB DEFAULT '{}', -- Project performance indicators
    velocity_metrics JSONB DEFAULT '{}', -- Development velocity tracking
    quality_metrics JSONB DEFAULT '{}', -- Quality measurements
    
    -- Integration and external systems
    external_integrations JSONB DEFAULT '[]', -- External system integrations
    api_endpoints JSONB DEFAULT '{}', -- Project API endpoints
    third_party_services JSONB DEFAULT '[]', -- Third-party services used
    
    -- Lessons learned and retrospectives
    lessons_learned JSONB DEFAULT '[]', -- Captured lessons learned
    retrospective_notes JSONB DEFAULT '{}', -- Retrospective feedback
    best_practices JSONB DEFAULT '[]', -- Best practices identified
    
    -- Archive and closure
    closure_notes TEXT, -- Project closure documentation
    post_mortem_completed BOOLEAN DEFAULT FALSE,
    archive_location VARCHAR(500), -- Location of archived project data
    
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
    CONSTRAINT chk_project_level CHECK (project_level > 0 AND project_level <= 5),
    CONSTRAINT chk_progress_percentage CHECK (progress_percentage >= 0 AND progress_percentage <= 100),
    CONSTRAINT chk_budget_spent CHECK (budget_spent >= 0),
    CONSTRAINT chk_actual_effort_hours CHECK (actual_effort_hours >= 0),
    CONSTRAINT chk_max_team_size CHECK (max_team_size > 0 AND max_team_size <= 100),
    CONSTRAINT chk_current_team_size CHECK (current_team_size >= 0),
    CONSTRAINT chk_sprint_duration CHECK (sprint_duration_weeks > 0 AND sprint_duration_weeks <= 8),
    CONSTRAINT chk_date_logic CHECK (
        (planned_start_date IS NULL OR planned_end_date IS NULL OR planned_start_date <= planned_end_date) AND
        (actual_start_date IS NULL OR actual_end_date IS NULL OR actual_start_date <= actual_end_date)
    )
);

-- Create indexes for performance
CREATE INDEX idx_phtnai_projects_project_id ON phtnai_projects(project_id);
CREATE INDEX idx_phtnai_projects_tenant_group_id ON phtnai_projects(tenant_group_id);
CREATE INDEX idx_phtnai_projects_tenant_id ON phtnai_projects(tenant_id);
CREATE INDEX idx_phtnai_projects_domain_id ON phtnai_projects(domain_id);
CREATE INDEX idx_phtnai_projects_primary_team_id ON phtnai_projects(primary_team_id);
CREATE INDEX idx_phtnai_projects_name ON phtnai_projects(name);
CREATE INDEX idx_phtnai_projects_status ON phtnai_projects(status);
CREATE INDEX idx_phtnai_projects_project_type ON phtnai_projects(project_type);
CREATE INDEX idx_phtnai_projects_category ON phtnai_projects(category);
CREATE INDEX idx_phtnai_projects_priority ON phtnai_projects(priority);
CREATE INDEX idx_phtnai_projects_health_status ON phtnai_projects(health_status);
CREATE INDEX idx_phtnai_projects_parent_id ON phtnai_projects(parent_project_id);
CREATE INDEX idx_phtnai_projects_project_level ON phtnai_projects(project_level);
CREATE INDEX idx_phtnai_projects_project_manager ON phtnai_projects(project_manager_id);
CREATE INDEX idx_phtnai_projects_project_owner ON phtnai_projects(project_owner_id);
CREATE INDEX idx_phtnai_projects_tech_lead ON phtnai_projects(tech_lead_id);
CREATE INDEX idx_phtnai_projects_planned_dates ON phtnai_projects(planned_start_date, planned_end_date);
CREATE INDEX idx_phtnai_projects_actual_dates ON phtnai_projects(actual_start_date, actual_end_date);
CREATE INDEX idx_phtnai_projects_created_at ON phtnai_projects(created_at);
CREATE INDEX idx_phtnai_projects_not_deleted ON phtnai_projects(id) WHERE is_deleted = FALSE;
CREATE INDEX idx_phtnai_projects_active ON phtnai_projects(status) WHERE status IN ('PLANNING', 'ACTIVE');

-- Create unique constraint on tenant_group_id + tenant_id + domain_id + project_id for active records
CREATE UNIQUE INDEX idx_phtnai_projects_unique_active 
ON phtnai_projects(tenant_group_id, tenant_id, domain_id, project_id) 
WHERE is_deleted = FALSE;

-- Create composite index for team + project lookups
CREATE INDEX idx_phtnai_projects_team_lookup 
ON phtnai_projects(primary_team_id, project_id) 
WHERE is_deleted = FALSE;

-- Create index for hierarchy queries
CREATE INDEX idx_phtnai_projects_hierarchy 
ON phtnai_projects(domain_id, parent_project_id, project_level) 
WHERE is_deleted = FALSE;

-- Create index for budget tracking
CREATE INDEX idx_phtnai_projects_budget ON phtnai_projects(budget_allocated, budget_spent) 
WHERE budget_allocated IS NOT NULL;

-- Add comments for documentation
COMMENT ON TABLE phtnai_projects IS 'Projects within the multi-tenant platform hierarchy';
COMMENT ON COLUMN phtnai_projects.project_id IS 'Unique business identifier for project';
COMMENT ON COLUMN phtnai_projects.tenant_group_id IS 'Reference to parent tenant group for complete isolation';
COMMENT ON COLUMN phtnai_projects.tenant_id IS 'Reference to parent tenant';
COMMENT ON COLUMN phtnai_projects.domain_id IS 'Reference to parent domain';
COMMENT ON COLUMN phtnai_projects.primary_team_id IS 'Primary team responsible for project';
COMMENT ON COLUMN phtnai_projects.parent_project_id IS 'Reference to parent project for hierarchy';
COMMENT ON COLUMN phtnai_projects.methodology IS 'Project management methodology';
COMMENT ON COLUMN phtnai_projects.ai_agents_used IS 'Array of AI agents utilized in project';
COMMENT ON COLUMN phtnai_projects.tech_stack IS 'Array of technologies used in project';
COMMENT ON COLUMN phtnai_projects.milestones IS 'Array of project milestones and deadlines';
COMMENT ON COLUMN phtnai_projects.risks IS 'Array of project risks and mitigation strategies';

-- Create trigger for updated_at and calculated fields
CREATE OR REPLACE FUNCTION update_phtnai_projects_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    NEW.version = OLD.version + 1;
    
    -- Auto-set project_level based on parent
    IF NEW.parent_project_id IS NULL THEN
        NEW.project_level = 1;
    ELSE
        SELECT project_level + 1
        INTO NEW.project_level
        FROM phtnai_projects 
        WHERE id = NEW.parent_project_id;
    END IF;
    
    -- Auto-generate display_name if not provided
    IF NEW.display_name IS NULL OR NEW.display_name = '' THEN
        NEW.display_name = NEW.name;
    END IF;
    
    -- Calculate estimated duration if dates are provided
    IF NEW.planned_start_date IS NOT NULL AND NEW.planned_end_date IS NOT NULL THEN
        NEW.estimated_duration_days = NEW.planned_end_date - NEW.planned_start_date;
    END IF;
    
    -- Ensure budget_spent doesn't exceed budget_allocated
    IF NEW.budget_allocated IS NOT NULL AND NEW.budget_spent > NEW.budget_allocated THEN
        RAISE WARNING 'Budget spent (%) exceeds allocated budget (%)', NEW.budget_spent, NEW.budget_allocated;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_projects_updated_at
    BEFORE UPDATE ON phtnai_projects
    FOR EACH ROW
    EXECUTE FUNCTION update_phtnai_projects_updated_at();

-- Create trigger for calculated fields on insert
CREATE OR REPLACE FUNCTION set_phtnai_projects_calculated_fields()
RETURNS TRIGGER AS $$
BEGIN
    -- Auto-set project_level based on parent
    IF NEW.parent_project_id IS NULL THEN
        NEW.project_level = 1;
    ELSE
        SELECT project_level + 1
        INTO NEW.project_level
        FROM phtnai_projects 
        WHERE id = NEW.parent_project_id;
    END IF;
    
    -- Auto-generate display_name if not provided
    IF NEW.display_name IS NULL OR NEW.display_name = '' THEN
        NEW.display_name = NEW.name;
    END IF;
    
    -- Calculate estimated duration if dates are provided
    IF NEW.planned_start_date IS NOT NULL AND NEW.planned_end_date IS NOT NULL THEN
        NEW.estimated_duration_days = NEW.planned_end_date - NEW.planned_start_date;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_projects_set_calculated_fields
    BEFORE INSERT ON phtnai_projects
    FOR EACH ROW
    EXECUTE FUNCTION set_phtnai_projects_calculated_fields();

\echo 'Created phtnai_projects table with indexes, triggers, and project management features';
