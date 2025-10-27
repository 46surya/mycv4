-- =============================================================================
-- PHTN AI Platform - Users Table
-- Database: phtnai-platform-db
-- Multi-tenant architecture - Users within teams and domains
-- Created: 2025-10-09
-- =============================================================================

-- Drop table if exists (for development)
DROP TABLE IF EXISTS phtnai_users CASCADE;

-- Create users table
CREATE TABLE phtnai_users (
    -- Primary identifiers
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id VARCHAR(100) NOT NULL,
    
    -- Foreign keys for multi-tenant hierarchy
    tenant_group_id UUID NOT NULL REFERENCES phtnai_tenant_group(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL REFERENCES phtnai_tenant(id) ON DELETE CASCADE,
    domain_id UUID NOT NULL REFERENCES phtnai_domain(id) ON DELETE CASCADE,
    primary_team_id UUID REFERENCES phtnai_team(id), -- User's primary team
    
    -- Authentication and identity
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    email_verified BOOLEAN DEFAULT FALSE,
    password_hash VARCHAR(255), -- For local authentication
    
    -- External identity providers
    external_auth_provider VARCHAR(50), -- GOOGLE, MICROSOFT, OKTA, SAML, etc.
    external_auth_id VARCHAR(255), -- ID from external provider
    external_auth_metadata JSONB DEFAULT '{}',
    
    -- Personal information
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    middle_name VARCHAR(100),
    display_name VARCHAR(200),
    preferred_name VARCHAR(100),
    
    -- Contact information
    phone VARCHAR(50),
    mobile_phone VARCHAR(50),
    work_phone VARCHAR(50),
    emergency_contact JSONB DEFAULT '{}', -- Emergency contact details
    
    -- Professional information
    job_title VARCHAR(200),
    employee_id VARCHAR(100),
    department VARCHAR(100),
    manager_user_id UUID REFERENCES phtnai_users(id), -- Self-referential for manager
    hire_date DATE,
    employment_type VARCHAR(50) DEFAULT 'FULL_TIME', -- FULL_TIME, PART_TIME, CONTRACTOR, INTERN
    
    -- Location and work arrangements
    office_location VARCHAR(255),
    work_location VARCHAR(255),
    timezone VARCHAR(50) DEFAULT 'UTC',
    work_arrangement VARCHAR(20) DEFAULT 'HYBRID', -- REMOTE, HYBRID, ONSITE
    
    -- User preferences and settings
    language VARCHAR(10) DEFAULT 'en-US',
    date_format VARCHAR(20) DEFAULT 'MM/DD/YYYY',
    time_format VARCHAR(10) DEFAULT '12h', -- 12h, 24h
    currency VARCHAR(3) DEFAULT 'USD',
    
    -- Profile and avatar
    avatar_url VARCHAR(500),
    bio TEXT,
    profile_settings JSONB DEFAULT '{}',
    
    -- Skills and expertise
    skills JSONB DEFAULT '[]', -- Array of user skills
    certifications JSONB DEFAULT '[]', -- Array of certifications
    expertise_areas JSONB DEFAULT '[]', -- Areas of expertise
    experience_level VARCHAR(20) DEFAULT 'INTERMEDIATE', -- JUNIOR, INTERMEDIATE, SENIOR, EXPERT
    
    -- Security and access
    security_clearance_level VARCHAR(50) DEFAULT 'STANDARD', -- STANDARD, ELEVATED, RESTRICTED
    require_mfa BOOLEAN DEFAULT FALSE,
    mfa_enabled BOOLEAN DEFAULT FALSE,
    mfa_secret VARCHAR(255), -- For TOTP
    backup_codes JSONB DEFAULT '[]', -- MFA backup codes
    
    -- Session and authentication
    last_login_at TIMESTAMP WITH TIME ZONE,
    last_login_ip INET,
    failed_login_attempts INTEGER DEFAULT 0,
    account_locked_until TIMESTAMP WITH TIME ZONE,
    password_changed_at TIMESTAMP WITH TIME ZONE,
    force_password_change BOOLEAN DEFAULT FALSE,
    
    -- Agent and AI preferences
    ai_assistant_preferences JSONB DEFAULT '{}',
    preferred_agent_types JSONB DEFAULT '[]', -- Preferred agent types
    agent_interaction_history JSONB DEFAULT '{}', -- Usage patterns and preferences
    
    -- Notification and communication preferences
    notification_preferences JSONB DEFAULT '{}', -- Email, SMS, push notification settings
    communication_channels JSONB DEFAULT '{}', -- Slack, Teams, etc.
    working_hours JSONB DEFAULT '{}', -- Preferred working hours
    
    -- Privacy and consent
    privacy_settings JSONB DEFAULT '{}',
    consent_records JSONB DEFAULT '[]', -- Privacy and terms consent history
    data_processing_consent BOOLEAN DEFAULT FALSE,
    
    -- Performance and metrics
    performance_metrics JSONB DEFAULT '{}',
    goal_settings JSONB DEFAULT '{}',
    achievement_records JSONB DEFAULT '[]',
    
    -- Integration and external tools
    external_tool_integrations JSONB DEFAULT '{}', -- Connected external tools
    api_keys JSONB DEFAULT '{}', -- Encrypted API keys for integrations
    
    -- Status and lifecycle
    status VARCHAR(20) DEFAULT 'ACTIVE', -- ACTIVE, INACTIVE, SUSPENDED, PENDING_ACTIVATION, DEACTIVATED
    user_type VARCHAR(50) DEFAULT 'EMPLOYEE', -- EMPLOYEE, CONTRACTOR, PARTNER, ADMIN, SYSTEM
    onboarding_status VARCHAR(20) DEFAULT 'PENDING', -- PENDING, IN_PROGRESS, COMPLETED
    offboarding_date DATE,
    
    -- Compliance and legal
    terms_accepted_at TIMESTAMP WITH TIME ZONE,
    privacy_policy_accepted_at TIMESTAMP WITH TIME ZONE,
    compliance_training_status JSONB DEFAULT '{}',
    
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
    CONSTRAINT chk_failed_login_attempts CHECK (failed_login_attempts >= 0),
    CONSTRAINT chk_email_format CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$')
);

-- Create indexes for performance
CREATE INDEX idx_phtnai_users_user_id ON phtnai_users(user_id);
CREATE INDEX idx_phtnai_users_username ON phtnai_users(username);
CREATE INDEX idx_phtnai_users_email ON phtnai_users(email);
CREATE INDEX idx_phtnai_users_tenant_group_id ON phtnai_users(tenant_group_id);
CREATE INDEX idx_phtnai_users_tenant_id ON phtnai_users(tenant_id);
CREATE INDEX idx_phtnai_users_domain_id ON phtnai_users(domain_id);
CREATE INDEX idx_phtnai_users_primary_team_id ON phtnai_users(primary_team_id);
CREATE INDEX idx_phtnai_users_manager_id ON phtnai_users(manager_user_id);
CREATE INDEX idx_phtnai_users_status ON phtnai_users(status);
CREATE INDEX idx_phtnai_users_user_type ON phtnai_users(user_type);
CREATE INDEX idx_phtnai_users_employee_id ON phtnai_users(employee_id) WHERE employee_id IS NOT NULL;
CREATE INDEX idx_phtnai_users_external_auth ON phtnai_users(external_auth_provider, external_auth_id) WHERE external_auth_provider IS NOT NULL;
CREATE INDEX idx_phtnai_users_last_login ON phtnai_users(last_login_at);
CREATE INDEX idx_phtnai_users_created_at ON phtnai_users(created_at);
CREATE INDEX idx_phtnai_users_not_deleted ON phtnai_users(id) WHERE is_deleted = FALSE;
CREATE INDEX idx_phtnai_users_hire_date ON phtnai_users(hire_date) WHERE hire_date IS NOT NULL;

-- Create unique constraints for active records
CREATE UNIQUE INDEX idx_phtnai_users_username_unique_active 
ON phtnai_users(username) 
WHERE is_deleted = FALSE;

CREATE UNIQUE INDEX idx_phtnai_users_email_unique_active 
ON phtnai_users(email) 
WHERE is_deleted = FALSE;

CREATE UNIQUE INDEX idx_phtnai_users_employee_id_unique_active 
ON phtnai_users(tenant_group_id, tenant_id, employee_id) 
WHERE is_deleted = FALSE AND employee_id IS NOT NULL;

-- Create composite index for tenant group + tenant + domain + user lookups
CREATE INDEX idx_phtnai_users_tenant_domain_lookup 
ON phtnai_users(tenant_group_id, tenant_id, domain_id, user_id) 
WHERE is_deleted = FALSE;

-- Create index for authentication queries
CREATE INDEX idx_phtnai_users_auth_lookup 
ON phtnai_users(username, status) 
WHERE is_deleted = FALSE;

-- Add comments for documentation
COMMENT ON TABLE phtnai_users IS 'Users within the multi-tenant platform hierarchy';
COMMENT ON COLUMN phtnai_users.user_id IS 'Unique business identifier for user';
COMMENT ON COLUMN phtnai_users.tenant_group_id IS 'Reference to parent tenant group for complete isolation';
COMMENT ON COLUMN phtnai_users.tenant_id IS 'Reference to parent tenant';
COMMENT ON COLUMN phtnai_users.domain_id IS 'Reference to parent domain';
COMMENT ON COLUMN phtnai_users.primary_team_id IS 'User primary team assignment';
COMMENT ON COLUMN phtnai_users.external_auth_provider IS 'External identity provider (SSO)';
COMMENT ON COLUMN phtnai_users.skills IS 'Array of user skills and competencies';
COMMENT ON COLUMN phtnai_users.ai_assistant_preferences IS 'User preferences for AI assistants and agents';
COMMENT ON COLUMN phtnai_users.notification_preferences IS 'Communication and notification settings';
COMMENT ON COLUMN phtnai_users.privacy_settings IS 'User privacy and data handling preferences';

-- Create trigger for updated_at
CREATE OR REPLACE FUNCTION update_phtnai_users_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    NEW.version = OLD.version + 1;
    
    -- Auto-generate display_name if not provided
    IF NEW.display_name IS NULL OR NEW.display_name = '' THEN
        NEW.display_name = COALESCE(NEW.preferred_name, NEW.first_name) || ' ' || NEW.last_name;
    END IF;
    
    -- Track password changes
    IF OLD.password_hash IS DISTINCT FROM NEW.password_hash THEN
        NEW.password_changed_at = CURRENT_TIMESTAMP;
        NEW.force_password_change = FALSE;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_users_updated_at
    BEFORE UPDATE ON phtnai_users
    FOR EACH ROW
    EXECUTE FUNCTION update_phtnai_users_updated_at();

-- Create trigger for display_name on insert
CREATE OR REPLACE FUNCTION set_phtnai_users_display_name()
RETURNS TRIGGER AS $$
BEGIN
    -- Auto-generate display_name if not provided
    IF NEW.display_name IS NULL OR NEW.display_name = '' THEN
        NEW.display_name = COALESCE(NEW.preferred_name, NEW.first_name) || ' ' || NEW.last_name;
    END IF;
    
    -- Set initial password change timestamp
    IF NEW.password_hash IS NOT NULL THEN
        NEW.password_changed_at = CURRENT_TIMESTAMP;
    END IF;
    
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_phtnai_users_set_display_name
    BEFORE INSERT ON phtnai_users
    FOR EACH ROW
    EXECUTE FUNCTION set_phtnai_users_display_name();

\echo 'Created phtnai_users table with indexes, triggers, and security features';
