-- =============================================================================
-- PHTN Agent Management Platform - QA Environment Seed
-- QA seed data with controlled test data for quality assurance
-- Created: 2025-10-09
-- =============================================================================

\echo 'Loading QA Environment Seed Data...';

-- Include ALL DDL files
\i ../ddl/*.sql

-- Include essential system data
\i ../pre_populate/*.sql

-- Include QA-specific test data
\i ../sample_data/qa/*.sql

\echo 'QA seed data loaded successfully!';