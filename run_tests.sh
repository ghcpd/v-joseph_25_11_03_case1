#!/bin/bash

# Flask Async Task API - Test Runner Script
# This script runs the test suite for the Flask Task API

set -e  # Exit on error

# Color codes
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo "================================================"
echo "Flask Async Task API - Test Suite"
echo "================================================"
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo -e "${RED}Error: Virtual environment not found${NC}"
    echo "Please run ./setup.sh first"
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

# Check if pytest is installed
if ! python -c "import pytest" 2>/dev/null; then
    echo -e "${YELLOW}Warning: pytest not installed. Installing...${NC}"
    pip install pytest requests
    echo ""
fi

# Check prerequisites
echo "Checking prerequisites..."
echo ""

# Check Redis
echo -n "Checking Redis... "
if redis-cli ping &> /dev/null; then
    echo -e "${GREEN}✓ Running${NC}"
else
    echo -e "${RED}✗ Not running${NC}"
    echo ""
    echo -e "${YELLOW}Please start Redis first:${NC}"
    echo "  redis-server"
    echo ""
    exit 1
fi

# Check Flask app
echo -n "Checking Flask app... "
if curl -s http://localhost:5000/ping > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Running${NC}"
else
    echo -e "${RED}✗ Not running${NC}"
    echo ""
    echo -e "${YELLOW}Please start the Flask app first:${NC}"
    echo "  python app.py"
    echo ""
    exit 1
fi

# Note about Celery worker
echo ""
echo -e "${BLUE}Note: Make sure Celery worker is running:${NC}"
echo "  celery -A tasks worker --loglevel=info --pool=solo"
echo ""

# Run tests
echo "================================================"
echo "Running Test Suite"
echo "================================================"
echo ""

# Run pytest with verbose output
if [ -f "test_files/test_api.py" ]; then
    echo "Running automated tests..."
    echo ""
    pytest test_files/test_api.py -v --tb=short
    TEST_EXIT_CODE=$?
    echo ""
    
    if [ $TEST_EXIT_CODE -eq 0 ]; then
        echo -e "${GREEN}✓ All tests passed!${NC}"
    else
        echo -e "${RED}✗ Some tests failed${NC}"
        exit $TEST_EXIT_CODE
    fi
else
    echo -e "${RED}Error: test_api.py not found in test_files/${NC}"
    exit 1
fi

echo ""
echo "================================================"
echo "Test Suite Complete"
echo "================================================"
echo ""

# Optional: Run manual tests
echo "To run manual tests interactively:"
echo "  python test_files/manual_test.py"
echo ""
