# Multi-stage Production Dockerfile for PHTN AI Middleware Core
# Optimized for Azure Marketplace deployment with enterprise security

# ============================================================================
# Stage 1: Builder - Dependencies compilation
# ============================================================================
FROM python:3.12-slim as builder

# Build arguments for metadata and configuration
ARG BUILD_DATE
ARG VERSION=1.0.0
ARG VCS_REF
ARG ENVIRONMENT=production

# Security: Update system packages and install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    g++ \
    curl \
    git \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Create virtual environment for dependency isolation
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Upgrade pip and install build tools
RUN pip install --no-cache-dir --upgrade \
    pip==24.0 \
    setuptools==69.0.2 \
    wheel==0.42.0

# Copy and install requirements
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Optionally copy and install production requirements if exists
# Comment out the next 2 lines if you only want requirements.txt
# COPY requirements-production.txt /tmp/requirements-production.txt
# RUN pip install --no-cache-dir -r /tmp/requirements-production.txt

# ============================================================================
# Stage 2: Production - Minimal runtime image
# ============================================================================
FROM python:3.12-slim as production

# Build arguments
ARG BUILD_DATE
ARG VERSION=1.0.0
ARG VCS_REF
ARG ENVIRONMENT=production

# OCI Labels for metadata and Azure Marketplace compliance
LABEL org.opencontainers.image.created="${BUILD_DATE}" \
      org.opencontainers.image.title="PHTN AI Middleware Core" \
      org.opencontainers.image.description="Enterprise-grade AI middleware for Azure Marketplace deployment" \
      org.opencontainers.image.version="${VERSION}" \
      org.opencontainers.image.revision="${VCS_REF}" \
      org.opencontainers.image.vendor="PHTN Technologies" \
      org.opencontainers.image.licenses="MIT" \
      org.opencontainers.image.source="https://github.com/phtn/middleware-core" \
      org.opencontainers.image.documentation="https://docs.phtn.ai/middleware" \
      maintainer="PHTN Engineering <engineering@phtn.ai>" \
      version="${VERSION}" \
      environment="${ENVIRONMENT}"

# Install minimal runtime dependencies and security tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    ca-certificates \
    tini \
    libpq5 \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean \
    && rm -rf /var/cache/apt/archives/*

# Copy Python virtual environment from builder stage
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Security: Create non-root user with minimal privileges
RUN groupadd -r phtn --gid=1001 && \
    useradd -r -g phtn --uid=1001 --home-dir=/app --shell=/sbin/nologin phtn && \
    mkdir -p /app/logs /app/tmp /app/data && \
    chmod 750 /app

# Set secure working directory
WORKDIR /app

# Copy application code with proper ownership and permissions
COPY --chown=phtn:phtn . /app/

# Create necessary directories with proper permissions
RUN chown -R phtn:phtn /app && \
    chmod -R 750 /app && \
    chmod -R 770 /app/logs /app/tmp && \
    find /app -type f -name "*.py" -exec chmod 640 {} \; 2>/dev/null || true

# Switch to non-root user for security
USER phtn

# Production environment variables
ENV PYTHONPATH=/app \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONHASHSEED=random \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    ENVIRONMENT=${ENVIRONMENT} \
    HOST=0.0.0.0 \
    PORT=8080 \
    LOG_LEVEL=INFO \
    WORKERS=4 \
    WORKER_CLASS=uvicorn.workers.UvicornWorker \
    MAX_REQUESTS=1000 \
    MAX_REQUESTS_JITTER=100 \
    TIMEOUT=30 \
    KEEPALIVE=5

# Security: Expose only necessary port
EXPOSE 8080

# Health check for container orchestration
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8080/health/live || exit 1

# Volume for persistent data (logs, cache, etc.)
VOLUME ["/app/logs", "/app/data"]

# Use tini for proper signal handling and zombie reaping
ENTRYPOINT ["/usr/bin/tini", "--"]

# Production startup command - Runs the FastAPI application via uvicorn
CMD ["python", "main.py"]

# Alternative: Gunicorn for high-load production (uncomment if needed)
# Uncomment below and comment out the CMD above to use Gunicorn
# CMD ["gunicorn", \
#      "--bind", "0.0.0.0:3000", \
#      "--workers", "4", \
#      "--worker-class", "uvicorn.workers.UvicornWorker", \
#      "--max-requests", "1000", \
#      "--max-requests-jitter", "100", \
#      "--timeout", "30", \
#      "--keepalive", "5", \
#      "--preload", \
#      "--access-logfile", "-", \
#      "--error-logfile", "-", \
#      "--log-level", "info", \
#      "main:app"]

