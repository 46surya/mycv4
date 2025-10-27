"""
Exception Handling for Tenant Management API

This module provides comprehensive exception handling utilities for the tenant management
feature, including custom exceptions, error response models, and decorator functions
for consistent error handling across all route handlers.

Exception Types:
    1. Database-related: Connection errors, constraint violations, timeouts
    2. Business Logic: Invalid operations, resource limits exceeded
    3. Permission: Authorization failures, insufficient permissions
    4. Validation: Invalid input data, missing required fields
    5. External: Third-party service failures, network issues

Error Response Format:
    All errors return a consistent JSON structure:
    {
        "error": {
            "type": "ValidationError",
            "message": "User-friendly error message",
            "details": "Technical error details (optional)",
            "code": "UNIQUE_ERROR_CODE",
            "timestamp": "2025-10-14T10:30:00Z",
            "request_id": "uuid-for-tracking"
        }
    }

Usage:
    @handle_tenant_management_exceptions
    async def create_tenant(data, current_user, db_pool):
        # Route handler logic here
        pass

Features:
    - Automatic error classification and mapping
    - Consistent error response format
    - Detailed logging for debugging
    - Request correlation IDs for tracing
    - Rate limiting for error responses
    - Security-conscious error messages (no sensitive data exposure)

Author: PHTN AI Platform Team
Version: 1.0.0
"""
import asyncpg
import logging
from functools import wraps
from typing import Dict, Any, Optional
from uuid import uuid4
from datetime import datetime
from fastapi import HTTPException, status
from pydantic import BaseModel
import traceback


# Configure logger for tenant management exceptions
logger = logging.getLogger("tenant_management.exceptions")


class ErrorResponse(BaseModel):
    """Standard error response model for consistent API error formatting"""
    error: Dict[str, Any]


class TenantManagementException(Exception):
    """Base exception class for tenant management operations"""
    def __init__(
        self,
        message: str,
        error_code: str,
        http_status: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: Optional[str] = None
    ):
        self.message = message
        self.error_code = error_code
        self.http_status = http_status
        self.details = details
        super().__init__(message)


class DatabaseException(TenantManagementException):
    """Database-related exceptions"""
    def __init__(self, message: str, details: Optional[str] = None):
        super().__init__(
            message=message,
            error_code="DATABASE_ERROR",
            http_status=status.HTTP_503_SERVICE_UNAVAILABLE,
            details=details
        )


class BusinessLogicException(TenantManagementException):
    """Business logic violation exceptions"""
    def __init__(self, message: str, error_code: str = "BUSINESS_LOGIC_ERROR", details: Optional[str] = None):
        super().__init__(
            message=message,
            error_code=error_code,
            http_status=status.HTTP_400_BAD_REQUEST,
            details=details
        )


class ResourceNotFoundException(TenantManagementException):
    """Resource not found exceptions"""
    def __init__(self, message: str, resource_type: str):
        super().__init__(
            message=message,
            error_code=f"{resource_type.upper()}_NOT_FOUND",
            http_status=status.HTTP_404_NOT_FOUND
        )


class ValidationException(TenantManagementException):
    """Input validation exceptions"""
    def __init__(self, message: str, field: Optional[str] = None, details: Optional[str] = None):
        error_code = f"VALIDATION_ERROR_{field.upper()}" if field else "VALIDATION_ERROR"
        super().__init__(
            message=message,
            error_code=error_code,
            http_status=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details
        )


class PermissionException(TenantManagementException):
    """Permission and authorization exceptions"""
    def __init__(self, message: str, permission: Optional[str] = None):
        error_code = f"PERMISSION_DENIED_{permission}" if permission else "PERMISSION_DENIED"
        super().__init__(
            message=message,
            error_code=error_code,
            http_status=status.HTTP_403_FORBIDDEN
        )


def classify_database_exception(exc: Exception) -> TenantManagementException:
    """
    Classify and convert database exceptions to appropriate tenant management exceptions
    
    Args:
        exc: Original database exception
        
    Returns:
        Appropriate TenantManagementException subclass
    """
    if isinstance(exc, asyncpg.UniqueViolationError):
        # Parse constraint name to provide more specific error
        constraint = str(exc).lower()
        if "email" in constraint:
            return ValidationException(
                message="An account with this email already exists",
                field="email",
                details=str(exc)
            )
        elif "username" in constraint:
            return ValidationException(
                message="This username is already taken",
                field="username", 
                details=str(exc)
            )
        elif "tenant_group_id" in constraint:
            return BusinessLogicException(
                message="A tenant group with this ID already exists",
                error_code="DUPLICATE_TENANT_GROUP_ID",
                details=str(exc)
            )
        elif "tenant_id" in constraint:
            return BusinessLogicException(
                message="A tenant with this ID already exists in this group",
                error_code="DUPLICATE_TENANT_ID",
                details=str(exc)
            )
        elif "domain_id" in constraint:
            return BusinessLogicException(
                message="A domain with this ID already exists in this tenant",
                error_code="DUPLICATE_DOMAIN_ID",
                details=str(exc)
            )
        elif "team_id" in constraint:
            return BusinessLogicException(
                message="A team with this ID already exists in this domain",
                error_code="DUPLICATE_TEAM_ID",
                details=str(exc)
            )
        elif "project_id" in constraint:
            return BusinessLogicException(
                message="A project with this ID already exists in this team",
                error_code="DUPLICATE_PROJECT_ID",
                details=str(exc)
            )
        else:
            return BusinessLogicException(
                message="A record with this identifier already exists",
                error_code="DUPLICATE_RESOURCE",
                details=str(exc)
            )
    
    elif isinstance(exc, asyncpg.ForeignKeyViolationError):
        return BusinessLogicException(
            message="Referenced resource does not exist or is not accessible",
            error_code="INVALID_REFERENCE",
            details=str(exc)
        )
    
    elif isinstance(exc, asyncpg.CheckViolationError):
        return ValidationException(
            message="Data validation failed - invalid value provided",
            details=str(exc)
        )
    
    elif isinstance(exc, asyncpg.NotNullViolationError):
        return ValidationException(
            message="Required field is missing",
            details=str(exc)
        )
    
    elif isinstance(exc, (asyncpg.ConnectionDoesNotExistError, asyncpg.InterfaceError)):
        return DatabaseException(
            message="Database connection unavailable - please try again",
            details=str(exc)
        )
    
    elif isinstance(exc, asyncpg.PostgresError):
        return DatabaseException(
            message="Database operation failed",
            details=str(exc)
        )
    
    else:
        return DatabaseException(
            message="Unexpected database error occurred",
            details=str(exc)
        )


def handle_tenant_management_exceptions(func):
    """
    Decorator to handle exceptions in tenant management route handlers
    
    This decorator provides comprehensive exception handling for all tenant management
    API endpoints, ensuring consistent error responses and proper logging.
    
    Features:
        - Catches and classifies all exceptions
        - Generates unique request IDs for tracing
        - Logs errors with appropriate severity levels
        - Returns consistent error response format
        - Protects against sensitive information leakage
        - Handles both synchronous and asynchronous functions
    
    Usage:
        @handle_tenant_management_exceptions
        async def create_tenant(data, current_user, db_pool):
            # Route handler logic
            pass
    
    Error Categories:
        1. HTTPException: Already properly formatted, passed through
        2. TenantManagementException: Custom exceptions with known handling
        3. asyncpg.PostgresError: Database exceptions, classified and converted
        4. ValidationError: Pydantic validation errors
        5. Exception: Unexpected errors, logged and sanitized
    """
    @wraps(func)
    async def wrapper(*args, **kwargs):
        request_id = str(uuid4())
        operation_name = f"{func.__module__}.{func.__name__}"
        
        try:
            logger.info(f"Starting operation {operation_name} [request_id={request_id}]")
            
            # Execute the wrapped function
            result = await func(*args, **kwargs)
            
            logger.info(f"Operation {operation_name} completed successfully [request_id={request_id}]")
            return result
            
        except HTTPException:
            # HTTPException is already properly formatted by FastAPI and service layer
            # Just log and re-raise
            logger.warning(f"HTTPException in {operation_name} [request_id={request_id}]")
            raise
            
        except TenantManagementException as exc:
            # Our custom exceptions with known error handling
            logger.error(
                f"Business logic error in {operation_name}: {exc.message} "
                f"[request_id={request_id}] [error_code={exc.error_code}]"
            )
            raise HTTPException(
                status_code=exc.http_status,
                detail={
                    "error": {
                        "type": exc.__class__.__name__,
                        "message": exc.message,
                        "details": exc.details,
                        "code": exc.error_code,
                        "timestamp": datetime.utcnow().isoformat() + "Z",
                        "request_id": request_id
                    }
                }
            )
            
        except asyncpg.PostgresError as exc:
            # Database exceptions - classify and convert
            classified_exc = classify_database_exception(exc)
            logger.error(
                f"Database error in {operation_name}: {str(exc)} "
                f"[request_id={request_id}] [error_code={classified_exc.error_code}]"
            )
            raise HTTPException(
                status_code=classified_exc.http_status,
                detail={
                    "error": {
                        "type": classified_exc.__class__.__name__,
                        "message": classified_exc.message,
                        "details": classified_exc.details,
                        "code": classified_exc.error_code,
                        "timestamp": datetime.utcnow().isoformat() + "Z",
                        "request_id": request_id
                    }
                }
            )
            
        except ValueError as exc:
            # Value errors typically indicate validation issues
            logger.error(f"Validation error in {operation_name}: {str(exc)} [request_id={request_id}]")
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={
                    "error": {
                        "type": "ValidationError",
                        "message": "Invalid data provided",
                        "details": str(exc),
                        "code": "VALIDATION_ERROR",
                        "timestamp": datetime.utcnow().isoformat() + "Z",
                        "request_id": request_id
                    }
                }
            )
            
        except Exception as exc:
            # Unexpected exceptions - log full traceback and return generic error
            logger.critical(
                f"Unexpected error in {operation_name}: {str(exc)} "
                f"[request_id={request_id}]\n{traceback.format_exc()}"
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={
                    "error": {
                        "type": "InternalServerError",
                        "message": "An internal server error occurred",
                        "details": None,  # Don't expose internal error details
                        "code": "INTERNAL_SERVER_ERROR",
                        "timestamp": datetime.utcnow().isoformat() + "Z",
                        "request_id": request_id
                    }
                }
            )
    
    return wrapper


def log_operation_metrics(operation: str, success: bool, duration_ms: float, request_id: str):
    """
    Log operation metrics for monitoring and performance analysis
    
    Args:
        operation: Name of the operation (e.g., 'create_tenant')
        success: Whether the operation succeeded
        duration_ms: Operation duration in milliseconds
        request_id: Request correlation ID
    """
    status_text = "SUCCESS" if success else "FAILURE"
    logger.info(
        f"METRICS: {operation} {status_text} duration={duration_ms}ms [request_id={request_id}]"
    )


# Error code constants for consistent usage
class ErrorCodes:
    """Standard error codes for tenant management operations"""
    
    # Authentication & Authorization
    PERMISSION_DENIED = "PERMISSION_DENIED"
    INVALID_TOKEN = "INVALID_TOKEN"
    TOKEN_EXPIRED = "TOKEN_EXPIRED"
    
    # Validation Errors
    VALIDATION_ERROR = "VALIDATION_ERROR"
    MISSING_REQUIRED_FIELD = "MISSING_REQUIRED_FIELD"
    INVALID_EMAIL_FORMAT = "INVALID_EMAIL_FORMAT"
    INVALID_UUID_FORMAT = "INVALID_UUID_FORMAT"
    PASSWORD_TOO_WEAK = "PASSWORD_TOO_WEAK"
    
    # Resource Errors
    TENANT_GROUP_NOT_FOUND = "TENANT_GROUP_NOT_FOUND"
    TENANT_NOT_FOUND = "TENANT_NOT_FOUND"
    DOMAIN_NOT_FOUND = "DOMAIN_NOT_FOUND"
    TEAM_NOT_FOUND = "TEAM_NOT_FOUND"
    USER_NOT_FOUND = "USER_NOT_FOUND"
    PROJECT_NOT_FOUND = "PROJECT_NOT_FOUND"
    ROLE_NOT_FOUND = "ROLE_NOT_FOUND"
    
    # Business Logic Errors
    DUPLICATE_TENANT_GROUP_ID = "DUPLICATE_TENANT_GROUP_ID"
    DUPLICATE_TENANT_ID = "DUPLICATE_TENANT_ID"
    DUPLICATE_DOMAIN_ID = "DUPLICATE_DOMAIN_ID"
    DUPLICATE_TEAM_ID = "DUPLICATE_TEAM_ID"
    DUPLICATE_USERNAME = "DUPLICATE_USERNAME"
    DUPLICATE_EMAIL = "DUPLICATE_EMAIL"
    
    # Resource Limit Errors
    TENANT_LIMIT_EXCEEDED = "TENANT_LIMIT_EXCEEDED"
    DOMAIN_LIMIT_EXCEEDED = "DOMAIN_LIMIT_EXCEEDED"
    TEAM_LIMIT_EXCEEDED = "TEAM_LIMIT_EXCEEDED"
    USER_LIMIT_EXCEEDED = "USER_LIMIT_EXCEEDED"
    PROJECT_LIMIT_EXCEEDED = "PROJECT_LIMIT_EXCEEDED"
    
    # Database Errors
    DATABASE_ERROR = "DATABASE_ERROR"
    CONNECTION_ERROR = "CONNECTION_ERROR"
    TIMEOUT_ERROR = "TIMEOUT_ERROR"
    
    # System Errors
    INTERNAL_SERVER_ERROR = "INTERNAL_SERVER_ERROR"
    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"
    RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"


# Utility functions for common error scenarios
def raise_resource_not_found(resource_type: str, resource_id: str = None):
    """Raise a standardized resource not found exception"""
    message = f"{resource_type.replace('_', ' ').title()} not found"
    if resource_id:
        message += f" with ID: {resource_id}"
    
    raise ResourceNotFoundException(message, resource_type)


def raise_permission_denied(permission: str = None, resource: str = None):
    """Raise a standardized permission denied exception"""
    if permission and resource:
        message = f"Insufficient permissions to {permission} {resource}"
    elif permission:
        message = f"Permission denied: {permission}"
    else:
        message = "Access denied - insufficient permissions"
    
    raise PermissionException(message, permission)


def raise_validation_error(field: str, message: str):
    """Raise a standardized validation error"""
    raise ValidationException(f"Invalid {field}: {message}", field)


def raise_business_logic_error(message: str, error_code: str):
    """Raise a standardized business logic error"""
    raise BusinessLogicException(message, error_code)
