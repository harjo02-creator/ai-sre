#!/bin/bash

# AI SRE PoC Setup Script
# This script helps set up the AI SRE environment

set -e

echo "🤖 AI SRE PoC Setup"
echo "===================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed${NC}"
    echo "Please install Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose is not installed${NC}"
    echo "Please install Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi

echo -e "${GREEN}✅ Docker and Docker Compose are installed${NC}"
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  .env file not found${NC}"
    echo "Creating .env from .env.example..."
    cp .env.example .env
    
    echo ""
    echo -e "${YELLOW}⚠️  IMPORTANT: You need to add your Anthropic API key to .env${NC}"
    echo ""
    echo "Please edit .env and add your ANTHROPIC_API_KEY:"
    echo "  ANTHROPIC_API_KEY=your_actual_api_key_here"
    echo ""
    
    read -p "Press Enter after you've added your API key to .env..."
    
    # Verify API key is set
    source .env
    if [ -z "$ANTHROPIC_API_KEY" ] || [ "$ANTHROPIC_API_KEY" = "your_anthropic_api_key_here" ]; then
        echo -e "${RED}❌ ANTHROPIC_API_KEY is not set properly${NC}"
        echo "Please edit .env and set your API key, then run this script again."
        exit 1
    fi
    
    echo -e "${GREEN}✅ API key configured${NC}"
else
    echo -e "${GREEN}✅ .env file exists${NC}"
    
    # Verify API key is set
    source .env
    if [ -z "$ANTHROPIC_API_KEY" ] || [ "$ANTHROPIC_API_KEY" = "your_anthropic_api_key_here" ]; then
        echo -e "${RED}❌ ANTHROPIC_API_KEY is not set properly in .env${NC}"
        echo "Please edit .env and set your API key, then run this script again."
        exit 1
    fi
fi

echo ""
echo "📦 Building and starting services..."
echo "This may take a few minutes on first run..."
echo ""

# Build and start services
docker-compose up -d --build

echo ""
echo "⏳ Waiting for services to be ready..."
echo ""

# Wait for services to be healthy
sleep 10

# Check service health
echo "Checking service health..."
echo ""

services=("sample-app:8080" "ai-agent:8002" "runbook-executor:8001" "prometheus:9090" "grafana:3000" "alertmanager:9093" "chromadb:8000")
all_healthy=true

for service in "${services[@]}"; do
    name=${service%%:*}
    port=${service##*:}
    
    if curl -f -s "http://localhost:$port" > /dev/null 2>&1 || \
       curl -f -s "http://localhost:$port/health" > /dev/null 2>&1 || \
       curl -f -s "http://localhost:$port/-/healthy" > /dev/null 2>&1 || \
       curl -f -s "http://localhost:$port/api/v1/heartbeat" > /dev/null 2>&1; then
        echo -e "${GREEN}✅ $name is healthy${NC}"
    else
        echo -e "${RED}❌ $name is not responding${NC}"
        all_healthy=false
    fi
done

echo ""

if [ "$all_healthy" = false ]; then
    echo -e "${YELLOW}⚠️  Some services are not healthy yet${NC}"
    echo "They may still be starting up. Check status with: docker-compose ps"
    echo "View logs with: docker-compose logs -f"
else
    echo -e "${GREEN}✅ All services are healthy!${NC}"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Access the services at:"
echo "  • Approval UI:        http://localhost:8501"
echo "  • Grafana:            http://localhost:3000 (admin/admin)"
echo "  • Prometheus:         http://localhost:9090"
echo "  • Alertmanager:       http://localhost:9093"
echo "  • Sample App:         http://localhost:8080"
echo "  • AI Agent:           http://localhost:8002"
echo "  • Runbook Executor:   http://localhost:8001"
echo ""
echo "📚 Quick Start:"
echo "  1. Open Grafana and explore the dashboards"
echo "  2. Open the Approval UI to see the interface"
echo "  3. Trigger a test incident:"
echo "     curl -X POST http://localhost:8080/trigger/errors"
echo "  4. Watch the AI agent respond in logs:"
echo "     docker-compose logs -f ai-agent"
echo "  5. Reset the issue:"
echo "     curl -X POST http://localhost:8080/reset"
echo ""
echo "📖 For more information, see:"
echo "  • README.md - General overview and usage"
echo "  • TESTING.md - Comprehensive testing guide"
echo "  • ARCHITECTURE.md - System architecture details"
echo ""
echo "🔍 Useful commands:"
echo "  • View logs:        docker-compose logs -f [service]"
echo "  • Stop services:    docker-compose stop"
echo "  • Start services:   docker-compose start"
echo "  • Restart service:  docker-compose restart [service]"
echo "  • Tear down:        docker-compose down"
echo ""

