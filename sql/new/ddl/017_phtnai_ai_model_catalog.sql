-- =============================================================================
-- PHTN AI Platform - AI Model Management Tables
-- Database: phtnai-platform-db
-- Complete AI model lifecycle: Catalog → Templates → Specifications → Instances
-- Created: 2025-10-09
-- =============================================================================

-- =============================================================================
-- 1. PHTNAI_AI_MODEL_CATALOG - Categories of AI Models
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_model_catalog CASCADE;

-- Create AI model catalog (categories) table
CREATE TABLE phtnai_ai_model_catalog (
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
    parent_catalog_id UUID REFERENCES phtnai_ai_model_catalog(id), -- For nested categories
    category_level INTEGER DEFAULT 1, -- 1=top level, 2=sub-category, etc.
    category_path VARCHAR(500), -- Materialized path for hierarchy queries
    sort_order INTEGER DEFAULT 100, -- Display order within parent
    
    -- Category classification
    category_type VARCHAR(50) NOT NULL DEFAULT 'FUNCTIONAL', -- ARCHITECTURE, AVAILABILITY, DOMAIN, USE_CASE, DEPLOYMENT, PERFORMANCE
    classification VARCHAR(100), -- Based on tree structure (AUTOREGRESSIVE, PROPRIETARY, etc.)
    scope VARCHAR(30) DEFAULT 'GENERAL', -- GENERAL, SPECIALIZED, ENTERPRISE, RESEARCH, EMERGING
    
    -- Metadata and characteristics
    icon_url VARCHAR(500), -- Category icon URL
    color_code VARCHAR(7), -- Hex color code for UI
    tags JSONB DEFAULT '[]', -- Array of tags for categorization
    metadata JSONB DEFAULT '{}', -- Additional metadata
    
    -- Category specifications
    typical_use_cases JSONB DEFAULT '[]', -- Array of typical use cases
    target_industries JSONB DEFAULT '[]', -- Array of target industries
    technical_requirements JSONB DEFAULT '{}', -- Technical requirements for models in this category
    
    -- Model characteristics
    architecture_patterns JSONB DEFAULT '[]', -- Array of architecture patterns
    parameter_ranges JSONB DEFAULT '{}', -- Parameter count ranges for this category
    performance_characteristics JSONB DEFAULT '{}', -- Performance characteristics
    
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
-- 2. PHTNAI_AI_MODEL_TEMPLATES - Predefined AI Models
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_model_templates CASCADE;

-- Create AI model templates table
CREATE TABLE phtnai_ai_model_templates (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    template_id VARCHAR(100) NOT NULL,
    
    -- Multi-tenant context
    tenant_group_id UUID REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE, -- NULL for global templates
    tenant_id UUID REFERENCES phtnai_tenant(id) ON DELETE CASCADE, -- NULL for global/tenant-group templates
    
    -- Foreign key relationships
    catalog_id UUID NOT NULL REFERENCES phtnai_ai_model_catalog(id) ON DELETE CASCADE, -- Parent category
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    short_description VARCHAR(500), -- Brief description for listings
    
    -- Model specifications
    model_family VARCHAR(100), -- e.g., 'GPT', 'CLAUDE', 'GEMINI', 'LLAMA'
    model_version VARCHAR(50), -- e.g., '4o', '3.5-sonnet', '1.5-pro'
    model_size VARCHAR(50), -- e.g., '8B', '70B', '405B', 'UNKNOWN'
    parameter_count BIGINT, -- Number of parameters (if known)
    
    -- Architecture details
    architecture_type VARCHAR(50), -- AUTOREGRESSIVE, ENCODER_DECODER, BIDIRECTIONAL, MOE, RAG
    base_architecture VARCHAR(50), -- TRANSFORMER, MAMBA, RWKV, RETNET, HYBRID
    attention_mechanism VARCHAR(50), -- FULL_ATTENTION, SPARSE_ATTENTION, LINEAR_ATTENTION, NONE
    
    -- Provider and licensing
    provider VARCHAR(100) NOT NULL, -- OpenAI, Anthropic, Google, Meta, Mistral, etc.
    license_type VARCHAR(50) DEFAULT 'PROPRIETARY', -- PROPRIETARY, OPEN_SOURCE, RESEARCH_ONLY, COMMERCIAL
    availability VARCHAR(50) DEFAULT 'API_ONLY', -- API_ONLY, DOWNLOADABLE, ON_PREMISE, HYBRID
    
    -- Capabilities
    context_length INTEGER DEFAULT 4096, -- Context window size in tokens
    supported_modalities JSONB DEFAULT '["text"]', -- Array of supported modalities
    supported_languages JSONB DEFAULT '["en"]', -- Array of supported languages
    function_calling BOOLEAN DEFAULT FALSE, -- Whether model supports function calling
    tool_use BOOLEAN DEFAULT FALSE, -- Whether model supports tool use
    code_generation BOOLEAN DEFAULT FALSE, -- Whether model is optimized for code
    
    -- Performance characteristics
    response_time_ms INTEGER, -- Average response time in milliseconds
    throughput_tokens_per_second INTEGER, -- Tokens per second throughput
    accuracy_benchmarks JSONB DEFAULT '{}', -- Accuracy on various benchmarks
    quality_scores JSONB DEFAULT '{}', -- Quality scores (MMLU, HumanEval, etc.)
    
    -- Resource requirements
    memory_requirements_gb INTEGER, -- Memory requirements in GB
    compute_requirements VARCHAR(50), -- CPU, GPU, TPU requirements
    storage_requirements_gb INTEGER, -- Storage requirements in GB
    network_bandwidth_mbps INTEGER, -- Network bandwidth requirements
    
    -- Pricing and cost
    pricing_model VARCHAR(50) DEFAULT 'TOKEN_BASED', -- TOKEN_BASED, SUBSCRIPTION, FREE, ENTERPRISE
    input_cost_per_million_tokens DECIMAL(10,6), -- Cost per million input tokens
    output_cost_per_million_tokens DECIMAL(10,6), -- Cost per million output tokens
    monthly_subscription_cost DECIMAL(10,2), -- Monthly subscription cost
    enterprise_pricing BOOLEAN DEFAULT FALSE, -- Whether enterprise pricing is available
    
    -- Quality and reliability
    quality_rating DECIMAL(3,2) DEFAULT 0.00, -- Quality rating (0-5.00)
    reliability_score DECIMAL(5,2) DEFAULT 0.00, -- Reliability score (0-100)
    user_satisfaction DECIMAL(3,2) DEFAULT 0.00, -- User satisfaction (0-5.00)
    review_count INTEGER DEFAULT 0, -- Number of user reviews
    
    -- Documentation and support
    documentation_url VARCHAR(500), -- Model documentation URL
    api_documentation_url VARCHAR(500), -- API documentation URL
    playground_url VARCHAR(500), -- Interactive playground URL
    support_resources JSONB DEFAULT '{}', -- Support resources and contacts
    
    -- Usage and analytics
    usage_count INTEGER DEFAULT 0, -- Number of times template was used
    deployment_count INTEGER DEFAULT 0, -- Number of deployments from this template
    success_rate DECIMAL(5,2) DEFAULT 0.00, -- Success rate of deployments
    last_used_at TIMESTAMP WITH TIME ZONE, -- When template was last used
    
    -- Compliance and security
    compliance_certifications JSONB DEFAULT '[]', -- Array of compliance certifications
    security_features JSONB DEFAULT '{}', -- Security features and capabilities
    data_privacy_features JSONB DEFAULT '{}', -- Data privacy and protection features
    audit_capabilities BOOLEAN DEFAULT FALSE, -- Whether model supports audit logging
    
    -- Status and availability
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, DEPRECATED, ARCHIVED, UNDER_DEVELOPMENT
    availability_status VARCHAR(20) DEFAULT 'AVAILABLE', -- AVAILABLE, WAITLIST, BETA, DISCONTINUED
    is_featured BOOLEAN DEFAULT FALSE, -- Whether template is featured
    is_recommended BOOLEAN DEFAULT FALSE, -- Whether template is recommended
    
    -- Lifecycle and versioning
    template_version VARCHAR(20) DEFAULT '1.0.0', -- Template version
    model_release_date DATE, -- When model was released
    last_updated_date DATE DEFAULT CURRENT_DATE, -- When template was last updated
    deprecation_date DATE, -- When template will be deprecated
    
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
    CONSTRAINT chk_parameter_count CHECK (parameter_count IS NULL OR parameter_count > 0),
    CONSTRAINT chk_context_length CHECK (context_length > 0),
    CONSTRAINT chk_quality_rating CHECK (quality_rating >= 0.00 AND quality_rating <= 5.00),
    CONSTRAINT chk_reliability_score CHECK (reliability_score >= 0.00 AND reliability_score <= 100.00),
    CONSTRAINT chk_user_satisfaction CHECK (user_satisfaction >= 0.00 AND user_satisfaction <= 5.00),
    CONSTRAINT chk_success_rate CHECK (success_rate >= 0.00 AND success_rate <= 100.00),
    CONSTRAINT chk_usage_counts CHECK (usage_count >= 0 AND deployment_count >= 0),
    CONSTRAINT chk_costs CHECK (
        (input_cost_per_million_tokens IS NULL OR input_cost_per_million_tokens >= 0) AND
        (output_cost_per_million_tokens IS NULL OR output_cost_per_million_tokens >= 0) AND
        (monthly_subscription_cost IS NULL OR monthly_subscription_cost >= 0)
    )
);

-- Create unique index for tenant context + template_id (using COALESCE for nullable fields)
CREATE UNIQUE INDEX idx_model_template_unique ON phtnai_ai_model_templates (
    COALESCE(tenant_group_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(tenant_id, '00000000-0000-0000-0000-000000000000'::uuid),
    template_id
);

-- =============================================================================
-- 3. PHTNAI_AI_MODEL_SPECIFICATIONS - User-Created Model Specifications
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_model_specifications CASCADE;

-- Create AI model specifications table
CREATE TABLE phtnai_ai_model_specifications (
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
    template_id UUID NOT NULL REFERENCES phtnai_ai_model_templates(id) ON DELETE CASCADE, -- Base template
    catalog_id UUID NOT NULL REFERENCES phtnai_ai_model_catalog(id) ON DELETE CASCADE, -- Category
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    business_justification TEXT, -- Business reason for creating this specification
    
    -- Specification details
    specification_type VARCHAR(50) DEFAULT 'CUSTOM', -- CUSTOM, MODIFIED_TEMPLATE, FINE_TUNED, COMPOSITE
    customization_level VARCHAR(20) DEFAULT 'MODERATE', -- MINIMAL, MODERATE, EXTENSIVE, COMPLETE_CUSTOM
    
    -- Model configuration
    model_configuration JSONB NOT NULL DEFAULT '{}', -- Complete model configuration
    custom_parameters JSONB DEFAULT '{}', -- Custom parameters beyond template
    environment_variables JSONB DEFAULT '{}', -- Environment-specific variables
    api_configuration JSONB DEFAULT '{}', -- API configuration and endpoints
    
    -- Fine-tuning and customization
    fine_tuning_configuration JSONB DEFAULT '{}', -- Fine-tuning parameters and settings
    training_data_specifications JSONB DEFAULT '{}', -- Training data requirements
    evaluation_metrics JSONB DEFAULT '{}', -- Evaluation metrics and benchmarks
    custom_prompts JSONB DEFAULT '[]', -- Array of custom prompts and templates
    
    -- Performance and quality requirements
    performance_requirements JSONB DEFAULT '{}', -- Performance targets and SLAs
    quality_requirements JSONB DEFAULT '{}', -- Quality gates and acceptance criteria
    accuracy_targets JSONB DEFAULT '{}', -- Accuracy targets for different tasks
    latency_requirements JSONB DEFAULT '{}', -- Latency and response time requirements
    
    -- Resource and deployment specifications
    resource_specifications JSONB DEFAULT '{}', -- CPU, memory, storage specifications
    deployment_specifications JSONB DEFAULT '{}', -- Deployment requirements and constraints
    scaling_specifications JSONB DEFAULT '{}', -- Scaling rules and parameters
    monitoring_specifications JSONB DEFAULT '{}', -- Monitoring and observability specs
    
    -- Integration and connectivity
    integration_specifications JSONB DEFAULT '{}', -- Integration requirements
    api_specifications JSONB DEFAULT '{}', -- API specifications and contracts
    webhook_configurations JSONB DEFAULT '[]', -- Webhook configurations
    data_pipeline_specs JSONB DEFAULT '{}', -- Data pipeline specifications
    
    -- Security and compliance
    security_requirements JSONB DEFAULT '{}', -- Security requirements and policies
    compliance_requirements JSONB DEFAULT '[]', -- Array of compliance requirements
    data_privacy_specifications JSONB DEFAULT '{}', -- Data privacy and protection specs
    audit_requirements JSONB DEFAULT '{}', -- Audit and logging requirements
    
    -- Cost and budget
    estimated_cost DECIMAL(12,2), -- Estimated cost for implementation
    budget_allocation DECIMAL(12,2), -- Allocated budget
    cost_model JSONB DEFAULT '{}', -- Cost model and breakdown
    roi_projections JSONB DEFAULT '{}', -- ROI projections and analysis
    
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
-- 4. PHTNAI_AI_MODEL_INSTANCES - Deployed AI Model Instances
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_model_instances CASCADE;

-- Create AI model instances table
CREATE TABLE phtnai_ai_model_instances (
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
    specification_id UUID NOT NULL REFERENCES phtnai_ai_model_specifications(id) ON DELETE CASCADE, -- Source specification
    template_id UUID NOT NULL REFERENCES phtnai_ai_model_templates(id) ON DELETE CASCADE, -- Base template
    catalog_id UUID NOT NULL REFERENCES phtnai_ai_model_catalog(id) ON DELETE CASCADE, -- Category
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    
    -- Instance details
    instance_type VARCHAR(50) DEFAULT 'PRODUCTION', -- DEVELOPMENT, TESTING, STAGING, PRODUCTION, SANDBOX
    environment VARCHAR(20) NOT NULL, -- DEV, QA, STAGING, PROD
    deployment_target VARCHAR(50) DEFAULT 'CLOUD', -- CLOUD, ON_PREMISE, HYBRID, EDGE, API_ONLY
    
    -- Model runtime configuration
    runtime_configuration JSONB NOT NULL DEFAULT '{}', -- Current runtime configuration
    model_parameters JSONB DEFAULT '{}', -- Model-specific parameters
    inference_configuration JSONB DEFAULT '{}', -- Inference configuration
    optimization_settings JSONB DEFAULT '{}', -- Performance optimization settings
    
    -- API and connectivity
    api_endpoint VARCHAR(500), -- Model API endpoint
    api_key_reference VARCHAR(255), -- Reference to API key (not actual key)
    authentication_config JSONB DEFAULT '{}', -- Authentication configuration
    rate_limiting_config JSONB DEFAULT '{}', -- Rate limiting configuration
    
    -- Resource allocation and performance
    allocated_resources JSONB DEFAULT '{}', -- Actually allocated resources
    resource_limits JSONB DEFAULT '{}', -- Resource limits and quotas
    performance_targets JSONB DEFAULT '{}', -- Performance targets and SLAs
    auto_scaling_config JSONB DEFAULT '{}', -- Auto-scaling configuration
    
    -- Status and health monitoring
    operational_status VARCHAR(20) DEFAULT 'STOPPED', -- STOPPED, STARTING, RUNNING, STOPPING, ERROR, MAINTENANCE
    health_status VARCHAR(20) DEFAULT 'UNKNOWN', -- HEALTHY, DEGRADED, UNHEALTHY, UNKNOWN
    last_health_check TIMESTAMP WITH TIME ZONE, -- Last health check timestamp
    uptime_percentage DECIMAL(5,2) DEFAULT 0.00, -- Uptime percentage
    
    -- Performance metrics and analytics
    performance_metrics JSONB DEFAULT '{}', -- Real-time performance metrics
    usage_statistics JSONB DEFAULT '{}', -- Usage statistics and analytics
    cost_metrics JSONB DEFAULT '{}', -- Cost metrics and tracking
    quality_metrics JSONB DEFAULT '{}', -- Quality metrics and benchmarks
    
    -- Error handling and reliability
    error_statistics JSONB DEFAULT '{}', -- Error rates and statistics
    failure_recovery_config JSONB DEFAULT '{}', -- Failure recovery configuration
    backup_configuration JSONB DEFAULT '{}', -- Backup and redundancy configuration
    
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
    
    -- Security and compliance
    security_configuration JSONB DEFAULT '{}', -- Security configuration
    compliance_status JSONB DEFAULT '{}', -- Compliance status by framework
    audit_configuration JSONB DEFAULT '{}', -- Audit configuration and retention
    data_encryption_config JSONB DEFAULT '{}', -- Data encryption configuration
    
    -- Integration and connectivity
    connected_services JSONB DEFAULT '[]', -- Array of connected services
    data_sources JSONB DEFAULT '[]', -- Array of data sources
    notification_channels JSONB DEFAULT '[]', -- Array of notification channels
    webhook_endpoints JSONB DEFAULT '[]', -- Array of webhook endpoints
    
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
    -- Unique constraint for environment + instance_id
    CONSTRAINT chk_instance_unique UNIQUE (project_id, environment, instance_id)
);

-- =============================================================================
-- CREATE INDEXES FOR ALL MODEL TABLES
-- =============================================================================

-- Indexes for phtnai_ai_model_catalog
CREATE INDEX idx_phtnai_ai_model_catalog_catalog_id ON phtnai_ai_model_catalog(catalog_id);
CREATE INDEX idx_phtnai_ai_model_catalog_tenant_group_id ON phtnai_ai_model_catalog(tenant_group_id);
CREATE INDEX idx_phtnai_ai_model_catalog_tenant_id ON phtnai_ai_model_catalog(tenant_id);
CREATE INDEX idx_phtnai_ai_model_catalog_parent_id ON phtnai_ai_model_catalog(parent_catalog_id);
CREATE INDEX idx_phtnai_ai_model_catalog_category_type ON phtnai_ai_model_catalog(category_type);
CREATE INDEX idx_phtnai_ai_model_catalog_classification ON phtnai_ai_model_catalog(classification);
CREATE INDEX idx_phtnai_ai_model_catalog_status ON phtnai_ai_model_catalog(status);
CREATE INDEX idx_phtnai_ai_model_catalog_featured ON phtnai_ai_model_catalog(is_featured);
CREATE INDEX idx_phtnai_ai_model_catalog_not_deleted ON phtnai_ai_model_catalog(id) WHERE is_deleted = FALSE;

-- Indexes for phtnai_ai_model_templates
CREATE INDEX idx_phtnai_ai_model_templates_template_id ON phtnai_ai_model_templates(template_id);
CREATE INDEX idx_phtnai_ai_model_templates_tenant_group_id ON phtnai_ai_model_templates(tenant_group_id);
CREATE INDEX idx_phtnai_ai_model_templates_tenant_id ON phtnai_ai_model_templates(tenant_id);
CREATE INDEX idx_phtnai_ai_model_templates_catalog_id ON phtnai_ai_model_templates(catalog_id);
CREATE INDEX idx_phtnai_ai_model_templates_model_family ON phtnai_ai_model_templates(model_family);
CREATE INDEX idx_phtnai_ai_model_templates_provider ON phtnai_ai_model_templates(provider);
CREATE INDEX idx_phtnai_ai_model_templates_architecture_type ON phtnai_ai_model_templates(architecture_type);
CREATE INDEX idx_phtnai_ai_model_templates_license_type ON phtnai_ai_model_templates(license_type);
CREATE INDEX idx_phtnai_ai_model_templates_availability ON phtnai_ai_model_templates(availability);
CREATE INDEX idx_phtnai_ai_model_templates_status ON phtnai_ai_model_templates(status);
CREATE INDEX idx_phtnai_ai_model_templates_featured ON phtnai_ai_model_templates(is_featured);
CREATE INDEX idx_phtnai_ai_model_templates_not_deleted ON phtnai_ai_model_templates(id) WHERE is_deleted = FALSE;

-- Indexes for phtnai_ai_model_specifications
CREATE INDEX idx_phtnai_ai_model_specifications_specification_id ON phtnai_ai_model_specifications(specification_id);
CREATE INDEX idx_phtnai_ai_model_specifications_tenant_group_id ON phtnai_ai_model_specifications(tenant_group_id);
CREATE INDEX idx_phtnai_ai_model_specifications_tenant_id ON phtnai_ai_model_specifications(tenant_id);
CREATE INDEX idx_phtnai_ai_model_specifications_domain_id ON phtnai_ai_model_specifications(domain_id);
CREATE INDEX idx_phtnai_ai_model_specifications_team_id ON phtnai_ai_model_specifications(team_id);
CREATE INDEX idx_phtnai_ai_model_specifications_project_id ON phtnai_ai_model_specifications(project_id);
CREATE INDEX idx_phtnai_ai_model_specifications_template_id ON phtnai_ai_model_specifications(template_id);
CREATE INDEX idx_phtnai_ai_model_specifications_catalog_id ON phtnai_ai_model_specifications(catalog_id);
CREATE INDEX idx_phtnai_ai_model_specifications_approval_status ON phtnai_ai_model_specifications(approval_status);
CREATE INDEX idx_phtnai_ai_model_specifications_implementation_status ON phtnai_ai_model_specifications(implementation_status);
CREATE INDEX idx_phtnai_ai_model_specifications_lifecycle_stage ON phtnai_ai_model_specifications(lifecycle_stage);
CREATE INDEX idx_phtnai_ai_model_specifications_created_by ON phtnai_ai_model_specifications(created_by);
CREATE INDEX idx_phtnai_ai_model_specifications_not_deleted ON phtnai_ai_model_specifications(id) WHERE is_deleted = FALSE;

-- Indexes for phtnai_ai_model_instances
CREATE INDEX idx_phtnai_ai_model_instances_instance_id ON phtnai_ai_model_instances(instance_id);
CREATE INDEX idx_phtnai_ai_model_instances_tenant_group_id ON phtnai_ai_model_instances(tenant_group_id);
CREATE INDEX idx_phtnai_ai_model_instances_tenant_id ON phtnai_ai_model_instances(tenant_id);
CREATE INDEX idx_phtnai_ai_model_instances_domain_id ON phtnai_ai_model_instances(domain_id);
CREATE INDEX idx_phtnai_ai_model_instances_team_id ON phtnai_ai_model_instances(team_id);
CREATE INDEX idx_phtnai_ai_model_instances_project_id ON phtnai_ai_model_instances(project_id);
CREATE INDEX idx_phtnai_ai_model_instances_specification_id ON phtnai_ai_model_instances(specification_id);
CREATE INDEX idx_phtnai_ai_model_instances_template_id ON phtnai_ai_model_instances(template_id);
CREATE INDEX idx_phtnai_ai_model_instances_environment ON phtnai_ai_model_instances(environment);
CREATE INDEX idx_phtnai_ai_model_instances_operational_status ON phtnai_ai_model_instances(operational_status);
CREATE INDEX idx_phtnai_ai_model_instances_health_status ON phtnai_ai_model_instances(health_status);
CREATE INDEX idx_phtnai_ai_model_instances_deployment_date ON phtnai_ai_model_instances(deployment_date);
CREATE INDEX idx_phtnai_ai_model_instances_lifecycle_stage ON phtnai_ai_model_instances(lifecycle_stage);
CREATE INDEX idx_phtnai_ai_model_instances_created_by ON phtnai_ai_model_instances(created_by);
CREATE INDEX idx_phtnai_ai_model_instances_not_deleted ON phtnai_ai_model_instances(id) WHERE is_deleted = FALSE;

-- Composite indexes for common queries
CREATE INDEX idx_ai_model_catalog_hierarchy ON phtnai_ai_model_catalog(parent_catalog_id, category_level) WHERE is_deleted = FALSE;
CREATE INDEX idx_ai_model_templates_catalog_provider ON phtnai_ai_model_templates(catalog_id, provider) WHERE is_deleted = FALSE;
CREATE INDEX idx_ai_model_specs_project_status ON phtnai_ai_model_specifications(project_id, approval_status, implementation_status) WHERE is_deleted = FALSE;
CREATE INDEX idx_ai_model_instances_env_status ON phtnai_ai_model_instances(environment, operational_status, health_status) WHERE is_deleted = FALSE;

-- GIN indexes for JSONB fields
CREATE INDEX idx_ai_model_catalog_tags ON phtnai_ai_model_catalog USING GIN(tags) WHERE tags != '[]'::jsonb;
CREATE INDEX idx_ai_model_templates_capabilities ON phtnai_ai_model_templates USING GIN(supported_modalities) WHERE supported_modalities != '["text"]'::jsonb;
CREATE INDEX idx_ai_model_specs_requirements ON phtnai_ai_model_specifications USING GIN(performance_requirements) WHERE performance_requirements != '{}'::jsonb;
CREATE INDEX idx_ai_model_instances_performance ON phtnai_ai_model_instances USING GIN(performance_metrics) WHERE performance_metrics != '{}'::jsonb;

-- Add comments for documentation
COMMENT ON TABLE phtnai_ai_model_catalog IS 'Categories and hierarchical organization of AI models';
COMMENT ON TABLE phtnai_ai_model_templates IS 'Predefined AI model templates ready for customization';
COMMENT ON TABLE phtnai_ai_model_specifications IS 'User-created model specifications based on templates';
COMMENT ON TABLE phtnai_ai_model_instances IS 'Deployed AI model instances across environments';

-- Create triggers for all tables
CREATE OR REPLACE FUNCTION update_ai_model_tables_updated_at()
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

-- Apply triggers to all AI model tables
CREATE TRIGGER trigger_phtnai_ai_model_catalog_updated_at
    BEFORE UPDATE ON phtnai_ai_model_catalog
    FOR EACH ROW EXECUTE FUNCTION update_ai_model_tables_updated_at();

CREATE TRIGGER trigger_phtnai_ai_model_templates_updated_at
    BEFORE UPDATE ON phtnai_ai_model_templates
    FOR EACH ROW EXECUTE FUNCTION update_ai_model_tables_updated_at();

CREATE TRIGGER trigger_phtnai_ai_model_specifications_updated_at
    BEFORE UPDATE ON phtnai_ai_model_specifications
    FOR EACH ROW EXECUTE FUNCTION update_ai_model_tables_updated_at();

CREATE TRIGGER trigger_phtnai_ai_model_instances_updated_at
    BEFORE UPDATE ON phtnai_ai_model_instances
    FOR EACH ROW EXECUTE FUNCTION update_ai_model_tables_updated_at();

\echo 'Created complete AI model management system: Catalog → Templates → Specifications → Instances';
