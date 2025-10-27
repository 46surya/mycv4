#!/usr/bin/env python3
"""
External Authentication - Code Verification Script
===================================================

This script verifies that all external authentication components are properly
implemented and configured without actually running tests against the database.

Checks:
1. All required files exist
2. All required classes and functions are defined
3. Import statements are correct
4. Database schema references are correct
5. Code follows proper structure

Usage:
    python verify_external_auth.py

Author: PHTN AI Platform Team
Version: 2.0.0
Created: 2025-10-21
"""

import os
import sys
import importlib.util
from pathlib import Path
from typing import List, Tuple, Dict, Any

# Colors for output
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def print_header(message: str):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.END}")
    print(f"{Colors.HEADER}{Colors.BOLD}{message.center(80)}{Colors.END}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.END}\n")

def print_success(message: str):
    print(f"{Colors.GREEN}✅ {message}{Colors.END}")

def print_error(message: str):
    print(f"{Colors.RED}❌ {message}{Colors.END}")

def print_warning(message: str):
    print(f"{Colors.YELLOW}⚠️  {message}{Colors.END}")

def print_info(message: str):
    print(f"{Colors.BLUE}ℹ️  {message}{Colors.END}")

def check_file_exists(filepath: str) -> bool:
    """Check if a file exists"""
    if os.path.exists(filepath):
        print_success(f"File exists: {filepath}")
        return True
    else:
        print_error(f"File missing: {filepath}")
        return False

def check_class_in_file(filepath: str, class_name: str) -> bool:
    """Check if a class is defined in a file"""
    try:
        with open(filepath, 'r') as f:
            content = f.read()
            if f"class {class_name}" in content:
                print_success(f"  ✓ Class '{class_name}' found")
                return True
            else:
                print_error(f"  ✗ Class '{class_name}' not found")
                return False
    except Exception as e:
        print_error(f"  ✗ Error reading file: {str(e)}")
        return False

def check_function_in_file(filepath: str, function_name: str) -> bool:
    """Check if a function is defined in a file"""
    try:
        with open(filepath, 'r') as f:
            content = f.read()
            patterns = [
                f"def {function_name}(",
                f"async def {function_name}("
            ]
            if any(pattern in content for pattern in patterns):
                print_success(f"  ✓ Function '{function_name}' found")
                return True
            else:
                print_error(f"  ✗ Function '{function_name}' not found")
                return False
    except Exception as e:
        print_error(f"  ✗ Error reading file: {str(e)}")
        return False

def check_import_in_file(filepath: str, import_statement: str) -> bool:
    """Check if an import statement exists in a file"""
    try:
        with open(filepath, 'r') as f:
            content = f.read()
            if import_statement in content:
                print_success(f"  ✓ Import found: {import_statement}")
                return True
            else:
                print_warning(f"  ! Import not found: {import_statement}")
                return False
    except Exception as e:
        print_error(f"  ✗ Error reading file: {str(e)}")
        return False

def verify_file_structure():
    """Verify all required files exist"""
    print_header("Step 1: File Structure Verification")
    
    files_to_check = [
        "api/features/auth/auth_orchestrator.py",
        "api/features/auth/data_repository.py",
        "api/features/auth/guest_context_service.py",
        "api/features/auth/user_creation_service.py",
        "api/features/auth/guest_role_service.py",
        "api/features/auth/routes.py",
        "api/features/auth/schemas.py",
        "api/features/auth/__init__.py",
        "api/features/auth/COMPLETE_GUIDE.md",
        "sql/new/pre_populate/007_1_pp_phtnai_guest_role.sql",
        "tests/test_external_auth_complete.py",
    ]
    
    all_exist = True
    for filepath in files_to_check:
        if not check_file_exists(filepath):
            all_exist = False
    
    return all_exist

def verify_data_repository():
    """Verify data repository implementation"""
    print_header("Step 2: Data Repository Verification")
    
    filepath = "api/features/auth/data_repository.py"
    
    if not os.path.exists(filepath):
        print_error(f"File not found: {filepath}")
        return False
    
    all_checks_pass = True
    
    # Check class
    all_checks_pass &= check_class_in_file(filepath, "ExternalAuthRepository")
    
    # Check key methods
    methods = [
        "get_user_by_email",
        "create_user",
        "update_external_auth_info",
        "update_last_login",
        "get_user_roles",
        "get_user_permissions",
        "get_guest_role",
        "assign_role_to_user",
        "get_context_by_name",
        "create_tenant_group",
        "create_tenant",
        "create_domain",
        "get_user_context_details"
    ]
    
    for method in methods:
        all_checks_pass &= check_function_in_file(filepath, method)
    
    return all_checks_pass

def verify_services():
    """Verify domain services implementation"""
    print_header("Step 3: Domain Services Verification")
    
    all_checks_pass = True
    
    # Context Management Service
    print_info("Checking ContextManagementService...")
    filepath = "api/features/auth/guest_context_service.py"
    if os.path.exists(filepath):
        all_checks_pass &= check_class_in_file(filepath, "ContextManagementService")
        all_checks_pass &= check_function_in_file(filepath, "get_or_create_guest_context")
    else:
        print_error(f"File not found: {filepath}")
        all_checks_pass = False
    
    # User Provisioning Service
    print_info("Checking UserProvisioningService...")
    filepath = "api/features/auth/user_creation_service.py"
    if os.path.exists(filepath):
        all_checks_pass &= check_class_in_file(filepath, "UserProvisioningService")
        all_checks_pass &= check_function_in_file(filepath, "create_guest_user")
    else:
        print_error(f"File not found: {filepath}")
        all_checks_pass = False
    
    # Role Assignment Service
    print_info("Checking RoleAssignmentService...")
    filepath = "api/features/auth/guest_role_service.py"
    if os.path.exists(filepath):
        all_checks_pass &= check_class_in_file(filepath, "RoleAssignmentService")
        all_checks_pass &= check_function_in_file(filepath, "assign_guest_role")
    else:
        print_error(f"File not found: {filepath}")
        all_checks_pass = False
    
    return all_checks_pass

def verify_orchestrator():
    """Verify main orchestrator implementation"""
    print_header("Step 4: Orchestrator Verification")
    
    filepath = "api/features/auth/auth_orchestrator.py"
    
    if not os.path.exists(filepath):
        print_error(f"File not found: {filepath}")
        return False
    
    all_checks_pass = True
    
    # Check class
    all_checks_pass &= check_class_in_file(filepath, "ExternalAuthOrchestrator")
    
    # Check key methods
    methods = [
        "authenticate_external_user",
        "_handle_existing_user",
        "_handle_new_user",
        "_get_user_context",
        "_generate_jwt_token",
        "_build_login_response"
    ]
    
    for method in methods:
        all_checks_pass &= check_function_in_file(filepath, method)
    
    # Check imports
    imports = [
        "from .data_repository import ExternalAuthRepository",
        "from .guest_context_service import ContextManagementService",
        "from .user_creation_service import UserProvisioningService",
        "from .guest_role_service import RoleAssignmentService"
    ]
    
    for import_stmt in imports:
        all_checks_pass &= check_import_in_file(filepath, import_stmt)
    
    return all_checks_pass

def verify_routes():
    """Verify API routes implementation"""
    print_header("Step 5: API Routes Verification")
    
    filepath = "api/features/auth/routes.py"
    
    if not os.path.exists(filepath):
        print_error(f"File not found: {filepath}")
        return False
    
    all_checks_pass = True
    
    # Check for external_login endpoint
    all_checks_pass &= check_function_in_file(filepath, "external_login")
    
    # Check import
    all_checks_pass &= check_import_in_file(filepath, "from .auth_orchestrator import ExternalAuthOrchestrator")
    
    # Check ExternalAuthOrchestrator usage
    with open(filepath, 'r') as f:
        content = f.read()
        if "ExternalAuthOrchestrator" in content and "authenticate_external_user" in content:
            print_success("  ✓ ExternalAuthOrchestrator properly used in routes")
        else:
            print_error("  ✗ ExternalAuthOrchestrator not properly used in routes")
            all_checks_pass = False
    
    return all_checks_pass

def verify_schemas():
    """Verify schemas implementation"""
    print_header("Step 6: Schemas Verification")
    
    filepath = "api/features/auth/schemas.py"
    
    if not os.path.exists(filepath):
        print_error(f"File not found: {filepath}")
        return False
    
    all_checks_pass = True
    
    # Check key schemas
    schemas = [
        "ExternalAuthRequest",
        "LoginResponse",
        "UserProfileInfo",
        "UserContextInfo",
        "UserRoleInfo"
    ]
    
    for schema in schemas:
        all_checks_pass &= check_class_in_file(filepath, schema)
    
    return all_checks_pass

def verify_sql_script():
    """Verify GUEST role SQL script"""
    print_header("Step 7: SQL Script Verification")
    
    filepath = "sql/new/pre_populate/007_1_pp_phtnai_guest_role.sql"
    
    if not os.path.exists(filepath):
        print_error(f"File not found: {filepath}")
        return False
    
    all_checks_pass = True
    
    try:
        with open(filepath, 'r') as f:
            content = f.read()
            
            # Check for GUEST role creation
            if "role_id = 'GUEST'" in content or "role_id, 'GUEST'" in content:
                print_success("  ✓ GUEST role creation found")
            else:
                print_error("  ✗ GUEST role creation not found")
                all_checks_pass = False
            
            # Check for permission assignment
            if "CAN_VIEW_AGENT_STUDIO_ACCESS" in content:
                print_success("  ✓ CAN_VIEW_AGENT_STUDIO_ACCESS permission found")
            else:
                print_error("  ✗ CAN_VIEW_AGENT_STUDIO_ACCESS permission not found")
                all_checks_pass = False
            
            # Check for role-permission mapping
            if "phtnai_roles_permissions" in content:
                print_success("  ✓ Role-permission mapping found")
            else:
                print_error("  ✗ Role-permission mapping not found")
                all_checks_pass = False
    
    except Exception as e:
        print_error(f"  ✗ Error reading SQL file: {str(e)}")
        all_checks_pass = False
    
    return all_checks_pass

def verify_documentation():
    """Verify documentation exists"""
    print_header("Step 8: Documentation Verification")
    
    docs = [
        ("api/features/auth/COMPLETE_GUIDE.md", "Complete implementation guide"),
        ("tests/EXTERNAL_AUTH_TESTING_GUIDE.md", "Testing guide"),
        ("tests/TESTING_GUIDE.md", "General testing guide"),
    ]
    
    all_exist = True
    for filepath, description in docs:
        if os.path.exists(filepath):
            print_success(f"  ✓ {description}: {filepath}")
        else:
            print_warning(f"  ! {description} missing: {filepath}")
            all_exist = False
    
    return all_exist

def main():
    """Main verification process"""
    print_header("External Authentication - Code Verification")
    print_info("This script verifies the implementation without running tests")
    print_info("Current directory: " + os.getcwd())
    
    # Run all verifications
    results = {
        "File Structure": verify_file_structure(),
        "Data Repository": verify_data_repository(),
        "Domain Services": verify_services(),
        "Orchestrator": verify_orchestrator(),
        "API Routes": verify_routes(),
        "Schemas": verify_schemas(),
        "SQL Script": verify_sql_script(),
        "Documentation": verify_documentation()
    }
    
    # Summary
    print_header("Verification Summary")
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for category, result in results.items():
        if result:
            print_success(f"{category}: PASS")
        else:
            print_error(f"{category}: FAIL")
    
    print(f"\n{Colors.BOLD}Results: {passed}/{total} checks passed{Colors.END}")
    
    if passed == total:
        print_success("\n🎉 All verification checks passed!")
        print_info("Implementation appears to be correct.")
        print_info("Next steps:")
        print_info("  1. Ensure database has GUEST role: psql -f sql/new/pre_populate/007_1_pp_phtnai_guest_role.sql")
        print_info("  2. Start the server: python main.py")
        print_info("  3. Run tests: python tests/test_external_auth.py")
        return 0
    else:
        print_error("\n❌ Some verification checks failed.")
        print_info("Please review the errors above and fix the implementation.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

