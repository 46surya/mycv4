#!/bin/bash

# Unified Docker Deployment Script for ALM Orchestrator Platform
# Supports development, staging, and production environments

set -euo pipefail

# Configuration
ENVIRONMENTS=("development" "staging" "production")
DEFAULT_ENVIRONMENT="development"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to validate environment
validate_environment() {
    local env="$1"
    
    for valid_env in "${ENVIRONMENTS[@]}"; do
        if [[ "$env" == "$valid_env" ]]; then
            return 0
        fi
    done
    
    log_error "Invalid environment: $env"
    log_info "Valid environments: ${ENVIRONMENTS[*]}"
    return 1
}

# Function to set environment variables
set_environment_vars() {
    local env="$1"
    
    export ENVIRONMENT="$env"
    export BUILD_DATE=$(date -u +'%Y-%m-%dT%H:%M:%SZ')
    export VERSION="${VERSION:-latest}"
    export VCS_REF="${VCS_REF:-$(git rev-parse --short HEAD 2>/dev/null || echo 'unknown')}"
    
    case "$env" in
        "development")
            export REDIS_PORT=6379
            export APP_PORT=3000
            export REDIS_MEMORY=256M
            export APP_MEMORY=512M
            export REDIS_CPU=0.25
            export APP_CPU=0.5
            ;;
        "staging")
            export REDIS_PORT=6379
            export APP_PORT=3000
            export NGINX_PORT=80
            export PROMETHEUS_PORT=9090
            export GRAFANA_PORT=3000
            export REDIS_MEMORY=512M
            export APP_MEMORY=1G
            export REDIS_CPU=0.5
            export APP_CPU=1.0
            ;;
        "production")
            export REDIS_PORT=6379
            export APP_PORT=8000
            export NGINX_PORT=80
            export PROMETHEUS_PORT=9090
            export GRAFANA_PORT=3000
            export REDIS_MEMORY=1G
            export APP_MEMORY=2G
            export REDIS_CPU=1.0
            export APP_CPU=2.0
            ;;
    esac
    
    log_info "Environment variables set for $env"
}

# Function to start services
start_services() {
    local env="$1"
    
    set_environment_vars "$env"
    
    log_info "Starting ALM Orchestrator in $env environment..."
    
    # Choose compose files based on environment
    local compose_files="-f docker-compose.yml"
    
    case "$env" in
        "development")
            compose_files="$compose_files -f docker-compose.override.yml"
            ;;
        "production")
            compose_files="$compose_files -f docker-compose.prod.yml"
            ;;
        "staging")
            compose_files="$compose_files -f docker-compose.prod.yml"
            export ENVIRONMENT=staging
            ;;
    esac
    
    # Start services
    docker-compose $compose_files up -d
    
    log_success "ALM Orchestrator started in $env environment"
    
    # Show service information
    echo ""
    log_info "Service Information:"
    echo "  🌐 ALM Orchestrator: http://localhost:${APP_PORT}"
    echo "  🔍 Health Check: http://localhost:${APP_PORT}/health"
    echo "  📊 Environment Info: http://localhost:${APP_PORT}/environment"
    echo "  📈 API Docs: http://localhost:${APP_PORT}/docs"
    
    if [[ "$env" != "development" ]]; then
        echo "  🌐 Nginx: http://localhost:${NGINX_PORT:-80}"
        echo "  📊 Prometheus: http://localhost:${PROMETHEUS_PORT:-9090}"
        echo "  📈 Grafana: http://localhost:${GRAFANA_PORT:-3000}"
    fi
    
    echo ""
    log_info "Management Commands:"
    echo "  View logs: docker-compose $compose_files logs -f alm-orchestrator"
    echo "  Check status: docker-compose $compose_files ps"
    echo "  Stop services: $0 stop $env"
}

# Function to stop services
stop_services() {
    local env="$1"
    
    set_environment_vars "$env"
    
    log_info "Stopping ALM Orchestrator services..."
    
    # Choose compose files based on environment
    local compose_files="-f docker-compose.yml"
    
    case "$env" in
        "development")
            compose_files="$compose_files -f docker-compose.override.yml"
            ;;
        "production"|"staging")
            compose_files="$compose_files -f docker-compose.prod.yml"
            ;;
    esac
    
    docker-compose $compose_files down
    
    log_success "ALM Orchestrator stopped"
}

# Function to show logs
show_logs() {
    local env="$1"
    local service="${2:-alm-orchestrator}"
    
    set_environment_vars "$env"
    
    local compose_files="-f docker-compose.yml"
    
    case "$env" in
        "development")
            compose_files="$compose_files -f docker-compose.override.yml"
            ;;
        "production"|"staging")
            compose_files="$compose_files -f docker-compose.prod.yml"
            ;;
    esac
    
    docker-compose $compose_files logs -f "$service"
}

# Function to check status
check_status() {
    local env="$1"
    
    set_environment_vars "$env"
    
    local compose_files="-f docker-compose.yml"
    
    case "$env" in
        "development")
            compose_files="$compose_files -f docker-compose.override.yml"
            ;;
        "production"|"staging")
            compose_files="$compose_files -f docker-compose.prod.yml"
            ;;
    esac
    
    log_info "ALM Orchestrator Status ($env):"
    docker-compose $compose_files ps
    
    echo ""
    log_info "Health Check:"
    if curl -f -s "http://localhost:${APP_PORT:-8000}/health" > /dev/null; then
        log_success "ALM Orchestrator is healthy"
    else
        log_warning "ALM Orchestrator health check failed"
    fi
}

# Main function
main() {
    local command="${1:-help}"
    local environment="${2:-$DEFAULT_ENVIRONMENT}"
    
    case "$command" in
        "start")
            validate_environment "$environment" || exit 1
            start_services "$environment"
            ;;
        "stop")
            validate_environment "$environment" || exit 1
            stop_services "$environment"
            ;;
        "restart")
            validate_environment "$environment" || exit 1
            stop_services "$environment"
            sleep 2
            start_services "$environment"
            ;;
        "logs")
            validate_environment "$environment" || exit 1
            show_logs "$environment" "${3:-alm-orchestrator}"
            ;;
        "status")
            validate_environment "$environment" || exit 1
            check_status "$environment"
            ;;
        "help"|*)
            cat << EOF
ALM Orchestrator Platform - Docker Deployment

Usage: $0 <command> [environment] [options]

Commands:
  start      Start ALM orchestrator
  stop       Stop ALM orchestrator
  restart    Restart ALM orchestrator
  logs       Show service logs
  status     Check service status
  help       Show this help

Environments:
  development  Local development (2 workers, debug)
  staging      Pre-production (8 workers, monitoring)
  production   Production (20 workers, full stack)

Examples:
  # Start development environment
  $0 start development

  # Start production with monitoring
  $0 start production

  # Check status
  $0 status production

  # View logs
  $0 logs production alm-orchestrator

Environment Variables:
  ENVIRONMENT    Target environment
  VERSION        Image version tag
  WORKER_COUNT   Override worker count
  LOG_LEVEL      Override log level

EOF
            ;;
    esac
}

# Error handling
trap 'log_error "Script failed at line $LINENO"' ERR

# Run main function
main "$@"
