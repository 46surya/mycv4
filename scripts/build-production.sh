#!/bin/bash

# Production Docker Build Script for Scalable Orchestrator
# This script builds a production-ready Docker image with proper versioning and metadata

set -euo pipefail

# Configuration
IMAGE_NAME="scalable-orchestrator"
REGISTRY="${DOCKER_REGISTRY:-localhost:5000}"
BUILD_DATE=$(date -u +'%Y-%m-%dT%H:%M:%SZ')
VERSION="${VERSION:-$(git describe --tags --always --dirty 2>/dev/null || echo 'dev')}"
VCS_REF="${VCS_REF:-$(git rev-parse --short HEAD 2>/dev/null || echo 'unknown')}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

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

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed or not in PATH"
        exit 1
    fi
    
    if ! docker info &> /dev/null; then
        log_error "Docker daemon is not running"
        exit 1
    fi
    
    log_success "Prerequisites check passed"
}

# Build the Docker image
build_image() {
    local tag="${REGISTRY}/${IMAGE_NAME}:${VERSION}"
    local latest_tag="${REGISTRY}/${IMAGE_NAME}:latest"
    
    log_info "Building Docker image..."
    log_info "Image: ${tag}"
    log_info "Build Date: ${BUILD_DATE}"
    log_info "Version: ${VERSION}"
    log_info "VCS Ref: ${VCS_REF}"
    
    # Build with build args and proper context
    docker build \
        --file scripts/Dockerfile \
        --build-arg BUILD_DATE="${BUILD_DATE}" \
        --build-arg VERSION="${VERSION}" \
        --build-arg VCS_REF="${VCS_REF}" \
        --tag "${tag}" \
        --tag "${latest_tag}" \
        --target production \
        .
    
    log_success "Docker image built successfully"
    
    # Display image information
    log_info "Image details:"
    docker images "${REGISTRY}/${IMAGE_NAME}" --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}\t{{.CreatedAt}}"
}

# Security scan (if trivy is available)
security_scan() {
    if command -v trivy &> /dev/null; then
        log_info "Running security scan with Trivy..."
        trivy image "${REGISTRY}/${IMAGE_NAME}:${VERSION}" || log_warning "Security scan found issues"
    else
        log_warning "Trivy not found, skipping security scan"
    fi
}

# Test the built image
test_image() {
    local tag="${REGISTRY}/${IMAGE_NAME}:${VERSION}"
    
    log_info "Testing the built image..."
    
    # Test that the image can start
    local container_id
    container_id=$(docker run -d --rm \
        -e REDIS_URL=redis://localhost:6379/0 \
        -p 3000:3000 \
        "${tag}")
    
    # Wait a bit for startup
    sleep 5
    
    # Check if container is still running
    if docker ps -q --filter "id=${container_id}" | grep -q .; then
        log_success "Container started successfully"
        docker stop "${container_id}" > /dev/null
    else
        log_error "Container failed to start"
        docker logs "${container_id}" || true
        exit 1
    fi
}

# Push to registry (optional)
push_image() {
    if [[ "${PUSH:-false}" == "true" ]]; then
        log_info "Pushing image to registry..."
        docker push "${REGISTRY}/${IMAGE_NAME}:${VERSION}"
        docker push "${REGISTRY}/${IMAGE_NAME}:latest"
        log_success "Image pushed to registry"
    else
        log_info "Skipping push (set PUSH=true to enable)"
    fi
}

# Cleanup old images (optional)
cleanup() {
    if [[ "${CLEANUP:-false}" == "true" ]]; then
        log_info "Cleaning up old images..."
        docker image prune -f
        log_success "Cleanup completed"
    fi
}

# Main execution
main() {
    log_info "Starting production build for Scalable Orchestrator"
    
    check_prerequisites
    build_image
    security_scan
    test_image
    push_image
    cleanup
    
    log_success "Production build completed successfully!"
    log_info "Image: ${REGISTRY}/${IMAGE_NAME}:${VERSION}"
}

# Help function
show_help() {
    cat << EOF
Production Docker Build Script for Scalable Orchestrator

Usage: $0 [OPTIONS]

Environment Variables:
  VERSION         Version tag for the image (default: git describe or 'dev')
  DOCKER_REGISTRY Registry to use (default: localhost:5000)
  PUSH           Set to 'true' to push to registry (default: false)
  CLEANUP        Set to 'true' to cleanup old images (default: false)

Examples:
  # Basic build
  $0

  # Build and push to registry
  PUSH=true $0

  # Build specific version
  VERSION=v1.2.3 $0

  # Build and push to Docker Hub
  DOCKER_REGISTRY=myorg VERSION=v1.0.0 PUSH=true $0

EOF
}

# Parse command line arguments
case "${1:-}" in
    -h|--help)
        show_help
        exit 0
        ;;
    *)
        main "$@"
        ;;
esac
