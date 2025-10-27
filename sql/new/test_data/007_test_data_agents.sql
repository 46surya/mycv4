-- ============================================================================
-- TEST DATA: LEVEL 7 - AI AGENT SPECIFICATIONS
-- ============================================================================
-- Purpose: Create test AI agents for various projects
-- Load Order: 7
-- Dependencies: 006_test_data_projects.sql
-- ============================================================================

\echo '========================================';
\echo 'Loading Level 7: AI Agents';
\echo '========================================';

-- ============================================================================
-- CLEANUP (Optional - uncomment to reset)
-- ============================================================================
/*
DELETE FROM phtnai_ai_agent_catalog_specifications WHERE specification_id LIKE '%agent%';
*/

-- ============================================================================
-- Core Platform Project Agents
-- ============================================================================

-- AGENT: Infrastructure Monitoring Agent
INSERT INTO phtnai_ai_agent_catalog_specifications (
    id, specification_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id, project_id,
    agent_type, category, subcategory,
    capabilities, input_types, output_types,
    configuration, status, version,
    created_by, created_at
) VALUES (
    '30000000-0000-0001-0001-000000000001'::uuid,
    'infra-monitoring-agent',
    'Infrastructure Monitoring Agent',
    'Infra Monitor',
    'Monitors system health, performance, and alerts on issues',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000001'::uuid,
    '20000000-0000-0001-0001-000000000001'::uuid,  -- Core Platform Project
    'MONITORING',
    'OPERATIONS',
    'INFRASTRUCTURE',
    '["health_check", "performance_monitoring", "alerting", "log_analysis"]'::jsonb,
    '["metrics", "logs", "traces"]'::jsonb,
    '["alerts", "reports", "dashboards"]'::jsonb,
    '{"check_interval": "30s", "alert_threshold": {"cpu": 80, "memory": 85, "disk": 90}}'::jsonb,
    'ACTIVE',
    '1.0.0',
    '10000000-0000-0000-0005-000000000001'::uuid,  -- platform.lead
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- AGENT: Log Analysis Agent
INSERT INTO phtnai_ai_agent_catalog_specifications (
    id, specification_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id, project_id,
    agent_type, category, subcategory,
    capabilities, input_types, output_types,
    configuration, status, version,
    created_by, created_at
) VALUES (
    '30000000-0000-0001-0001-000000000002'::uuid,
    'log-analysis-agent',
    'Log Analysis Agent',
    'Log Analyzer',
    'Analyzes application logs using AI to detect anomalies and patterns',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000001'::uuid,
    '20000000-0000-0001-0001-000000000001'::uuid,
    'ANALYSIS',
    'OBSERVABILITY',
    'LOG_MANAGEMENT',
    '["anomaly_detection", "pattern_recognition", "root_cause_analysis", "trend_prediction"]'::jsonb,
    '["logs", "traces", "events"]'::jsonb,
    '["insights", "alerts", "recommendations"]'::jsonb,
    '{"model": "llm", "provider": "openai", "context_window": 8000}'::jsonb,
    'ACTIVE',
    '1.2.0',
    '10000000-0000-0000-0006-000000000001'::uuid,  -- john.doe
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- Authentication System Project Agents
-- ============================================================================

-- AGENT: Security Scanner Agent
INSERT INTO phtnai_ai_agent_catalog_specifications (
    id, specification_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id, project_id,
    agent_type, category, subcategory,
    capabilities, input_types, output_types,
    configuration, status, version,
    created_by, created_at
) VALUES (
    '30000000-0000-0001-0002-000000000001'::uuid,
    'security-scanner-agent',
    'Security Scanner Agent',
    'Sec Scanner',
    'Scans code for security vulnerabilities and compliance issues',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000001'::uuid,
    '20000000-0000-0001-0001-000000000002'::uuid,  -- Auth System Project
    'SECURITY',
    'CODE_ANALYSIS',
    'VULNERABILITY_SCANNING',
    '["sast", "dast", "dependency_check", "compliance_scan"]'::jsonb,
    '["code", "dependencies", "configurations"]'::jsonb,
    '["vulnerabilities", "compliance_report", "fix_suggestions"]'::jsonb,
    '{"scanners": ["sonar", "snyk", "owasp"], "severity_threshold": "medium"}'::jsonb,
    'ACTIVE',
    '2.0.1',
    '10000000-0000-0000-0006-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- REST API V2 Project Agents
-- ============================================================================

-- AGENT: API Documentation Generator
INSERT INTO phtnai_ai_agent_catalog_specifications (
    id, specification_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id, project_id,
    agent_type, category, subcategory,
    capabilities, input_types, output_types,
    configuration, status, version,
    created_by, created_at
) VALUES (
    '30000000-0000-0001-0003-000000000001'::uuid,
    'api-doc-generator-agent',
    'API Documentation Generator',
    'API Doc Gen',
    'Automatically generates API documentation from code and schemas',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000002'::uuid,  -- API Team
    '20000000-0000-0001-0002-000000000001'::uuid,  -- REST API V2
    'AUTOMATION',
    'DOCUMENTATION',
    'API_DOCS',
    '["openapi_generation", "example_generation", "schema_validation", "changelog_generation"]'::jsonb,
    '["code", "schemas", "annotations"]'::jsonb,
    '["openapi_spec", "markdown_docs", "interactive_docs"]'::jsonb,
    '{"format": "OpenAPI 3.0", "auto_update": true, "include_examples": true}'::jsonb,
    'ACTIVE',
    '1.5.0',
    '10000000-0000-0000-0005-000000000002'::uuid,  -- api.lead
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- AGENT: API Test Generator
INSERT INTO phtnai_ai_agent_catalog_specifications (
    id, specification_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id, project_id,
    agent_type, category, subcategory,
    capabilities, input_types, output_types,
    configuration, status, version,
    created_by, created_at
) VALUES (
    '30000000-0000-0001-0003-000000000002'::uuid,
    'api-test-generator-agent',
    'API Test Generator',
    'API Test Gen',
    'Generates comprehensive API test suites from specifications',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000002'::uuid,
    '20000000-0000-0001-0002-000000000001'::uuid,
    'TESTING',
    'AUTOMATION',
    'TEST_GENERATION',
    '["unit_test_gen", "integration_test_gen", "e2e_test_gen", "test_data_gen"]'::jsonb,
    '["api_spec", "schemas", "business_rules"]'::jsonb,
    '["test_code", "test_data", "coverage_report"]'::jsonb,
    '{"framework": "pytest", "coverage_target": 90, "include_edge_cases": true}'::jsonb,
    'ACTIVE',
    '1.3.0',
    '10000000-0000-0000-0006-000000000002'::uuid,  -- jane.smith
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- Design System Project Agents
-- ============================================================================

-- AGENT: UI Component Generator
INSERT INTO phtnai_ai_agent_catalog_specifications (
    id, specification_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id, project_id,
    agent_type, category, subcategory,
    capabilities, input_types, output_types,
    configuration, status, version,
    created_by, created_at
) VALUES (
    '30000000-0000-0001-0004-000000000001'::uuid,
    'ui-component-generator-agent',
    'UI Component Generator',
    'UI Gen',
    'Generates React components from design specifications',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000002'::uuid,  -- Frontend Domain
    '00000000-0000-0004-0002-000000000001'::uuid,  -- UI Team
    '20000000-0000-0001-0003-000000000001'::uuid,  -- Design System
    'CODE_GENERATION',
    'UI_UX',
    'COMPONENT_GEN',
    '["component_gen", "style_gen", "prop_types_gen", "storybook_gen", "test_gen"]'::jsonb,
    '["design_specs", "figma_files", "requirements"]'::jsonb,
    '["react_components", "styles", "stories", "tests"]'::jsonb,
    '{"framework": "React", "styling": "Tailwind", "typescript": true, "accessibility": "WCAG 2.1"}'::jsonb,
    'ACTIVE',
    '2.1.0',
    '10000000-0000-0000-0006-000000000003'::uuid,  -- alice.johnson
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- CRM Integration Project Agents
-- ============================================================================

-- AGENT: Data Sync Agent
INSERT INTO phtnai_ai_agent_catalog_specifications (
    id, specification_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id, project_id,
    agent_type, category, subcategory,
    capabilities, input_types, output_types,
    configuration, status, version,
    created_by, created_at
) VALUES (
    '30000000-0000-0001-0005-000000000001'::uuid,
    'data-sync-agent',
    'Data Synchronization Agent',
    'Data Sync',
    'Bidirectional data sync between platform and Salesforce',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000002'::uuid,  -- Sales Division
    '00000000-0000-0003-0002-000000000001'::uuid,  -- Enterprise Sales
    '00000000-0000-0004-0003-000000000001'::uuid,  -- Enterprise Sales Team
    '20000000-0000-0001-0004-000000000001'::uuid,  -- CRM Integration
    'INTEGRATION',
    'DATA_SYNC',
    'CRM',
    '["bidirectional_sync", "conflict_resolution", "data_mapping", "validation"]'::jsonb,
    '["crm_data", "platform_data", "sync_rules"]'::jsonb,
    '["sync_status", "sync_logs", "error_reports"]'::jsonb,
    '{"crm": "Salesforce", "sync_frequency": "5min", "conflict_strategy": "newest_wins"}'::jsonb,
    'ACTIVE',
    '1.1.0',
    '10000000-0000-0000-0006-000000000005'::uuid,  -- sales.rep
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- MVP Development Project Agents (TechStart)
-- ============================================================================

-- AGENT: User Feedback Analyzer
INSERT INTO phtnai_ai_agent_catalog_specifications (
    id, specification_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id, project_id,
    agent_type, category, subcategory,
    capabilities, input_types, output_types,
    configuration, status, version,
    created_by, created_at
) VALUES (
    '30000000-0000-0002-0004-000000000001'::uuid,
    'feedback-analyzer-agent',
    'User Feedback Analyzer',
    'Feedback AI',
    'Analyzes user feedback using NLP to extract insights',
    '00000000-0000-0001-0000-000000000002'::uuid,  -- TechStart
    '00000000-0000-0002-0002-000000000001'::uuid,  -- TechStart Product
    '00000000-0000-0003-0003-000000000001'::uuid,  -- Product Management
    '00000000-0000-0004-0004-000000000001'::uuid,  -- Product Team
    '20000000-0000-0002-0004-000000000001'::uuid,  -- MVP Development
    'ANALYSIS',
    'PRODUCT',
    'FEEDBACK_ANALYSIS',
    '["sentiment_analysis", "topic_extraction", "feature_request_detection", "priority_scoring"]'::jsonb,
    '["feedback_text", "surveys", "support_tickets", "reviews"]'::jsonb,
    '["insights", "trends", "feature_suggestions", "sentiment_scores"]'::jsonb,
    '{"model": "llm", "provider": "openai", "languages": ["en"], "real_time": true}'::jsonb,
    'ACTIVE',
    '1.0.0',
    '10000000-0000-0000-0002-000000000002'::uuid,  -- techstart.admin
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- Test Agents in Different States
-- ============================================================================

-- AGENT: Draft Agent (for testing)
INSERT INTO phtnai_ai_agent_catalog_specifications (
    id, specification_id, name, display_name, description,
    tenant_group_id, tenant_id, domain_id, team_id, project_id,
    agent_type, category, subcategory,
    capabilities, input_types, output_types,
    configuration, status, version,
    created_by, created_at
) VALUES (
    '30000000-0000-0001-0001-000000000099'::uuid,
    'draft-test-agent',
    'Draft Test Agent',
    'Draft Agent',
    'Test agent in draft status',
    '00000000-0000-0001-0000-000000000001'::uuid,
    '00000000-0000-0002-0001-000000000001'::uuid,
    '00000000-0000-0003-0001-000000000001'::uuid,
    '00000000-0000-0004-0001-000000000001'::uuid,
    '20000000-0000-0001-0001-000000000001'::uuid,
    'TESTING',
    'TEST',
    'DRAFT',
    '["test_capability"]'::jsonb,
    '["test_input"]'::jsonb,
    '["test_output"]'::jsonb,
    '{}'::jsonb,
    'DRAFT',
    '0.1.0',
    '10000000-0000-0000-0006-000000000001'::uuid,
    NOW()
) ON CONFLICT (id) DO NOTHING;

-- ============================================================================
-- VERIFICATION
-- ============================================================================

DO $$
DECLARE
    count_result INTEGER;
    status_counts RECORD;
BEGIN
    SELECT COUNT(*) INTO count_result FROM phtnai_ai_agent_catalog_specifications
    WHERE specification_id LIKE '%agent%';
    
    RAISE NOTICE '✓ Agents created: %', count_result;
    
    -- Count by status
    FOR status_counts IN 
        SELECT status, COUNT(*) as cnt 
        FROM phtnai_ai_agent_catalog_specifications 
        WHERE specification_id LIKE '%agent%'
        GROUP BY status
    LOOP
        RAISE NOTICE '  - % agents: %', status_counts.status, status_counts.cnt;
    END LOOP;
    
    -- Count by category
    FOR status_counts IN 
        SELECT category, COUNT(*) as cnt 
        FROM phtnai_ai_agent_catalog_specifications 
        WHERE specification_id LIKE '%agent%'
        GROUP BY category
        ORDER BY cnt DESC
        LIMIT 5
    LOOP
        RAISE NOTICE '  - % category: %', status_counts.category, status_counts.cnt;
    END LOOP;
END $$;

-- Show created agents with project context
SELECT 
    a.specification_id,
    a.name,
    a.agent_type,
    p.project_id as project,
    a.status,
    a.version
FROM phtnai_ai_agent_catalog_specifications a
JOIN phtnai_projects p ON a.project_id = p.id
WHERE a.specification_id LIKE '%agent%'
ORDER BY a.status, a.agent_type;

\echo '✓ Level 7: AI Agents - COMPLETE';
\echo '';

