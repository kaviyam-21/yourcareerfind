#!/bin/bash

# FindYourCareer Setup Script
# This script automates the initial setup of the FindYourCareer project

set -e

echo "🚀 Setting up FindYourCareer..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Python 3.11+ is installed
check_python() {
    print_status "Checking Python version..."
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
        REQUIRED_VERSION="3.11"
        
        if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" = "$REQUIRED_VERSION" ]; then
            print_success "Python $PYTHON_VERSION found"
        else
            print_error "Python 3.11+ required, found $PYTHON_VERSION"
            exit 1
        fi
    else
        print_error "Python 3 not found"
        exit 1
    fi
}

# Check if Node.js is installed
check_node() {
    print_status "Checking Node.js version..."
    if command -v node &> /dev/null; then
        NODE_VERSION=$(node --version | cut -d'v' -f2)
        REQUIRED_VERSION="20.0.0"
        
        if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$NODE_VERSION" | sort -V | head -n1)" = "$REQUIRED_VERSION" ]; then
            print_success "Node.js $NODE_VERSION found"
        else
            print_error "Node.js 20+ required, found $NODE_VERSION"
            exit 1
        fi
    else
        print_error "Node.js not found"
        exit 1
    fi
}

# Create virtual environment
setup_python_env() {
    print_status "Setting up Python virtual environment..."
    
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        print_success "Virtual environment created"
    else
        print_warning "Virtual environment already exists"
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Upgrade pip
    pip install --upgrade pip
    
    # Install Python dependencies
    print_status "Installing Python dependencies..."
    pip install -r requirements.txt
    print_success "Python dependencies installed"
}

# Setup frontend
setup_frontend() {
    print_status "Setting up frontend..."
    
    cd frontend
    
    # Install Node.js dependencies
    if [ ! -d "node_modules" ]; then
        npm install
        print_success "Frontend dependencies installed"
    else
        print_warning "Frontend dependencies already installed"
    fi
    
    cd ..
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p models/quantized
    mkdir -p models/local
    mkdir -p data/onet
    mkdir -p data/esco
    mkdir -p logs
    
    print_success "Directories created"
}

# Setup environment file
setup_env() {
    print_status "Setting up environment configuration..."
    
    if [ ! -f ".env" ]; then
        cat > .env << EOF
# Model Configuration
USE_LOCAL_MODEL=true
LOCAL_MODEL_PATH=models/quantized/phi3-mini.gguf
HF_API_TOKEN=your_huggingface_token_here
HF_MODEL_NAME=microsoft/Phi-3-mini-4k-instruct

# Vector Database
CHROMA_PERSIST_DIR=./chroma_db
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=["http://localhost:3000", "http://localhost:5173"]

# Logging
LOG_LEVEL=INFO
ENABLE_TELEMETRY=false

# Rate Limiting
MAX_REQUESTS_PER_MINUTE=30
EOF
        print_success "Environment file created (.env)"
        print_warning "Please update .env with your Hugging Face API token if using cloud inference"
    else
        print_warning "Environment file already exists"
    fi
}

# Initialize database
setup_database() {
    print_status "Setting up vector database..."
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Setup database
    python scripts/setup_db.py
    
    # Ingest sample data
    python scripts/ingest_data.py
    
    print_success "Database initialized with sample data"
}

# Download sample model (optional)
download_model() {
    print_status "Would you like to download a sample quantized model? (y/N)"
    read -r response
    
    if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        print_status "Downloading Phi-3-mini quantized model..."
        
        # Check if wget is available
        if command -v wget &> /dev/null; then
            wget -O models/quantized/phi3-mini.gguf \
                "https://huggingface.co/TheBloke/Phi-3-mini-4k-instruct-GGUF/resolve/main/phi-3-mini-4k-instruct.Q4_K_M.gguf"
            print_success "Model downloaded successfully"
        else
            print_warning "wget not found. Please manually download a quantized model to models/quantized/"
            print_status "Recommended: https://huggingface.co/TheBloke/Phi-3-mini-4k-instruct-GGUF"
        fi
    else
        print_warning "Skipping model download. You can download models manually later."
    fi
}

# Main setup function
main() {
    echo "🎯 FindYourCareer Setup Script"
    echo "================================"
    
    # Check prerequisites
    check_python
    check_node
    
    # Setup environment
    create_directories
    setup_env
    
    # Setup Python environment
    setup_python_env
    
    # Setup frontend
    setup_frontend
    
    # Setup database
    setup_database
    
    # Download model (optional)
    download_model
    
    echo ""
    echo "🎉 Setup completed successfully!"
    echo ""
    echo "Next steps:"
    echo "1. Update .env with your Hugging Face API token (if using cloud inference)"
    echo "2. Download a quantized model to models/quantized/ (if using local inference)"
    echo "3. Start the development servers:"
    echo "   Terminal 1: uvicorn backend.main:app --reload --port 8000"
    echo "   Terminal 2: cd frontend && npm run dev"
    echo "4. Visit http://localhost:5173 to use the application"
    echo ""
    echo "For more information, see README.md"
}

# Run main function
main "$@"
