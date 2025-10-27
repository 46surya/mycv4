"""
Enterprise API routes for PHTN AI Middleware Core.
Provides comprehensive REST API endpoints with full OpenAPI documentation.
"""

from typing import Dict, Any, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Depends, Query, Path
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from utils.telemetry import get_logger, get_tracer
from core.config import get_settings

# Auth imports
from api.features.auth.models import (
    TokenValidationResponse,
    UserInfo
)
from api.features.auth.jwt_utils import verify_jwt_token
from api.features.auth.dependencies import get_current_user, security

logger = get_logger(__name__)
tracer = get_tracer(__name__)
settings = get_settings()

router = APIRouter(
    tags=["PHTN AI Middleware"],
    responses={
        404: {"description": "Not found"},
        500: {"description": "Internal server error"}
    }
)

# Pydantic models for API documentation
class HealthResponse(BaseModel):
    """Health check response model."""
    status: str = Field(..., description="Health status", example="healthy")
    timestamp: str = Field(..., description="ISO timestamp", example="2025-09-27T18:41:04Z")
    version: str = Field(..., description="Service version", example="1.0.0")
    environment: str = Field(..., description="Environment", example="production")
    uptime_seconds: Optional[float] = Field(None, description="Service uptime in seconds")

class TaskRequest(BaseModel):
    """Task submission request model."""
    task_type: str = Field(..., description="Type of task to execute", example="llm_prompt_processing")
    payload: Dict[str, Any] = Field(..., description="Task payload data")
    priority: int = Field(1, description="Task priority (1-10)", ge=1, le=10)
    timeout: Optional[int] = Field(300, description="Task timeout in seconds", ge=1, le=3600)
    metadata: Optional[Dict[str, str]] = Field(None, description="Additional metadata")

class TaskResponse(BaseModel):
    """Task submission response model."""
    task_id: str = Field(..., description="Unique task identifier")
    status: str = Field(..., description="Task status", example="queued")
    created_at: str = Field(..., description="Task creation timestamp")
    estimated_completion: Optional[str] = Field(None, description="Estimated completion time")

# API Endpoints

@router.get("/", 
    summary="API Information",
    description="Get basic information about the PHTN AI Middleware Core API",
    response_model=Dict[str, Any])
async def api_info():
    """Get API information and available endpoints."""
    with tracer.start_as_current_span("api_info"):
        return {
            "name": "PHTN AI Middleware Core API",
            "version": "1.0.0",
            "description": "Enterprise-grade AI middleware platform",
            "documentation": "/api/docs",
            "health_check": "/health",
            "metrics": "/metrics",
            "environment": settings.environment,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

@router.get("/health",
    summary="Health Check",
    description="Basic health check endpoint",
    response_model=HealthResponse,
    tags=["Health"])
async def health_check():
    """Basic health check endpoint."""
    with tracer.start_as_current_span("health_check"):
        return HealthResponse(
            status="healthy",
            timestamp=datetime.now(timezone.utc).isoformat(),
            version=settings.service_version,
            environment=settings.environment,
            uptime_seconds=0.0
        )

@router.post("/tasks",
    summary="Submit Task",
    description="Submit a new task for processing",
    response_model=TaskResponse,
    status_code=201,
    tags=["Tasks"])
async def submit_task(task: TaskRequest):
    """Submit a new task for processing."""
    with tracer.start_as_current_span("submit_task") as span:
        span.set_attributes({
            "task.type": task.task_type,
            "task.priority": task.priority
        })
        
        logger.info("Task submitted", task_type=task.task_type)
        
        # Simulate task creation
        import uuid
        task_id = str(uuid.uuid4())
        
        return TaskResponse(
            task_id=task_id,
            status="queued",
            created_at=datetime.now(timezone.utc).isoformat()
        )

@router.get("/tasks/{task_id}",
    summary="Get Task Status",
    description="Get task status and results",
    tags=["Tasks"])
async def get_task_status(task_id: str = Path(..., description="Task ID")):
    """Get task status and results."""
    with tracer.start_as_current_span("get_task_status"):
        logger.info("Task status requested", task_id=task_id)
        
        return {
            "task_id": task_id,
            "status": "completed",
            "result": {"message": "Task completed successfully"},
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

@router.get("/system/metrics",
    summary="System Metrics",
    description="Get system metrics",
    tags=["System"])
async def get_system_metrics():
    """Get system metrics."""
    with tracer.start_as_current_span("get_system_metrics"):
        import psutil
        
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage('/').percent,
            "version": settings.service_version,
            "environment": settings.environment
        }


# =============================================================================
# TOKEN VALIDATION ENDPOINT
# Note: Main authentication logic is handled by api/features/auth/routes.py
# This is a simplified endpoint for token validation
# =============================================================================


@router.post("/auth/validate", response_model=TokenValidationResponse, tags=["Authentication"])
async def validate_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Validate JWT token and return user information.
    
    This is a lightweight endpoint for token validation.
    For full authentication features, use /api/v1/auth/login endpoint.
    """
    token = credentials.credentials
    
    try:
        # Decode and verify token (JWT validation handles expiration)
        payload = verify_jwt_token(token)
        
        # Extract information from token payload
        return TokenValidationResponse(
            valid=True,
            user_id=payload.get('user_id'),
            tenant_id=payload.get('tenant_id'),
            email=payload.get('email'),
            name=payload.get('name'),
            roles=payload.get('roles', []),
            expires_at=datetime.fromtimestamp(payload.get('exp', 0), tz=timezone.utc) if payload.get('exp') else None
        )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Token validation failed", error=str(e))
        return TokenValidationResponse(valid=False)