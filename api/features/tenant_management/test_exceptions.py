"""
Exception Handling Test Suite for Tenant Management

This file demonstrates and tests various exception scenarios to ensure proper
handling in the tenant management API. It can be used for testing the exception
handling implementation and as documentation for expected behavior.

Test Categories:
    1. Database Exceptions (AsyncPG errors)
    2. Business Logic Exceptions (Custom tenant management errors)
    3. Validation Exceptions (Input validation errors)
    4. Permission Exceptions (Authorization failures)
    5. External Service Exceptions (Third-party service failures)

Usage:
    This file is for demonstration and testing purposes. It shows how the
    exception handling works in practice and can be run as a test suite.

Author: PHTN AI Platform Team
Version: 1.0.0
"""
import asyncio
import asyncpg
from uuid import uuid4
from typing import Dict, Any

from .exceptions import (
    handle_tenant_management_exceptions,
    TenantManagementException,
    DatabaseException,
    BusinessLogicException,
    ValidationException,
    PermissionException,
    ResourceNotFoundException,
    classify_database_exception
)
from .logging import tenant_logger, operation_context


# ============================================================================
# EXCEPTION SCENARIOS FOR TESTING
# ============================================================================

class ExceptionTestScenarios:
    """
    Test scenarios for various exception handling cases
    """
    
    @staticmethod
    @handle_tenant_management_exceptions
    async def test_database_unique_violation():
        """Test handling of unique constraint violations"""
        # Simulate asyncpg.UniqueViolationError
        raise asyncpg.UniqueViolationError("duplicate key value violates unique constraint \"phtnai_users_email_key\"")
    
    @staticmethod
    @handle_tenant_management_exceptions
    async def test_database_foreign_key_violation():
        """Test handling of foreign key violations"""
        raise asyncpg.ForeignKeyViolationError("insert or update on table \"phtnai_tenant\" violates foreign key constraint \"fk_tenant_group\"")
    
    @staticmethod
    @handle_tenant_management_exceptions
    async def test_database_not_null_violation():
        """Test handling of not null constraint violations"""
        raise asyncpg.NotNullViolationError("null value in column \"name\" violates not-null constraint")
    
    @staticmethod
    @handle_tenant_management_exceptions
    async def test_database_connection_error():
        """Test handling of database connection errors"""
        raise asyncpg.ConnectionDoesNotExistError("connection does not exist")
    
    @staticmethod
    @handle_tenant_management_exceptions
    async def test_business_logic_error():
        """Test handling of business logic violations"""
        raise BusinessLogicException(
            message="Tenant group has reached maximum tenant limit: 10",
            error_code="TENANT_LIMIT_EXCEEDED"
        )
    
    @staticmethod
    @handle_tenant_management_exceptions
    async def test_validation_error():
        """Test handling of validation errors"""
        raise ValidationException(
            message="Invalid email format",
            field="email",
            details="Email must be a valid email address"
        )
    
    @staticmethod
    @handle_tenant_management_exceptions
    async def test_permission_error():
        """Test handling of permission errors"""
        raise PermissionException(
            message="User does not have permission to create tenants",
            permission="CAN_MANAGE_TENANT"
        )
    
    @staticmethod
    @handle_tenant_management_exceptions
    async def test_resource_not_found():
        """Test handling of resource not found errors"""
        raise ResourceNotFoundException(
            message="Tenant group not found",
            resource_type="tenant_group"
        )
    
    @staticmethod
    @handle_tenant_management_exceptions
    async def test_unexpected_error():
        """Test handling of unexpected errors"""
        raise Exception("Unexpected error occurred during processing")
    
    @staticmethod
    @handle_tenant_management_exceptions
    async def test_value_error():
        """Test handling of value errors"""
        raise ValueError("Invalid UUID format: not-a-uuid")


# ============================================================================
# EXCEPTION CLASSIFICATION TESTS
# ============================================================================

def test_database_exception_classification():
    """
    Test database exception classification
    """
    print("Testing Database Exception Classification")
    print("=" * 50)
    
    test_cases = [
        # Unique violation cases
        (asyncpg.UniqueViolationError("duplicate key value violates unique constraint \"phtnai_users_email_key\""), "Email constraint"),
        (asyncpg.UniqueViolationError("duplicate key value violates unique constraint \"phtnai_users_username_key\""), "Username constraint"),
        (asyncpg.UniqueViolationError("duplicate key value violates unique constraint \"phtnai_tenant_group_tenant_group_id_key\""), "Tenant group ID constraint"),
        
        # Foreign key violations
        (asyncpg.ForeignKeyViolationError("insert or update on table \"phtnai_tenant\" violates foreign key constraint \"fk_tenant_group\""), "Foreign key violation"),
        
        # Not null violations
        (asyncpg.NotNullViolationError("null value in column \"name\" violates not-null constraint"), "Not null violation"),
        
        # Connection errors
        (asyncpg.ConnectionDoesNotExistError("connection does not exist"), "Connection error"),
        
        # Generic PostgreSQL errors
        (asyncpg.PostgresError("syntax error at or near \"SELECT\""), "Generic PostgreSQL error"),
        
        # Unexpected errors
        (Exception("Some random error"), "Unexpected error")
    ]
    
    for exc, description in test_cases:
        classified = classify_database_exception(exc)
        print(f"\n{description}:")
        print(f"  Original: {exc.__class__.__name__}: {str(exc)}")
        print(f"  Classified: {classified.__class__.__name__}")
        print(f"  Message: {classified.message}")
        print(f"  Error Code: {classified.error_code}")
        print(f"  HTTP Status: {classified.http_status}")


# ============================================================================
# LOGGING INTEGRATION TESTS
# ============================================================================

async def test_logging_integration():
    """
    Test logging integration with exception handling
    """
    print("\nTesting Logging Integration")
    print("=" * 50)
    
    # Test operation context logging
    try:
        with operation_context("create_tenant", user_id="test-user-123", tenant_data={"name": "Test Tenant"}) as request_id:
            print(f"Started operation with request_id: {request_id}")
            
            # Simulate some work
            await asyncio.sleep(0.1)
            
            # Simulate an error
            raise ValidationException("Invalid tenant name", field="name")
            
    except Exception as e:
        print(f"Caught exception: {e}")
    
    # Test manual logging
    request_id = str(uuid4())
    tenant_logger.operation_start("update_user", user_id="test-user-123", request_id=request_id)
    
    try:
        # Simulate operation
        await asyncio.sleep(0.05)
        raise BusinessLogicException("User limit exceeded", "USER_LIMIT_EXCEEDED")
        
    except Exception as e:
        tenant_logger.operation_error("update_user", request_id, e, 50.0, user_id="test-user-123")
    
    # Test security logging
    tenant_logger.security_event("login_attempt", user_id="test-user-123", success=False, reason="invalid_password")
    
    # Test permission logging
    tenant_logger.permission_check("test-user-123", "CAN_MANAGE_TENANT", "tenant", "tenant-456", granted=False)
    
    # Test audit trail
    tenant_logger.audit_trail(
        action="create",
        resource_type="user",
        resource_id="user-789",
        user_id="admin-123",
        changes={"email": "new@example.com", "role": "TEAM_ADMIN"}
    )


# ============================================================================
# COMPREHENSIVE EXCEPTION HANDLING DEMO
# ============================================================================

async def demonstrate_exception_handling():
    """
    Comprehensive demonstration of exception handling
    """
    print("Tenant Management Exception Handling Demonstration")
    print("=" * 60)
    
    scenarios = [
        ("Database Unique Violation", ExceptionTestScenarios.test_database_unique_violation),
        ("Database Foreign Key Violation", ExceptionTestScenarios.test_database_foreign_key_violation),
        ("Database Not Null Violation", ExceptionTestScenarios.test_database_not_null_violation),
        ("Database Connection Error", ExceptionTestScenarios.test_database_connection_error),
        ("Business Logic Error", ExceptionTestScenarios.test_business_logic_error),
        ("Validation Error", ExceptionTestScenarios.test_validation_error),
        ("Permission Error", ExceptionTestScenarios.test_permission_error),
        ("Resource Not Found", ExceptionTestScenarios.test_resource_not_found),
        ("Unexpected Error", ExceptionTestScenarios.test_unexpected_error),
        ("Value Error", ExceptionTestScenarios.test_value_error),
    ]
    
    for scenario_name, scenario_func in scenarios:
        print(f"\n{scenario_name}:")
        print("-" * 40)
        
        try:
            await scenario_func()
            print("  ✓ No exception raised (unexpected)")
        except Exception as e:
            print(f"  ✓ Exception handled: {e.__class__.__name__}")
            if hasattr(e, 'detail') and isinstance(e.detail, dict):
                error_detail = e.detail.get('error', {})
                print(f"  - Type: {error_detail.get('type', 'N/A')}")
                print(f"  - Message: {error_detail.get('message', 'N/A')}")
                print(f"  - Code: {error_detail.get('code', 'N/A')}")
                print(f"  - Request ID: {error_detail.get('request_id', 'N/A')}")
            else:
                print(f"  - Details: {str(e)}")


# ============================================================================
# ERROR RESPONSE FORMAT EXAMPLES
# ============================================================================

def show_error_response_examples():
    """
    Show examples of error response formats
    """
    print("\nError Response Format Examples")
    print("=" * 40)
    
    examples = [
        {
            "scenario": "Validation Error",
            "response": {
                "error": {
                    "type": "ValidationError",
                    "message": "Invalid email format",
                    "details": "Email must be a valid email address",
                    "code": "VALIDATION_ERROR_EMAIL",
                    "timestamp": "2025-10-14T10:30:00Z",
                    "request_id": "123e4567-e89b-12d3-a456-426614174000"
                }
            }
        },
        {
            "scenario": "Permission Denied",
            "response": {
                "error": {
                    "type": "PermissionException",
                    "message": "User does not have permission to create tenants",
                    "details": None,
                    "code": "PERMISSION_DENIED_CAN_MANAGE_TENANT",
                    "timestamp": "2025-10-14T10:30:00Z",
                    "request_id": "123e4567-e89b-12d3-a456-426614174000"
                }
            }
        },
        {
            "scenario": "Resource Not Found",
            "response": {
                "error": {
                    "type": "ResourceNotFoundException",
                    "message": "Tenant group not found",
                    "details": None,
                    "code": "TENANT_GROUP_NOT_FOUND",
                    "timestamp": "2025-10-14T10:30:00Z",
                    "request_id": "123e4567-e89b-12d3-a456-426614174000"
                }
            }
        },
        {
            "scenario": "Business Logic Error",
            "response": {
                "error": {
                    "type": "BusinessLogicException",
                    "message": "Tenant group has reached maximum tenant limit: 10",
                    "details": "Current tenant count exceeds the allowed limit for this subscription tier",
                    "code": "TENANT_LIMIT_EXCEEDED", 
                    "timestamp": "2025-10-14T10:30:00Z",
                    "request_id": "123e4567-e89b-12d3-a456-426614174000"
                }
            }
        },
        {
            "scenario": "Internal Server Error",
            "response": {
                "error": {
                    "type": "InternalServerError",
                    "message": "An internal server error occurred",
                    "details": None,
                    "code": "INTERNAL_SERVER_ERROR",
                    "timestamp": "2025-10-14T10:30:00Z",
                    "request_id": "123e4567-e89b-12d3-a456-426614174000"
                }
            }
        }
    ]
    
    for example in examples:
        print(f"\n{example['scenario']}:")
        import json
        print(json.dumps(example['response'], indent=2))


# ============================================================================
# MAIN DEMONSTRATION FUNCTION
# ============================================================================

async def main():
    """
    Main function to run all exception handling demonstrations
    """
    print("🚀 TENANT MANAGEMENT EXCEPTION HANDLING SUITE")
    print("=" * 60)
    
    # Test database exception classification
    test_database_exception_classification()
    
    # Test logging integration
    await test_logging_integration()
    
    # Demonstrate comprehensive exception handling
    await demonstrate_exception_handling()
    
    # Show error response examples
    show_error_response_examples()
    
    print("\n" + "=" * 60)
    print("✅ Exception handling demonstration completed!")
    print("\nKey Benefits:")
    print("- ✓ Consistent error response format")
    print("- ✓ Comprehensive logging and monitoring")
    print("- ✓ Security-conscious error messages")
    print("- ✓ Request correlation for debugging")
    print("- ✓ Automated exception classification")
    print("- ✓ Performance and audit logging")
    
    print("\nNext Steps:")
    print("1. Run this demonstration: python -m api.features.tenant_management.test_exceptions")
    print("2. Monitor logs in your logging system")
    print("3. Test API endpoints with various invalid inputs")
    print("4. Verify error responses match expected format")
    print("5. Set up alerting for critical errors")


if __name__ == "__main__":
    """
    Run the exception handling demonstration
    """
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Demonstration interrupted by user")
    except Exception as e:
        print(f"\n❌ Unexpected error in demonstration: {e}")
        raise
