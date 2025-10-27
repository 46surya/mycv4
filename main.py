"""
Enterprise PHTN AI Middleware Core - Production Ready
Supports Azure Marketplace deployment with full observability.
"""

import os
import sys
import signal
import asyncio
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, Request, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response

# Core imports
from core.loader import load_framework
from core.middleware import CoreMiddleware, SecurityMiddleware, MetricsMiddleware
from core.auth import AuthMiddleware
from core.rate_limit import RateLimitMiddleware
from core.config import get_settings
from core.health import HealthChecker
from api.routes import router as rest_router
from api.sse import router as sse_router
from api.ai_conversation import router as ai_router
from api.features.dashboard.dashboard import router as dashboard_router
from api.features.dashboard.finops_usage import router as finops_router

from api.features.dashboard.techops import router as techops_router
# from api.features.dashboard.techops_obs import router as techops_router

from api.features.users.routes import router as users_router
from api.features.config.routes import router as config_router
# Auth routes with complete RBAC implementation
from api.features.auth import auth_router
# FinOps Dashboard import
from api.features.dashboard.finops_dashboard import router as finops_dashboard_router
from utils.telemetry import setup_telemetry, get_logger, set_correlation_id, set_request_id
import plugins.example_plugin as plugin

# LangFlow Integration imports
from api.langflow_integration import langflow_router
from api.websockets.langflow_bridge import websocket_manager
from api.services.hot_modification.live_updater import live_updater

# Ontological Intelligence imports
from api.ontology import ontology_router

# Catalog API imports
from api.features.catalogs.simple_agent_catalog import router as simple_agent_catalog_router
from api.features.catalogs import (
    tool_catalog_router, 
    model_catalog_router,
    ontology_catalog_router
)

# Tenant Management imports
from api.features.tenant_management.main_routes import tenant_management_router
from api.features.tenant_management.roles import routes as roles_routes

# Initialize settings and telemetry
settings = get_settings()
setup_telemetry()
logger = get_logger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management with proper startup/shutdown."""
    logger.info(
        "Starting PHTN AI Middleware",
        version=settings.service_version,
        environment=settings.environment
    )
    
    # Startup
    try:
        # Initialize database pool (optional for development)
        from api.features.auth.database import init_db_pool, close_db_pool
        try:
            app.state.db_pool = await init_db_pool()
            logger.info("Database connection pool initialized")
        except Exception as db_error:
            logger.warning(f"Database connection failed (continuing without DB): {str(db_error)}")
            app.state.db_pool = None
            logger.info("⚠️ Running in NO-DATABASE mode - some features may not work")
        
        # Initialize health checker
        app.state.health_checker = HealthChecker()
        try:
            await app.state.health_checker.initialize()
        except Exception as health_error:
            logger.warning(f"Health checker initialization failed: {str(health_error)}")
        
        # Start LangFlow live updater
        asyncio.create_task(live_updater.start_update_processor())
        logger.info("LangFlow live updater started")
        
        logger.info("✅ Application startup completed successfully")
        yield
        
    except Exception as e:
        logger.error("Failed to start application", error=str(e))
        raise
    finally:
        # Shutdown
        logger.info("Shutting down application")
        
        # Stop live updater
        await live_updater.stop_update_processor()
        logger.info("LangFlow live updater stopped")
        
        # Close database pool
        if hasattr(app.state, 'db_pool'):
            from api.features.auth.database import close_db_pool
            await close_db_pool()
            logger.info("Database connection pool closed")
        
        if hasattr(app.state, 'health_checker'):
            await app.state.health_checker.cleanup()
        logger.info("Application shutdown completed")

def create_application() -> FastAPI:
    """Create and configure the FastAPI application."""
    
    # Create FastAPI app with production settings
    app = FastAPI(
        title="PHTN AI Middleware Core",
        description="Enterprise-grade AI middleware for Azure Marketplace deployment",
        version=settings.service_version,
        docs_url="/api/docs",  # Always enable Swagger UI
        redoc_url="/api/redoc",  # Always enable ReDoc
        openapi_url="/api/openapi.json",  # Always enable OpenAPI spec
        swagger_ui_oauth2_redirect_url="/api/docs/oauth2-redirect",
        lifespan=lifespan
    )
    
    # Configure CORS for production
    if settings.cors_enabled:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.allowed_origins,
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            allow_headers=["*"],
            expose_headers=["X-Request-ID", "X-Correlation-ID"]
        )
    
    # Security middleware
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.allowed_hosts
    )
    
    # Compression middleware
    if settings.enable_compression:
        app.add_middleware(GZipMiddleware, minimum_size=1000)
    
    # Custom middleware stack (order matters)
    app.add_middleware(SecurityMiddleware)
    app.add_middleware(MetricsMiddleware)
    app.add_middleware(CoreMiddleware)
    
    if settings.enable_auth:
        app.add_middleware(AuthMiddleware)
    
    if settings.enable_rate_limiting:
        app.add_middleware(RateLimitMiddleware)
    
    # Request ID and correlation middleware
    @app.middleware("http")
    async def add_request_correlation(request: Request, call_next):
        """Add request and correlation IDs to all requests."""
        import uuid
        
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
        
        set_request_id(request_id)
        set_correlation_id(correlation_id)
        
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Correlation-ID"] = correlation_id
        
        return response
    
    # Global exception handler
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        """Global exception handler with proper logging."""
        logger.error(
            "Unhandled exception",
            path=request.url.path,
            method=request.method,
            error=str(exc),
            exc_info=True
        )
        
        if isinstance(exc, HTTPException):
            return JSONResponse(
                status_code=exc.status_code,
                content={
                    "error": exc.detail,
                    "request_id": request.headers.get("X-Request-ID"),
                    "timestamp": "2025-09-27T18:41:04Z"  # Should be dynamic
                }
            )
        
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal server error",
                "request_id": request.headers.get("X-Request-ID"),
                "timestamp": "2025-09-27T18:41:04Z"  # Should be dynamic
            }
        )
    
    # Health and metrics endpoints
    @app.get("/health", tags=["Health"])
    async def health_check():
        """Comprehensive health check endpoint."""
        if hasattr(app.state, 'health_checker'):
            return await app.state.health_checker.check_health()
        return {"status": "ok", "timestamp": "2025-09-27T18:41:04Z"}
    
    @app.get("/health/ready", tags=["Health"])
    async def readiness_check():
        """Readiness probe for Kubernetes."""
        if hasattr(app.state, 'health_checker'):
            return await app.state.health_checker.check_readiness()
        return {"status": "ready"}
    
    @app.get("/health/live", tags=["Health"])
    async def liveness_check():
        """Liveness probe for Kubernetes."""
        return {"status": "alive", "timestamp": "2025-09-27T18:41:04Z"}
    
    @app.get("/metrics", tags=["Monitoring"])
    async def get_metrics():
        """Prometheus metrics endpoint."""
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
    
    # Include routers
    app.include_router(auth_router, prefix="/api/v1")  # Authentication with complete RBAC
    app.include_router(rest_router, prefix="/api/v1")
    app.include_router(sse_router, prefix="/api/v1")
    app.include_router(ai_router, prefix="/api/v1")
    app.include_router(dashboard_router, prefix="/api/v1")
    app.include_router(finops_router, prefix="/api/v1")
    app.include_router(finops_dashboard_router, prefix="/api/v1")  # FinOps Dashboard router
    app.include_router(techops_router, prefix="/api/v1")
    app.include_router(users_router, prefix="/api/v1")
    app.include_router(config_router, prefix="/api/v1")
    app.include_router(langflow_router)  # LangFlow integration routes
    app.include_router(ontology_router)  # Ontological intelligence routes
    
    # Catalog API routes
    app.include_router(simple_agent_catalog_router)  # Simple agent catalog (phtnai_agent_catalog)
    app.include_router(tool_catalog_router)   # Tool catalog management
    app.include_router(model_catalog_router)  # Model catalog management
    app.include_router(ontology_catalog_router)  # Ontology catalog management
    
    # Tenant Management routes (RBAC)
    app.include_router(tenant_management_router)  # Hierarchical tenant management with RBAC
    app.include_router(roles_routes.router, prefix="/api/v1")  # Role CRUD operations
    
    # Authentication routes are now integrated into rest_router
    
    # Load plugins
    plugin.register(app)
    
    # OpenTelemetry instrumentation
    FastAPIInstrumentor.instrument_app(app)
    
    logger.info("FastAPI application configured successfully")
    return app

# Create the application
app = create_application()

# LangFlow WebSocket endpoints
@app.websocket("/ws/langflow-bridge/{workflow_id}")
async def langflow_websocket(websocket: WebSocket, workflow_id: str):
    """WebSocket endpoint for LangFlow connections"""
    import json
    from api.langflow_integration.bidirectional_bridge import bridge
    
    await bridge.connect_langflow(websocket, workflow_id)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            await bridge.handle_langflow_message(websocket, message)
    except WebSocketDisconnect:
        bridge.disconnect_langflow(websocket)
    except Exception as e:
        logger.error(f"LangFlow WebSocket error: {e}")
        bridge.disconnect_langflow(websocket)

@app.websocket("/ws/phtn-frontend/{user_id}")
async def phtn_frontend_websocket(websocket: WebSocket, user_id: str):
    """WebSocket endpoint for PHTN frontend connections"""
    import json
    from api.langflow_integration.bidirectional_bridge import bridge
    
    await bridge.connect_phtn_frontend(websocket, user_id)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            await bridge.handle_phtn_message(websocket, message)
    except WebSocketDisconnect:
        bridge.disconnect_phtn_frontend(websocket)
    except Exception as e:
        logger.error(f"PHTN frontend WebSocket error: {e}")
        bridge.disconnect_phtn_frontend(websocket)

def setup_signal_handlers():
    """Setup graceful shutdown signal handlers."""
    def signal_handler(signum, frame):
        logger.info(f"Received signal {signum}, initiating graceful shutdown")
        sys.exit(0)
    
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)

if __name__ == "__main__":
    import uvicorn
    
    setup_signal_handlers()
    
    # Production server configuration
    uvicorn_config = {
        "app": "main:app",
        "host": settings.host,
        "port": settings.port,
        "workers": 1,  # Use external process manager for multiple workers
        "log_level": settings.log_level.lower(),
        "access_log": settings.debug,
        "reload": settings.debug,
        "proxy_headers": True,
        "forwarded_allow_ips": "*" if settings.environment != "production" else settings.allowed_hosts,
    }
    
    logger.info(
        "Starting uvicorn server",
        host=settings.host,
        port=settings.port,
        environment=settings.environment
    )
    
    uvicorn.run(**uvicorn_config)
