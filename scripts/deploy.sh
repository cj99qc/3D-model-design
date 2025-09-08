#!/bin/bash

# Text-to-3D Architecture Design App Deployment Script
# This script handles development and production deployment

set -e  # Exit on any error

# Configuration
APP_NAME="text-to-3d-architecture"
BACKEND_PORT=8000
FRONTEND_PORT=3000
DOCKER_IMAGE_NAME="arch3d"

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

# Check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check system requirements
check_requirements() {
    log_info "Checking system requirements..."
    
    # Check Python
    if command_exists python3; then
        PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
        log_success "Python3 found: $PYTHON_VERSION"
    else
        log_error "Python3 not found. Please install Python 3.10 or later."
        exit 1
    fi
    
    # Check Node.js
    if command_exists node; then
        NODE_VERSION=$(node --version)
        log_success "Node.js found: $NODE_VERSION"
    else
        log_error "Node.js not found. Please install Node.js 18 or later."
        exit 1
    fi
    
    # Check npm
    if command_exists npm; then
        NPM_VERSION=$(npm --version)
        log_success "npm found: $NPM_VERSION"
    else
        log_error "npm not found. Please install npm."
        exit 1
    fi
    
    # Check pip
    if command_exists pip; then
        log_success "pip found"
    else
        log_error "pip not found. Please install pip."
        exit 1
    fi
    
    # Check GPU availability (optional)
    if command_exists nvidia-smi; then
        log_success "NVIDIA GPU drivers found"
        nvidia-smi --query-gpu=name --format=csv,noheader,nounits | head -1
    else
        log_warning "NVIDIA GPU drivers not found. Will use CPU mode."
    fi
}

# Setup development environment
setup_dev() {
    log_info "Setting up development environment..."
    
    # Create virtual environment for Python
    if [ ! -d "venv" ]; then
        log_info "Creating Python virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install Python dependencies
    log_info "Installing Python dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
    
    # Initialize database
    log_info "Initializing database..."
    python db/init_db.py create
    
    # Install Node.js dependencies
    log_info "Installing Node.js dependencies..."
    cd frontend
    npm install
    cd ..
    
    # Create directories
    mkdir -p generated_models
    mkdir -p static
    mkdir -p logs
    
    log_success "Development environment setup complete!"
}

# Start development servers
start_dev() {
    log_info "Starting development servers..."
    
    # Check if backend is already running
    if lsof -i:$BACKEND_PORT >/dev/null 2>&1; then
        log_warning "Port $BACKEND_PORT is already in use. Stopping existing process..."
        kill $(lsof -t -i:$BACKEND_PORT) || true
        sleep 2
    fi
    
    # Check if frontend is already running
    if lsof -i:$FRONTEND_PORT >/dev/null 2>&1; then
        log_warning "Port $FRONTEND_PORT is already in use. Stopping existing process..."
        kill $(lsof -t -i:$FRONTEND_PORT) || true
        sleep 2
    fi
    
    # Start backend
    log_info "Starting backend server on port $BACKEND_PORT..."
    source venv/bin/activate
    uvicorn backend.app:app --host 0.0.0.0 --port $BACKEND_PORT --reload &
    BACKEND_PID=$!
    
    # Wait for backend to start
    sleep 5
    
    # Start frontend
    log_info "Starting frontend server on port $FRONTEND_PORT..."
    cd frontend
    npm run dev &
    FRONTEND_PID=$!
    cd ..
    
    # Save PIDs for later cleanup
    echo $BACKEND_PID > .backend.pid
    echo $FRONTEND_PID > .frontend.pid
    
    log_success "Development servers started!"
    log_info "Backend: http://localhost:$BACKEND_PORT"
    log_info "Frontend: http://localhost:$FRONTEND_PORT"
    log_info "Use 'Ctrl+C' or './deploy.sh stop' to stop servers"
}

# Stop development servers
stop_dev() {
    log_info "Stopping development servers..."
    
    # Stop backend
    if [ -f .backend.pid ]; then
        BACKEND_PID=$(cat .backend.pid)
        if ps -p $BACKEND_PID > /dev/null; then
            kill $BACKEND_PID
            log_success "Backend server stopped"
        fi
        rm .backend.pid
    fi
    
    # Stop frontend
    if [ -f .frontend.pid ]; then
        FRONTEND_PID=$(cat .frontend.pid)
        if ps -p $FRONTEND_PID > /dev/null; then
            kill $FRONTEND_PID
            log_success "Frontend server stopped"
        fi
        rm .frontend.pid
    fi
    
    # Kill any remaining processes on the ports
    if lsof -i:$BACKEND_PORT >/dev/null 2>&1; then
        kill $(lsof -t -i:$BACKEND_PORT) || true
    fi
    
    if lsof -i:$FRONTEND_PORT >/dev/null 2>&1; then
        kill $(lsof -t -i:$FRONTEND_PORT) || true
    fi
}

# Build Docker image
build_docker() {
    log_info "Building Docker image..."
    
    # Check if Docker is installed
    if ! command_exists docker; then
        log_error "Docker not found. Please install Docker."
        exit 1
    fi
    
    # Build image
    docker build -t $DOCKER_IMAGE_NAME .
    
    log_success "Docker image '$DOCKER_IMAGE_NAME' built successfully!"
}

# Run Docker container
run_docker() {
    log_info "Running Docker container..."
    
    # Stop existing container if running
    if docker ps -q -f name=$APP_NAME >/dev/null 2>&1; then
        log_warning "Stopping existing container..."
        docker stop $APP_NAME
        docker rm $APP_NAME
    fi
    
    # Check if GPU support is available
    GPU_FLAG=""
    if command_exists nvidia-docker || (command_exists docker && docker info | grep -q "nvidia"); then
        GPU_FLAG="--gpus all"
        log_info "GPU support enabled"
    else
        log_warning "No GPU support available, running in CPU mode"
    fi
    
    # Run container
    docker run -d \
        --name $APP_NAME \
        $GPU_FLAG \
        -p $BACKEND_PORT:8000 \
        -p $FRONTEND_PORT:3000 \
        -v $(pwd)/generated_models:/app/generated_models \
        -v $(pwd)/db:/app/db \
        $DOCKER_IMAGE_NAME
    
    log_success "Docker container started!"
    log_info "Backend: http://localhost:$BACKEND_PORT"
    log_info "Frontend: http://localhost:$FRONTEND_PORT"
}

# Test the application
test_app() {
    log_info "Testing application..."
    
    # Test backend health
    log_info "Testing backend health endpoint..."
    if curl -f http://localhost:$BACKEND_PORT/health >/dev/null 2>&1; then
        log_success "Backend health check passed"
    else
        log_error "Backend health check failed"
        return 1
    fi
    
    # Test frontend
    log_info "Testing frontend..."
    if curl -f http://localhost:$FRONTEND_PORT >/dev/null 2>&1; then
        log_success "Frontend accessibility check passed"
    else
        log_error "Frontend accessibility check failed"
        return 1
    fi
    
    # Test model generation (simple test)
    log_info "Testing model generation..."
    RESPONSE=$(curl -s -X POST "http://localhost:$BACKEND_PORT/generate" \
        -H "Content-Type: application/json" \
        -d '{"prompt":"simple house","style_preset":"Kerala_contemporary"}')
    
    if echo "$RESPONSE" | grep -q "model_id"; then
        log_success "Model generation test passed"
    else
        log_warning "Model generation test failed - this may be normal if models aren't set up"
    fi
    
    log_success "Application testing completed!"
}

# Clean up temporary files
cleanup() {
    log_info "Cleaning up..."
    
    # Remove Python cache
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find . -name "*.pyc" -delete 2>/dev/null || true
    
    # Remove Node.js cache
    rm -rf frontend/.next 2>/dev/null || true
    rm -rf frontend/node_modules/.cache 2>/dev/null || true
    
    # Remove log files
    rm -rf logs/*.log 2>/dev/null || true
    
    log_success "Cleanup completed!"
}

# Show help
show_help() {
    echo "Text-to-3D Architecture Design App Deployment Script"
    echo ""
    echo "Usage: $0 [command]"
    echo ""
    echo "Commands:"
    echo "  check       Check system requirements"
    echo "  setup       Setup development environment"
    echo "  start       Start development servers"
    echo "  stop        Stop development servers"
    echo "  restart     Restart development servers"
    echo "  build       Build Docker image"
    echo "  docker      Run Docker container"
    echo "  test        Test the application"
    echo "  clean       Clean up temporary files"
    echo "  help        Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 setup     # First time setup"
    echo "  $0 start     # Start development"
    echo "  $0 docker    # Run in Docker"
}

# Main script logic
main() {
    case "${1:-help}" in
        "check")
            check_requirements
            ;;
        "setup")
            check_requirements
            setup_dev
            ;;
        "start")
            start_dev
            ;;
        "stop")
            stop_dev
            ;;
        "restart")
            stop_dev
            sleep 2
            start_dev
            ;;
        "build")
            build_docker
            ;;
        "docker")
            build_docker
            run_docker
            ;;
        "test")
            test_app
            ;;
        "clean")
            cleanup
            ;;
        "help"|*)
            show_help
            ;;
    esac
}

# Handle Ctrl+C gracefully
trap 'log_warning "Interrupted by user"; stop_dev; exit 1' INT

# Run main function
main "$@"
