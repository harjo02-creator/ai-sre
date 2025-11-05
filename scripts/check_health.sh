#!/bin/bash

# Health check script for all services
# Usage: ./check_health.sh

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_header() {
    echo -e "\n${BLUE}=== $1 ===${NC}\n"
}

check_http() {
    local name=$1
    local url=$2
    
    if curl -f -s "$url" > /dev/null 2>&1; then
        echo -e "${GREEN}✅ $name${NC} - $url"
        return 0
    else
        echo -e "${RED}❌ $name${NC} - $url"
        return 1
    fi
}

check_docker_container() {
    local container=$1
    
    if docker ps --format '{{.Names}}' | grep -q "^${container}$"; then
        status=$(docker inspect --format='{{.State.Status}}' "$container")
        if [ "$status" = "running" ]; then
            echo -e "${GREEN}✅ $container${NC} - running"
            return 0
        else
            echo -e "${RED}❌ $container${NC} - $status"
            return 1
        fi
    else
        echo -e "${RED}❌ $container${NC} - not found"
        return 1
    fi
}

print_header "Docker Containers"

containers=("prometheus" "alertmanager" "grafana" "chromadb" "sample-app" "runbook-executor" "ai-agent" "approval-ui")
container_health=0

for container in "${containers[@]}"; do
    if ! check_docker_container "$container"; then
        container_health=1
    fi
done

print_header "HTTP Endpoints"

http_health=0

check_http "Sample App" "http://localhost:8080/health" || http_health=1
check_http "AI Agent" "http://localhost:8002/health" || http_health=1
check_http "Runbook Executor" "http://localhost:8001/health" || http_health=1
check_http "Prometheus" "http://localhost:9090/-/healthy" || http_health=1
check_http "Grafana" "http://localhost:3000/api/health" || http_health=1
check_http "Alertmanager" "http://localhost:9093/-/healthy" || http_health=1
check_http "ChromaDB" "http://localhost:8000/api/v1/heartbeat" || http_health=1
check_http "Approval UI" "http://localhost:8501" || http_health=1

print_header "System Statistics"

echo "Docker containers: $(docker-compose ps | grep -c Up || echo 0)/8"
echo ""

# Check ChromaDB collections
echo "Checking ChromaDB data..."
incidents=$(docker-compose exec -T ai-agent python -c "
import chromadb
try:
    client = chromadb.HttpClient(host='chromadb', port=8000)
    collection = client.get_collection('incidents')
    print(collection.count())
except:
    print(0)
" 2>/dev/null || echo "N/A")

echo "  - Incidents stored: $incidents"

# Check Prometheus
echo ""
echo "Checking Prometheus..."
alerts=$(curl -s http://localhost:9090/api/v1/alerts | jq -r '.data.alerts | length' 2>/dev/null || echo "N/A")
echo "  - Active alerts: $alerts"

# Check sample app
echo ""
echo "Checking Sample App..."
app_status=$(curl -s http://localhost:8080/status 2>/dev/null | jq -r '.issues | to_entries | map(select(.value == true)) | map(.key) | join(", ")' || echo "N/A")
if [ -z "$app_status" ]; then
    echo "  - Active issues: None"
else
    echo "  - Active issues: $app_status"
fi

# Overall status
print_header "Overall Status"

if [ $container_health -eq 0 ] && [ $http_health -eq 0 ]; then
    echo -e "${GREEN}✅ All systems operational${NC}"
    exit 0
else
    echo -e "${RED}❌ Some services are not healthy${NC}"
    echo ""
    echo "Troubleshooting steps:"
    echo "  1. Check logs: docker-compose logs [service]"
    echo "  2. Restart services: docker-compose restart"
    echo "  3. Rebuild: docker-compose up -d --build"
    exit 1
fi

