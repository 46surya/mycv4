"""
Logging Configuration for Tenant Management

This module provides comprehensive logging configuration for the tenant management
feature, including structured logging, performance monitoring, security auditing,
and error tracking.

Logging Categories:
    1. Operation Logs: CRUD operations, business logic execution
    2. Security Logs: Authentication, authorization, permission checks
    3. Performance Logs: Operation timings, database query performance
    4. Error Logs: Exceptions, failures, debugging information
    5. Audit Logs: User actions, data changes, compliance tracking

Log Levels:
    - DEBUG: Detailed diagnostic information (development only)
    - INFO: General information about application operation
    - WARNING: Warning messages that don't stop operation
    - ERROR: Error events but application continues
    - CRITICAL: Serious error events that may cause termination

Features:
    - Structured JSON logging for production
    - Request correlation IDs for tracing
    - Performance metrics and timing
    - Security event tracking
    - Compliance audit trails
    - Log rotation and retention
    - External log shipping (ELK, Splunk, etc.)

Author: PHTN AI Platform Team  
Version: 1.0.0
"""
import logging
import logging.config
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional
from uuid import uuid4
from contextlib import contextmanager


class TenantManagementLogger:
    """
    Centralized logger for tenant management operations with structured logging,
    performance monitoring, and security auditing.
    """
    
    def __init__(self):
        self.logger = logging.getLogger("tenant_management")
        self._configure_logging()
    
    def _configure_logging(self):
        """Configure structured logging for tenant management"""
        
        # JSON formatter for structured logs
        class JSONFormatter(logging.Formatter):
            def format(self, record):
                log_entry = {
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "level": record.levelname,
                    "logger": record.name,
                    "message": record.getMessage(),
                    "module": record.module,
                    "function": record.funcName,
                    "line": record.lineno
                }
                
                # Add extra fields from record
                for key, value in record.__dict__.items():
                    if key not in ['name', 'msg', 'args', 'levelname', 'levelno', 
                                 'pathname', 'filename', 'module', 'lineno', 'funcName',
                                 'created', 'msecs', 'relativeCreated', 'thread',
                                 'threadName', 'processName', 'process', 'getMessage']:
                        log_entry[key] = value
                
                return json.dumps(log_entry)
        
        # Configure handler
        handler = logging.StreamHandler()
        handler.setFormatter(JSONFormatter())
        
        # Set up logger
        self.logger.setLevel(logging.INFO)
        self.logger.addHandler(handler)
        self.logger.propagate = False
    
    @contextmanager
    def operation_context(self, operation: str, user_id: Optional[str] = None, **kwargs):
        """
        Context manager for tracking operation performance and logging
        
        Args:
            operation: Name of the operation (e.g., 'create_tenant')
            user_id: User performing the operation
            **kwargs: Additional context data
        """
        request_id = str(uuid4())
        start_time = time.time()
        
        try:
            self.info(
                f"Starting {operation}",
                extra={
                    "operation": operation,
                    "request_id": request_id,
                    "user_id": user_id,
                    "context": kwargs
                }
            )
            
            yield request_id
            
            duration_ms = (time.time() - start_time) * 1000
            self.info(
                f"Completed {operation} successfully",
                extra={
                    "operation": operation,
                    "request_id": request_id,
                    "user_id": user_id,
                    "duration_ms": round(duration_ms, 2),
                    "status": "success"
                }
            )
            
        except Exception as exc:
            duration_ms = (time.time() - start_time) * 1000
            self.error(
                f"Failed {operation}: {str(exc)}",
                extra={
                    "operation": operation,
                    "request_id": request_id,
                    "user_id": user_id,
                    "duration_ms": round(duration_ms, 2),
                    "status": "error",
                    "error_type": exc.__class__.__name__,
                    "error_message": str(exc)
                }
            )
            raise
    
    def operation_start(self, operation: str, user_id: Optional[str] = None, **kwargs):
        """Log the start of an operation"""
        request_id = str(uuid4())
        self.info(
            f"Starting {operation}",
            extra={
                "event_type": "operation_start",
                "operation": operation,
                "request_id": request_id,
                "user_id": user_id,
                "context": kwargs
            }
        )
        return request_id
    
    def operation_success(self, operation: str, request_id: str, duration_ms: float, 
                         user_id: Optional[str] = None, **kwargs):
        """Log successful completion of an operation"""
        self.info(
            f"Completed {operation} successfully",
            extra={
                "event_type": "operation_success",
                "operation": operation,
                "request_id": request_id,
                "user_id": user_id,
                "duration_ms": round(duration_ms, 2),
                "result": kwargs
            }
        )
    
    def operation_error(self, operation: str, request_id: str, error: Exception,
                       duration_ms: float, user_id: Optional[str] = None, **kwargs):
        """Log operation failure"""
        self.error(
            f"Failed {operation}: {str(error)}",
            extra={
                "event_type": "operation_error",
                "operation": operation,
                "request_id": request_id,
                "user_id": user_id,
                "duration_ms": round(duration_ms, 2),
                "error_type": error.__class__.__name__,
                "error_message": str(error),
                "context": kwargs
            }
        )
    
    def security_event(self, event_type: str, user_id: Optional[str] = None, 
                      success: bool = True, **kwargs):
        """Log security-related events"""
        level = "info" if success else "warning"
        getattr(self.logger, level)(
            f"Security event: {event_type}",
            extra={
                "event_type": "security_event",
                "security_event": event_type,
                "user_id": user_id,
                "success": success,
                "details": kwargs
            }
        )
    
    def permission_check(self, user_id: str, permission: str, resource_type: str,
                        resource_id: Optional[str] = None, granted: bool = True):
        """Log permission checks"""
        level = "info" if granted else "warning"
        getattr(self.logger, level)(
            f"Permission check: {permission} on {resource_type}",
            extra={
                "event_type": "permission_check",
                "user_id": user_id,
                "permission": permission,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "granted": granted
            }
        )
    
    def audit_trail(self, action: str, resource_type: str, resource_id: str,
                   user_id: str, changes: Optional[Dict[str, Any]] = None, **kwargs):
        """Log audit trail for compliance"""
        self.info(
            f"Audit: {action} {resource_type}",
            extra={
                "event_type": "audit_trail",
                "action": action,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "user_id": user_id,
                "changes": changes,
                "metadata": kwargs
            }
        )
    
    def performance_metric(self, operation: str, duration_ms: float, 
                          record_count: Optional[int] = None, **kwargs):
        """Log performance metrics"""
        self.info(
            f"Performance metric: {operation}",
            extra={
                "event_type": "performance_metric",
                "operation": operation,
                "duration_ms": round(duration_ms, 2),
                "record_count": record_count,
                "metrics": kwargs
            }
        )
    
    def database_operation(self, operation: str, table: str, duration_ms: float,
                          rows_affected: Optional[int] = None, query_hash: Optional[str] = None):
        """Log database operations"""
        self.debug(
            f"Database operation: {operation} on {table}",
            extra={
                "event_type": "database_operation",
                "db_operation": operation,
                "table": table,
                "duration_ms": round(duration_ms, 2),
                "rows_affected": rows_affected,
                "query_hash": query_hash
            }
        )
    
    def business_rule_violation(self, rule: str, resource_type: str, 
                               user_id: Optional[str] = None, **kwargs):
        """Log business rule violations"""
        self.warning(
            f"Business rule violation: {rule}",
            extra={
                "event_type": "business_rule_violation",
                "rule": rule,
                "resource_type": resource_type,
                "user_id": user_id,
                "details": kwargs
            }
        )
    
    def rate_limit_event(self, user_id: str, operation: str, limit_type: str,
                        current_count: int, limit: int, blocked: bool = False):
        """Log rate limiting events"""
        level = "warning" if blocked else "info"
        getattr(self.logger, level)(
            f"Rate limit event: {operation} for user {user_id}",
            extra={
                "event_type": "rate_limit",
                "user_id": user_id,
                "operation": operation,
                "limit_type": limit_type,
                "current_count": current_count,
                "limit": limit,
                "blocked": blocked
            }
        )
    
    # Standard logging methods with structured extras
    def debug(self, message: str, **kwargs):
        """Log debug message with structured extras"""
        self.logger.debug(message, extra=kwargs)
    
    def info(self, message: str, **kwargs):
        """Log info message with structured extras"""
        self.logger.info(message, extra=kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message with structured extras"""
        self.logger.warning(message, extra=kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message with structured extras"""
        self.logger.error(message, extra=kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log critical message with structured extras"""
        self.logger.critical(message, extra=kwargs)


# Global logger instance
tenant_logger = TenantManagementLogger()


# Convenience functions for common logging patterns
def log_operation_start(operation: str, user_id: Optional[str] = None, **kwargs) -> str:
    """Log the start of an operation and return request ID"""
    return tenant_logger.operation_start(operation, user_id, **kwargs)


def log_operation_success(operation: str, request_id: str, duration_ms: float,
                         user_id: Optional[str] = None, **kwargs):
    """Log successful operation completion"""
    tenant_logger.operation_success(operation, request_id, duration_ms, user_id, **kwargs)


def log_operation_error(operation: str, request_id: str, error: Exception,
                       duration_ms: float, user_id: Optional[str] = None, **kwargs):
    """Log operation failure"""
    tenant_logger.operation_error(operation, request_id, error, duration_ms, user_id, **kwargs)


def log_security_event(event_type: str, user_id: Optional[str] = None,
                      success: bool = True, **kwargs):
    """Log security-related event"""
    tenant_logger.security_event(event_type, user_id, success, **kwargs)


def log_permission_check(user_id: str, permission: str, resource_type: str,
                        resource_id: Optional[str] = None, granted: bool = True):
    """Log permission check"""
    tenant_logger.permission_check(user_id, permission, resource_type, resource_id, granted)


def log_audit_trail(action: str, resource_type: str, resource_id: str,
                   user_id: str, changes: Optional[Dict[str, Any]] = None, **kwargs):
    """Log audit trail"""
    tenant_logger.audit_trail(action, resource_type, resource_id, user_id, changes, **kwargs)


# Context manager for operation logging
def operation_context(operation: str, user_id: Optional[str] = None, **kwargs):
    """Context manager for operation logging"""
    return tenant_logger.operation_context(operation, user_id, **kwargs)


# Logger configuration for different environments
def configure_logging(environment: str = "development"):
    """
    Configure logging based on environment
    
    Args:
        environment: Environment name (development, staging, production)
    """
    
    if environment == "production":
        # Production: JSON logging with higher log level
        config = {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "json": {
                    "()": "pythonjsonlogger.jsonlogger.JsonFormatter",
                    "format": "%(asctime)s %(name)s %(levelname)s %(message)s"
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "json",
                    "level": "INFO"
                },
                "file": {
                    "class": "logging.handlers.RotatingFileHandler",
                    "filename": "/var/log/tenant_management.log",
                    "maxBytes": 10485760,  # 10MB
                    "backupCount": 5,
                    "formatter": "json",
                    "level": "INFO"
                }
            },
            "loggers": {
                "tenant_management": {
                    "handlers": ["console", "file"],
                    "level": "INFO",
                    "propagate": False
                }
            }
        }
    elif environment == "staging":
        # Staging: Detailed logging for debugging
        config = {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "detailed": {
                    "format": "%(asctime)s [%(levelname)s] %(name)s:%(lineno)d - %(message)s"
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "detailed",
                    "level": "DEBUG"
                }
            },
            "loggers": {
                "tenant_management": {
                    "handlers": ["console"],
                    "level": "DEBUG",
                    "propagate": False
                }
            }
        }
    else:  # development
        # Development: Simple console logging
        config = {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "simple": {
                    "format": "%(asctime)s [%(levelname)s] %(name)s - %(message)s"
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "simple",
                    "level": "DEBUG"
                }
            },
            "loggers": {
                "tenant_management": {
                    "handlers": ["console"],
                    "level": "DEBUG",
                    "propagate": False
                }
            }
        }
    
    logging.config.dictConfig(config)


# Usage examples and patterns
"""
Example Usage:

# Basic operation logging
with operation_context("create_tenant", user_id="123", tenant_data=data) as request_id:
    # Perform operation
    result = await create_tenant_operation(data)

# Manual logging
request_id = log_operation_start("update_user", user_id="123", user_id_to_update="456")
try:
    result = await update_user_operation(user_id, data)
    log_operation_success("update_user", request_id, duration_ms, user_id="123")
except Exception as e:
    log_operation_error("update_user", request_id, e, duration_ms, user_id="123")

# Security event logging
log_security_event("login_attempt", user_id="123", success=True, ip_address="192.168.1.1")

# Permission check logging
log_permission_check(
    user_id="123", 
    permission="CAN_MANAGE_TENANT", 
    resource_type="tenant",
    resource_id="tenant-456",
    granted=True
)

# Audit trail logging
log_audit_trail(
    action="update",
    resource_type="user", 
    resource_id="user-456",
    user_id="123",
    changes={"email": {"from": "old@example.com", "to": "new@example.com"}}
)
"""
