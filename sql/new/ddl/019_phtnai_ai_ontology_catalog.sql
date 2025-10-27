-- =============================================================================
-- PHTN AI Platform - AI Ontology Management Tables
-- Database: phtnai-platform-db
-- Complete AI ontology lifecycle: Catalog → Templates → Specifications → Instances
-- Created: 2025-10-09
-- =============================================================================

-- =============================================================================
-- 1. PHTNAI_AI_ONTOLOGY_CATALOG - Categories of AI Ontologies
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_ontology_catalog CASCADE;

-- Create AI ontology catalog (categories) table
CREATE TABLE phtnai_ai_ontology_catalog (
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
    parent_catalog_id UUID REFERENCES phtnai_ai_ontology_catalog(id), -- For nested categories
    category_level INTEGER DEFAULT 1, -- 1=top level, 2=sub-category, etc.
    category_path VARCHAR(500), -- Materialized path for hierarchy queries
    sort_order INTEGER DEFAULT 100, -- Display order within parent
    
    -- Category classification
    category_type VARCHAR(50) NOT NULL DEFAULT 'FUNCTIONAL', -- FOUNDATIONAL, DOMAIN, PURPOSE, STRUCTURAL, INTEROPERABILITY
    classification VARCHAR(100), -- Based on tree structure (TOP_LEVEL, BIOMEDICAL, etc.)
    scope VARCHAR(30) DEFAULT 'GENERAL', -- GENERAL, SPECIALIZED, FOUNDATIONAL, RESEARCH, EMERGING
    
    -- Ontological characteristics
    ontology_type VARCHAR(50), -- TOP_LEVEL, MID_LEVEL, DOMAIN, APPLICATION, REFERENCE
    formality_level VARCHAR(30) DEFAULT 'FORMAL', -- INFORMAL, SEMI_FORMAL, FORMAL, HIGHLY_FORMAL
    expressiveness VARCHAR(30) DEFAULT 'MEDIUM', -- LOW, MEDIUM, HIGH, VERY_HIGH
    
    -- Metadata and characteristics
    icon_url VARCHAR(500), -- Category icon URL
    color_code VARCHAR(7), -- Hex color code for UI
    tags JSONB DEFAULT '[]', -- Array of tags for categorization
    metadata JSONB DEFAULT '{}', -- Additional metadata
    
    -- Category specifications
    typical_use_cases JSONB DEFAULT '[]', -- Array of typical use cases
    target_domains JSONB DEFAULT '[]', -- Array of target domains
    technical_requirements JSONB DEFAULT '{}', -- Technical requirements for ontologies in this category
    
    -- Ontological specifications
    logical_foundations JSONB DEFAULT '[]', -- Array of logical foundations (FOL, DL, etc.)
    representation_languages JSONB DEFAULT '[]', -- Array of representation languages (OWL, RDF, etc.)
    reasoning_capabilities JSONB DEFAULT '[]', -- Array of reasoning capabilities
    
    -- Standards and compliance
    standards_compliance JSONB DEFAULT '[]', -- Array of standards (W3C, ISO, etc.)
    interoperability_level VARCHAR(20) DEFAULT 'MEDIUM', -- LOW, MEDIUM, HIGH, VERY_HIGH
    reusability_score DECIMAL(5,2) DEFAULT 0.00, -- Reusability score (0-100)
    
    -- Performance and quality
    maturity_level VARCHAR(20) DEFAULT 'STABLE', -- EXPERIMENTAL, BETA, STABLE, MATURE, LEGACY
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
    CONSTRAINT chk_adoption_rate CHECK (adoption_rate >= 0.00 AND adoption_rate <= 100.00),
    CONSTRAINT chk_reusability_score CHECK (reusability_score >= 0.00 AND reusability_score <= 100.00)
);

-- =============================================================================
-- 2. PHTNAI_AI_ONTOLOGY_TEMPLATES - Predefined AI Ontologies
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_ontology_templates CASCADE;

-- Create AI ontology templates table
CREATE TABLE phtnai_ai_ontology_templates (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    template_id VARCHAR(100) NOT NULL,
    
    -- Multi-tenant context
    tenant_group_id UUID REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE, -- NULL for global templates
    tenant_id UUID REFERENCES phtnai_tenant(id) ON DELETE CASCADE, -- NULL for global/tenant-group templates
    
    -- Foreign key relationships
    catalog_id UUID NOT NULL REFERENCES phtnai_ai_ontology_catalog(id) ON DELETE CASCADE, -- Parent category
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    short_description VARCHAR(500), -- Brief description for listings
    
    -- Ontology specifications
    ontology_type VARCHAR(50), -- TOP_LEVEL, MID_LEVEL, DOMAIN, APPLICATION, REFERENCE
    ontology_standard VARCHAR(100), -- e.g., 'W3C_OWL', 'ISO_21838', 'OMG_ODM'
    version VARCHAR(50), -- Ontology version
    namespace_uri VARCHAR(500), -- Ontology namespace URI
    
    -- Logical and formal characteristics
    logical_foundation VARCHAR(50), -- FOL, DL, MODAL_LOGIC, TEMPORAL_LOGIC, FUZZY_LOGIC
    representation_language VARCHAR(50), -- OWL_DL, OWL_LITE, OWL_FULL, RDF_SCHEMA, RDFS
    reasoning_complexity VARCHAR(30) DEFAULT 'POLYNOMIAL', -- POLYNOMIAL, EXPONENTIAL, UNDECIDABLE
    decidability VARCHAR(20) DEFAULT 'DECIDABLE', -- DECIDABLE, UNDECIDABLE, SEMI_DECIDABLE
    
    -- Expressiveness and capabilities
    expressiveness_level VARCHAR(20) DEFAULT 'MEDIUM', -- LOW, MEDIUM, HIGH, VERY_HIGH
    concept_count INTEGER DEFAULT 0, -- Number of concepts/classes
    property_count INTEGER DEFAULT 0, -- Number of properties/relations
    axiom_count INTEGER DEFAULT 0, -- Number of axioms/constraints
    
    -- Domain and application characteristics
    domain_coverage JSONB DEFAULT '[]', -- Array of covered domains
    application_areas JSONB DEFAULT '[]', -- Array of application areas
    target_audience JSONB DEFAULT '[]', -- Array of target user types
    use_case_examples JSONB DEFAULT '[]', -- Array of use case examples
    
    -- Technical specifications
    file_formats JSONB DEFAULT '[]', -- Array of supported file formats (OWL, RDF/XML, Turtle, etc.)
    serialization_formats JSONB DEFAULT '[]', -- Array of serialization formats
    query_languages JSONB DEFAULT '[]', -- Array of supported query languages (SPARQL, etc.)
    reasoning_engines JSONB DEFAULT '[]', -- Array of compatible reasoning engines
    
    -- Quality and validation
    validation_status VARCHAR(20) DEFAULT 'UNVALIDATED', -- VALIDATED, UNVALIDATED, PARTIALLY_VALIDATED
    consistency_status VARCHAR(20) DEFAULT 'UNKNOWN', -- CONSISTENT, INCONSISTENT, UNKNOWN
    completeness_score DECIMAL(5,2) DEFAULT 0.00, -- Completeness assessment (0-100)
    accuracy_score DECIMAL(5,2) DEFAULT 0.00, -- Accuracy assessment (0-100)
    
    -- Maintenance and governance
    maintainer VARCHAR(255), -- Organization or individual maintaining the ontology
    license_type VARCHAR(50) DEFAULT 'OPEN', -- OPEN, PROPRIETARY, CREATIVE_COMMONS, MIT, GPL
    update_frequency VARCHAR(20) DEFAULT 'IRREGULAR', -- DAILY, WEEKLY, MONTHLY, YEARLY, IRREGULAR
    last_updated_date DATE, -- When ontology was last updated
    
    -- Community and adoption
    community_size INTEGER DEFAULT 0, -- Size of user community
    citation_count INTEGER DEFAULT 0, -- Number of academic citations
    download_count INTEGER DEFAULT 0, -- Number of downloads
    implementation_count INTEGER DEFAULT 0, -- Number of known implementations
    
    -- Documentation and resources
    documentation_url VARCHAR(500), -- Ontology documentation URL
    specification_url VARCHAR(500), -- Formal specification URL
    download_url VARCHAR(500), -- Download URL for ontology files
    tutorial_url VARCHAR(500), -- Tutorial and learning resources URL
    
    -- Interoperability and integration
    alignment_ontologies JSONB DEFAULT '[]', -- Array of aligned/mapped ontologies
    import_dependencies JSONB DEFAULT '[]', -- Array of imported ontologies
    extension_ontologies JSONB DEFAULT '[]', -- Array of extending ontologies
    translation_mappings JSONB DEFAULT '{}', -- Translation mappings to other ontologies
    
    -- Quality metrics and ratings
    quality_rating DECIMAL(3,2) DEFAULT 0.00, -- Quality rating (0-5.00)
    usability_score DECIMAL(5,2) DEFAULT 0.00, -- Usability score (0-100)
    interoperability_score DECIMAL(5,2) DEFAULT 0.00, -- Interoperability score (0-100)
    review_count INTEGER DEFAULT 0, -- Number of expert reviews
    
    -- Usage and analytics
    usage_count INTEGER DEFAULT 0, -- Number of times template was used
    implementation_success_rate DECIMAL(5,2) DEFAULT 0.00, -- Success rate of implementations
    last_used_at TIMESTAMP WITH TIME ZONE, -- When template was last used
    
    -- Status and availability
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, DEPRECATED, ARCHIVED, UNDER_DEVELOPMENT
    availability_status VARCHAR(20) DEFAULT 'AVAILABLE', -- AVAILABLE, RESTRICTED, BETA, DISCONTINUED
    is_featured BOOLEAN DEFAULT FALSE, -- Whether template is featured
    is_recommended BOOLEAN DEFAULT FALSE, -- Whether template is recommended
    
    -- Lifecycle and versioning
    template_version VARCHAR(20) DEFAULT '1.0.0', -- Template version
    ontology_release_date DATE, -- When ontology was first released
    deprecation_date DATE, -- When template will be deprecated
    replacement_template_id UUID REFERENCES phtnai_ai_ontology_templates(id), -- Replacement template
    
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
    CONSTRAINT chk_concept_count CHECK (concept_count >= 0),
    CONSTRAINT chk_property_count CHECK (property_count >= 0),
    CONSTRAINT chk_axiom_count CHECK (axiom_count >= 0),
    CONSTRAINT chk_quality_scores CHECK (
        quality_rating >= 0.00 AND quality_rating <= 5.00 AND
        usability_score >= 0.00 AND usability_score <= 100.00 AND
        interoperability_score >= 0.00 AND interoperability_score <= 100.00 AND
        completeness_score >= 0.00 AND completeness_score <= 100.00 AND
        accuracy_score >= 0.00 AND accuracy_score <= 100.00
    ),
    CONSTRAINT chk_success_rate CHECK (implementation_success_rate >= 0.00 AND implementation_success_rate <= 100.00),
    CONSTRAINT chk_counts CHECK (
        community_size >= 0 AND citation_count >= 0 AND 
        download_count >= 0 AND implementation_count >= 0 AND
        usage_count >= 0 AND review_count >= 0
    )
);

-- Create unique index for tenant context + template_id (using COALESCE for nullable fields)
CREATE UNIQUE INDEX idx_ontology_template_unique ON phtnai_ai_ontology_templates (
    COALESCE(tenant_group_id, '00000000-0000-0000-0000-000000000000'::uuid),
    COALESCE(tenant_id, '00000000-0000-0000-0000-000000000000'::uuid),
    template_id
);

-- =============================================================================
-- 3. PHTNAI_AI_ONTOLOGY_SPECIFICATIONS - User-Created Ontology Specifications
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_ontology_specifications CASCADE;

-- Create AI ontology specifications table
CREATE TABLE phtnai_ai_ontology_specifications (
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
    template_id UUID NOT NULL REFERENCES phtnai_ai_ontology_templates(id) ON DELETE CASCADE, -- Base template
    catalog_id UUID NOT NULL REFERENCES phtnai_ai_ontology_catalog(id) ON DELETE CASCADE, -- Category
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    business_justification TEXT, -- Business reason for creating this specification
    
    -- Specification details
    specification_type VARCHAR(50) DEFAULT 'CUSTOM', -- CUSTOM, EXTENDED, ALIGNED, COMPOSITE, DOMAIN_SPECIFIC
    customization_level VARCHAR(20) DEFAULT 'MODERATE', -- MINIMAL, MODERATE, EXTENSIVE, COMPLETE_CUSTOM
    
    -- Ontology configuration
    ontology_configuration JSONB NOT NULL DEFAULT '{}', -- Complete ontology configuration
    namespace_configuration JSONB DEFAULT '{}', -- Namespace and URI configuration
    import_configuration JSONB DEFAULT '{}', -- Import and dependency configuration
    alignment_configuration JSONB DEFAULT '{}', -- Alignment and mapping configuration
    
    -- Knowledge modeling specifications
    concept_modeling_specs JSONB DEFAULT '{}', -- Concept modeling specifications
    relationship_modeling_specs JSONB DEFAULT '{}', -- Relationship modeling specifications
    constraint_specifications JSONB DEFAULT '{}', -- Constraint and axiom specifications
    inference_specifications JSONB DEFAULT '{}', -- Inference and reasoning specifications
    
    -- Domain-specific requirements
    domain_requirements JSONB DEFAULT '{}', -- Domain-specific modeling requirements
    business_rules JSONB DEFAULT '[]', -- Array of business rules to be encoded
    data_source_specifications JSONB DEFAULT '{}', -- Data source integration specifications
    validation_requirements JSONB DEFAULT '{}', -- Validation and quality requirements
    
    -- Technical and implementation specs
    implementation_platform JSONB DEFAULT '{}', -- Implementation platform specifications
    query_requirements JSONB DEFAULT '{}', -- Query and retrieval requirements
    performance_requirements JSONB DEFAULT '{}', -- Performance and scalability requirements
    integration_specifications JSONB DEFAULT '{}', -- Integration requirements with other systems
    
    -- Quality and governance
    quality_requirements JSONB DEFAULT '{}', -- Quality standards and metrics
    governance_requirements JSONB DEFAULT '{}', -- Governance and maintenance requirements
    compliance_requirements JSONB DEFAULT '[]', -- Array of compliance requirements
    security_requirements JSONB DEFAULT '{}', -- Security and access control requirements
    
    -- Cost and resource planning
    estimated_cost DECIMAL(12,2), -- Estimated cost for development
    budget_allocation DECIMAL(12,2), -- Allocated budget
    resource_requirements JSONB DEFAULT '{}', -- Resource requirements (time, expertise, tools)
    maintenance_cost_projections JSONB DEFAULT '{}', -- Ongoing maintenance cost projections
    
    -- Lifecycle and versioning
    specification_version VARCHAR(20) DEFAULT '1.0.0', -- Specification version
    changelog JSONB DEFAULT '[]', -- Array of version changes
    approval_status VARCHAR(20) DEFAULT 'DRAFT', -- DRAFT, REVIEW, APPROVED, REJECTED, DEPRECATED
    approved_by_user_id UUID REFERENCES phtnai_users(id), -- Who approved the specification
    approved_at TIMESTAMP WITH TIME ZONE, -- When approved
    
    -- Development and implementation tracking
    development_status VARCHAR(20) DEFAULT 'PLANNED', -- PLANNED, IN_PROGRESS, DEVELOPED, DEPLOYED, MAINTAINED
    development_progress DECIMAL(5,2) DEFAULT 0.00, -- Development progress percentage
    implementation_notes TEXT, -- Implementation notes and updates
    
    -- Usage and feedback
    usage_statistics JSONB DEFAULT '{}', -- Usage statistics and analytics
    expert_feedback JSONB DEFAULT '[]', -- Array of expert feedback
    validation_results JSONB DEFAULT '{}', -- Validation and testing results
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
    CONSTRAINT chk_development_progress CHECK (development_progress >= 0.00 AND development_progress <= 100.00),
    CONSTRAINT chk_estimated_cost CHECK (estimated_cost IS NULL OR estimated_cost >= 0),
    CONSTRAINT chk_budget_allocation CHECK (budget_allocation IS NULL OR budget_allocation >= 0),
    -- Unique constraint for project + specification_id
    CONSTRAINT chk_specification_unique UNIQUE (project_id, specification_id)
);

-- =============================================================================
-- 4. PHTNAI_AI_ONTOLOGY_INSTANCES - Deployed AI Ontology Instances
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_ai_ontology_instances CASCADE;

-- Create AI ontology instances table
CREATE TABLE phtnai_ai_ontology_instances (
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
    specification_id UUID NOT NULL REFERENCES phtnai_ai_ontology_specifications(id) ON DELETE CASCADE, -- Source specification
    template_id UUID NOT NULL REFERENCES phtnai_ai_ontology_templates(id) ON DELETE CASCADE, -- Base template
    catalog_id UUID NOT NULL REFERENCES phtnai_ai_ontology_catalog(id) ON DELETE CASCADE, -- Category
    
    -- Basic information
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    
    -- Instance details
    instance_type VARCHAR(50) DEFAULT 'PRODUCTION', -- DEVELOPMENT, TESTING, STAGING, PRODUCTION, RESEARCH
    environment VARCHAR(20) NOT NULL, -- DEV, QA, STAGING, PROD
    deployment_target VARCHAR(50) DEFAULT 'TRIPLE_STORE', -- TRIPLE_STORE, GRAPH_DATABASE, FILE_SYSTEM, MEMORY
    
    -- Ontology runtime configuration
    runtime_configuration JSONB NOT NULL DEFAULT '{}', -- Current runtime configuration
    namespace_bindings JSONB DEFAULT '{}', -- Namespace prefix bindings
    import_configurations JSONB DEFAULT '{}', -- Import and dependency configurations
    reasoning_configuration JSONB DEFAULT '{}', -- Reasoning engine configuration
    
    -- Storage and persistence
    storage_backend VARCHAR(50) DEFAULT 'TRIPLE_STORE', -- TRIPLE_STORE, GRAPH_DB, RDBMS, FILE_SYSTEM
    storage_configuration JSONB DEFAULT '{}', -- Storage backend configuration
    indexing_configuration JSONB DEFAULT '{}', -- Indexing and optimization configuration
    backup_configuration JSONB DEFAULT '{}', -- Backup and recovery configuration
    
    -- Query and access configuration
    sparql_endpoint VARCHAR(500), -- SPARQL endpoint URL
    graph_api_endpoint VARCHAR(500), -- Graph API endpoint
    rest_api_configuration JSONB DEFAULT '{}', -- REST API configuration
    access_control_config JSONB DEFAULT '{}', -- Access control configuration
    
    -- Performance and resource allocation
    allocated_resources JSONB DEFAULT '{}', -- Actually allocated resources
    performance_targets JSONB DEFAULT '{}', -- Performance targets and SLAs
    query_performance_config JSONB DEFAULT '{}', -- Query performance optimization
    caching_configuration JSONB DEFAULT '{}', -- Caching strategy configuration
    
    -- Status and health monitoring
    operational_status VARCHAR(20) DEFAULT 'STOPPED', -- STOPPED, STARTING, RUNNING, STOPPING, ERROR, MAINTENANCE
    health_status VARCHAR(20) DEFAULT 'UNKNOWN', -- HEALTHY, DEGRADED, UNHEALTHY, UNKNOWN
    consistency_status VARCHAR(20) DEFAULT 'UNKNOWN', -- CONSISTENT, INCONSISTENT, UNKNOWN, CHECKING
    last_health_check TIMESTAMP WITH TIME ZONE, -- Last health check timestamp
    uptime_percentage DECIMAL(5,2) DEFAULT 0.00, -- Uptime percentage
    
    -- Knowledge base metrics
    knowledge_metrics JSONB DEFAULT '{}', -- Knowledge base metrics (concepts, relations, etc.)
    query_statistics JSONB DEFAULT '{}', -- Query execution statistics
    reasoning_statistics JSONB DEFAULT '{}', -- Reasoning performance statistics
    usage_analytics JSONB DEFAULT '{}', -- Usage patterns and analytics
    
    -- Data integration and synchronization
    data_sources JSONB DEFAULT '[]', -- Array of connected data sources
    synchronization_config JSONB DEFAULT '{}', -- Data synchronization configuration
    data_quality_metrics JSONB DEFAULT '{}', -- Data quality and consistency metrics
    
    -- Lifecycle management
    deployment_date TIMESTAMP WITH TIME ZONE, -- When instance was deployed
    last_update_date TIMESTAMP WITH TIME ZONE, -- Last ontology update
    last_reasoning_update TIMESTAMP WITH TIME ZONE, -- Last reasoning/inference update
    planned_retirement_date DATE, -- Planned retirement date
    actual_retirement_date DATE, -- Actual retirement date
    
    -- Monitoring and observability
    monitoring_enabled BOOLEAN DEFAULT TRUE, -- Whether monitoring is enabled
    logging_level VARCHAR(20) DEFAULT 'INFO', -- DEBUG, INFO, WARN, ERROR, FATAL
    metrics_collection BOOLEAN DEFAULT TRUE, -- Whether metrics collection is enabled
    reasoning_monitoring BOOLEAN DEFAULT TRUE, -- Whether reasoning monitoring is enabled
    
    -- Security and compliance
    security_configuration JSONB DEFAULT '{}', -- Security configuration
    access_policies JSONB DEFAULT '{}', -- Access control policies
    audit_configuration JSONB DEFAULT '{}', -- Audit configuration and retention
    compliance_status JSONB DEFAULT '{}', -- Compliance status by framework
    
    -- Knowledge evolution and maintenance
    evolution_tracking JSONB DEFAULT '{}', -- Knowledge evolution tracking
    change_management JSONB DEFAULT '{}', -- Change management configuration
    version_control_config JSONB DEFAULT '{}', -- Version control configuration
    
    -- Troubleshooting and support
    troubleshooting_info JSONB DEFAULT '{}', -- Troubleshooting information and logs
    support_tickets JSONB DEFAULT '[]', -- Array of related support tickets
    known_issues JSONB DEFAULT '[]', -- Array of known issues
    performance_issues JSONB DEFAULT '[]', -- Array of performance issues
    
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
-- CREATE INDEXES FOR ALL ONTOLOGY TABLES
-- =============================================================================

-- Indexes for phtnai_ai_ontology_catalog
CREATE INDEX idx_phtnai_ai_ontology_catalog_catalog_id ON phtnai_ai_ontology_catalog(catalog_id);
CREATE INDEX idx_phtnai_ai_ontology_catalog_tenant_group_id ON phtnai_ai_ontology_catalog(tenant_group_id);
CREATE INDEX idx_phtnai_ai_ontology_catalog_tenant_id ON phtnai_ai_ontology_catalog(tenant_id);
CREATE INDEX idx_phtnai_ai_ontology_catalog_parent_id ON phtnai_ai_ontology_catalog(parent_catalog_id);
CREATE INDEX idx_phtnai_ai_ontology_catalog_category_type ON phtnai_ai_ontology_catalog(category_type);
CREATE INDEX idx_phtnai_ai_ontology_catalog_classification ON phtnai_ai_ontology_catalog(classification);
CREATE INDEX idx_phtnai_ai_ontology_catalog_ontology_type ON phtnai_ai_ontology_catalog(ontology_type);
CREATE INDEX idx_phtnai_ai_ontology_catalog_status ON phtnai_ai_ontology_catalog(status);
CREATE INDEX idx_phtnai_ai_ontology_catalog_featured ON phtnai_ai_ontology_catalog(is_featured);
CREATE INDEX idx_phtnai_ai_ontology_catalog_not_deleted ON phtnai_ai_ontology_catalog(id) WHERE is_deleted = FALSE;

-- Indexes for phtnai_ai_ontology_templates
CREATE INDEX idx_phtnai_ai_ontology_templates_template_id ON phtnai_ai_ontology_templates(template_id);
CREATE INDEX idx_phtnai_ai_ontology_templates_tenant_group_id ON phtnai_ai_ontology_templates(tenant_group_id);
CREATE INDEX idx_phtnai_ai_ontology_templates_tenant_id ON phtnai_ai_ontology_templates(tenant_id);
CREATE INDEX idx_phtnai_ai_ontology_templates_catalog_id ON phtnai_ai_ontology_templates(catalog_id);
CREATE INDEX idx_phtnai_ai_ontology_templates_ontology_type ON phtnai_ai_ontology_templates(ontology_type);
CREATE INDEX idx_phtnai_ai_ontology_templates_ontology_standard ON phtnai_ai_ontology_templates(ontology_standard);
CREATE INDEX idx_phtnai_ai_ontology_templates_logical_foundation ON phtnai_ai_ontology_templates(logical_foundation);
CREATE INDEX idx_phtnai_ai_ontology_templates_representation_language ON phtnai_ai_ontology_templates(representation_language);
CREATE INDEX idx_phtnai_ai_ontology_templates_maintainer ON phtnai_ai_ontology_templates(maintainer);
CREATE INDEX idx_phtnai_ai_ontology_templates_license_type ON phtnai_ai_ontology_templates(license_type);
CREATE INDEX idx_phtnai_ai_ontology_templates_status ON phtnai_ai_ontology_templates(status);
CREATE INDEX idx_phtnai_ai_ontology_templates_availability_status ON phtnai_ai_ontology_templates(availability_status);
CREATE INDEX idx_phtnai_ai_ontology_templates_featured ON phtnai_ai_ontology_templates(is_featured);
CREATE INDEX idx_phtnai_ai_ontology_templates_not_deleted ON phtnai_ai_ontology_templates(id) WHERE is_deleted = FALSE;

-- Indexes for phtnai_ai_ontology_specifications
CREATE INDEX idx_phtnai_ai_ontology_specifications_specification_id ON phtnai_ai_ontology_specifications(specification_id);
CREATE INDEX idx_phtnai_ai_ontology_specifications_tenant_group_id ON phtnai_ai_ontology_specifications(tenant_group_id);
CREATE INDEX idx_phtnai_ai_ontology_specifications_tenant_id ON phtnai_ai_ontology_specifications(tenant_id);
CREATE INDEX idx_phtnai_ai_ontology_specifications_domain_id ON phtnai_ai_ontology_specifications(domain_id);
CREATE INDEX idx_phtnai_ai_ontology_specifications_team_id ON phtnai_ai_ontology_specifications(team_id);
CREATE INDEX idx_phtnai_ai_ontology_specifications_project_id ON phtnai_ai_ontology_specifications(project_id);
CREATE INDEX idx_phtnai_ai_ontology_specifications_template_id ON phtnai_ai_ontology_specifications(template_id);
CREATE INDEX idx_phtnai_ai_ontology_specifications_catalog_id ON phtnai_ai_ontology_specifications(catalog_id);
CREATE INDEX idx_phtnai_ai_ontology_specifications_approval_status ON phtnai_ai_ontology_specifications(approval_status);
CREATE INDEX idx_phtnai_ai_ontology_specifications_development_status ON phtnai_ai_ontology_specifications(development_status);
CREATE INDEX idx_phtnai_ai_ontology_specifications_lifecycle_stage ON phtnai_ai_ontology_specifications(lifecycle_stage);
CREATE INDEX idx_phtnai_ai_ontology_specifications_created_by ON phtnai_ai_ontology_specifications(created_by);
CREATE INDEX idx_phtnai_ai_ontology_specifications_not_deleted ON phtnai_ai_ontology_specifications(id) WHERE is_deleted = FALSE;

-- Indexes for phtnai_ai_ontology_instances
CREATE INDEX idx_phtnai_ai_ontology_instances_instance_id ON phtnai_ai_ontology_instances(instance_id);
CREATE INDEX idx_phtnai_ai_ontology_instances_tenant_group_id ON phtnai_ai_ontology_instances(tenant_group_id);
CREATE INDEX idx_phtnai_ai_ontology_instances_tenant_id ON phtnai_ai_ontology_instances(tenant_id);
CREATE INDEX idx_phtnai_ai_ontology_instances_domain_id ON phtnai_ai_ontology_instances(domain_id);
CREATE INDEX idx_phtnai_ai_ontology_instances_team_id ON phtnai_ai_ontology_instances(team_id);
CREATE INDEX idx_phtnai_ai_ontology_instances_project_id ON phtnai_ai_ontology_instances(project_id);
CREATE INDEX idx_phtnai_ai_ontology_instances_specification_id ON phtnai_ai_ontology_instances(specification_id);
CREATE INDEX idx_phtnai_ai_ontology_instances_template_id ON phtnai_ai_ontology_instances(template_id);
CREATE INDEX idx_phtnai_ai_ontology_instances_environment ON phtnai_ai_ontology_instances(environment);
CREATE INDEX idx_phtnai_ai_ontology_instances_operational_status ON phtnai_ai_ontology_instances(operational_status);
CREATE INDEX idx_phtnai_ai_ontology_instances_health_status ON phtnai_ai_ontology_instances(health_status);
CREATE INDEX idx_phtnai_ai_ontology_instances_consistency_status ON phtnai_ai_ontology_instances(consistency_status);
CREATE INDEX idx_phtnai_ai_ontology_instances_deployment_date ON phtnai_ai_ontology_instances(deployment_date);
CREATE INDEX idx_phtnai_ai_ontology_instances_lifecycle_stage ON phtnai_ai_ontology_instances(lifecycle_stage);
CREATE INDEX idx_phtnai_ai_ontology_instances_created_by ON phtnai_ai_ontology_instances(created_by);
CREATE INDEX idx_phtnai_ai_ontology_instances_not_deleted ON phtnai_ai_ontology_instances(id) WHERE is_deleted = FALSE;

-- Composite indexes for common queries
CREATE INDEX idx_ai_ontology_catalog_hierarchy ON phtnai_ai_ontology_catalog(parent_catalog_id, category_level) WHERE is_deleted = FALSE;
CREATE INDEX idx_ai_ontology_templates_catalog_type ON phtnai_ai_ontology_templates(catalog_id, ontology_type) WHERE is_deleted = FALSE;
CREATE INDEX idx_ai_ontology_specs_project_status ON phtnai_ai_ontology_specifications(project_id, approval_status, development_status) WHERE is_deleted = FALSE;
CREATE INDEX idx_ai_ontology_instances_env_status ON phtnai_ai_ontology_instances(environment, operational_status, health_status) WHERE is_deleted = FALSE;

-- GIN indexes for JSONB fields
CREATE INDEX idx_ai_ontology_catalog_tags ON phtnai_ai_ontology_catalog USING GIN(tags) WHERE tags != '[]'::jsonb;
CREATE INDEX idx_ai_ontology_templates_capabilities ON phtnai_ai_ontology_templates USING GIN(domain_coverage) WHERE domain_coverage != '[]'::jsonb;
CREATE INDEX idx_ai_ontology_specs_requirements ON phtnai_ai_ontology_specifications USING GIN(domain_requirements) WHERE domain_requirements != '{}'::jsonb;
CREATE INDEX idx_ai_ontology_instances_metrics ON phtnai_ai_ontology_instances USING GIN(knowledge_metrics) WHERE knowledge_metrics != '{}'::jsonb;

-- Add comments for documentation
COMMENT ON TABLE phtnai_ai_ontology_catalog IS 'Categories and hierarchical organization of AI ontologies';
COMMENT ON TABLE phtnai_ai_ontology_templates IS 'Predefined AI ontology templates ready for customization';
COMMENT ON TABLE phtnai_ai_ontology_specifications IS 'User-created ontology specifications based on templates';
COMMENT ON TABLE phtnai_ai_ontology_instances IS 'Deployed AI ontology instances across environments';

-- Create triggers for all tables
CREATE OR REPLACE FUNCTION update_ai_ontology_tables_updated_at()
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

-- Apply triggers to all AI ontology tables
CREATE TRIGGER trigger_phtnai_ai_ontology_catalog_updated_at
    BEFORE UPDATE ON phtnai_ai_ontology_catalog
    FOR EACH ROW EXECUTE FUNCTION update_ai_ontology_tables_updated_at();

CREATE TRIGGER trigger_phtnai_ai_ontology_templates_updated_at
    BEFORE UPDATE ON phtnai_ai_ontology_templates
    FOR EACH ROW EXECUTE FUNCTION update_ai_ontology_tables_updated_at();

CREATE TRIGGER trigger_phtnai_ai_ontology_specifications_updated_at
    BEFORE UPDATE ON phtnai_ai_ontology_specifications
    FOR EACH ROW EXECUTE FUNCTION update_ai_ontology_tables_updated_at();

CREATE TRIGGER trigger_phtnai_ai_ontology_instances_updated_at
    BEFORE UPDATE ON phtnai_ai_ontology_instances
    FOR EACH ROW EXECUTE FUNCTION update_ai_ontology_tables_updated_at();

\echo 'Created complete AI ontology management system: Catalog → Templates → Specifications → Instances';
