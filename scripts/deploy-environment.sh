#!/bin/bash

# Multi-Environment Deployment Script for Orchestrator Platform
# Supports deployment to development, qa, staging, and production environments

set -euo pipefail

# Configuration
ENVIRONMENTS=("development" "qa" "staging" "production")
DEFAULT_ENVIRONMENT="development"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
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

log_env() {
    echo -e "${PURPLE}[${1^^}]${NC} $2"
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

# Function to check prerequisites
check_prerequisites() {
    local env="$1"
    
    log_info "Checking prerequisites for $env environment..."
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        log_error "Python 3 is not installed"
        return 1
    fi
    
    # Check virtual environment
    if [[ ! -d "$PROJECT_ROOT/venv" ]]; then
        log_warning "Virtual environment not found, creating..."
        cd "$PROJECT_ROOT"
        python3 -m venv venv
    fi
    
    # Check Redis for non-development environments
    if [[ "$env" != "development" ]]; then
        if ! command -v redis-cli &> /dev/null; then
            log_error "Redis CLI not found (required for $env)"
            return 1
        fi
    fi
    
    # Check environment configuration file
    local env_file="$PROJECT_ROOT/config/${env}.env"
    if [[ ! -f "$env_file" ]]; then
        log_error "Environment configuration file not found: $env_file"
        return 1
    fi
    
    log_success "Prerequisites check passed for $env"
    return 0
}

# Function to install dependencies
install_dependencies() {
    local env="$1"
    
    log_env "$env" "Installing dependencies..."
    
    cd "$PROJECT_ROOT"
    source venv/bin/activate
    
    # Install base requirements
    pip install --upgrade pip
    pip install -r requirements.txt
    
    # Install environment-specific requirements
    case "$env" in
        "development")
            pip install -r requirements-test.txt
            pip install -r requirements-otel.txt
            ;;
        "qa")
            pip install -r requirements-test.txt
            pip install -r requirements-otel.txt
            ;;
        "staging")
            pip install -r requirements-otel.txt
            ;;
        "production")
            pip install -r requirements-otel.txt
            # Optional: Install Azure dependencies for production
            if [[ -f "requirements-azure.txt" ]]; then
                pip install -r requirements-azure.txt
            fi
            ;;
    esac
    
    log_success "Dependencies installed for $env"
}

# Function to configure environment
configure_environment() {
    local env="$1"
    
    log_env "$env" "Configuring environment..."
    
    # Set environment variable
    export ENVIRONMENT="$env"
    
    # Copy environment-specific configuration
    local env_file="$PROJECT_ROOT/config/${env}.env"
    local target_file="$PROJECT_ROOT/.env"
    
    if [[ -f "$env_file" ]]; then
        cp "$env_file" "$target_file"
        log_info "Copied $env configuration to .env"
    fi
    
    # Environment-specific setup
    case "$env" in
        "development")
            log_info "Development setup: Debug enabled, verbose logging"
            ;;
        "qa")
            log_info "QA setup: Testing endpoints enabled, moderate logging"
            ;;
        "staging")
            log_info "Staging setup: Production-like configuration, comprehensive logging"
            ;;
        "production")
            log_info "Production setup: Optimized performance, security enabled"
            # Validate production secrets
            if [[ -z "${REDIS_URL:-}" ]] && [[ ! -f "$PROJECT_ROOT/.env" ]]; then
                log_warning "Production Redis URL not set"
            fi
            ;;
    esac
    
    log_success "Environment $env configured"
}

# Function to start services
start_services() {
    local env="$1"
    local mode="${2:-foreground}"
    
    log_env "$env" "Starting orchestrator services..."
    
    cd "$PROJECT_ROOT"
    source venv/bin/activate
    
    # Set environment
    export ENVIRONMENT="$env"
    
    # Start Redis if needed (development only)
    if [[ "$env" == "development" ]]; then
        if ! redis-cli ping &> /dev/null; then
            log_info "Starting local Redis for development..."
            redis-server --daemonize yes --port 6379 || log_warning "Failed to start Redis"
        fi
    fi
    
    # Start the orchestrator
    local start_command="python -m orchestrator_platform.core.environment_orchestrator"
    
    if [[ "$mode" == "background" ]]; then
        nohup $start_command > "logs/${env}.log" 2>&1 &
        local pid=$!
        echo "$pid" > "logs/${env}.pid"
        log_success "Orchestrator started in background (PID: $pid)"
        log_info "Logs: tail -f logs/${env}.log"
    else
        log_info "Starting orchestrator in foreground..."
        $start_command
    fi
}

# Function to stop services
stop_services() {
    local env="$1"
    
    log_env "$env" "Stopping orchestrator services..."
    
    # Stop orchestrator
    if [[ -f "$PROJECT_ROOT/logs/${env}.pid" ]]; then
        local pid=$(cat "$PROJECT_ROOT/logs/${env}.pid")
        if kill -0 "$pid" 2>/dev/null; then
            kill "$pid"
            log_success "Stopped orchestrator (PID: $pid)"
        fi
        rm -f "$PROJECT_ROOT/logs/${env}.pid"
    else
        # Fallback: kill by process name
        pkill -f "environment_orchestrator" && log_success "Orchestrator stopped" || log_info "No orchestrator process found"
    fi
}

# Function to check status
check_status() {
    local env="$1"
    
    log_env "$env" "Checking orchestrator status..."
    
    # Check if process is running
    if [[ -f "$PROJECT_ROOT/logs/${env}.pid" ]]; then
        local pid=$(cat "$PROJECT_ROOT/logs/${env}.pid")
        if kill -0 "$pid" 2>/dev/null; then
            log_success "Orchestrator is running (PID: $pid)"
        else
            log_warning "PID file exists but process not running"
            rm -f "$PROJECT_ROOT/logs/${env}.pid"
        fi
    else
        log_info "No PID file found"
    fi
    
    # Check health endpoint
    local port=3000
    if curl -f -s "http://localhost:$port/health" > /dev/null 2>&1; then
        log_success "Health check passed"
        
        # Get environment info
        local env_info=$(curl -s "http://localhost:$port/environment" 2>/dev/null || echo "{}")
        if [[ "$env_info" != "{}" ]]; then
            local current_env=$(echo "$env_info" | python3 -c "import sys, json; print(json.load(sys.stdin).get('environment', 'unknown'))" 2>/dev/null || echo "unknown")
            log_info "Current environment: $current_env"
        fi
    else
        log_warning "Health check failed or service not running"
    fi
}

# Function to show logs
show_logs() {
    local env="$1"
    local lines="${2:-50}"
    
    log_env "$env" "Showing last $lines log lines..."
    
    local log_file="$PROJECT_ROOT/logs/${env}.log"
    if [[ -f "$log_file" ]]; then
        tail -n "$lines" "$log_file"
    else
        log_warning "Log file not found: $log_file"
    fi
}

# Function to run tests
run_tests() {
    local env="$1"
    
    log_env "$env" "Running tests for $env environment..."
    
    cd "$PROJECT_ROOT"
    source venv/bin/activate
    export ENVIRONMENT="$env"
    
    # Run environment-specific tests
    case "$env" in
        "development"|"qa")
            python -m pytest tests/ -v --tb=short
            ;;
        "staging")
            python -m pytest tests/integration/ -v
            ;;
        "production")
            log_warning "Production tests not run automatically for safety"
            ;;
    esac
}

# Main function
main() {
    local command="${1:-help}"
    local environment="${2:-$DEFAULT_ENVIRONMENT}"
    
    # Create logs directory if it doesn't exist
    mkdir -p "$PROJECT_ROOT/logs"
    
    case "$command" in
        "start")
            validate_environment "$environment" || exit 1
            check_prerequisites "$environment" || exit 1
            install_dependencies "$environment"
            configure_environment "$environment"
            start_services "$environment" "background"
            sleep 2
            check_status "$environment"
            ;;
        "start-fg")
            validate_environment "$environment" || exit 1
            check_prerequisites "$environment" || exit 1
            install_dependencies "$environment"
            configure_environment "$environment"
            start_services "$environment" "foreground"
            ;;
        "stop")
            validate_environment "$environment" || exit 1
            stop_services "$environment"
            ;;
        "restart")
            validate_environment "$environment" || exit 1
            stop_services "$environment"
            sleep 2
            start_services "$environment" "background"
            sleep 2
            check_status "$environment"
            ;;
        "status")
            validate_environment "$environment" || exit 1
            check_status "$environment"
            ;;
        "logs")
            validate_environment "$environment" || exit 1
            show_logs "$environment" "${3:-50}"
            ;;
        "test")
            validate_environment "$environment" || exit 1
            run_tests "$environment"
            ;;
        "config")
            validate_environment "$environment" || exit 1
            configure_environment "$environment"
            ;;
        "help"|*)
            cat << EOF
Multi-Environment Deployment Script for Orchestrator Platform

Usage: $0 <command> [environment] [options]

Commands:
  start      Start orchestrator in background
  start-fg   Start orchestrator in foreground
  stop       Stop orchestrator
  restart    Restart orchestrator
  status     Check orchestrator status
  logs       Show orchestrator logs
  test       Run environment-specific tests
  config     Configure environment
  help       Show this help message

Environments:
  development  Local development with debug enabled
  qa           QA environment with testing features
  staging      Production-like staging environment
  production   Production environment with security

Examples:
  # Start development environment
  $0 start development

  # Start production environment
  $0 start production

  # Check staging status
  $0 status staging

  # View QA logs
  $0 logs qa 100

  # Run tests in development
  $0 test development

Environment Variables:
  ENVIRONMENT    Target environment (development/qa/staging/production)
  REDIS_URL      Redis connection URL (production)
  LOG_LEVEL      Logging level (DEBUG/INFO/WARNING/ERROR)

EOF
            ;;
    esac
}

# Error handling
trap 'log_error "Script failed at line $LINENO"' ERR

# Run main function
main "$@"
