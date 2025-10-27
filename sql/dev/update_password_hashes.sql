-- ============================================================================
-- Development Seed: Update User Password Hashes
-- ============================================================================
-- Purpose: Update password hashes to proper bcrypt format for development
-- Environment: DEVELOPMENT ONLY
-- Date: 2024-10-26
-- ============================================================================
-- IMPORTANT: This should only be run in development environment
-- Production passwords should be set through the application
-- ============================================================================

-- Enable pgcrypto extension for bcrypt hashing
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- ============================================================================
-- Update Superadmin Password
-- ============================================================================
-- Email: superadmin@phtn.ai
-- Password: SuperAdmin@2024
-- ============================================================================

-- Force update to ensure correct password (idempotent - always updates)
UPDATE phtnai_users
SET password_hash = crypt('SuperAdmin@2024', gen_salt('bf')),
    updated_at = NOW()
WHERE email = 'superadmin@phtn.ai';

-- ============================================================================
-- Update Other Development Users (if needed)
-- ============================================================================
-- Add more users as needed for development

-- Example: Admin user
-- UPDATE phtnai_users
-- SET password_hash = crypt('Admin@2024', gen_salt('bf')),
--     updated_at = NOW()
-- WHERE email = 'admin@phtn.ai';

-- Example: Regular user
-- UPDATE phtnai_users
-- SET password_hash = crypt('User@2024', gen_salt('bf')),
--     updated_at = NOW()
-- WHERE email = 'user@phtn.ai';

-- ============================================================================
-- Verification
-- ============================================================================

DO $$
DECLARE
    v_count INTEGER;
    v_invalid_count INTEGER;
BEGIN
    -- Count users with valid bcrypt hashes
    SELECT COUNT(*) INTO v_count
    FROM phtnai_users
    WHERE password_hash IS NOT NULL
      AND (password_hash LIKE '$2a$%' OR password_hash LIKE '$2b$%')
      AND LENGTH(password_hash) = 60;
    
    -- Count users with invalid or missing password hashes
    SELECT COUNT(*) INTO v_invalid_count
    FROM phtnai_users
    WHERE password_hash IS NULL
       OR LENGTH(password_hash) < 60
       OR NOT (password_hash LIKE '$2a$%' OR password_hash LIKE '$2b$%');
    
    RAISE NOTICE '================================================';
    RAISE NOTICE 'Password Hash Update Summary:';
    RAISE NOTICE '================================================';
    RAISE NOTICE 'Users with valid bcrypt hashes: %', v_count;
    RAISE NOTICE 'Users with invalid/missing hashes: %', v_invalid_count;
    RAISE NOTICE '================================================';
    
    IF v_invalid_count > 0 THEN
        RAISE NOTICE 'WARNING: Some users still have invalid password hashes!';
        RAISE NOTICE 'These users may not be able to log in.';
    ELSE
        RAISE NOTICE 'SUCCESS: All users have valid password hashes!';
    END IF;
    RAISE NOTICE '================================================';
END $$;

-- ============================================================================
-- Notes
-- ============================================================================
-- 1. This script ALWAYS updates passwords to ensure correctness
-- 2. Safe to run multiple times - generates new hash each time
-- 3. For production, passwords should be set through the application API
-- 4. Each run generates a different hash (bcrypt salt) but validates the same
-- ============================================================================

