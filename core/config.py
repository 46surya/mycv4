"""
Enterprise configuration management with environment-specific settings.
Supports Azure Key Vault integration and secure secret management.
"""

import os
import json
from typing import List, Optional, Dict, Any, Union
from functools import lru_cache
from pydantic import Field, validator
from pydantic_settings import BaseSettings
from azure.keyvault.secrets import SecretClient
from azure.identity import DefaultAzureCredential
import structlog

logger = structlog.get_logger(__name__)

def get_cors_origins_from_env() -> List[str]:
    """
    Get CORS allowed origins from environment variable as a list.
    Supports both JSON format and comma-separated values.
    
    Examples:
        ALLOWED_ORIGINS='["http://localhost:3001","https://app.com"]'  # JSON
        ALLOWED_ORIGINS='http://localhost:3001,https://app.com'        # CSV
        ALLOWED_ORIGINS='*'                                             # Wildcard
    """
    origins_env = os.environ.get("ALLOWED_ORIGINS", '["*"]')
    
    try:
        # Try parsing as JSON list
        origins = json.loads(origins_env)
        if isinstance(origins, list):
            return origins
    except (json.JSONDecodeError, ValueError):
        pass
    
    # Fallback: treat as comma-separated string
    if "," in origins_env:
        return [o.strip() for o in origins_env.split(",") if o.strip()]
    
    # Single origin or wildcard
    return [origins_env] if origins_env else ["*"]

class AzureKeyVaultSettings(BaseSettings):
    """Azure Key Vault configuration."""
    vault_url: Optional[str] = Field(None, env="AZURE_KEY_VAULT_URL")
    enabled: bool = Field(False, env="AZURE_KEY_VAULT_ENABLED")
    
    class Config:
        env_prefix = "AZURE_KEY_VAULT_"
        extra = "ignore"

class DatabaseSettings(BaseSettings):
    """Database configuration settings."""
    url: str = Field("sqlite:///./middleware.db", env="DATABASE_URL")
    pool_size: int = Field(20, env="DATABASE_POOL_SIZE")
    max_overflow: int = Field(30, env="DATABASE_MAX_OVERFLOW")
    pool_timeout: int = Field(30, env="DATABASE_POOL_TIMEOUT")
    pool_recycle: int = Field(3600, env="DATABASE_POOL_RECYCLE")
    echo: bool = Field(False, env="DATABASE_ECHO")
    
    class Config:
        env_prefix = "DATABASE_"
        extra = "ignore"

class RedisSettings(BaseSettings):
    """Redis configuration settings."""
    url: str = Field("redis://localhost:6379/0", env="REDIS_URL")
    max_connections: int = Field(100, env="REDIS_MAX_CONNECTIONS")
    socket_timeout: int = Field(5, env="REDIS_SOCKET_TIMEOUT")
    socket_connect_timeout: int = Field(5, env="REDIS_SOCKET_CONNECT_TIMEOUT")
    retry_on_timeout: bool = Field(True, env="REDIS_RETRY_ON_TIMEOUT")
    health_check_interval: int = Field(30, env="REDIS_HEALTH_CHECK_INTERVAL")
    
    # Redis Cluster settings
    enable_clustering: bool = Field(False, env="REDIS_ENABLE_CLUSTERING")
    cluster_nodes: List[str] = Field(default_factory=list, env="REDIS_CLUSTER_NODES")
    
    class Config:
        env_prefix = "REDIS_"
        extra = "ignore"
    
    @validator('cluster_nodes', pre=True)
    def parse_cluster_nodes(cls, v):
        if isinstance(v, str):
            return [node.strip() for node in v.split(",") if node.strip()]
        return v

class SecuritySettings(BaseSettings):
    """Security configuration settings."""
    secret_key: str = Field("development-secret-key-change-in-production", env="SECRET_KEY")
    jwt_algorithm: str = Field("HS256", env="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(30, env="JWT_EXPIRE_MINUTES")
    api_key_header: str = Field("X-API-Key", env="API_KEY_HEADER")
    
    # CORS settings
    cors_enabled: bool = Field(True, env="CORS_ENABLED")
    allowed_origins: List[str] = Field(default_factory=lambda: ["*"], env="ALLOWED_ORIGINS")
    allowed_hosts: List[str] = Field(default_factory=lambda: ["*"], env="ALLOWED_HOSTS")
    
    # Rate limiting
    rate_limit_per_minute: int = Field(100, env="RATE_LIMIT_PER_MINUTE")
    burst_limit: int = Field(20, env="BURST_LIMIT")
    
    class Config:
        env_prefix = "SECURITY_"
        extra = "ignore"
    
    @validator('allowed_origins', 'allowed_hosts', pre=True)
    def parse_list_from_string(cls, v):
        if isinstance(v, str):
            try:
                # Try to parse as JSON first
                return json.loads(v)
            except json.JSONDecodeError:
                # Fall back to comma-separated values
                return [item.strip() for item in v.split(",") if item.strip()]
        return v

class MonitoringSettings(BaseSettings):
    """Monitoring and observability settings."""
    # OpenTelemetry
    otel_enabled: bool = Field(True, env="OTEL_ENABLED")
    otel_service_name: str = Field("phtn-middleware", env="OTEL_SERVICE_NAME")
    otel_exporter_otlp_endpoint: Optional[str] = Field(None, env="OTEL_EXPORTER_OTLP_ENDPOINT")
    otel_exporter_otlp_headers: str = Field("", env="OTEL_EXPORTER_OTLP_HEADERS")
    
    # Azure Application Insights
    applicationinsights_connection_string: Optional[str] = Field(None, env="APPLICATIONINSIGHTS_CONNECTION_STRING")
    
    # Jaeger
    jaeger_endpoint: Optional[str] = Field(None, env="JAEGER_ENDPOINT")
    
    # Prometheus
    prometheus_port: int = Field(9464, env="PROMETHEUS_PORT")
    metrics_enabled: bool = Field(True, env="METRICS_ENABLED")
    
    # Health checks
    health_check_interval: int = Field(30, env="HEALTH_CHECK_INTERVAL")
    enable_health_checks: bool = Field(True, env="ENABLE_HEALTH_CHECKS")
    
    class Config:
        env_prefix = "MONITORING_"
        extra = "ignore"

class WorkerSettings(BaseSettings):
    """Worker and task processing settings."""
    worker_count: int = Field(4, env="WORKER_COUNT")
    max_concurrent_tasks: int = Field(100, env="MAX_CONCURRENT_TASKS")
    task_timeout: int = Field(300, env="TASK_TIMEOUT")
    queue_check_interval: float = Field(0.1, env="QUEUE_CHECK_INTERVAL")
    
    # Celery settings (if using Celery)
    celery_broker_url: Optional[str] = Field(None, env="CELERY_BROKER_URL")
    celery_result_backend: Optional[str] = Field(None, env="CELERY_RESULT_BACKEND")
    
    class Config:
        env_prefix = "WORKER_"
        extra = "ignore"

class Settings(BaseSettings):
    """Main application settings."""
    
    # Basic app settings
    app_name: str = Field("PHTN AI Middleware Core", env="APP_NAME")
    environment: str = Field("development", env="ENVIRONMENT")
    debug: bool = Field(True, env="DEBUG")
    service_version: str = Field("1.0.0", env="SERVICE_VERSION")
    
    # Server settings
    host: str = Field("0.0.0.0", env="HOST")
    port: int = Field(5000, env="PORT")
    
    # Logging
    log_level: str = Field("INFO", env="LOG_LEVEL")
    log_format: str = Field("json", env="LOG_FORMAT")
    log_file: Optional[str] = Field(None, env="LOG_FILE")
    
    # Feature flags
    enable_auth: bool = Field(False, env="ENABLE_AUTH")
    enable_rate_limiting: bool = Field(False, env="ENABLE_RATE_LIMITING")
    enable_compression: bool = Field(True, env="ENABLE_COMPRESSION")
    enable_api_docs: bool = Field(True, env="ENABLE_API_DOCS")
    
    # Nested settings
    azure_keyvault: AzureKeyVaultSettings = Field(default_factory=AzureKeyVaultSettings)
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    security: SecuritySettings = Field(default_factory=SecuritySettings)
    monitoring: MonitoringSettings = Field(default_factory=MonitoringSettings)
    worker: WorkerSettings = Field(default_factory=WorkerSettings)
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from config files
        
        @classmethod
        def customise_sources(cls, init_settings, env_settings, file_secret_settings):
            """Customize settings sources to include Azure Key Vault."""
            return (
                init_settings,
                env_settings,
                file_secret_settings,
            )
    
    @validator('log_level')
    def validate_log_level(cls, v):
        valid_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if v.upper() not in valid_levels:
            raise ValueError(f'log_level must be one of {valid_levels}')
        return v.upper()
    
    @validator('environment')
    def validate_environment(cls, v):
        valid_envs = ['development', 'qa', 'staging', 'production']
        if v.lower() not in valid_envs:
            raise ValueError(f'environment must be one of {valid_envs}')
        return v.lower()
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Load environment-specific config file
        env_file = f"config/{self.environment}.env"
        if os.path.exists(env_file):
            logger.info(f"Loading environment config: {env_file}")
            # Reload with environment-specific file
            super().__init__(_env_file=env_file, **kwargs)
    
    @property
    def cors_enabled(self) -> bool:
        """CORS enabled based on security settings."""
        return self.security.cors_enabled
    
    @property
    def allowed_origins(self) -> List[str]:
        """Allowed origins for CORS."""
        return self.security.allowed_origins
    
    @property
    def allowed_hosts(self) -> List[str]:
        """Allowed hosts for trusted host middleware."""
        return self.security.allowed_hosts

class AzureKeyVaultClient:
    """Azure Key Vault client for secure secret management."""
    
    def __init__(self, vault_url: str):
        self.vault_url = vault_url
        self.credential = DefaultAzureCredential()
        self.client = SecretClient(vault_url=vault_url, credential=self.credential)
        self.logger = structlog.get_logger(__name__)
    
    def get_secret(self, secret_name: str) -> Optional[str]:
        """Get a secret from Azure Key Vault."""
        try:
            secret = self.client.get_secret(secret_name)
            self.logger.info(f"Retrieved secret: {secret_name}")
            return secret.value
        except Exception as e:
            self.logger.error(f"Failed to retrieve secret {secret_name}: {str(e)}")
            return None
    
    def set_secret(self, secret_name: str, secret_value: str) -> bool:
        """Set a secret in Azure Key Vault."""
        try:
            self.client.set_secret(secret_name, secret_value)
            self.logger.info(f"Set secret: {secret_name}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to set secret {secret_name}: {str(e)}")
            return False

class ConfigManager:
    """Configuration manager with Azure Key Vault integration."""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.keyvault_client = None
        
        if settings.azure_keyvault.enabled and settings.azure_keyvault.vault_url:
            try:
                self.keyvault_client = AzureKeyVaultClient(settings.azure_keyvault.vault_url)
                logger.info("Azure Key Vault client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Azure Key Vault client: {str(e)}")
    
    def get_secret(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Get a secret from Key Vault or environment variables."""
        # Try Key Vault first
        if self.keyvault_client:
            secret = self.keyvault_client.get_secret(key)
            if secret:
                return secret
        
        # Fall back to environment variable
        return os.getenv(key, default)
    
    def update_setting(self, key: str, value: str) -> bool:
        """Update a setting in Key Vault."""
        if self.keyvault_client:
            return self.keyvault_client.set_secret(key, value)
        return False

@lru_cache()
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()

@lru_cache()
def get_config_manager() -> ConfigManager:
    """Get cached configuration manager."""
    return ConfigManager(get_settings())
