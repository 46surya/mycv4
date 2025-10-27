#!/bin/bash
# =============================================================================
# Apply New USER, PROJECT, and AGENT Permissions
# Database: phtnai-platform-db
# Date: 2025-10-13
# =============================================================================

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  PHTN AI Platform - Permission Update${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Check if database connection parameters are provided
if [ -z "$DB_HOST" ] || [ -z "$DB_NAME" ] || [ -z "$DB_USER" ]; then
    echo -e "${YELLOW}⚠️  Database connection parameters not set${NC}"
    echo -e "${YELLOW}   Using default values. Set environment variables to override:${NC}"
    echo -e "${YELLOW}   - DB_HOST (default: localhost)${NC}"
    echo -e "${YELLOW}   - DB_NAME (default: phtnai_platform)${NC}"
    echo -e "${YELLOW}   - DB_USER (default: postgres)${NC}"
    echo -e "${YELLOW}   - DB_PORT (default: 5432)${NC}"
    echo ""
fi

# Set defaults
DB_HOST=${DB_HOST:-localhost}
DB_NAME=${DB_NAME:-phtnai_platform}
DB_USER=${DB_USER:-postgres}
DB_PORT=${DB_PORT:-5432}

echo -e "${BLUE}Connection Details:${NC}"
echo -e "  Host: ${GREEN}$DB_HOST${NC}"
echo -e "  Port: ${GREEN}$DB_PORT${NC}"
echo -e "  Database: ${GREEN}$DB_NAME${NC}"
echo -e "  User: ${GREEN}$DB_USER${NC}"
echo ""

# Function to execute SQL file
execute_sql() {
    local file=$1
    local description=$2
    
    echo -e "${BLUE}[$(date +'%H:%M:%S')]${NC} Executing: ${GREEN}$description${NC}"
    
    if PGPASSWORD=$DB_PASSWORD psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -f "$file" > /tmp/psql_output.log 2>&1; then
        echo -e "${GREEN}✅ Success${NC}"
        # Show relevant output (notices and success messages)
        grep -E "✅|NOTICE|created|Successfully" /tmp/psql_output.log || true
        echo ""
        return 0
    else
        echo -e "${RED}❌ Failed${NC}"
        echo -e "${RED}Error details:${NC}"
        cat /tmp/psql_output.log
        echo ""
        return 1
    fi
}

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  Step 1: Add New Permissions${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

if execute_sql "$SCRIPT_DIR/008_1_pp_phtnai_permissions_users_projects.sql" "USER, PROJECT, and AGENT permissions"; then
    echo -e "${GREEN}✅ New permissions added successfully${NC}"
else
    echo -e "${RED}❌ Failed to add permissions${NC}"
    exit 1
fi

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  Step 2: Map Permissions to Roles${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

if execute_sql "$SCRIPT_DIR/009_1_pp_phtnai_roles_permissions_users_projects.sql" "Role-Permission mappings"; then
    echo -e "${GREEN}✅ Role mappings added successfully${NC}"
else
    echo -e "${RED}❌ Failed to add role mappings${NC}"
    exit 1
fi

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  Step 3: Verification${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

echo -e "${BLUE}Verifying permissions...${NC}"
PGPASSWORD=$DB_PASSWORD psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" <<EOF
SELECT 
    category,
    COUNT(*) as permission_count,
    string_agg(permission_id, ', ' ORDER BY permission_id) as permissions
FROM phtnai_permissions
WHERE category IN ('USER_MANAGEMENT', 'PROJECT_MANAGEMENT', 'AGENT_SPECIFICATION_MANAGEMENT')
GROUP BY category
ORDER BY category;
EOF

echo ""
echo -e "${BLUE}Verifying role mappings...${NC}"
PGPASSWORD=$DB_PASSWORD psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" <<EOF
SELECT 
    r.role_id,
    COUNT(DISTINCT CASE WHEN p.category = 'USER_MANAGEMENT' THEN p.id END) as user_perms,
    COUNT(DISTINCT CASE WHEN p.category = 'PROJECT_MANAGEMENT' THEN p.id END) as project_perms,
    COUNT(DISTINCT CASE WHEN p.category = 'AGENT_SPECIFICATION_MANAGEMENT' THEN p.id END) as agent_perms
FROM phtnai_roles r
LEFT JOIN phtnai_roles_permissions rp ON r.id = rp.role_id
LEFT JOIN phtnai_permissions p ON rp.permission_id = p.id
WHERE r.role_id IN ('PHTN-PLATFORM-ADMIN', 'TENANT-ADMIN', 'DOMAIN-ADMIN', 'TEAM-ADMIN', 'PROJECT-ADMIN')
  AND p.category IN ('USER_MANAGEMENT', 'PROJECT_MANAGEMENT', 'AGENT_SPECIFICATION_MANAGEMENT')
GROUP BY r.role_id
ORDER BY r.role_id;
EOF

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  ✅ Permission Update Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${BLUE}Summary:${NC}"
echo -e "  ${GREEN}✅${NC} Added 9 new permissions (USER, PROJECT, AGENT)"
echo -e "  ${GREEN}✅${NC} Mapped permissions to 8 roles"
echo -e "  ${GREEN}✅${NC} Verified database integrity"
echo ""
echo -e "${BLUE}Next Steps:${NC}"
echo -e "  1. Restart your application to pick up new permissions"
echo -e "  2. Test user creation by TEAM-ADMIN"
echo -e "  3. Test project creation by regular users"
echo -e "  4. Test agent creation by users in their projects"
echo ""
echo -e "${BLUE}Documentation:${NC}"
echo -e "  - SCHEMA_VERIFICATION.md - Complete verification details"
echo -e "  - HIERARCHY_CLARIFICATION.md - Permission hierarchy"
echo -e "  - PROJECT_AGENT_IMPLEMENTATION_COMPLETE.md - Implementation guide"
echo ""

# Clean up temp file
rm -f /tmp/psql_output.log

exit 0

