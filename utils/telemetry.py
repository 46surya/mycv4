"""
Enterprise-grade OpenTelemetry configuration for production observability.
Supports Azure Application Insights, Jaeger, and Prometheus.
"""

import os
import logging
from typing import Optional, Dict, Any
from contextvars import ContextVar
from opentelemetry import trace, metrics, baggage
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource, SERVICE_NAME, SERVICE_VERSION
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.instrumentation.redis import RedisInstrumentor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.exporter.prometheus import PrometheusMetricReader
from azure.monitor.opentelemetry.exporter import AzureMonitorTraceExporter, AzureMonitorMetricExporter
import structlog

# Context variables for correlation
correlation_id: ContextVar[Optional[str]] = ContextVar('correlation_id', default=None)
user_id: ContextVar[Optional[str]] = ContextVar('user_id', default=None)
request_id: ContextVar[Optional[str]] = ContextVar('request_id', default=None)

class TelemetryConfig:
    """Configuration for OpenTelemetry setup."""
    
    def __init__(self):
        self.service_name = os.getenv("OTEL_SERVICE_NAME", "phtn-middleware")
        self.service_version = os.getenv("SERVICE_VERSION", "1.0.0")
        self.environment = os.getenv("ENVIRONMENT", "production")
        self.enable_otel = os.getenv("OTEL_ENABLED", "true").lower() == "true"
        
        # Azure Application Insights
        self.azure_connection_string = os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING")
        self.enable_azure_insights = bool(self.azure_connection_string)
        
        # OTLP Configuration
        self.otlp_endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
        self.otlp_headers = os.getenv("OTEL_EXPORTER_OTLP_HEADERS", "")
        
        # Jaeger Configuration
        self.jaeger_endpoint = os.getenv("JAEGER_ENDPOINT")
        
        # Prometheus Configuration
        self.prometheus_port = int(os.getenv("PROMETHEUS_PORT", "9464"))
        
        # Sampling Configuration
        self.trace_sample_rate = float(os.getenv("OTEL_TRACE_SAMPLE_RATE", "1.0"))
        
        # Log Level
        self.log_level = os.getenv("LOG_LEVEL", "INFO").upper()

class EnterpriseLogger:
    """Enterprise-grade structured logging with OpenTelemetry integration."""
    
    def __init__(self, config: TelemetryConfig):
        self.config = config
        self._setup_structured_logging()
    
    def _setup_structured_logging(self):
        """Configure structured logging with correlation IDs."""
        
        def add_correlation_id(logger, method_name, event_dict):
            """Add correlation IDs to log events."""
            event_dict["correlation_id"] = correlation_id.get()
            event_dict["user_id"] = user_id.get()
            event_dict["request_id"] = request_id.get()
            event_dict["service_name"] = self.config.service_name
            event_dict["environment"] = self.config.environment
            
            # Add trace context if available
            span = trace.get_current_span()
            if span.is_recording():
                span_context = span.get_span_context()
                event_dict["trace_id"] = f"{span_context.trace_id:032x}"
                event_dict["span_id"] = f"{span_context.span_id:016x}"
            
            return event_dict
        
        def add_severity_level(logger, method_name, event_dict):
            """Add severity level for Azure Application Insights."""
            level_map = {
                "debug": 0,
                "info": 1,
                "warning": 2,
                "error": 3,
                "critical": 4
            }
            event_dict["severity_level"] = level_map.get(event_dict.get("level", "info"), 1)
            return event_dict
        
        # Configure structlog
        structlog.configure(
            processors=[
                structlog.contextvars.merge_contextvars,
                add_correlation_id,
                add_severity_level,
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.add_log_level,
                structlog.processors.StackInfoRenderer(),
                structlog.dev.set_exc_info,
                structlog.processors.JSONRenderer()
            ],
            wrapper_class=structlog.make_filtering_bound_logger(
                getattr(logging, self.config.log_level)
            ),
            logger_factory=structlog.PrintLoggerFactory(),
            cache_logger_on_first_use=True,
        )

class TelemetryManager:
    """Manages OpenTelemetry setup for enterprise production deployment."""
    
    def __init__(self):
        self.config = TelemetryConfig()
        self.logger_manager = EnterpriseLogger(self.config)
        self.tracer_provider: Optional[TracerProvider] = None
        self.meter_provider: Optional[MeterProvider] = None
        self.logger = structlog.get_logger(__name__)
    
    def setup_telemetry(self) -> None:
        """Initialize complete telemetry stack."""
        if not self.config.enable_otel:
            self.logger.info("OpenTelemetry disabled by configuration")
            return
        
        try:
            self._setup_tracing()
            self._setup_metrics()
            self._setup_instrumentation()
            self.logger.info(
                "OpenTelemetry initialized successfully",
                service_name=self.config.service_name,
                environment=self.config.environment
            )
        except Exception as e:
            self.logger.error("Failed to initialize OpenTelemetry", error=str(e))
            raise
    
    def _setup_tracing(self) -> None:
        """Configure distributed tracing with multiple exporters."""
        resource = Resource.create({
            SERVICE_NAME: self.config.service_name,
            SERVICE_VERSION: self.config.service_version,
            "service.instance.id": os.getenv("HOSTNAME", "unknown"),
            "deployment.environment": self.config.environment,
        })
        
        self.tracer_provider = TracerProvider(resource=resource)
        
        # Azure Application Insights
        if self.config.enable_azure_insights:
            azure_exporter = AzureMonitorTraceExporter(
                connection_string=self.config.azure_connection_string
            )
            self.tracer_provider.add_span_processor(
                BatchSpanProcessor(azure_exporter)
            )
            self.logger.info("Azure Application Insights tracing enabled")
        
        # OTLP Exporter (for services like DataDog, New Relic)
        if self.config.otlp_endpoint:
            otlp_exporter = OTLPSpanExporter(
                endpoint=self.config.otlp_endpoint,
                headers=dict(h.split("=") for h in self.config.otlp_headers.split(",") if "=" in h)
            )
            self.tracer_provider.add_span_processor(
                BatchSpanProcessor(otlp_exporter)
            )
            self.logger.info("OTLP tracing enabled", endpoint=self.config.otlp_endpoint)
        
        # Jaeger Exporter
        if self.config.jaeger_endpoint:
            jaeger_exporter = JaegerExporter(
                agent_host_name=self.config.jaeger_endpoint,
                agent_port=14268,
            )
            self.tracer_provider.add_span_processor(
                BatchSpanProcessor(jaeger_exporter)
            )
            self.logger.info("Jaeger tracing enabled", endpoint=self.config.jaeger_endpoint)
        
        trace.set_tracer_provider(self.tracer_provider)
    
    def _setup_metrics(self) -> None:
        """Configure metrics collection and export."""
        resource = Resource.create({
            SERVICE_NAME: self.config.service_name,
            SERVICE_VERSION: self.config.service_version,
        })
        
        readers = []
        
        # Prometheus metrics
        prometheus_reader = PrometheusMetricReader()
        readers.append(prometheus_reader)
        self.logger.info("Prometheus metrics enabled")
        
        # Azure Monitor metrics
        if self.config.enable_azure_insights:
            azure_metric_exporter = AzureMonitorMetricExporter(
                connection_string=self.config.azure_connection_string
            )
            azure_reader = PeriodicExportingMetricReader(
                exporter=azure_metric_exporter,
                export_interval_millis=30000
            )
            readers.append(azure_reader)
            self.logger.info("Azure Monitor metrics enabled")
        
        # OTLP metrics
        if self.config.otlp_endpoint:
            otlp_metric_exporter = OTLPMetricExporter(
                endpoint=self.config.otlp_endpoint.replace("/traces", "/metrics"),
                headers=dict(h.split("=") for h in self.config.otlp_headers.split(",") if "=" in h)
            )
            otlp_reader = PeriodicExportingMetricReader(
                exporter=otlp_metric_exporter,
                export_interval_millis=30000
            )
            readers.append(otlp_reader)
            self.logger.info("OTLP metrics enabled")
        
        self.meter_provider = MeterProvider(resource=resource, metric_readers=readers)
        metrics.set_meter_provider(self.meter_provider)
    
    def _setup_instrumentation(self) -> None:
        """Configure automatic instrumentation for common libraries."""
        # FastAPI instrumentation will be done in main.py
        # Here we set up other instrumentations
        
        HTTPXClientInstrumentor().instrument()
        RedisInstrumentor().instrument()
        
        self.logger.info("Auto-instrumentation enabled for HTTPX and Redis")
    
    def get_tracer(self, name: str):
        """Get a tracer for manual instrumentation."""
        return trace.get_tracer(name)
    
    def get_meter(self, name: str):
        """Get a meter for custom metrics."""
        return metrics.get_meter(name)
    
    def shutdown(self) -> None:
        """Gracefully shutdown telemetry providers."""
        if self.tracer_provider:
            self.tracer_provider.shutdown()
        if self.meter_provider:
            self.meter_provider.shutdown()
        self.logger.info("Telemetry shutdown completed")

# Global telemetry manager instance
telemetry_manager = TelemetryManager()

def setup_telemetry():
    """Initialize telemetry for the application."""
    telemetry_manager.setup_telemetry()

def get_logger(name: str = None):
    """Get a structured logger with OpenTelemetry integration."""
    return structlog.get_logger(name or __name__)

def set_correlation_id(cid: str):
    """Set correlation ID for request tracing."""
    correlation_id.set(cid)

def set_user_id(uid: str):
    """Set user ID for request tracing."""
    user_id.set(uid)

def set_request_id(rid: str):
    """Set request ID for request tracing."""
    request_id.set(rid)

def get_tracer(name: str):
    """Get a tracer for manual instrumentation."""
    return telemetry_manager.get_tracer(name)

def get_meter(name: str):
    """Get a meter for custom metrics."""
    return telemetry_manager.get_meter(name)
