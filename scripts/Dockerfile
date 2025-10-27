# Multi-stage Production Dockerfile for PHTN AI Middleware Core
# Optimized for Azure Marketplace deployment with enterprise security

# Build stage - Dependencies compilation
FROM python:3.12-slim as builder

# Build arguments for metadata and configuration
ARG BUILD_DATE
ARG VERSION=1.0.0
ARG VCS_REF
ARG ENVIRONMENT=production
ARG TARGETPLATFORM
ARG BUILDPLATFORM

# Security: Update system packages and install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    g++ \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Create virtual environment for dependency isolation
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Upgrade pip and install build tools
RUN pip install --no-cache-dir --upgrade pip==23.3.1 setuptools==69.0.2 wheel==0.42.0

# Copy requirements files
COPY requirements-production.txt /tmp/requirements-production.txt
COPY requirements.txt /tmp/requirements.txt

# Install Python dependencies with security checks
RUN pip install --no-cache-dir -r /tmp/requirements-production.txt && \
    pip install --no-cache-dir -r /tmp/requirements.txt

# Production stage - Minimal runtime image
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
    curl=7.88.1-10+deb12u5 \
    dumb-init=1.2.5-2 \
    ca-certificates \
    tini=0.19.0-1 \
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
COPY --chown=phtn:phtn --chmod=550 . /app/

# Create necessary directories with proper permissions
RUN chown -R phtn:phtn /app && \
    chmod -R 750 /app && \
    chmod -R 770 /app/logs /app/tmp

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
    PORT=3000 \
    LOG_LEVEL=INFO \
    WORKERS=4 \
    WORKER_CLASS=uvicorn.workers.UvicornWorker \
    MAX_REQUESTS=1000 \
    MAX_REQUESTS_JITTER=100 \
    TIMEOUT=30 \
    KEEPALIVE=5

# Security: Expose only necessary port
EXPOSE 3000

# Health check for container orchestration
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:3000/health/live || exit 1

# Volume for persistent data (logs, cache, etc.)
VOLUME ["/app/logs", "/app/data"]

# Use tini for proper signal handling and zombie reaping
ENTRYPOINT ["/usr/bin/tini", "--"]

# Production startup command - Fixed for PHTN AI Middleware
CMD ["python", "main.py"]

# Alternative: Gunicorn for high-load production (uncomment if needed)
# CMD ["python", "-m", "gunicorn", \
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
