"""
Configuration management API endpoints for PHTN AI Middleware Core.
Provides comprehensive configuration management functionality.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Query, Depends, Body
from pydantic import BaseModel, Field
import json
import uuid
from utils.telemetry import get_logger, get_tracer
from core.config import get_settings, get_config_manager

logger = get_logger(__name__)
tracer = get_tracer(__name__)
settings = get_settings()
config_manager = get_config_manager()

router = APIRouter(
    prefix="/config",
    tags=["Configuration Management"]
)

# Pydantic models for configuration
class ConfigItem(BaseModel):
    """Configuration item model."""
    key: str = Field(..., description="Configuration key")
    value: Any = Field(..., description="Configuration value")
    description: Optional[str] = Field(None, description="Configuration description")
    category: str = Field("general", description="Configuration category")
    is_secret: bool = Field(False, description="Whether this is a secret value")
    is_readonly: bool = Field(False, description="Whether this is read-only")

class ConfigUpdate(BaseModel):
    """Configuration update model."""
    value: Any = Field(..., description="New configuration value")
    description: Optional[str] = Field(None, description="Updated description")

class ConfigResponse(ConfigItem):
    """Configuration response model."""
    id: str = Field(..., description="Configuration ID")
    created_at: str = Field(..., description="Creation timestamp")
    updated_at: str = Field(..., description="Last update timestamp")
    updated_by: Optional[str] = Field(None, description="Last updated by user")

class ConfigCategory(BaseModel):
    """Configuration category model."""
    name: str = Field(..., description="Category name")
    description: Optional[str] = Field(None, description="Category description")
    config_count: int = Field(..., description="Number of configs in category")

class ConfigBackup(BaseModel):
    """Configuration backup model."""
    id: str = Field(..., description="Backup ID")
    name: str = Field(..., description="Backup name")
    description: Optional[str] = Field(None, description="Backup description")
    created_at: str = Field(..., description="Creation timestamp")
    config_count: int = Field(..., description="Number of configurations backed up")

# In-memory storage (use database in production)
configs_db: Dict[str, Dict[str, Any]] = {}
config_backups_db: Dict[str, Dict[str, Any]] = {}

# Initialize with default configurations
def initialize_default_configs():
    """Initialize default configurations."""
    default_configs = [
        {
            "key": "app_name",
            "value": settings.app_name,
            "description": "Application name",
            "category": "application",
            "is_readonly": True
        },
        {
            "key": "environment",
            "value": settings.environment,
            "description": "Current environment",
            "category": "application",
            "is_readonly": True
        },
        {
            "key": "log_level",
            "value": settings.log_level,
            "description": "Logging level",
            "category": "logging"
        },
        {
            "key": "enable_auth",
            "value": settings.enable_auth,
            "description": "Enable authentication",
            "category": "security"
        },
        {
            "key": "rate_limit_per_minute",
            "value": settings.security.rate_limit_per_minute,
            "description": "Rate limit per minute",
            "category": "security"
        },
        {
            "key": "redis_max_connections",
            "value": settings.redis.max_connections,
            "description": "Maximum Redis connections",
            "category": "database"
        },
        {
            "key": "worker_count",
            "value": settings.worker.worker_count,
            "description": "Number of worker processes",
            "category": "performance"
        },
        {
            "key": "otel_enabled",
            "value": settings.monitoring.otel_enabled,
            "description": "Enable OpenTelemetry",
            "category": "monitoring"
        }
    ]
    
    for config in default_configs:
        config_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()
        
        configs_db[config_id] = {
            "id": config_id,
            "created_at": now,
            "updated_at": now,
            "updated_by": "system",
            **config
        }

# Initialize default configs
initialize_default_configs()

def mask_secret_value(value: Any) -> str:
    """Mask secret values for display."""
    if isinstance(value, str) and len(value) > 8:
        return f"{value[:4]}{'*' * (len(value) - 8)}{value[-4:]}"
    return "***"

@router.get("/",
    summary="List Configurations",
    description="Get all configuration items with optional filtering",
    response_model=List[ConfigResponse])
async def list_configurations(
    category: Optional[str] = Query(None, description="Filter by category"),
    include_secrets: bool = Query(False, description="Include secret values"),
    include_readonly: bool = Query(True, description="Include read-only configs")
):
    """Get all configuration items with optional filtering."""
    with tracer.start_as_current_span("list_configurations"):
        logger.info(f"Listing configurations: category={category}, include_secrets={include_secrets}")
        
        filtered_configs = []
        for config_data in configs_db.values():
            if category and config_data.get("category") != category:
                continue
            if not include_readonly and config_data.get("is_readonly"):
                continue
            
            # Mask secret values if not explicitly requested
            config_response = config_data.copy()
            if config_data.get("is_secret") and not include_secrets:
                config_response["value"] = mask_secret_value(config_data["value"])
            
            filtered_configs.append(ConfigResponse(**config_response))
        
        return filtered_configs

@router.get("/categories",
    summary="List Categories",
    description="Get all configuration categories",
    response_model=List[ConfigCategory])
async def list_categories():
    """Get all configuration categories."""
    with tracer.start_as_current_span("list_categories"):
        logger.info("Listing configuration categories")
        
        categories = {}
        for config_data in configs_db.values():
            category_name = config_data.get("category", "general")
            if category_name not in categories:
                categories[category_name] = {
                    "name": category_name,
                    "config_count": 0
                }
            categories[category_name]["config_count"] += 1
        
        # Add descriptions for known categories
        category_descriptions = {
            "application": "Application-level configuration",
            "security": "Security and authentication settings",
            "database": "Database and Redis configuration",
            "logging": "Logging and monitoring settings",
            "performance": "Performance and scaling settings",
            "monitoring": "Observability and metrics settings"
        }
        
        for category in categories.values():
            category["description"] = category_descriptions.get(
                category["name"], 
                f"Configuration items for {category['name']}"
            )
        
        return [ConfigCategory(**cat) for cat in categories.values()]

@router.get("/{config_id}",
    summary="Get Configuration",
    description="Get a specific configuration item",
    response_model=ConfigResponse)
async def get_configuration(config_id: str, include_secret: bool = Query(False)):
    """Get a specific configuration item."""
    with tracer.start_as_current_span("get_configuration") as span:
        span.set_attributes({"config.id": config_id})
        
        logger.info(f"Getting configuration: {config_id}")
        
        if config_id not in configs_db:
            raise HTTPException(status_code=404, detail="Configuration not found")
        
        config_data = configs_db[config_id].copy()
        
        # Mask secret value if not explicitly requested
        if config_data.get("is_secret") and not include_secret:
            config_data["value"] = mask_secret_value(config_data["value"])
        
        return ConfigResponse(**config_data)

@router.put("/{config_id}",
    summary="Update Configuration",
    description="Update a specific configuration item",
    response_model=ConfigResponse)
async def update_configuration(config_id: str, config_update: ConfigUpdate):
    """Update a specific configuration item."""
    with tracer.start_as_current_span("update_configuration") as span:
        span.set_attributes({"config.id": config_id})
        
        logger.info(f"Updating configuration: {config_id}")
        
        if config_id not in configs_db:
            raise HTTPException(status_code=404, detail="Configuration not found")
        
        config_data = configs_db[config_id]
        
        # Check if configuration is read-only
        if config_data.get("is_readonly"):
            raise HTTPException(status_code=400, detail="Configuration is read-only")
        
        # Update configuration
        config_data["value"] = config_update.value
        if config_update.description is not None:
            config_data["description"] = config_update.description
        config_data["updated_at"] = datetime.now(timezone.utc).isoformat()
        config_data["updated_by"] = "api_user"  # TODO: Get from authentication
        
        logger.info(f"Configuration updated: {config_id}")
        
        # Mask secret value in response
        response_data = config_data.copy()
        if config_data.get("is_secret"):
            response_data["value"] = mask_secret_value(config_data["value"])
        
        return ConfigResponse(**response_data)

@router.post("/",
    summary="Create Configuration",
    description="Create a new configuration item",
    response_model=ConfigResponse,
    status_code=201)
async def create_configuration(config: ConfigItem):
    """Create a new configuration item."""
    with tracer.start_as_current_span("create_configuration") as span:
        span.set_attributes({"config.key": config.key})
        
        logger.info(f"Creating configuration: {config.key}")
        
        # Check if configuration key already exists
        for existing_config in configs_db.values():
            if existing_config["key"] == config.key:
                raise HTTPException(status_code=400, detail="Configuration key already exists")
        
        # Create new configuration
        config_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()
        
        config_data = {
            "id": config_id,
            "created_at": now,
            "updated_at": now,
            "updated_by": "api_user",  # TODO: Get from authentication
            **config.dict()
        }
        
        configs_db[config_id] = config_data
        
        logger.info(f"Configuration created: {config_id}")
        
        # Mask secret value in response
        response_data = config_data.copy()
        if config_data.get("is_secret"):
            response_data["value"] = mask_secret_value(config_data["value"])
        
        return ConfigResponse(**response_data)

@router.delete("/{config_id}",
    summary="Delete Configuration",
    description="Delete a specific configuration item",
    status_code=204)
async def delete_configuration(config_id: str):
    """Delete a specific configuration item."""
    with tracer.start_as_current_span("delete_configuration") as span:
        span.set_attributes({"config.id": config_id})
        
        logger.info(f"Deleting configuration: {config_id}")
        
        if config_id not in configs_db:
            raise HTTPException(status_code=404, detail="Configuration not found")
        
        config_data = configs_db[config_id]
        
        # Check if configuration is read-only
        if config_data.get("is_readonly"):
            raise HTTPException(status_code=400, detail="Configuration is read-only")
        
        # Delete configuration
        del configs_db[config_id]
        
        logger.info(f"Configuration deleted: {config_id}")

@router.post("/backup",
    summary="Create Backup",
    description="Create a backup of current configurations",
    response_model=ConfigBackup,
    status_code=201)
async def create_config_backup(
    name: str = Body(..., description="Backup name"),
    description: Optional[str] = Body(None, description="Backup description")
):
    """Create a backup of current configurations."""
    with tracer.start_as_current_span("create_config_backup"):
        logger.info(f"Creating configuration backup: {name}")
        
        # Create backup
        backup_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()
        
        backup_data = {
            "id": backup_id,
            "name": name,
            "description": description,
            "created_at": now,
            "config_count": len(configs_db),
            "configurations": json.dumps(configs_db)  # Store as JSON string
        }
        
        config_backups_db[backup_id] = backup_data
        
        logger.info(f"Configuration backup created: {backup_id}")
        
        return ConfigBackup(**{k: v for k, v in backup_data.items() if k != "configurations"})

@router.get("/backups",
    summary="List Backups",
    description="Get all configuration backups",
    response_model=List[ConfigBackup])
async def list_config_backups():
    """Get all configuration backups."""
    with tracer.start_as_current_span("list_config_backups"):
        logger.info("Listing configuration backups")
        
        backups = []
        for backup_data in config_backups_db.values():
            backup_response = {k: v for k, v in backup_data.items() if k != "configurations"}
            backups.append(ConfigBackup(**backup_response))
        
        return backups

@router.post("/restore/{backup_id}",
    summary="Restore Backup",
    description="Restore configurations from a backup")
async def restore_config_backup(backup_id: str):
    """Restore configurations from a backup."""
    with tracer.start_as_current_span("restore_config_backup") as span:
        span.set_attributes({"backup.id": backup_id})
        
        logger.info(f"Restoring configuration backup: {backup_id}")
        
        if backup_id not in config_backups_db:
            raise HTTPException(status_code=404, detail="Backup not found")
        
        backup_data = config_backups_db[backup_id]
        
        # Restore configurations
        try:
            restored_configs = json.loads(backup_data["configurations"])
            
            # Clear current configurations (except read-only ones)
            current_readonly = {
                k: v for k, v in configs_db.items() 
                if v.get("is_readonly")
            }
            
            # Restore from backup
            configs_db.clear()
            configs_db.update(restored_configs)
            
            # Re-add read-only configurations
            configs_db.update(current_readonly)
            
            logger.info(f"Configuration backup restored: {backup_id}")
            
            return {
                "message": "Configuration backup restored successfully",
                "backup_id": backup_id,
                "restored_count": len(restored_configs),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        
        except json.JSONDecodeError:
            raise HTTPException(status_code=500, detail="Invalid backup data")

@router.get("/export",
    summary="Export Configurations",
    description="Export configurations as JSON")
async def export_configurations(
    category: Optional[str] = Query(None, description="Filter by category"),
    include_secrets: bool = Query(False, description="Include secret values")
):
    """Export configurations as JSON."""
    with tracer.start_as_current_span("export_configurations"):
        logger.info(f"Exporting configurations: category={category}")
        
        filtered_configs = {}
        for config_id, config_data in configs_db.items():
            if category and config_data.get("category") != category:
                continue
            
            export_data = config_data.copy()
            
            # Mask secret values if not explicitly requested
            if config_data.get("is_secret") and not include_secrets:
                export_data["value"] = mask_secret_value(config_data["value"])
            
            filtered_configs[config_id] = export_data
        
        return {
            "configurations": filtered_configs,
            "export_timestamp": datetime.now(timezone.utc).isoformat(),
            "total_count": len(filtered_configs),
            "category_filter": category,
            "includes_secrets": include_secrets
        }
