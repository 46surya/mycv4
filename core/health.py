"""
Enterprise health check system for production monitoring.
Supports comprehensive service health monitoring and dependency checks.
"""

import asyncio
import time
import psutil
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from dataclasses import dataclass
from enum import Enum

import redis
import httpx
from sqlalchemy import create_engine, text
from prometheus_client import Gauge, Counter, Histogram

from core.config import get_settings
from utils.telemetry import get_logger

logger = get_logger(__name__)

class HealthStatus(str, Enum):
    """Health check status enumeration."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"

@dataclass
class HealthCheckResult:
    """Health check result data structure."""
    name: str
    status: HealthStatus
    message: str
    duration_ms: float
    timestamp: datetime
    details: Optional[Dict[str, Any]] = None

class HealthMetrics:
    """Prometheus metrics for health checks."""
    
    def __init__(self):
        self.health_check_duration = Histogram(
            'health_check_duration_seconds',
            'Time spent on health checks',
            ['check_name']
        )
        
        self.health_check_status = Gauge(
            'health_check_status',
            'Health check status (1=healthy, 0.5=degraded, 0=unhealthy)',
            ['check_name']
        )
        
        self.health_check_total = Counter(
            'health_check_total',
            'Total health checks performed',
            ['check_name', 'status']
        )
        
        self.system_cpu_usage = Gauge('system_cpu_usage_percent', 'System CPU usage percentage')
        self.system_memory_usage = Gauge('system_memory_usage_percent', 'System memory usage percentage')
        self.system_disk_usage = Gauge('system_disk_usage_percent', 'System disk usage percentage')

class BaseHealthCheck:
    """Base class for health checks."""
    
    def __init__(self, name: str):
        self.name = name
        self.logger = get_logger(f"health_check.{name}")
    
    async def check(self) -> HealthCheckResult:
        """Perform the health check."""
        start_time = time.time()
        
        try:
            result = await self._perform_check()
            duration_ms = (time.time() - start_time) * 1000
            
            return HealthCheckResult(
                name=self.name,
                status=result.get('status', HealthStatus.UNKNOWN),
                message=result.get('message', 'Check completed'),
                duration_ms=duration_ms,
                timestamp=datetime.now(timezone.utc),
                details=result.get('details')
            )
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            self.logger.error(f"Health check failed: {str(e)}", exc_info=True)
            
            return HealthCheckResult(
                name=self.name,
                status=HealthStatus.UNHEALTHY,
                message=f"Check failed: {str(e)}",
                duration_ms=duration_ms,
                timestamp=datetime.now(timezone.utc)
            )
    
    async def _perform_check(self) -> Dict[str, Any]:
        """Override this method to implement specific health check logic."""
        raise NotImplementedError

class SystemHealthCheck(BaseHealthCheck):
    """System resource health check."""
    
    def __init__(self):
        super().__init__("system")
        self.cpu_threshold = 90.0
        self.memory_threshold = 90.0
        self.disk_threshold = 90.0
    
    async def _perform_check(self) -> Dict[str, Any]:
        """Check system resources."""
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        issues = []
        status = HealthStatus.HEALTHY
        
        if cpu_percent > self.cpu_threshold:
            issues.append(f"High CPU usage: {cpu_percent:.1f}%")
            status = HealthStatus.DEGRADED if cpu_percent < 95 else HealthStatus.UNHEALTHY
        
        if memory.percent > self.memory_threshold:
            issues.append(f"High memory usage: {memory.percent:.1f}%")
            status = HealthStatus.DEGRADED if memory.percent < 95 else HealthStatus.UNHEALTHY
        
        disk_percent = (disk.used / disk.total) * 100
        if disk_percent > self.disk_threshold:
            issues.append(f"High disk usage: {disk_percent:.1f}%")
            status = HealthStatus.DEGRADED if disk_percent < 95 else HealthStatus.UNHEALTHY
        
        return {
            'status': status,
            'message': '; '.join(issues) if issues else 'System resources healthy',
            'details': {
                'cpu_percent': cpu_percent,
                'memory_percent': memory.percent,
                'disk_percent': disk_percent,
                'memory_available_gb': memory.available / (1024**3),
                'disk_free_gb': disk.free / (1024**3)
            }
        }

class RedisHealthCheck(BaseHealthCheck):
    """Redis connectivity health check."""
    
    def __init__(self, redis_url: str):
        super().__init__("redis")
        self.redis_url = redis_url
        self.redis_client = None
    
    async def _perform_check(self) -> Dict[str, Any]:
        """Check Redis connectivity."""
        try:
            if not self.redis_client:
                self.redis_client = redis.from_url(self.redis_url, socket_timeout=5)
            
            # Test basic operations
            await asyncio.to_thread(self.redis_client.ping)
            info = await asyncio.to_thread(self.redis_client.info)
            
            # Check memory usage
            used_memory = info.get('used_memory', 0)
            max_memory = info.get('maxmemory', 0)
            
            status = HealthStatus.HEALTHY
            message = "Redis connection healthy"
            
            if max_memory > 0:
                memory_usage = (used_memory / max_memory) * 100
                if memory_usage > 90:
                    status = HealthStatus.DEGRADED
                    message = f"Redis memory usage high: {memory_usage:.1f}%"
            
            return {
                'status': status,
                'message': message,
                'details': {
                    'connected_clients': info.get('connected_clients', 0),
                    'used_memory_mb': used_memory / (1024 * 1024),
                    'keyspace_hits': info.get('keyspace_hits', 0),
                    'keyspace_misses': info.get('keyspace_misses', 0),
                    'redis_version': info.get('redis_version', 'unknown')
                }
            }
        except Exception as e:
            return {
                'status': HealthStatus.UNHEALTHY,
                'message': f"Redis connection failed: {str(e)}"
            }

class DatabaseHealthCheck(BaseHealthCheck):
    """Database connectivity health check."""
    
    def __init__(self, database_url: str):
        super().__init__("database")
        self.database_url = database_url
        self.engine = None
    
    async def _perform_check(self) -> Dict[str, Any]:
        """Check database connectivity."""
        try:
            if not self.engine:
                self.engine = create_engine(self.database_url, pool_pre_ping=True)
            
            # Test connection
            with self.engine.connect() as conn:
                result = conn.execute(text("SELECT 1")).fetchone()
                
                # Get basic database info
                if 'postgresql' in self.database_url:
                    db_info = conn.execute(text("SELECT version()")).fetchone()
                    version_info = db_info[0] if db_info else "unknown"
                elif 'mysql' in self.database_url:
                    db_info = conn.execute(text("SELECT VERSION()")).fetchone()
                    version_info = db_info[0] if db_info else "unknown"
                else:
                    version_info = "SQLite or other"
            
            return {
                'status': HealthStatus.HEALTHY,
                'message': "Database connection healthy",
                'details': {
                    'version': version_info,
                    'pool_size': self.engine.pool.size(),
                    'checked_out': self.engine.pool.checkedout(),
                }
            }
        except Exception as e:
            return {
                'status': HealthStatus.UNHEALTHY,
                'message': f"Database connection failed: {str(e)}"
            }

class ExternalServiceHealthCheck(BaseHealthCheck):
    """External service dependency health check."""
    
    def __init__(self, name: str, url: str, timeout: int = 10):
        super().__init__(f"external_service_{name}")
        self.url = url
        self.timeout = timeout
    
    async def _perform_check(self) -> Dict[str, Any]:
        """Check external service availability."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(self.url)
                
                if response.status_code == 200:
                    return {
                        'status': HealthStatus.HEALTHY,
                        'message': f"External service reachable",
                        'details': {
                            'status_code': response.status_code,
                            'response_time_ms': response.elapsed.total_seconds() * 1000
                        }
                    }
                else:
                    return {
                        'status': HealthStatus.DEGRADED,
                        'message': f"External service returned {response.status_code}",
                        'details': {'status_code': response.status_code}
                    }
        except Exception as e:
            return {
                'status': HealthStatus.UNHEALTHY,
                'message': f"External service unreachable: {str(e)}"
            }

class HealthChecker:
    """Main health checker orchestrator."""
    
    def __init__(self):
        self.settings = get_settings()
        self.health_checks: List[BaseHealthCheck] = []
        self.metrics = HealthMetrics()
        self.logger = get_logger(__name__)
        self._last_check_time = None
        self._cached_results = {}
    
    async def initialize(self):
        """Initialize health checks based on configuration."""
        # System health check
        self.health_checks.append(SystemHealthCheck())
        
        # Redis health check
        if self.settings.redis.url:
            self.health_checks.append(RedisHealthCheck(self.settings.redis.url))
        
        # Database health check
        if self.settings.database.url and not self.settings.database.url.startswith('sqlite://'):
            self.health_checks.append(DatabaseHealthCheck(self.settings.database.url))
        
        # External service checks (add as needed)
        # self.health_checks.append(ExternalServiceHealthCheck("openai", "https://api.openai.com/v1/models"))
        
        self.logger.info(f"Initialized {len(self.health_checks)} health checks")
    
    async def check_health(self) -> Dict[str, Any]:
        """Perform comprehensive health check."""
        start_time = time.time()
        results = []
        
        # Run all health checks concurrently
        tasks = [check.check() for check in self.health_checks]
        check_results = await asyncio.gather(*tasks, return_exceptions=True)
        
        overall_status = HealthStatus.HEALTHY
        
        for result in check_results:
            if isinstance(result, Exception):
                self.logger.error(f"Health check exception: {result}")
                continue
            
            results.append(result)
            
            # Update metrics
            status_value = self._status_to_value(result.status)
            self.metrics.health_check_status.labels(check_name=result.name).set(status_value)
            self.metrics.health_check_duration.labels(check_name=result.name).observe(result.duration_ms / 1000)
            self.metrics.health_check_total.labels(check_name=result.name, status=result.status).inc()
            
            # Determine overall status
            if result.status == HealthStatus.UNHEALTHY:
                overall_status = HealthStatus.UNHEALTHY
            elif result.status == HealthStatus.DEGRADED and overall_status == HealthStatus.HEALTHY:
                overall_status = HealthStatus.DEGRADED
        
        # Update system metrics
        await self._update_system_metrics()
        
        duration_ms = (time.time() - start_time) * 1000
        self._last_check_time = datetime.now(timezone.utc)
        
        health_response = {
            "status": overall_status,
            "timestamp": self._last_check_time.isoformat(),
            "duration_ms": duration_ms,
            "service": {
                "name": self.settings.app_name,
                "version": self.settings.service_version,
                "environment": self.settings.environment
            },
            "checks": [
                {
                    "name": result.name,
                    "status": result.status,
                    "message": result.message,
                    "duration_ms": result.duration_ms,
                    "details": result.details
                }
                for result in results
            ]
        }
        
        # Cache results
        self._cached_results = health_response
        
        return health_response
    
    async def check_readiness(self) -> Dict[str, Any]:
        """Readiness probe - checks if service can handle requests."""
        critical_checks = ['redis', 'database']  # Add critical dependencies
        
        if not self._cached_results:
            await self.check_health()
        
        ready = True
        for check in self._cached_results.get('checks', []):
            if check['name'] in critical_checks and check['status'] == HealthStatus.UNHEALTHY:
                ready = False
                break
        
        return {
            "status": "ready" if ready else "not_ready",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    
    async def check_liveness(self) -> Dict[str, Any]:
        """Liveness probe - checks if service is alive."""
        return {
            "status": "alive",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "uptime_seconds": time.time() - (self._last_check_time.timestamp() if self._last_check_time else time.time())
        }
    
    async def _update_system_metrics(self):
        """Update system-level Prometheus metrics."""
        try:
            cpu_percent = psutil.cpu_percent()
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            self.metrics.system_cpu_usage.set(cpu_percent)
            self.metrics.system_memory_usage.set(memory.percent)
            self.metrics.system_disk_usage.set((disk.used / disk.total) * 100)
        except Exception as e:
            self.logger.error(f"Failed to update system metrics: {e}")
    
    def _status_to_value(self, status: HealthStatus) -> float:
        """Convert health status to numeric value for metrics."""
        mapping = {
            HealthStatus.HEALTHY: 1.0,
            HealthStatus.DEGRADED: 0.5,
            HealthStatus.UNHEALTHY: 0.0,
            HealthStatus.UNKNOWN: -1.0
        }
        return mapping.get(status, -1.0)
    
    async def cleanup(self):
        """Cleanup resources."""
        self.logger.info("Health checker cleanup completed")
