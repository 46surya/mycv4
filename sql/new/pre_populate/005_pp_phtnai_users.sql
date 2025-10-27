-- =============================================================================
-- PHTN AI Platform - Pre-populate Default Admin User
-- Database: phtnai-platform-db
-- Essential system data - Default "PHTN Platform Admin" user
-- Created: 2025-10-09
-- =============================================================================

\echo 'Creating default PHTN Platform Admin user...';

-- Insert default PHTN Platform Admin user
INSERT INTO phtnai_users (
    id,
    user_id,
    tenant_group_id,
    tenant_id,
    domain_id,
    primary_team_id,
    username,
    email,
    email_verified,
    password_hash,
    external_auth_provider,
    external_auth_id,
    external_auth_metadata,
    first_name,
    last_name,
    middle_name,
    display_name,
    preferred_name,
    phone,
    mobile_phone,
    work_phone,
    emergency_contact,
    job_title,
    employee_id,
    department,
    manager_user_id,
    hire_date,
    employment_type,
    office_location,
    work_location,
    timezone,
    work_arrangement,
    language,
    date_format,
    time_format,
    currency,
    avatar_url,
    bio,
    profile_settings,
    skills,
    certifications,
    expertise_areas,
    experience_level,
    security_clearance_level,
    require_mfa,
    mfa_enabled,
    mfa_secret,
    backup_codes,
    last_login_at,
    last_login_ip,
    failed_login_attempts,
    account_locked_until,
    password_changed_at,
    force_password_change,
    ai_assistant_preferences,
    preferred_agent_types,
    agent_interaction_history,
    notification_preferences,
    communication_channels,
    working_hours,
    privacy_settings,
    consent_records,
    data_processing_consent,
    performance_metrics,
    goal_settings,
    achievement_records,
    external_tool_integrations,
    api_keys,
    status,
    user_type,
    onboarding_status,
    offboarding_date,
    terms_accepted_at,
    privacy_policy_accepted_at,
    compliance_training_status,
    created_by
) VALUES (
    '00000000-0000-0000-0000-000000000005'::uuid,  -- Fixed UUID for system admin user
    'PHTN-PLATFORM-ADMIN',                         -- Business identifier
    '00000000-0000-0000-0000-000000000001'::uuid,  -- Reference to PHTN GROUP
    '00000000-0000-0000-0000-000000000002'::uuid,  -- Reference to PHTN tenant
    '00000000-0000-0000-0000-000000000003'::uuid,  -- Reference to Product domain
    '00000000-0000-0000-0000-000000000004'::uuid,  -- Reference to IT team
    'superadmin',                                   -- Username
    'superadmin@phtn.ai',                          -- Email as specified
    true,                                          -- Email verified
    '$2b$12$nbvCkfxQOjun3vcvn6K3M.QhTrg7Rkx4QPOywF4nKOjkDOEJB0KLu',  -- Bcrypt hash of "Marve1Un1verse@2030"
    NULL,                                          -- No external auth initially
    NULL,                                          -- No external auth ID
    '{}'::jsonb,                                   -- Empty external auth metadata
    'PHTN',                                        -- First name
    'Platform Admin',                              -- Last name
    NULL,                                          -- No middle name
    'PHTN Platform Admin',                         -- Display name as specified
    'Platform Admin',                              -- Preferred name
    '+1-800-PHTN-AI',                             -- Phone
    '+1-800-PHTN-AI',                             -- Mobile phone
    '+1-800-PHTN-AI',                             -- Work phone
    '{
        "name": "PHTN Security Team",
        "phone": "+1-800-PHTN-SEC",
        "email": "security@phtn.ai",
        "relationship": "Security Team"
    }'::jsonb,                                     -- Emergency contact
    'Platform Administrator',                      -- Job title
    'PHTN-ADMIN-001',                             -- Employee ID
    'IT - Platform Operations',                   -- Department
    NULL,                                          -- No manager (top-level admin)
    CURRENT_DATE,                                  -- Hire date
    'FULL_TIME',                                   -- Employment type
    'San Francisco, CA - HQ',                     -- Office location
    'San Francisco, CA',                          -- Work location
    'UTC',                                         -- Timezone
    'HYBRID',                                      -- Work arrangement
    'en-US',                                       -- Language
    'MM/DD/YYYY',                                  -- Date format
    '24h',                                         -- Time format (24-hour for admin)
    'USD',                                         -- Currency
    'https://phtn.ai/assets/admin-avatar.png',    -- Avatar URL
    'PHTN AI Platform Super Administrator - Responsible for platform architecture, security, and operations management.',
    '{
        "theme": "dark",
        "dashboard_layout": "advanced",
        "notifications": "all",
        "sidebar_collapsed": false,
        "show_advanced_features": true
    }'::jsonb,                                     -- Profile settings
    '["platform_architecture", "system_administration", "devops", "security", "cloud_infrastructure", "ai_platform_management", "database_administration", "monitoring", "automation", "team_leadership"]'::jsonb, -- Skills
    '["AWS Solutions Architect Professional", "Kubernetes Certified Administrator", "Docker Certified", "Terraform Associate", "Security+ CE", "CISSP", "Agile Certified Practitioner", "ITIL Foundation"]'::jsonb, -- Certifications
    '["AI Platform Architecture", "Multi-tenant Systems", "Enterprise Security", "DevOps Excellence", "Team Leadership", "Strategic Planning"]'::jsonb, -- Expertise areas
    'EXPERT',                                      -- Experience level
    'RESTRICTED',                                  -- Highest security clearance
    true,                                          -- Require MFA
    false,                                         -- MFA not enabled yet (will be set up on first login)
    NULL,                                          -- MFA secret (will be generated)
    '[]'::jsonb,                                   -- Backup codes (will be generated)
    NULL,                                          -- Last login (never logged in yet)
    NULL,                                          -- Last login IP
    0,                                             -- No failed attempts
    NULL,                                          -- Account not locked
    CURRENT_TIMESTAMP,                             -- Password changed at creation
    false,                                         -- No forced password change
    '{
        "ai_model_preference": "gpt-4",
        "response_style": "professional",
        "code_assistance": true,
        "documentation_help": true,
        "monitoring_insights": true,
        "security_recommendations": true,
        "performance_optimization": true
    }'::jsonb,                                     -- AI assistant preferences
    '["platform_admin_agent", "security_agent", "monitoring_agent", "deployment_agent", "analytics_agent"]'::jsonb, -- Preferred agent types
    '{}'::jsonb,                                   -- Empty interaction history
    '{
        "email_notifications": true,
        "sms_notifications": true,
        "slack_notifications": true,
        "teams_notifications": true,
        "push_notifications": true,
        "security_alerts": "immediate",
        "system_alerts": "immediate",
        "maintenance_notices": "email",
        "newsletter": false
    }'::jsonb,                                     -- Notification preferences
    '{
        "slack": "@phtn.admin",
        "teams": "phtn.admin@phtn.ai",
        "phone": "+1-800-PHTN-AI",
        "emergency": "+1-800-PHTN-SEC"
    }'::jsonb,                                     -- Communication channels
    '{
        "timezone": "UTC",
        "start_time": "08:00",
        "end_time": "18:00",
        "days": ["monday", "tuesday", "wednesday", "thursday", "friday"],
        "on_call_24_7": true,
        "emergency_availability": true
    }'::jsonb,                                     -- Working hours
    '{
        "profile_visibility": "internal",
        "contact_info_sharing": "team_only",
        "activity_tracking": "enabled",
        "analytics_participation": true,
        "data_sharing_consent": true
    }'::jsonb,                                     -- Privacy settings
    jsonb_build_array(
        jsonb_build_object(
            'type', 'terms_of_service',
            'version', '1.0',
            'accepted_at', CURRENT_TIMESTAMP,
            'ip_address', '127.0.0.1'
        ),
        jsonb_build_object(
            'type', 'privacy_policy',
            'version', '1.0', 
            'accepted_at', CURRENT_TIMESTAMP,
            'ip_address', '127.0.0.1'
        )
    ),                                             -- Consent records
    true,                                          -- Data processing consent
    '{
        "platform_uptime": 99.9,
        "incident_response_time": 5,
        "security_score": 98,
        "team_satisfaction": 4.8,
        "project_success_rate": 95
    }'::jsonb,                                     -- Performance metrics
    '{
        "q1_2024": "Achieve 99.95% platform uptime",
        "q2_2024": "Complete security audit certification",
        "q3_2024": "Implement AI-driven monitoring",
        "q4_2024": "Launch multi-region deployment"
    }'::jsonb,                                     -- Goal settings
    '[
        {
            "achievement": "Platform Launch",
            "date": "2024-01-15",
            "description": "Successfully launched PHTN AI Platform"
        },
        {
            "achievement": "Security Certification",
            "date": "2024-06-01",
            "description": "Achieved SOC2 Type II certification"
        }
    ]'::jsonb,                                     -- Achievement records
    '{
        "github": {
            "username": "phtn-admin",
            "access_level": "admin"
        },
        "aws": {
            "account_id": "phtn-production",
            "role": "administrator"
        },
        "datadog": {
            "api_key_configured": true,
            "admin_access": true
        }
    }'::jsonb,                                     -- External tool integrations
    '{}'::jsonb,                                   -- API keys (encrypted, managed separately)
    'ACTIVE',                                      -- Status
    'ADMIN',                                       -- User type
    'COMPLETED',                                   -- Onboarding completed
    NULL,                                          -- No offboarding date
    CURRENT_TIMESTAMP,                             -- Terms accepted
    CURRENT_TIMESTAMP,                             -- Privacy policy accepted
    jsonb_build_object(
        'security_training', 'completed',
        'compliance_training', 'completed',
        'platform_training', 'completed',
        'last_updated', CURRENT_DATE::text
    ),                                             -- Compliance training status
    '00000000-0000-0000-0000-000000000001'::uuid  -- Created by system
) ON CONFLICT (email) DO UPDATE SET
    first_name = EXCLUDED.first_name,
    last_name = EXCLUDED.last_name,
    display_name = EXCLUDED.display_name,
    job_title = EXCLUDED.job_title,
    phone = EXCLUDED.phone,
    skills = EXCLUDED.skills,
    certifications = EXCLUDED.certifications,
    updated_at = CURRENT_TIMESTAMP,
    updated_by = EXCLUDED.created_by;

-- Update the IT team to set this user as team lead and manager
UPDATE phtnai_team 
SET 
    team_lead_user_id = '00000000-0000-0000-0000-000000000005'::uuid,
    manager_user_id = '00000000-0000-0000-0000-000000000005'::uuid,
    updated_at = CURRENT_TIMESTAMP,
    updated_by = '00000000-0000-0000-0000-000000000001'::uuid
WHERE team_id = 'IT';

-- Verify the user was created and properly associated
DO $$
DECLARE
    user_count INTEGER;
    user_name TEXT;
    user_email TEXT;
    team_name TEXT;
    domain_name TEXT;
    tenant_name TEXT;
    tenant_group_name TEXT;
    association_valid BOOLEAN;
    team_leadership_set BOOLEAN;
BEGIN
    -- Check user creation
    SELECT COUNT(*), MAX(u.display_name), MAX(u.email)
    INTO user_count, user_name, user_email
    FROM phtnai_users u
    WHERE u.email = 'superadmin@phtn.ai';
    
    IF user_count = 0 THEN
        RAISE EXCEPTION 'Failed to create PHTN Platform Admin user';
    END IF;
    
    -- Verify full association chain
    SELECT 
        COUNT(*) > 0,
        MAX(t.name),
        MAX(d.name),
        MAX(tn.name),
        MAX(tg.name)
    INTO association_valid, team_name, domain_name, tenant_name, tenant_group_name
    FROM phtnai_users u
    JOIN phtnai_team t ON u.primary_team_id = t.id
    JOIN phtnai_domain d ON u.domain_id = d.id
    JOIN phtnai_tenant tn ON u.tenant_id = tn.id
    JOIN phtnai_tenant_group tg ON u.tenant_group_id = tg.id
    WHERE u.email = 'superadmin@phtn.ai'
      AND t.team_id = 'IT'
      AND d.domain_id = 'PRODUCT'
      AND tn.tenant_id = 'PHTN' 
      AND tg.tenant_group_id = 'PHTN-GROUP';
    
    IF NOT association_valid THEN
        RAISE EXCEPTION 'Failed to associate admin user with complete hierarchy';
    END IF;
    
    -- Check team leadership assignment
    SELECT COUNT(*) > 0
    INTO team_leadership_set
    FROM phtnai_team
    WHERE team_id = 'IT' 
      AND team_lead_user_id = '00000000-0000-0000-0000-000000000005'::uuid
      AND manager_user_id = '00000000-0000-0000-0000-000000000005'::uuid;
    
    IF NOT team_leadership_set THEN
        RAISE EXCEPTION 'Failed to set admin user as team lead and manager';
    END IF;
    
    RAISE NOTICE '✅ Successfully created admin user: %', user_name;
    RAISE NOTICE '   Email: %', user_email;
    RAISE NOTICE '   Username: superadmin';
    RAISE NOTICE '   Employee ID: PHTN-ADMIN-001';
    RAISE NOTICE '   Associated with Team: %', team_name;
    RAISE NOTICE '   Associated with Domain: %', domain_name;
    RAISE NOTICE '   Associated with Tenant: %', tenant_name;
    RAISE NOTICE '   Associated with Tenant Group: %', tenant_group_name;
    RAISE NOTICE '   Status: ACTIVE (Admin)';
    RAISE NOTICE '   Security Clearance: RESTRICTED';
    RAISE NOTICE '   Team Role: Lead & Manager of IT team';
    RAISE NOTICE '   Password: Encrypted with bcrypt';
    RAISE NOTICE '   MFA: Required (to be set up on first login)';
END $$;

\echo 'Default PHTN Platform Admin user created successfully!';
