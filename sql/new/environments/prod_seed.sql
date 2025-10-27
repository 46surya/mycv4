-- =============================================================================
-- PHTN Agent Management Platform - Production Environment Seed
-- Production seed data with only essential system data (no sample data)
-- Created: 2025-10-09
-- =============================================================================

\echo 'Loading Production Environment Seed Data...';

-- Include ALL DDL files
\i ../ddl/*.sql

-- Include essential system data
\i ../pre_populate/*.sql

-- NO SAMPLE DATA IN PRODUCTION
-- Production should only contain essential system configurations

\echo 'Production seed data loaded successfully!';
\echo 'WARNING: Production environment - no sample data included';