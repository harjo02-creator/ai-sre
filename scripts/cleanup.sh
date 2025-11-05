#!/bin/bash

# Cleanup script to reset the entire environment
# Usage: ./cleanup.sh [--full]

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

FULL_CLEANUP=false

if [ "$1" = "--full" ]; then
    FULL_CLEANUP=true
fi

echo -e "${YELLOW}AI SRE Cleanup${NC}"
echo ""

if [ "$FULL_CLEANUP" = true ]; then
    echo -e "${RED}⚠️  Full cleanup will remove all data and volumes${NC}"
    read -p "Are you sure? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Cancelled"
        exit 0
    fi
    
    echo ""
    echo "Stopping and removing containers, networks, and volumes..."
    docker-compose down -v
    
    echo ""
    echo -e "${GREEN}✅ Full cleanup complete${NC}"
    echo ""
    echo "To restart:"
    echo "  docker-compose up -d --build"
else
    echo "Stopping containers..."
    docker-compose stop
    
    echo ""
    echo "Removing containers..."
    docker-compose rm -f
    
    echo ""
    echo -e "${GREEN}✅ Cleanup complete (volumes preserved)${NC}"
    echo ""
    echo "To restart:"
    echo "  docker-compose up -d"
    echo ""
    echo "For full cleanup (including data):"
    echo "  ./cleanup.sh --full"
fi

