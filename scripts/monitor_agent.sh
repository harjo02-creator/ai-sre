#!/bin/bash

# Script to monitor AI agent activity in real-time
# Usage: ./monitor_agent.sh

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${BLUE}=== AI Agent Monitor ===${NC}"
echo ""
echo "Monitoring agent activity in real-time..."
echo "Press Ctrl+C to exit"
echo ""

# Function to colorize log output
colorize_logs() {
    while IFS= read -r line; do
        if echo "$line" | grep -q "ERROR"; then
            echo -e "${RED}$line${NC}"
        elif echo "$line" | grep -q "WARNING"; then
            echo -e "${YELLOW}$line${NC}"
        elif echo "$line" | grep -q "alert"; then
            echo -e "${CYAN}$line${NC}"
        elif echo "$line" | grep -q "confidence"; then
            echo -e "${GREEN}$line${NC}"
        elif echo "$line" | grep -q "runbook"; then
            echo -e "${GREEN}$line${NC}"
        elif echo "$line" | grep -q "SUCCESS\|success"; then
            echo -e "${GREEN}$line${NC}"
        else
            echo "$line"
        fi
    done
}

# Follow agent logs with colorization
docker-compose logs -f --tail=50 ai-agent | colorize_logs

