#!/bin/bash

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Functions
log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check dependencies
check_dependencies() {
    log_info "Checking dependencies..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose is not installed"
        exit 1
    fi
    
    log_info "All dependencies found"
}

# Start development environment
start_dev() {
    log_info "Starting development environment..."
    docker-compose up -d
    
    log_info "Waiting for services to be ready..."
    sleep 5
    
    log_info "Running migrations..."
    docker-compose exec -T api alembic upgrade head
    
    log_info "Development environment started successfully"
    echo ""
    echo "API Documentation: http://localhost:8000/api/docs"
    echo "Database: postgresql://urlshortener:dev_password@localhost:5432/urlshortener"
    echo "Redis: redis://localhost:6379/0"
    echo "Kafka: localhost:9092"
}

# Stop development environment
stop_dev() {
    log_info "Stopping development environment..."
    docker-compose down
}

# Run tests
run_tests() {
    log_info "Running tests..."
    docker-compose exec -T api pytest tests/ -v
}

# Build production image
build_prod() {
    log_info "Building production Docker image..."
    docker build -f docker/Dockerfile -t url-shortener:latest .
    log_info "Build completed"
}

# Show help
show_help() {
    echo "Usage: ./scripts/build.sh [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  start       - Start development environment"
    echo "  stop        - Stop development environment"
    echo "  test        - Run tests"
    echo "  build       - Build production image"
    echo "  help        - Show this help message"
}

# Main
case "${1:-help}" in
    start)
        check_dependencies
        start_dev
        ;;
    stop)
        stop_dev
        ;;
    test)
        run_tests
        ;;
    build)
        check_dependencies
        build_prod
        ;;
    help|*)
        show_help
        ;;
esac
