#!/bin/bash

# Production startup script for PR Security Reviewer

set -e

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║      PR Security Reviewer - Production Mode Startup           ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment not found. Creating...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi

# Activate virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if ! python -c "import fastapi" 2>/dev/null; then
    echo -e "${YELLOW}⚠️  Dependencies not installed. Installing...${NC}"
    pip install -q -r requirements.txt
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo -e "${GREEN}✓ Dependencies already installed${NC}"
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo -e "${RED}❌ Error: .env file not found${NC}"
    echo "   Please copy .env.example to .env and configure:"
    echo "   cp .env.example .env"
    exit 1
fi

echo -e "${GREEN}✓ Configuration file found${NC}"

# Create logs directory
mkdir -p logs
echo -e "${GREEN}✓ Logs directory ready${NC}"

# Pre-flight checks
echo ""
echo "🔍 Running pre-flight checks..."

# Check Python version
PYTHON_VERSION=$(python3 --version | cut -d ' ' -f 2)
echo "   Python version: $PYTHON_VERSION"

# Check if Google Cloud credentials are configured
if [ ! -f "service-account-key.json" ]; then
    echo -e "${YELLOW}   ⚠️  Warning: service-account-key.json not found${NC}"
    echo "   The application will run in FALLBACK mode (pattern-based detection only)"
    echo "   To enable AI features, add your service account key file"
else
    echo -e "${GREEN}   ✓ Google Cloud credentials found${NC}"
fi

# Display configuration
echo ""
echo "📋 Configuration:"
source .env
echo "   Project: ${GOOGLE_CLOUD_PROJECT}"
echo "   Region: ${GCP_REGION}"
echo "   API Port: ${API_PORT}"
echo "   Model: ${VERTEX_AI_MODEL}"

echo ""
echo "🔐 Security Features:"
echo "   ✓ API Key Authentication Enabled"
echo "   ✓ Rate Limiting: 60 req/min, 1000 req/hour"
echo "   ✓ Request Size Limit: 100KB"
echo "   ✓ Input Validation Enabled"
echo "   ✓ Structured Logging Enabled"

echo ""
echo "📝 Logs will be written to:"
echo "   - logs/app.log (all logs, JSON format)"
echo "   - logs/errors.log (errors only, JSON format)"

echo ""
echo "🚀 Starting production server..."
echo "   Access the API at: http://localhost:${API_PORT}"
echo "   API Documentation: http://localhost:${API_PORT}/docs"
echo "   Health Check: http://localhost:${API_PORT}/health"
echo ""
echo "   API Key (from .env): ${API_KEY}"
echo ""
echo "   Example request:"
echo "   curl -X POST http://localhost:${API_PORT}/api/v1/review \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -H 'X-API-Key: ${API_KEY}' \\"
echo "     -d '{\"code\":\"password=\\\"test123\\\"\",\"language\":\"python\"}'"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""
echo "════════════════════════════════════════════════════════════════"

# Start the production server
python main_production.py