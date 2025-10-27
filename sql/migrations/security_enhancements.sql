-- Security Enhancement Tables for Login Functionality
-- Created: 2024-10-26
-- Purpose: Add audit logging, session management, and account lockout support

-- ============================================================================
-- Login Attempts Tracking Table
-- ============================================================================

CREATE TABLE IF NOT EXISTS phtnai_login_attempts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES phtnai_users(id) ON DELETE CASCADE,
    email VARCHAR(255) NOT NULL,
    ip_address VARCHAR(45) NOT NULL,
    user_agent TEXT,
    attempt_type VARCHAR(20) NOT NULL CHECK (attempt_type IN ('SUCCESS', 'FAILED')),
    attempt_time TIMESTAMP NOT NULL DEFAULT NOW(),
    success BOOLEAN NOT NULL DEFAULT FALSE,
    session_id UUID,
    failure_reason TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    
    -- Indexes for performance
    INDEX idx_login_attempts_email (email),
    INDEX idx_login_attempts_user_id (user_id),
    INDEX idx_login_attempts_ip (ip_address),
    INDEX idx_login_attempts_time (attempt_time DESC),
    INDEX idx_login_attempts_success (email, success, attempt_time)
);

COMMENT ON TABLE phtnai_login_attempts IS 'Audit log of all login attempts for security monitoring';
COMMENT ON COLUMN phtnai_login_attempts.attempt_type IS 'SUCCESS or FAILED login attempt';
COMMENT ON COLUMN phtnai_login_attempts.session_id IS 'Session ID for successful logins';


-- ============================================================================
-- User Sessions Table
-- ============================================================================

CREATE TABLE IF NOT EXISTS phtnai_user_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID UNIQUE NOT NULL,
    user_id UUID NOT NULL REFERENCES phtnai_users(id) ON DELETE CASCADE,
    access_token TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMP NOT NULL,
    last_activity TIMESTAMP DEFAULT NOW(),
    ip_address VARCHAR(45),
    user_agent TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    invalidated_at TIMESTAMP,
    invalidation_reason VARCHAR(100),
    
    -- Indexes for performance
    INDEX idx_sessions_session_id (session_id),
    INDEX idx_sessions_user_id (user_id),
    INDEX idx_sessions_active (user_id, is_active, expires_at),
    INDEX idx_sessions_expires (expires_at)
);

COMMENT ON TABLE phtnai_user_sessions IS 'Active user sessions for JWT token management and logout support';
COMMENT ON COLUMN phtnai_user_sessions.session_id IS 'Unique session identifier included in JWT';
COMMENT ON COLUMN phtnai_user_sessions.is_active IS 'Session status - false after logout';
COMMENT ON COLUMN phtnai_user_sessions.invalidation_reason IS 'Reason for session invalidation (LOGOUT, EXPIRED, ADMIN_REVOKED, etc.)';


-- ============================================================================
-- Cleanup Function for Old Login Attempts
-- ============================================================================

CREATE OR REPLACE FUNCTION cleanup_old_login_attempts()
RETURNS void AS $$
BEGIN
    -- Delete login attempts older than 90 days
    DELETE FROM phtnai_login_attempts
    WHERE attempt_time < NOW() - INTERVAL '90 days';
    
    RAISE NOTICE 'Cleaned up old login attempts';
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION cleanup_old_login_attempts() IS 'Cleanup login attempts older than 90 days - run periodically';


-- ============================================================================
-- Cleanup Function for Expired Sessions
-- ============================================================================

CREATE OR REPLACE FUNCTION cleanup_expired_sessions()
RETURNS void AS $$
BEGIN
    -- Mark expired sessions as inactive
    UPDATE phtnai_user_sessions
    SET is_active = FALSE,
        invalidated_at = NOW(),
        invalidation_reason = 'EXPIRED'
    WHERE expires_at < NOW()
      AND is_active = TRUE;
    
    -- Delete very old sessions (older than 30 days)
    DELETE FROM phtnai_user_sessions
    WHERE expires_at < NOW() - INTERVAL '30 days';
    
    RAISE NOTICE 'Cleaned up expired sessions';
END;
$$ LANGUAGE plpgsql;

COMMENT ON FUNCTION cleanup_expired_sessions() IS 'Cleanup expired sessions - run periodically';


-- ============================================================================
-- View for Recent Login Activity
-- ============================================================================

CREATE OR REPLACE VIEW vw_recent_login_activity AS
SELECT 
    la.id,
    la.user_id,
    u.email,
    u.first_name || ' ' || u.last_name as user_name,
    la.ip_address,
    la.attempt_type,
    la.success,
    la.attempt_time,
    la.session_id
FROM phtnai_login_attempts la
LEFT JOIN phtnai_users u ON la.user_id = u.id
WHERE la.attempt_time > NOW() - INTERVAL '7 days'
ORDER BY la.attempt_time DESC;

COMMENT ON VIEW vw_recent_login_activity IS 'Recent login activity for the last 7 days';


-- ============================================================================
-- View for Active Sessions
-- ============================================================================

CREATE OR REPLACE VIEW vw_active_sessions AS
SELECT 
    s.session_id,
    s.user_id,
    u.email,
    u.first_name || ' ' || u.last_name as user_name,
    s.created_at,
    s.expires_at,
    s.last_activity,
    s.ip_address,
    s.user_agent,
    EXTRACT(EPOCH FROM (s.expires_at - NOW())) as seconds_until_expiry
FROM phtnai_user_sessions s
JOIN phtnai_users u ON s.user_id = u.id
WHERE s.is_active = TRUE
  AND s.expires_at > NOW()
ORDER BY s.last_activity DESC;

COMMENT ON VIEW vw_active_sessions IS 'Currently active user sessions';


-- ============================================================================
-- Grant Permissions
-- ============================================================================

-- Grant permissions to application user (adjust username as needed)
-- GRANT SELECT, INSERT, UPDATE, DELETE ON phtnai_login_attempts TO your_app_user;
-- GRANT SELECT, INSERT, UPDATE, DELETE ON phtnai_user_sessions TO your_app_user;
-- GRANT SELECT ON vw_recent_login_activity TO your_app_user;
-- GRANT SELECT ON vw_active_sessions TO your_app_user;
-- GRANT EXECUTE ON FUNCTION cleanup_old_login_attempts() TO your_app_user;
-- GRANT EXECUTE ON FUNCTION cleanup_expired_sessions() TO your_app_user;


-- ============================================================================
-- Initial Data / Examples
-- ============================================================================

-- No initial data needed - tables will be populated by application


-- ============================================================================
-- Verification Queries
-- ============================================================================

-- Check table creation
SELECT 
    table_name,
    table_type
FROM information_schema.tables
WHERE table_schema = 'public'
  AND table_name IN ('phtnai_login_attempts', 'phtnai_user_sessions');

-- Check views creation
SELECT 
    table_name as view_name,
    view_definition
FROM information_schema.views
WHERE table_schema = 'public'
  AND table_name IN ('vw_recent_login_activity', 'vw_active_sessions');

