-- =============================================================================
-- PHTN AI Platform - AI Agent Management Tables
-- Database: phtnai-platform-db
-- Complete AI agent lifecycle: Categories → Templates → Specifications → Instances
-- Created: 2025-10-09
-- =============================================================================

-- =============================================================================
-- 1. PHTNAI_AI_AGENT_CATALOG - Categories of AI Agents
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_agent_catalog CASCADE;

-- Create AI agent catalog (categories) table
CREATE TABLE phtnai_ai_agent_catalog (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    catalog_id VARCHAR(100) UNIQUE NOT NULL,
    
    -- Multi-tenant context
    tenant_group_id UUID REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE, -- NULL for global categories
    tenant_id UUID REFERENCES phtnai_tenant(id) ON DELETE CASCADE, -- NULL for global/tenant-group categories
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    
    -- Category hierarchy and organization
    parent_catalog_id UUID REFERENCES phtnai_ai_agent_catalog(id), -- For nested categories
    category_level INTEGER DEFAULT 1, -- 1=top level, 2=sub-category, etc.
    category_path VARCHAR(500), -- Materialized path for hierarchy queries
    sort_order INTEGER DEFAULT 100, -- Display order within parent
    
    -- Category classification
    category_type VARCHAR(50) NOT NULL DEFAULT 'FUNCTIONAL', -- FUNCTIONAL, INDUSTRY, TECHNICAL, DEPLOYMENT, INTERACTION
    classification VARCHAR(100), -- Based on tree structure (CONVERSATIONAL, ANALYTICAL, etc.)
    scope VARCHAR(30) DEFAULT 'GENERAL', -- GENERAL, SPECIALIZED, ENTERPRISE, RESEARCH, EMERGING
    
    -- Metadata and characteristics
    icon_url VARCHAR(500), -- Category icon URL
    color_code VARCHAR(7), -- Hex color code for UI
    tags JSONB DEFAULT '[]', -- Array of tags for categorization
    metadata JSONB DEFAULT '{}', -- Additional metadata
    
    -- Category specifications
    typical_use_cases JSONB DEFAULT '[]', -- Array of typical use cases
    target_industries JSONB DEFAULT '[]', -- Array of target industries
    technical_requirements JSONB DEFAULT '{}', -- Technical requirements for agents in this category
    
    -- Agent type associations
    supported_agent_types JSONB DEFAULT '[]', -- Array of agent type IDs from phtnai_ai_agent_types
    default_agent_type_id UUID REFERENCES phtnai_ai_agent_types(id), -- Default agent type for this category
    
    -- Performance and quality
    maturity_level VARCHAR(20) DEFAULT 'STABLE', -- EXPERIMENTAL, BETA, STABLE, MATURE
    popularity_score DECIMAL(5,2) DEFAULT 0.00, -- Popularity score (0-100)
    success_rate DECIMAL(5,2) DEFAULT 0.00, -- Success rate for agents in this category
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, DEPRECATED, ARCHIVED, UNDER_DEVELOPMENT
    is_featured BOOLEAN DEFAULT FALSE, -- Whether category is featured
    is_recommended BOOLEAN DEFAULT FALSE, -- Whether category is recommended
    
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
    CONSTRAINT chk_category_level CHECK (category_level > 0 AND category_level <= 10),
    CONSTRAINT chk_popularity_score CHECK (popularity_score >= 0.00 AND popularity_score <= 100.00),
    CONSTRAINT chk_success_rate CHECK (success_rate >= 0.00 AND success_rate <= 100.00)
);

-- =============================================================================
-- 2. PHTNAI_AI_AGENT_CATALOG_TEMPLATES - Predefined AI Agents
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_agent_catalog_templates CASCADE;

-- Create AI agent catalog templates table
CREATE TABLE phtnai_ai_agent_catalog_templates (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    template_id VARCHAR(100) NOT NULL,
    
    -- Multi-tenant context
    tenant_group_id UUID REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE, -- NULL for global templates
    tenant_id UUID REFERENCES phtnai_tenant(id) ON DELETE CASCADE, -- NULL for global/tenant-group templates
    
    -- Foreign key relationships
    catalog_id UUID NOT NULL REFERENCES phtnai_ai_agent_catalog(id) ON DELETE CASCADE, -- Parent category
    agent_type_id UUID NOT NULL REFERENCES phtnai_ai_agent_types(id) ON DELETE CASCADE, -- Agent architecture type
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    short_description VARCHAR(500), -- Brief description for listings
    
    -- Template classification
    template_type VARCHAR(50) DEFAULT 'STANDARD', -- STANDARD, PREMIUM, ENTERPRISE, CUSTOM, EXPERIMENTAL
    complexity_level VARCHAR(20) DEFAULT 'INTERMEDIATE', -- BASIC, INTERMEDIATE, ADVANCED, EXPERT, MASTER
    difficulty_score INTEGER DEFAULT 5, -- 1-10 difficulty scale
    
    -- Template specifications
    configuration_template JSONB NOT NULL DEFAULT '{}', -- Default configuration template
    parameter_definitions JSONB DEFAULT '{}', -- Parameter definitions and constraints
    required_parameters JSONB DEFAULT '[]', -- Array of required parameters
    optional_parameters JSONB DEFAULT '[]', -- Array of optional parameters
    
    -- Capabilities and features
    primary_capabilities JSONB DEFAULT '[]', -- Array of primary capabilities
    secondary_capabilities JSONB DEFAULT '[]', -- Array of secondary capabilities
    supported_operations JSONB DEFAULT '[]', -- Array of supported operations
    integration_points JSONB DEFAULT '[]', -- Array of integration capabilities
    
    -- Technical specifications
    resource_requirements JSONB DEFAULT '{}', -- CPU, memory, storage requirements
    performance_characteristics JSONB DEFAULT '{}', -- Response time, throughput, etc.
    scalability_options JSONB DEFAULT '{}', -- Scaling options and limits
    deployment_options JSONB DEFAULT '[]', -- Array of deployment options
    
    -- AI/ML specifications
    model_requirements JSONB DEFAULT '{}', -- AI model requirements
    training_requirements JSONB DEFAULT '{}', -- Training data and process requirements
    inference_specifications JSONB DEFAULT '{}', -- Inference requirements and constraints
    
    -- Business and usage
    target_audience JSONB DEFAULT '[]', -- Array of target user types
    use_case_examples JSONB DEFAULT '[]', -- Array of use case examples
    success_metrics JSONB DEFAULT '{}', -- Success metrics and KPIs
    roi_indicators JSONB DEFAULT '{}', -- ROI and business value indicators
    
    -- Pricing and licensing
    pricing_model VARCHAR(50) DEFAULT 'FREEMIUM', -- FREE, FREEMIUM, PAID, ENTERPRISE, CUSTOM
    base_cost DECIMAL(10,2) DEFAULT 0.00, -- Base cost for template usage
    usage_cost_model JSONB DEFAULT '{}', -- Usage-based cost model
    licensing_terms TEXT, -- Licensing terms and conditions
    
    -- Quality and reliability
    quality_score DECIMAL(5,2) DEFAULT 0.00, -- Quality score (0-100)
    reliability_rating DECIMAL(5,2) DEFAULT 0.00, -- Reliability rating (0-100)
    user_rating DECIMAL(3,2) DEFAULT 0.00, -- User rating (0-5.00)
    review_count INTEGER DEFAULT 0, -- Number of user reviews
    
    -- Documentation and support
    documentation_url VARCHAR(500), -- Documentation URL
    tutorial_url VARCHAR(500), -- Tutorial URL
    example_implementations JSONB DEFAULT '[]', -- Array of example implementations
    support_resources JSONB DEFAULT '{}', -- Support resources and contacts
    
    -- Lifecycle and versioning
    template_version VARCHAR(20) DEFAULT '1.0.0', -- Template version
    changelog JSONB DEFAULT '[]', -- Array of version changes
    deprecation_date DATE, -- When template will be deprecated
    replacement_template_id UUID REFERENCES phtnai_ai_agent_catalog_templates(id), -- Replacement template
    
    -- Usage and analytics
    usage_count INTEGER DEFAULT 0, -- Number of times template was used
    deployment_count INTEGER DEFAULT 0, -- Number of deployments from this template
    success_count INTEGER DEFAULT 0, -- Number of successful deployments
    last_used_at TIMESTAMP WITH TIME ZONE, -- When template was last used
    
    -- Status and availability
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, DEPRECATED, ARCHIVED, UNDER_DEVELOPMENT
    availability VARCHAR(20) DEFAULT 'PUBLIC', -- PUBLIC, PRIVATE, BETA, ENTERPRISE_ONLY
    is_featured BOOLEAN DEFAULT FALSE, -- Whether template is featured
    is_recommended BOOLEAN DEFAULT FALSE, -- Whether template is recommended
    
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
    CONSTRAINT chk_difficulty_score CHECK (difficulty_score >= 1 AND difficulty_score <= 10),
    CONSTRAINT chk_quality_score CHECK (quality_score >= 0.00 AND quality_score <= 100.00),
    CONSTRAINT chk_reliability_rating CHECK (reliability_rating >= 0.00 AND reliability_rating <= 100.00),
    CONSTRAINT chk_user_rating CHECK (user_rating >= 0.00 AND user_rating <= 5.00),
    CONSTRAINT chk_usage_counts CHECK (usage_count >= 0 AND deployment_count >= 0 AND success_count >= 0),
    CONSTRAINT chk_base_cost CHECK (base_cost >= 0.00)
);

-- Create unique index for tenant context + template_id (using COALESCE for nullable fields)
CREATE UNIQUE INDEX idx_template_unique ON phtnai_ai_agent_catalog_templates (
    COALESCE(tenant_group_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(tenant_id, '00000000-0000-0000-0000-000000000000'::uuid),
    template_id
);

-- =============================================================================
-- 3. PHTNAI_AI_AGENT_CATALOG_SPECIFICATIONS - User-Created Agent Specifications
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_agent_catalog_specifications CASCADE;

-- Create AI agent catalog specifications table
CREATE TABLE phtnai_ai_agent_catalog_specifications (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    specification_id VARCHAR(100) NOT NULL,
    
    -- Multi-tenant context (always required for user specifications)
    tenant_group_id UUID NOT NULL REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL REFERENCES phtnai_tenant(id) ON DELETE CASCADE,
    domain_id UUID NOT NULL REFERENCES phtnai_domain(id) ON DELETE CASCADE,
    team_id UUID NOT NULL REFERENCES phtnai_team(id) ON DELETE CASCADE,
    project_id UUID NOT NULL REFERENCES phtnai_projects(id) ON DELETE CASCADE,
    
    -- Foreign key relationships
    template_id UUID NOT NULL REFERENCES phtnai_ai_agent_catalog_templates(id) ON DELETE CASCADE, -- Base template
    catalog_id UUID NOT NULL REFERENCES phtnai_ai_agent_catalog(id) ON DELETE CASCADE, -- Category
    agent_type_id UUID NOT NULL REFERENCES phtnai_ai_agent_types(id) ON DELETE CASCADE, -- Architecture type
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    business_justification TEXT, -- Business reason for creating this specification
    
    -- Specification details
    specification_type VARCHAR(50) DEFAULT 'CUSTOM', -- CUSTOM, MODIFIED_TEMPLATE, COMPOSITE, EXPERIMENTAL
    customization_level VARCHAR(20) DEFAULT 'MODERATE', -- MINIMAL, MODERATE, EXTENSIVE, COMPLETE_CUSTOM
    
    -- Configuration and parameters
    agent_configuration JSONB NOT NULL DEFAULT '{}', -- Complete agent configuration
    custom_parameters JSONB DEFAULT '{}', -- Custom parameters beyond template
    environment_variables JSONB DEFAULT '{}', -- Environment-specific variables
    secrets_configuration JSONB DEFAULT '{}', -- Secrets and sensitive configuration
    
    -- Functional specifications
    functional_requirements JSONB DEFAULT '[]', -- Array of functional requirements
    non_functional_requirements JSONB DEFAULT '{}', -- Performance, security, etc.
    acceptance_criteria JSONB DEFAULT '[]', -- Array of acceptance criteria
    testing_requirements JSONB DEFAULT '{}', -- Testing requirements and procedures
    
    -- Integration and connectivity
    input_interfaces JSONB DEFAULT '[]', -- Array of input interface definitions
    output_interfaces JSONB DEFAULT '[]', -- Array of output interface definitions
    api_specifications JSONB DEFAULT '{}', -- API specifications and contracts
    webhook_configurations JSONB DEFAULT '[]', -- Webhook configurations
    
    -- Resource and deployment specifications
    resource_specifications JSONB DEFAULT '{}', -- CPU, memory, storage specifications
    deployment_specifications JSONB DEFAULT '{}', -- Deployment requirements and constraints
    scaling_specifications JSONB DEFAULT '{}', -- Scaling rules and parameters
    monitoring_specifications JSONB DEFAULT '{}', -- Monitoring and observability specs
    
    -- Security and compliance
    security_requirements JSONB DEFAULT '{}', -- Security requirements and policies
    compliance_requirements JSONB DEFAULT '[]', -- Array of compliance requirements
    data_privacy_specifications JSONB DEFAULT '{}', -- Data privacy and protection specs
    audit_requirements JSONB DEFAULT '{}', -- Audit and logging requirements
    
    -- Quality and performance
    performance_targets JSONB DEFAULT '{}', -- Performance targets and SLAs
    quality_gates JSONB DEFAULT '[]', -- Array of quality gates and checkpoints
    success_criteria JSONB DEFAULT '{}', -- Success criteria and metrics
    failure_handling JSONB DEFAULT '{}', -- Failure handling and recovery procedures
    
    -- Lifecycle and versioning
    specification_version VARCHAR(20) DEFAULT '1.0.0', -- Specification version
    changelog JSONB DEFAULT '[]', -- Array of version changes
    approval_status VARCHAR(20) DEFAULT 'DRAFT', -- DRAFT, REVIEW, APPROVED, REJECTED, DEPRECATED
    approved_by_user_id UUID REFERENCES phtnai_users(id), -- Who approved the specification
    approved_at TIMESTAMP WITH TIME ZONE, -- When approved
    
    -- Cost and budget
    estimated_cost DECIMAL(12,2), -- Estimated cost for implementation
    budget_allocation DECIMAL(12,2), -- Allocated budget
    cost_model JSONB DEFAULT '{}', -- Cost model and breakdown
    roi_projections JSONB DEFAULT '{}', -- ROI projections and analysis
    
    -- Implementation tracking
    implementation_status VARCHAR(20) DEFAULT 'PLANNED', -- PLANNED, IN_PROGRESS, IMPLEMENTED, DEPLOYED, RETIRED
    implementation_progress DECIMAL(5,2) DEFAULT 0.00, -- Implementation progress percentage
    implementation_notes TEXT, -- Implementation notes and updates
    
    -- Usage and feedback
    usage_statistics JSONB DEFAULT '{}', -- Usage statistics and analytics
    user_feedback JSONB DEFAULT '[]', -- Array of user feedback
    performance_metrics JSONB DEFAULT '{}', -- Actual performance metrics
    lessons_learned JSONB DEFAULT '[]', -- Array of lessons learned
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, INACTIVE, DEPRECATED, ARCHIVED
    lifecycle_stage VARCHAR(20) DEFAULT 'DESIGN', -- DESIGN, DEVELOPMENT, TESTING, PRODUCTION, MAINTENANCE
    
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
    CONSTRAINT chk_implementation_progress CHECK (implementation_progress >= 0.00 AND implementation_progress <= 100.00),
    CONSTRAINT chk_estimated_cost CHECK (estimated_cost IS NULL OR estimated_cost >= 0),
    CONSTRAINT chk_budget_allocation CHECK (budget_allocation IS NULL OR budget_allocation >= 0),
    -- Unique constraint for project + specification_id
    CONSTRAINT chk_specification_unique UNIQUE (project_id, specification_id)
);

-- =============================================================================
-- 4. PHTNAI_AI_AGENT_CATALOG_INSTANCES - Deployed AI Agent Instances
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_agent_catalog_instances CASCADE;

-- Create AI agent catalog instances table
CREATE TABLE phtnai_ai_agent_catalog_instances (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    instance_id VARCHAR(100) NOT NULL,
    
    -- Multi-tenant context (always required for instances)
    tenant_group_id UUID NOT NULL REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL REFERENCES phtnai_tenant(id) ON DELETE CASCADE,
    domain_id UUID NOT NULL REFERENCES phtnai_domain(id) ON DELETE CASCADE,
    team_id UUID NOT NULL REFERENCES phtnai_team(id) ON DELETE CASCADE,
    project_id UUID NOT NULL REFERENCES phtnai_projects(id) ON DELETE CASCADE,
    
    -- Foreign key relationships
    specification_id UUID NOT NULL REFERENCES phtnai_ai_agent_catalog_specifications(id) ON DELETE CASCADE, -- Source specification
    template_id UUID NOT NULL REFERENCES phtnai_ai_agent_catalog_templates(id) ON DELETE CASCADE, -- Base template
    catalog_id UUID NOT NULL REFERENCES phtnai_ai_agent_catalog(id) ON DELETE CASCADE, -- Category
    agent_type_id UUID NOT NULL REFERENCES phtnai_ai_agent_types(id) ON DELETE CASCADE, -- Architecture type
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    
    -- Instance details
    instance_type VARCHAR(50) DEFAULT 'PRODUCTION', -- DEVELOPMENT, TESTING, STAGING, PRODUCTION, SANDBOX
    environment VARCHAR(20) NOT NULL, -- DEV, QA, STAGING, PROD
    deployment_target VARCHAR(50) DEFAULT 'CLOUD', -- CLOUD, ON_PREMISE, HYBRID, EDGE, MOBILE
    
    -- Runtime configuration
    runtime_configuration JSONB NOT NULL DEFAULT '{}', -- Current runtime configuration
    environment_variables JSONB DEFAULT '{}', -- Environment-specific variables
    secrets_references JSONB DEFAULT '{}', -- References to secrets (not actual secrets)
    feature_flags JSONB DEFAULT '{}', -- Feature flags and toggles
    
    -- Deployment information
    deployment_id VARCHAR(100), -- External deployment system ID
    container_image VARCHAR(500), -- Container image reference
    deployment_manifest JSONB DEFAULT '{}', -- Kubernetes/Docker deployment manifest
    service_endpoints JSONB DEFAULT '[]', -- Array of service endpoints
    
    -- Resource allocation
    allocated_resources JSONB DEFAULT '{}', -- Actually allocated resources
    resource_limits JSONB DEFAULT '{}', -- Resource limits and quotas
    auto_scaling_config JSONB DEFAULT '{}', -- Auto-scaling configuration
    
    -- Status and health
    operational_status VARCHAR(20) DEFAULT 'STOPPED', -- STOPPED, STARTING, RUNNING, STOPPING, ERROR, MAINTENANCE
    health_status VARCHAR(20) DEFAULT 'UNKNOWN', -- HEALTHY, DEGRADED, UNHEALTHY, UNKNOWN
    last_health_check TIMESTAMP WITH TIME ZONE, -- Last health check timestamp
    uptime_percentage DECIMAL(5,2) DEFAULT 0.00, -- Uptime percentage
    
    -- Performance metrics
    performance_metrics JSONB DEFAULT '{}', -- Real-time performance metrics
    usage_statistics JSONB DEFAULT '{}', -- Usage statistics and analytics
    error_statistics JSONB DEFAULT '{}', -- Error rates and statistics
    cost_metrics JSONB DEFAULT '{}', -- Cost metrics and tracking
    
    -- Lifecycle management
    deployment_date TIMESTAMP WITH TIME ZONE, -- When instance was deployed
    last_deployment_date TIMESTAMP WITH TIME ZONE, -- Last deployment/update
    planned_retirement_date DATE, -- Planned retirement date
    actual_retirement_date DATE, -- Actual retirement date
    
    -- Monitoring and observability
    monitoring_enabled BOOLEAN DEFAULT TRUE, -- Whether monitoring is enabled
    logging_level VARCHAR(20) DEFAULT 'INFO', -- DEBUG, INFO, WARN, ERROR, FATAL
    metrics_collection BOOLEAN DEFAULT TRUE, -- Whether metrics collection is enabled
    tracing_enabled BOOLEAN DEFAULT FALSE, -- Whether distributed tracing is enabled
    
    -- Security and access
    access_controls JSONB DEFAULT '{}', -- Access control configuration
    network_policies JSONB DEFAULT '{}', -- Network policies and restrictions
    security_context JSONB DEFAULT '{}', -- Security context and permissions
    
    -- Backup and recovery
    backup_configuration JSONB DEFAULT '{}', -- Backup configuration and schedule
    recovery_procedures JSONB DEFAULT '{}', -- Recovery procedures and RTO/RPO
    disaster_recovery_plan JSONB DEFAULT '{}', -- Disaster recovery plan
    
    -- Integration and connectivity
    connected_services JSONB DEFAULT '[]', -- Array of connected services
    api_integrations JSONB DEFAULT '[]', -- Array of API integrations
    data_sources JSONB DEFAULT '[]', -- Array of data sources
    notification_channels JSONB DEFAULT '[]', -- Array of notification channels
    
    -- Compliance and governance
    compliance_status JSONB DEFAULT '{}', -- Compliance status by framework
    governance_policies JSONB DEFAULT '{}', -- Applied governance policies
    audit_configuration JSONB DEFAULT '{}', -- Audit configuration and retention
    
    -- Maintenance and updates
    maintenance_window JSONB DEFAULT '{}', -- Maintenance window configuration
    update_policy VARCHAR(20) DEFAULT 'MANUAL', -- MANUAL, AUTOMATIC, SCHEDULED, APPROVAL_REQUIRED
    last_updated TIMESTAMP WITH TIME ZONE, -- Last update timestamp
    next_maintenance_date DATE, -- Next scheduled maintenance
    
    -- Troubleshooting and support
    troubleshooting_info JSONB DEFAULT '{}', -- Troubleshooting information and logs
    support_tickets JSONB DEFAULT '[]', -- Array of related support tickets
    known_issues JSONB DEFAULT '[]', -- Array of known issues
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, INACTIVE, SUSPENDED, TERMINATED, ERROR
    lifecycle_stage VARCHAR(20) DEFAULT 'DEPLOYED', -- DEPLOYED, RUNNING, MAINTENANCE, RETIRING, RETIRED
    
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
    CONSTRAINT chk_uptime_percentage CHECK (uptime_percentage >= 0.00 AND uptime_percentage <= 100.00),
    CONSTRAINT chk_implementation_progress CHECK (implementation_progress >= 0.00 AND implementation_progress <= 100.00),
    -- Unique constraint for environment + instance_id
    CONSTRAINT chk_instance_unique UNIQUE (project_id, environment, instance_id)
);

-- =============================================================================
-- CREATE INDEXES FOR ALL TABLES
-- =============================================================================

-- Indexes for phtnai_ai_agent_catalog
CREATE INDEX idx_phtnai_ai_agent_catalog_catalog_id ON phtnai_ai_agent_catalog(catalog_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_tenant_group_id ON phtnai_ai_agent_catalog(tenant_group_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_tenant_id ON phtnai_ai_agent_catalog(tenant_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_parent_id ON phtnai_ai_agent_catalog(parent_catalog_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_category_type ON phtnai_ai_agent_catalog(category_type);
CREATE INDEX idx_phtnai_ai_agent_catalog_classification ON phtnai_ai_agent_catalog(classification);
CREATE INDEX idx_phtnai_ai_agent_catalog_status ON phtnai_ai_agent_catalog(status);
CREATE INDEX idx_phtnai_ai_agent_catalog_featured ON phtnai_ai_agent_catalog(is_featured);
CREATE INDEX idx_phtnai_ai_agent_catalog_not_deleted ON phtnai_ai_agent_catalog(id) WHERE is_deleted = FALSE;

-- Indexes for phtnai_ai_agent_catalog_templates
CREATE INDEX idx_phtnai_ai_agent_catalog_templates_template_id ON phtnai_ai_agent_catalog_templates(template_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_templates_tenant_group_id ON phtnai_ai_agent_catalog_templates(tenant_group_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_templates_tenant_id ON phtnai_ai_agent_catalog_templates(tenant_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_templates_catalog_id ON phtnai_ai_agent_catalog_templates(catalog_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_templates_agent_type_id ON phtnai_ai_agent_catalog_templates(agent_type_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_templates_template_type ON phtnai_ai_agent_catalog_templates(template_type);
CREATE INDEX idx_phtnai_ai_agent_catalog_templates_complexity_level ON phtnai_ai_agent_catalog_templates(complexity_level);
CREATE INDEX idx_phtnai_ai_agent_catalog_templates_status ON phtnai_ai_agent_catalog_templates(status);
CREATE INDEX idx_phtnai_ai_agent_catalog_templates_availability ON phtnai_ai_agent_catalog_templates(availability);
CREATE INDEX idx_phtnai_ai_agent_catalog_templates_featured ON phtnai_ai_agent_catalog_templates(is_featured);
CREATE INDEX idx_phtnai_ai_agent_catalog_templates_not_deleted ON phtnai_ai_agent_catalog_templates(id) WHERE is_deleted = FALSE;

-- Indexes for phtnai_ai_agent_catalog_specifications
CREATE INDEX idx_phtnai_ai_agent_catalog_specifications_specification_id ON phtnai_ai_agent_catalog_specifications(specification_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_specifications_tenant_group_id ON phtnai_ai_agent_catalog_specifications(tenant_group_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_specifications_tenant_id ON phtnai_ai_agent_catalog_specifications(tenant_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_specifications_domain_id ON phtnai_ai_agent_catalog_specifications(domain_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_specifications_team_id ON phtnai_ai_agent_catalog_specifications(team_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_specifications_project_id ON phtnai_ai_agent_catalog_specifications(project_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_specifications_template_id ON phtnai_ai_agent_catalog_specifications(template_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_specifications_catalog_id ON phtnai_ai_agent_catalog_specifications(catalog_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_specifications_agent_type_id ON phtnai_ai_agent_catalog_specifications(agent_type_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_specifications_approval_status ON phtnai_ai_agent_catalog_specifications(approval_status);
CREATE INDEX idx_phtnai_ai_agent_catalog_specifications_implementation_status ON phtnai_ai_agent_catalog_specifications(implementation_status);
CREATE INDEX idx_phtnai_ai_agent_catalog_specifications_lifecycle_stage ON phtnai_ai_agent_catalog_specifications(lifecycle_stage);
CREATE INDEX idx_phtnai_ai_agent_catalog_specifications_created_by ON phtnai_ai_agent_catalog_specifications(created_by);
CREATE INDEX idx_phtnai_ai_agent_catalog_specifications_not_deleted ON phtnai_ai_agent_catalog_specifications(id) WHERE is_deleted = FALSE;

-- Indexes for phtnai_ai_agent_catalog_instances
CREATE INDEX idx_phtnai_ai_agent_catalog_instances_instance_id ON phtnai_ai_agent_catalog_instances(instance_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_instances_tenant_group_id ON phtnai_ai_agent_catalog_instances(tenant_group_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_instances_tenant_id ON phtnai_ai_agent_catalog_instances(tenant_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_instances_domain_id ON phtnai_ai_agent_catalog_instances(domain_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_instances_team_id ON phtnai_ai_agent_catalog_instances(team_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_instances_project_id ON phtnai_ai_agent_catalog_instances(project_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_instances_specification_id ON phtnai_ai_agent_catalog_instances(specification_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_instances_template_id ON phtnai_ai_agent_catalog_instances(template_id);
CREATE INDEX idx_phtnai_ai_agent_catalog_instances_environment ON phtnai_ai_agent_catalog_instances(environment);
CREATE INDEX idx_phtnai_ai_agent_catalog_instances_operational_status ON phtnai_ai_agent_catalog_instances(operational_status);
CREATE INDEX idx_phtnai_ai_agent_catalog_instances_health_status ON phtnai_ai_agent_catalog_instances(health_status);
CREATE INDEX idx_phtnai_ai_agent_catalog_instances_deployment_date ON phtnai_ai_agent_catalog_instances(deployment_date);
CREATE INDEX idx_phtnai_ai_agent_catalog_instances_lifecycle_stage ON phtnai_ai_agent_catalog_instances(lifecycle_stage);
CREATE INDEX idx_phtnai_ai_agent_catalog_instances_created_by ON phtnai_ai_agent_catalog_instances(created_by);
CREATE INDEX idx_phtnai_ai_agent_catalog_instances_not_deleted ON phtnai_ai_agent_catalog_instances(id) WHERE is_deleted = FALSE;

-- Composite indexes for common queries
CREATE INDEX idx_ai_agent_catalog_hierarchy ON phtnai_ai_agent_catalog(parent_catalog_id, category_level) WHERE is_deleted = FALSE;
CREATE INDEX idx_ai_agent_templates_catalog_type ON phtnai_ai_agent_catalog_templates(catalog_id, template_type) WHERE is_deleted = FALSE;
CREATE INDEX idx_ai_agent_specs_project_status ON phtnai_ai_agent_catalog_specifications(project_id, approval_status, implementation_status) WHERE is_deleted = FALSE;
CREATE INDEX idx_ai_agent_instances_env_status ON phtnai_ai_agent_catalog_instances(environment, operational_status, health_status) WHERE is_deleted = FALSE;

-- GIN indexes for JSONB fields
CREATE INDEX idx_ai_agent_catalog_tags ON phtnai_ai_agent_catalog USING GIN(tags) WHERE tags != '[]'::jsonb;
CREATE INDEX idx_ai_agent_templates_capabilities ON phtnai_ai_agent_catalog_templates USING GIN(primary_capabilities) WHERE primary_capabilities != '[]'::jsonb;
CREATE INDEX idx_ai_agent_specs_requirements ON phtnai_ai_agent_catalog_specifications USING GIN(functional_requirements) WHERE functional_requirements != '[]'::jsonb;
CREATE INDEX idx_ai_agent_instances_performance ON phtnai_ai_agent_catalog_instances USING GIN(performance_metrics) WHERE performance_metrics != '{}'::jsonb;

-- Add comments for documentation
COMMENT ON TABLE phtnai_ai_agent_catalog IS 'Categories and hierarchical organization of AI agents';
COMMENT ON TABLE phtnai_ai_agent_catalog_templates IS 'Predefined AI agent templates ready for customization';
COMMENT ON TABLE phtnai_ai_agent_catalog_specifications IS 'User-created agent specifications based on templates';
COMMENT ON TABLE phtnai_ai_agent_catalog_instances IS 'Deployed AI agent instances across environments';

-- Create triggers for all tables
CREATE OR REPLACE FUNCTION update_ai_agent_tables_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    NEW.version = OLD.version + 1;
    
    -- Auto-generate display_name if not provided
    IF NEW.display_name IS NULL OR NEW.display_name = '' THEN
        NEW.display_name = NEW.name;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply triggers to all AI agent tables
CREATE TRIGGER trigger_phtnai_ai_agent_catalog_updated_at
    BEFORE UPDATE ON phtnai_ai_agent_catalog
    FOR EACH ROW EXECUTE FUNCTION update_ai_agent_tables_updated_at();

CREATE TRIGGER trigger_phtnai_ai_agent_catalog_templates_updated_at
    BEFORE UPDATE ON phtnai_ai_agent_catalog_templates
    FOR EACH ROW EXECUTE FUNCTION update_ai_agent_tables_updated_at();

CREATE TRIGGER trigger_phtnai_ai_agent_catalog_specifications_updated_at
    BEFORE UPDATE ON phtnai_ai_agent_catalog_specifications
    FOR EACH ROW EXECUTE FUNCTION update_ai_agent_tables_updated_at();

CREATE TRIGGER trigger_phtnai_ai_agent_catalog_instances_updated_at
    BEFORE UPDATE ON phtnai_ai_agent_catalog_instances
    FOR EACH ROW EXECUTE FUNCTION update_ai_agent_tables_updated_at();

\echo 'Created complete AI agent management system: Categories → Templates → Specifications → Instances';
