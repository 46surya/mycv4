-- =============================================================================
-- PHTN AI Platform - AI Tool Management Tables
-- Database: phtnai-platform-db
-- Complete AI tool lifecycle: Catalog → Templates → Specifications → Instances
-- Created: 2025-10-09
-- =============================================================================

-- =============================================================================
-- 1. PHTNAI_AI_TOOL_CATALOG - Categories of AI Tools
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_tool_catalog CASCADE;

-- Create AI tool catalog (categories) table
CREATE TABLE phtnai_ai_tool_catalog (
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
    parent_catalog_id UUID REFERENCES phtnai_ai_tool_catalog(id), -- For nested categories
    category_level INTEGER DEFAULT 1, -- 1=top level, 2=sub-category, etc.
    category_path VARCHAR(500), -- Materialized path for hierarchy queries
    sort_order INTEGER DEFAULT 100, -- Display order within parent
    
    -- Category classification
    category_type VARCHAR(50) NOT NULL DEFAULT 'FUNCTIONAL', -- FUNCTIONAL, INDUSTRY, TECHNICAL, DEPLOYMENT, BUSINESS
    classification VARCHAR(100), -- Based on tree structure (CONTENT_CREATION, DESIGN, etc.)
    scope VARCHAR(30) DEFAULT 'GENERAL', -- GENERAL, SPECIALIZED, ENTERPRISE, EMERGING
    
    -- Metadata and characteristics
    icon_url VARCHAR(500), -- Category icon URL
    color_code VARCHAR(7), -- Hex color code for UI
    tags JSONB DEFAULT '[]', -- Array of tags for categorization
    metadata JSONB DEFAULT '{}', -- Additional metadata
    
    -- Category specifications
    typical_use_cases JSONB DEFAULT '[]', -- Array of typical use cases
    target_industries JSONB DEFAULT '[]', -- Array of target industries
    technical_requirements JSONB DEFAULT '{}', -- Technical requirements for tools in this category
    
    -- Tool characteristics
    tool_patterns JSONB DEFAULT '[]', -- Array of common tool patterns
    integration_patterns JSONB DEFAULT '[]', -- Array of integration patterns
    pricing_patterns JSONB DEFAULT '{}', -- Common pricing patterns for category
    
    -- Performance and quality
    maturity_level VARCHAR(20) DEFAULT 'STABLE', -- EXPERIMENTAL, BETA, STABLE, MATURE
    popularity_score DECIMAL(5,2) DEFAULT 0.00, -- Popularity score (0-100)
    adoption_rate DECIMAL(5,2) DEFAULT 0.00, -- Enterprise adoption rate
    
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
    CONSTRAINT chk_adoption_rate CHECK (adoption_rate >= 0.00 AND adoption_rate <= 100.00)
);

-- =============================================================================
-- 2. PHTNAI_AI_TOOL_TEMPLATES - Predefined AI Tools
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_tool_templates CASCADE;

-- Create AI tool templates table
CREATE TABLE phtnai_ai_tool_templates (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    template_id VARCHAR(100) NOT NULL,
    
    -- Multi-tenant context
    tenant_group_id UUID REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE, -- NULL for global templates
    tenant_id UUID REFERENCES phtnai_tenant(id) ON DELETE CASCADE, -- NULL for global/tenant-group templates
    
    -- Foreign key relationships
    catalog_id UUID NOT NULL REFERENCES phtnai_ai_tool_catalog(id) ON DELETE CASCADE, -- Parent category
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    short_description VARCHAR(500), -- Brief description for listings
    
    -- Tool specifications
    tool_type VARCHAR(100), -- e.g., 'API', 'SaaS', 'LIBRARY', 'FRAMEWORK', 'PLATFORM'
    vendor VARCHAR(100), -- Tool vendor/provider
    tool_version VARCHAR(50), -- Current version
    release_date DATE, -- Initial release date
    
    -- Integration and connectivity
    integration_type VARCHAR(50) DEFAULT 'API', -- API, WEBHOOK, SDK, PLUGIN, NATIVE, EMBEDDED
    api_documentation_url VARCHAR(500), -- API documentation URL
    sdk_languages JSONB DEFAULT '[]', -- Array of supported SDK languages
    webhook_support BOOLEAN DEFAULT FALSE, -- Whether tool supports webhooks
    
    -- Authentication and security
    authentication_methods JSONB DEFAULT '[]', -- Array of supported auth methods
    security_features JSONB DEFAULT '{}', -- Security features and capabilities
    compliance_certifications JSONB DEFAULT '[]', -- Array of compliance certifications
    data_privacy_features JSONB DEFAULT '{}', -- Data privacy and protection features
    
    -- Capabilities and features
    primary_capabilities JSONB DEFAULT '[]', -- Array of primary capabilities
    secondary_capabilities JSONB DEFAULT '[]', -- Array of secondary capabilities
    supported_formats JSONB DEFAULT '[]', -- Array of supported file/data formats
    output_formats JSONB DEFAULT '[]', -- Array of output formats
    
    -- Technical specifications
    rate_limits JSONB DEFAULT '{}', -- Rate limiting information
    data_limits JSONB DEFAULT '{}', -- Data size and volume limits
    performance_characteristics JSONB DEFAULT '{}', -- Performance metrics and benchmarks
    scalability_options JSONB DEFAULT '{}', -- Scaling options and limits
    
    -- Deployment and hosting
    deployment_options JSONB DEFAULT '[]', -- Array of deployment options
    hosting_requirements JSONB DEFAULT '{}', -- Hosting and infrastructure requirements
    cloud_support JSONB DEFAULT '[]', -- Array of supported cloud platforms
    on_premise_support BOOLEAN DEFAULT FALSE, -- Whether on-premise deployment is supported
    
    -- Pricing and licensing
    pricing_model VARCHAR(50) DEFAULT 'FREEMIUM', -- FREE, FREEMIUM, SUBSCRIPTION, PAY_PER_USE, ENTERPRISE
    free_tier_limits JSONB DEFAULT '{}', -- Free tier limitations
    subscription_tiers JSONB DEFAULT '[]', -- Array of subscription tiers
    enterprise_pricing BOOLEAN DEFAULT FALSE, -- Whether enterprise pricing is available
    cost_per_api_call DECIMAL(10,6), -- Cost per API call
    
    -- Quality and reliability
    quality_rating DECIMAL(3,2) DEFAULT 0.00, -- Quality rating (0-5.00)
    reliability_score DECIMAL(5,2) DEFAULT 0.00, -- Reliability score (0-100)
    user_satisfaction DECIMAL(3,2) DEFAULT 0.00, -- User satisfaction (0-5.00)
    review_count INTEGER DEFAULT 0, -- Number of user reviews
    
    -- Support and documentation
    documentation_quality DECIMAL(3,2) DEFAULT 0.00, -- Documentation quality (0-5.00)
    support_channels JSONB DEFAULT '[]', -- Array of support channels
    community_size INTEGER DEFAULT 0, -- Size of user community
    tutorial_availability BOOLEAN DEFAULT FALSE, -- Whether tutorials are available
    
    -- Usage and analytics
    usage_count INTEGER DEFAULT 0, -- Number of times template was used
    integration_count INTEGER DEFAULT 0, -- Number of integrations created
    success_rate DECIMAL(5,2) DEFAULT 0.00, -- Success rate of integrations
    last_used_at TIMESTAMP WITH TIME ZONE, -- When template was last used
    
    -- Business and market information
    market_position VARCHAR(20) DEFAULT 'EMERGING', -- LEADER, CHALLENGER, NICHE, EMERGING
    competitive_advantages JSONB DEFAULT '[]', -- Array of competitive advantages
    target_market JSONB DEFAULT '[]', -- Array of target market segments
    customer_base_size VARCHAR(20), -- STARTUP, SMB, ENTERPRISE, GLOBAL
    
    -- Innovation and development
    innovation_score DECIMAL(3,2) DEFAULT 0.00, -- Innovation score (0-5.00)
    development_activity VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, MODERATE, SLOW, INACTIVE
    roadmap_transparency BOOLEAN DEFAULT FALSE, -- Whether roadmap is public
    open_source BOOLEAN DEFAULT FALSE, -- Whether tool is open source
    
    -- Status and availability
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, DEPRECATED, ARCHIVED, UNDER_DEVELOPMENT
    availability_status VARCHAR(20) DEFAULT 'AVAILABLE', -- AVAILABLE, WAITLIST, BETA, DISCONTINUED
    is_featured BOOLEAN DEFAULT FALSE, -- Whether template is featured
    is_recommended BOOLEAN DEFAULT FALSE, -- Whether template is recommended
    
    -- Lifecycle and versioning
    template_version VARCHAR(20) DEFAULT '1.0.0', -- Template version
    last_updated_date DATE DEFAULT CURRENT_DATE, -- When template was last updated
    deprecation_date DATE, -- When template will be deprecated
    replacement_template_id UUID REFERENCES phtnai_ai_tool_templates(id), -- Replacement template
    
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
    CONSTRAINT chk_quality_rating CHECK (quality_rating >= 0.00 AND quality_rating <= 5.00),
    CONSTRAINT chk_reliability_score CHECK (reliability_score >= 0.00 AND reliability_score <= 100.00),
    CONSTRAINT chk_user_satisfaction CHECK (user_satisfaction >= 0.00 AND user_satisfaction <= 5.00),
    CONSTRAINT chk_success_rate CHECK (success_rate >= 0.00 AND success_rate <= 100.00),
    CONSTRAINT chk_innovation_score CHECK (innovation_score >= 0.00 AND innovation_score <= 5.00),
    CONSTRAINT chk_documentation_quality CHECK (documentation_quality >= 0.00 AND documentation_quality <= 5.00),
    CONSTRAINT chk_usage_counts CHECK (usage_count >= 0 AND integration_count >= 0),
    CONSTRAINT chk_community_size CHECK (community_size >= 0),
    CONSTRAINT chk_cost_per_api_call CHECK (cost_per_api_call IS NULL OR cost_per_api_call >= 0)
);

-- Create unique index for tenant context + template_id (using COALESCE for nullable fields)
CREATE UNIQUE INDEX idx_tool_template_unique ON phtnai_ai_tool_templates (
    COALESCE(tenant_group_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(tenant_id, '00000000-0000-0000-0000-000000000000'::uuid),
    template_id
);

-- =============================================================================
-- 3. PHTNAI_AI_TOOL_SPECIFICATIONS - User-Created Tool Specifications
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_tool_specifications CASCADE;

-- Create AI tool specifications table
CREATE TABLE phtnai_ai_tool_specifications (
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
    template_id UUID NOT NULL REFERENCES phtnai_ai_tool_templates(id) ON DELETE CASCADE, -- Base template
    catalog_id UUID NOT NULL REFERENCES phtnai_ai_tool_catalog(id) ON DELETE CASCADE, -- Category
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    business_justification TEXT, -- Business reason for creating this specification
    
    -- Specification details
    specification_type VARCHAR(50) DEFAULT 'CUSTOM', -- CUSTOM, MODIFIED_TEMPLATE, INTEGRATION, COMPOSITE
    customization_level VARCHAR(20) DEFAULT 'MODERATE', -- MINIMAL, MODERATE, EXTENSIVE, COMPLETE_CUSTOM
    
    -- Tool configuration
    tool_configuration JSONB NOT NULL DEFAULT '{}', -- Complete tool configuration
    integration_configuration JSONB DEFAULT '{}', -- Integration-specific configuration
    authentication_configuration JSONB DEFAULT '{}', -- Authentication setup
    api_configuration JSONB DEFAULT '{}', -- API configuration and endpoints
    
    -- Functional specifications
    functional_requirements JSONB DEFAULT '[]', -- Array of functional requirements
    integration_requirements JSONB DEFAULT '{}', -- Integration requirements and specifications
    data_flow_specifications JSONB DEFAULT '{}', -- Data flow and processing specs
    workflow_specifications JSONB DEFAULT '{}', -- Workflow integration specifications
    
    -- Performance and SLA requirements
    performance_requirements JSONB DEFAULT '{}', -- Performance targets and SLAs
    availability_requirements JSONB DEFAULT '{}', -- Availability and uptime requirements
    scalability_requirements JSONB DEFAULT '{}', -- Scalability requirements
    reliability_requirements JSONB DEFAULT '{}', -- Reliability and fault tolerance
    
    -- Security and compliance
    security_requirements JSONB DEFAULT '{}', -- Security requirements and policies
    compliance_requirements JSONB DEFAULT '[]', -- Array of compliance requirements
    data_privacy_specifications JSONB DEFAULT '{}', -- Data privacy and protection specs
    audit_requirements JSONB DEFAULT '{}', -- Audit and logging requirements
    
    -- Integration and connectivity
    input_specifications JSONB DEFAULT '[]', -- Array of input specifications
    output_specifications JSONB DEFAULT '[]', -- Array of output specifications
    webhook_specifications JSONB DEFAULT '[]', -- Webhook specifications
    event_specifications JSONB DEFAULT '{}', -- Event handling specifications
    
    -- Cost and budget
    estimated_cost DECIMAL(12,2), -- Estimated cost for implementation
    budget_allocation DECIMAL(12,2), -- Allocated budget
    cost_model JSONB DEFAULT '{}', -- Cost model and breakdown
    usage_projections JSONB DEFAULT '{}', -- Usage projections and estimates
    
    -- Lifecycle and versioning
    specification_version VARCHAR(20) DEFAULT '1.0.0', -- Specification version
    changelog JSONB DEFAULT '[]', -- Array of version changes
    approval_status VARCHAR(20) DEFAULT 'DRAFT', -- DRAFT, REVIEW, APPROVED, REJECTED, DEPRECATED
    approved_by_user_id UUID REFERENCES phtnai_users(id), -- Who approved the specification
    approved_at TIMESTAMP WITH TIME ZONE, -- When approved
    
    -- Implementation tracking
    implementation_status VARCHAR(20) DEFAULT 'PLANNED', -- PLANNED, IN_PROGRESS, IMPLEMENTED, DEPLOYED, RETIRED
    implementation_progress DECIMAL(5,2) DEFAULT 0.00, -- Implementation progress percentage
    implementation_notes TEXT, -- Implementation notes and updates
    
    -- Usage and feedback
    usage_statistics JSONB DEFAULT '{}', -- Usage statistics and analytics
    user_feedback JSONB DEFAULT '[]', -- Array of user feedback
    performance_metrics JSONB DEFAULT '{}', -- Actual performance metrics
    integration_health JSONB DEFAULT '{}', -- Integration health and status
    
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
-- 4. PHTNAI_AI_TOOL_INSTANCES - Deployed AI Tool Instances
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_tool_instances CASCADE;

-- Create AI tool instances table
CREATE TABLE phtnai_ai_tool_instances (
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
    specification_id UUID NOT NULL REFERENCES phtnai_ai_tool_specifications(id) ON DELETE CASCADE, -- Source specification
    template_id UUID NOT NULL REFERENCES phtnai_ai_tool_templates(id) ON DELETE CASCADE, -- Base template
    catalog_id UUID NOT NULL REFERENCES phtnai_ai_tool_catalog(id) ON DELETE CASCADE, -- Category
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    
    -- Instance details
    instance_type VARCHAR(50) DEFAULT 'PRODUCTION', -- DEVELOPMENT, TESTING, STAGING, PRODUCTION, SANDBOX
    environment VARCHAR(20) NOT NULL, -- DEV, QA, STAGING, PROD
    deployment_target VARCHAR(50) DEFAULT 'CLOUD', -- CLOUD, ON_PREMISE, HYBRID, SAAS, API_ONLY
    
    -- Tool runtime configuration
    runtime_configuration JSONB NOT NULL DEFAULT '{}', -- Current runtime configuration
    integration_configuration JSONB DEFAULT '{}', -- Integration configuration
    authentication_configuration JSONB DEFAULT '{}', -- Authentication configuration
    api_configuration JSONB DEFAULT '{}', -- API configuration and settings
    
    -- Connection and endpoint information
    api_endpoint VARCHAR(500), -- Tool API endpoint
    webhook_endpoints JSONB DEFAULT '[]', -- Array of webhook endpoints
    authentication_credentials JSONB DEFAULT '{}', -- Reference to credentials (not actual creds)
    connection_settings JSONB DEFAULT '{}', -- Connection settings and parameters
    
    -- Resource allocation and performance
    allocated_resources JSONB DEFAULT '{}', -- Actually allocated resources
    usage_limits JSONB DEFAULT '{}', -- Usage limits and quotas
    performance_targets JSONB DEFAULT '{}', -- Performance targets and SLAs
    rate_limiting_config JSONB DEFAULT '{}', -- Rate limiting configuration
    
    -- Status and health monitoring
    operational_status VARCHAR(20) DEFAULT 'STOPPED', -- STOPPED, STARTING, RUNNING, STOPPING, ERROR, MAINTENANCE
    health_status VARCHAR(20) DEFAULT 'UNKNOWN', -- HEALTHY, DEGRADED, UNHEALTHY, UNKNOWN
    connection_status VARCHAR(20) DEFAULT 'DISCONNECTED', -- CONNECTED, DISCONNECTED, ERROR, TIMEOUT
    last_health_check TIMESTAMP WITH TIME ZONE, -- Last health check timestamp
    uptime_percentage DECIMAL(5,2) DEFAULT 0.00, -- Uptime percentage
    
    -- Performance metrics and analytics
    performance_metrics JSONB DEFAULT '{}', -- Real-time performance metrics
    usage_statistics JSONB DEFAULT '{}', -- Usage statistics and analytics
    cost_metrics JSONB DEFAULT '{}', -- Cost metrics and tracking
    integration_metrics JSONB DEFAULT '{}', -- Integration performance metrics
    
    -- Error handling and reliability
    error_statistics JSONB DEFAULT '{}', -- Error rates and statistics
    retry_configuration JSONB DEFAULT '{}', -- Retry and failure handling configuration
    circuit_breaker_config JSONB DEFAULT '{}', -- Circuit breaker configuration
    fallback_configuration JSONB DEFAULT '{}', -- Fallback and redundancy configuration
    
    -- Lifecycle management
    deployment_date TIMESTAMP WITH TIME ZONE, -- When instance was deployed
    last_deployment_date TIMESTAMP WITH TIME ZONE, -- Last deployment/update
    last_configuration_update TIMESTAMP WITH TIME ZONE, -- Last configuration update
    planned_retirement_date DATE, -- Planned retirement date
    actual_retirement_date DATE, -- Actual retirement date
    
    -- Monitoring and observability
    monitoring_enabled BOOLEAN DEFAULT TRUE, -- Whether monitoring is enabled
    logging_level VARCHAR(20) DEFAULT 'INFO', -- DEBUG, INFO, WARN, ERROR, FATAL
    metrics_collection BOOLEAN DEFAULT TRUE, -- Whether metrics collection is enabled
    alerting_enabled BOOLEAN DEFAULT TRUE, -- Whether alerting is enabled
    
    -- Security and compliance
    security_configuration JSONB DEFAULT '{}', -- Security configuration
    compliance_status JSONB DEFAULT '{}', -- Compliance status by framework
    audit_configuration JSONB DEFAULT '{}', -- Audit configuration and retention
    data_encryption_config JSONB DEFAULT '{}', -- Data encryption configuration
    
    -- Integration and data flow
    connected_systems JSONB DEFAULT '[]', -- Array of connected systems
    data_sources JSONB DEFAULT '[]', -- Array of data sources
    data_destinations JSONB DEFAULT '[]', -- Array of data destinations
    transformation_rules JSONB DEFAULT '[]', -- Array of data transformation rules
    
    -- Maintenance and updates
    maintenance_window JSONB DEFAULT '{}', -- Maintenance window configuration
    update_policy VARCHAR(20) DEFAULT 'MANUAL', -- MANUAL, AUTOMATIC, SCHEDULED, APPROVAL_REQUIRED
    last_updated TIMESTAMP WITH TIME ZONE, -- Last update timestamp
    next_maintenance_date DATE, -- Next scheduled maintenance
    
    -- Troubleshooting and support
    troubleshooting_info JSONB DEFAULT '{}', -- Troubleshooting information and logs
    support_tickets JSONB DEFAULT '[]', -- Array of related support tickets
    known_issues JSONB DEFAULT '[]', -- Array of known issues
    workarounds JSONB DEFAULT '[]', -- Array of known workarounds
    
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
    -- Unique constraint for environment + instance_id
    CONSTRAINT chk_instance_unique UNIQUE (project_id, environment, instance_id)
);

-- =============================================================================
-- CREATE INDEXES FOR ALL TOOL TABLES
-- =============================================================================

-- Indexes for phtnai_ai_tool_catalog
CREATE INDEX idx_phtnai_ai_tool_catalog_catalog_id ON phtnai_ai_tool_catalog(catalog_id);
CREATE INDEX idx_phtnai_ai_tool_catalog_tenant_group_id ON phtnai_ai_tool_catalog(tenant_group_id);
CREATE INDEX idx_phtnai_ai_tool_catalog_tenant_id ON phtnai_ai_tool_catalog(tenant_id);
CREATE INDEX idx_phtnai_ai_tool_catalog_parent_id ON phtnai_ai_tool_catalog(parent_catalog_id);
CREATE INDEX idx_phtnai_ai_tool_catalog_category_type ON phtnai_ai_tool_catalog(category_type);
CREATE INDEX idx_phtnai_ai_tool_catalog_classification ON phtnai_ai_tool_catalog(classification);
CREATE INDEX idx_phtnai_ai_tool_catalog_status ON phtnai_ai_tool_catalog(status);
CREATE INDEX idx_phtnai_ai_tool_catalog_featured ON phtnai_ai_tool_catalog(is_featured);
CREATE INDEX idx_phtnai_ai_tool_catalog_not_deleted ON phtnai_ai_tool_catalog(id) WHERE is_deleted = FALSE;

-- Indexes for phtnai_ai_tool_templates
CREATE INDEX idx_phtnai_ai_tool_templates_template_id ON phtnai_ai_tool_templates(template_id);
CREATE INDEX idx_phtnai_ai_tool_templates_tenant_group_id ON phtnai_ai_tool_templates(tenant_group_id);
CREATE INDEX idx_phtnai_ai_tool_templates_tenant_id ON phtnai_ai_tool_templates(tenant_id);
CREATE INDEX idx_phtnai_ai_tool_templates_catalog_id ON phtnai_ai_tool_templates(catalog_id);
CREATE INDEX idx_phtnai_ai_tool_templates_tool_type ON phtnai_ai_tool_templates(tool_type);
CREATE INDEX idx_phtnai_ai_tool_templates_vendor ON phtnai_ai_tool_templates(vendor);
CREATE INDEX idx_phtnai_ai_tool_templates_integration_type ON phtnai_ai_tool_templates(integration_type);
CREATE INDEX idx_phtnai_ai_tool_templates_pricing_model ON phtnai_ai_tool_templates(pricing_model);
CREATE INDEX idx_phtnai_ai_tool_templates_market_position ON phtnai_ai_tool_templates(market_position);
CREATE INDEX idx_phtnai_ai_tool_templates_status ON phtnai_ai_tool_templates(status);
CREATE INDEX idx_phtnai_ai_tool_templates_availability_status ON phtnai_ai_tool_templates(availability_status);
CREATE INDEX idx_phtnai_ai_tool_templates_featured ON phtnai_ai_tool_templates(is_featured);
CREATE INDEX idx_phtnai_ai_tool_templates_not_deleted ON phtnai_ai_tool_templates(id) WHERE is_deleted = FALSE;

-- Indexes for phtnai_ai_tool_specifications
CREATE INDEX idx_phtnai_ai_tool_specifications_specification_id ON phtnai_ai_tool_specifications(specification_id);
CREATE INDEX idx_phtnai_ai_tool_specifications_tenant_group_id ON phtnai_ai_tool_specifications(tenant_group_id);
CREATE INDEX idx_phtnai_ai_tool_specifications_tenant_id ON phtnai_ai_tool_specifications(tenant_id);
CREATE INDEX idx_phtnai_ai_tool_specifications_domain_id ON phtnai_ai_tool_specifications(domain_id);
CREATE INDEX idx_phtnai_ai_tool_specifications_team_id ON phtnai_ai_tool_specifications(team_id);
CREATE INDEX idx_phtnai_ai_tool_specifications_project_id ON phtnai_ai_tool_specifications(project_id);
CREATE INDEX idx_phtnai_ai_tool_specifications_template_id ON phtnai_ai_tool_specifications(template_id);
CREATE INDEX idx_phtnai_ai_tool_specifications_catalog_id ON phtnai_ai_tool_specifications(catalog_id);
CREATE INDEX idx_phtnai_ai_tool_specifications_approval_status ON phtnai_ai_tool_specifications(approval_status);
CREATE INDEX idx_phtnai_ai_tool_specifications_implementation_status ON phtnai_ai_tool_specifications(implementation_status);
CREATE INDEX idx_phtnai_ai_tool_specifications_lifecycle_stage ON phtnai_ai_tool_specifications(lifecycle_stage);
CREATE INDEX idx_phtnai_ai_tool_specifications_created_by ON phtnai_ai_tool_specifications(created_by);
CREATE INDEX idx_phtnai_ai_tool_specifications_not_deleted ON phtnai_ai_tool_specifications(id) WHERE is_deleted = FALSE;

-- Indexes for phtnai_ai_tool_instances
CREATE INDEX idx_phtnai_ai_tool_instances_instance_id ON phtnai_ai_tool_instances(instance_id);
CREATE INDEX idx_phtnai_ai_tool_instances_tenant_group_id ON phtnai_ai_tool_instances(tenant_group_id);
CREATE INDEX idx_phtnai_ai_tool_instances_tenant_id ON phtnai_ai_tool_instances(tenant_id);
CREATE INDEX idx_phtnai_ai_tool_instances_domain_id ON phtnai_ai_tool_instances(domain_id);
CREATE INDEX idx_phtnai_ai_tool_instances_team_id ON phtnai_ai_tool_instances(team_id);
CREATE INDEX idx_phtnai_ai_tool_instances_project_id ON phtnai_ai_tool_instances(project_id);
CREATE INDEX idx_phtnai_ai_tool_instances_specification_id ON phtnai_ai_tool_instances(specification_id);
CREATE INDEX idx_phtnai_ai_tool_instances_template_id ON phtnai_ai_tool_instances(template_id);
CREATE INDEX idx_phtnai_ai_tool_instances_environment ON phtnai_ai_tool_instances(environment);
CREATE INDEX idx_phtnai_ai_tool_instances_operational_status ON phtnai_ai_tool_instances(operational_status);
CREATE INDEX idx_phtnai_ai_tool_instances_health_status ON phtnai_ai_tool_instances(health_status);
CREATE INDEX idx_phtnai_ai_tool_instances_connection_status ON phtnai_ai_tool_instances(connection_status);
CREATE INDEX idx_phtnai_ai_tool_instances_deployment_date ON phtnai_ai_tool_instances(deployment_date);
CREATE INDEX idx_phtnai_ai_tool_instances_lifecycle_stage ON phtnai_ai_tool_instances(lifecycle_stage);
CREATE INDEX idx_phtnai_ai_tool_instances_created_by ON phtnai_ai_tool_instances(created_by);
CREATE INDEX idx_phtnai_ai_tool_instances_not_deleted ON phtnai_ai_tool_instances(id) WHERE is_deleted = FALSE;

-- Composite indexes for common queries
CREATE INDEX idx_ai_tool_catalog_hierarchy ON phtnai_ai_tool_catalog(parent_catalog_id, category_level) WHERE is_deleted = FALSE;
CREATE INDEX idx_ai_tool_templates_catalog_vendor ON phtnai_ai_tool_templates(catalog_id, vendor) WHERE is_deleted = FALSE;
CREATE INDEX idx_ai_tool_specs_project_status ON phtnai_ai_tool_specifications(project_id, approval_status, implementation_status) WHERE is_deleted = FALSE;
CREATE INDEX idx_ai_tool_instances_env_status ON phtnai_ai_tool_instances(environment, operational_status, health_status) WHERE is_deleted = FALSE;

-- GIN indexes for JSONB fields
CREATE INDEX idx_ai_tool_catalog_tags ON phtnai_ai_tool_catalog USING GIN(tags) WHERE tags != '[]'::jsonb;
CREATE INDEX idx_ai_tool_templates_capabilities ON phtnai_ai_tool_templates USING GIN(primary_capabilities) WHERE primary_capabilities != '[]'::jsonb;
CREATE INDEX idx_ai_tool_specs_requirements ON phtnai_ai_tool_specifications USING GIN(functional_requirements) WHERE functional_requirements != '[]'::jsonb;
CREATE INDEX idx_ai_tool_instances_performance ON phtnai_ai_tool_instances USING GIN(performance_metrics) WHERE performance_metrics != '{}'::jsonb;

-- Add comments for documentation
COMMENT ON TABLE phtnai_ai_tool_catalog IS 'Categories and hierarchical organization of AI tools';
COMMENT ON TABLE phtnai_ai_tool_templates IS 'Predefined AI tool templates ready for integration';
COMMENT ON TABLE phtnai_ai_tool_specifications IS 'User-created tool specifications based on templates';
COMMENT ON TABLE phtnai_ai_tool_instances IS 'Deployed AI tool instances across environments';

-- Create triggers for all tables
CREATE OR REPLACE FUNCTION update_ai_tool_tables_updated_at()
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

-- Apply triggers to all AI tool tables
CREATE TRIGGER trigger_phtnai_ai_tool_catalog_updated_at
    BEFORE UPDATE ON phtnai_ai_tool_catalog
    FOR EACH ROW EXECUTE FUNCTION update_ai_tool_tables_updated_at();

CREATE TRIGGER trigger_phtnai_ai_tool_templates_updated_at
    BEFORE UPDATE ON phtnai_ai_tool_templates
    FOR EACH ROW EXECUTE FUNCTION update_ai_tool_tables_updated_at();

CREATE TRIGGER trigger_phtnai_ai_tool_specifications_updated_at
    BEFORE UPDATE ON phtnai_ai_tool_specifications
    FOR EACH ROW EXECUTE FUNCTION update_ai_tool_tables_updated_at();

CREATE TRIGGER trigger_phtnai_ai_tool_instances_updated_at
    BEFORE UPDATE ON phtnai_ai_tool_instances
    FOR EACH ROW EXECUTE FUNCTION update_ai_tool_tables_updated_at();

\echo 'Created complete AI tool management system: Catalog → Templates → Specifications → Instances';
