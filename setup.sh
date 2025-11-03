#!/bin/bash

# Flask Async Task API - Setup Script
# This script sets up the development environment for the Flask Task API

set -e  # Exit on error

echo "================================================"
echo "Flask Async Task API - Environment Setup"
echo "================================================"
echo ""

# Color codes for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python version
echo "Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✓ Python $PYTHON_VERSION found${NC}"
echo ""

# Check Redis installation
echo "Checking Redis installation..."
if ! command -v redis-server &> /dev/null; then
    echo -e "${YELLOW}Warning: Redis is not installed${NC}"
    echo "Please install Redis:"
    echo "  - Ubuntu/Debian: sudo apt install redis-server"
    echo "  - macOS: brew install redis"
    echo "  - Or follow instructions at: https://redis.io/download"
    echo ""
else
    REDIS_VERSION=$(redis-server --version | cut -d' ' -f3 | cut -d'=' -f2)
    echo -e "${GREEN}✓ Redis $REDIS_VERSION found${NC}"
fi
echo ""

# Create virtual environment
echo "Creating Python virtual environment..."
if [ -d ".venv" ]; then
    echo -e "${YELLOW}Virtual environment already exists, skipping creation${NC}"
else
    python3 -m venv .venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo -e "${GREEN}✓ pip upgraded${NC}"
echo ""

# Install requirements
echo "Installing Python dependencies..."
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo -e "${RED}Error: requirements.txt not found${NC}"
    exit 1
fi
echo ""

# Create uploads directory
echo "Creating uploads directory..."
if [ ! -d "uploads" ]; then
    mkdir -p uploads
    echo -e "${GREEN}✓ uploads/ directory created${NC}"
else
    echo -e "${YELLOW}uploads/ directory already exists${NC}"
fi
echo ""

# Create test files directory
echo "Creating test_files directory..."
if [ ! -d "test_files" ]; then
    mkdir -p test_files
    echo -e "${GREEN}✓ test_files/ directory created${NC}"
else
    echo -e "${YELLOW}test_files/ directory already exists${NC}"
fi
echo ""

# Check if Redis is running
echo "Checking if Redis is running..."
if redis-cli ping &> /dev/null; then
    echo -e "${GREEN}✓ Redis is running${NC}"
else
    echo -e "${YELLOW}Redis is not running. Start it with:${NC}"
    echo "  redis-server"
fi
echo ""

# Summary
echo "================================================"
echo -e "${GREEN}Setup Complete!${NC}"
echo "================================================"
echo ""
echo "Next steps:"
echo ""
echo "1. Activate virtual environment (if not already active):"
echo "   source .venv/bin/activate"
echo ""
echo "2. Start Redis (if not running):"
echo "   redis-server"
echo ""
echo "3. Start Celery worker (in a separate terminal):"
echo "   source .venv/bin/activate"
echo "   celery -A tasks worker --loglevel=info"
echo ""
echo "4. Start Flask application (in another terminal):"
echo "   source .venv/bin/activate"
echo "   python app.py"
echo ""
echo "5. Test the API:"
echo "   curl http://localhost:5000/ping"
echo ""
echo "For more information, see README.md or corrected_readme.md"
echo ""
