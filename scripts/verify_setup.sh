#!/bin/bash

# Comprehensive setup verification script
# Usage: ./verify_setup.sh

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

PASSED=0
FAILED=0
WARNINGS=0

print_header() {
    echo ""
    echo -e "${BLUE}╔══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║  $1${NC}"
    echo -e "${BLUE}╚══════════════════════════════════════════════════════════════╝${NC}"
    echo ""
}

print_check() {
    echo -n "  Checking $1... "
}

print_pass() {
    echo -e "${GREEN}✓ PASS${NC}"
    ((PASSED++))
}

print_fail() {
    echo -e "${RED}✗ FAIL${NC} - $1"
    ((FAILED++))
}

print_warn() {
    echo -e "${YELLOW}⚠ WARNING${NC} - $1"
    ((WARNINGS++))
}

print_info() {
    echo -e "${CYAN}ℹ $1${NC}"
}

# Start verification
echo -e "${CYAN}"
cat << "EOF"
    ___    ____   _____ ____  ______
   /   |  /  _/  / ___// __ \/ ____/
  / /| |  / /    \__ \/ /_/ / __/   
 / ___ |_/ /    ___/ / _, _/ /___   
/_/  |_/___/   /____/_/ |_/_____/   
                                     
    Setup Verification
EOF
echo -e "${NC}"

# 1. Check Prerequisites
print_header "1. PREREQUISITES"

print_check "Docker"
if command -v docker &> /dev/null; then
    version=$(docker --version | awk '{print $3}')
    echo -e "${GREEN}✓${NC} Found: $version"
    ((PASSED++))
else
    print_fail "Docker not found. Install from https://docs.docker.com/get-docker/"
    exit 1
fi

print_check "Docker Compose"
if command -v docker-compose &> /dev/null; then
    version=$(docker-compose --version | awk '{print $3}')
    echo -e "${GREEN}✓${NC} Found: $version"
    ((PASSED++))
else
    print_fail "Docker Compose not found"
    exit 1
fi

print_check "curl"
if command -v curl &> /dev/null; then
    print_pass
else
    print_fail "curl not found"
fi

print_check "jq (optional)"
if command -v jq &> /dev/null; then
    print_pass
else
    print_warn "jq not found (optional, improves JSON output)"
fi

# 2. Check File Structure
print_header "2. FILE STRUCTURE"

required_files=(
    "docker-compose.yml"
    ".env.example"
    "README.md"
    "setup.sh"
    "Makefile"
)

for file in "${required_files[@]}"; do
    print_check "$file"
    if [ -f "$file" ]; then
        print_pass
    else
        print_fail "File missing"
    fi
done

required_dirs=(
    "agent"
    "runbooks/executor"
    "runbooks/library"
    "sample-app"
    "approval-ui"
    "prometheus"
    "grafana"
    "alertmanager"
    "scripts"
)

for dir in "${required_dirs[@]}"; do
    print_check "$dir/"
    if [ -d "$dir" ]; then
        print_pass
    else
        print_fail "Directory missing"
    fi
done

# 3. Check Environment
print_header "3. ENVIRONMENT CONFIGURATION"

print_check ".env file"
if [ -f ".env" ]; then
    print_pass
    
    # Check API key
    print_check "ANTHROPIC_API_KEY"
    if grep -q "ANTHROPIC_API_KEY=" .env; then
        key=$(grep "ANTHROPIC_API_KEY=" .env | cut -d'=' -f2)
        if [ -z "$key" ] || [ "$key" = "your_anthropic_api_key_here" ]; then
            print_fail "API key not set. Edit .env file"
        else
            echo -e "${GREEN}✓${NC} Configured (length: ${#key})"
            ((PASSED++))
        fi
    else
        print_fail "ANTHROPIC_API_KEY not found in .env"
    fi
else
    print_warn ".env not found. Will use .env.example"
fi

# 4. Check Runbooks
print_header "4. RUNBOOK LIBRARY"

runbooks=(
    "restart_service.yaml"
    "check_logs.yaml"
    "check_disk_space.yaml"
    "clear_cache.yaml"
    "scale_deployment.yaml"
    "restart_pods.yaml"
    "check_pod_status.yaml"
)

for runbook in "${runbooks[@]}"; do
    print_check "$runbook"
    if [ -f "runbooks/library/$runbook" ]; then
        print_pass
    else
        print_fail "Runbook missing"
    fi
done

# 5. Check Docker Containers
print_header "5. DOCKER CONTAINERS"

print_info "Checking if containers are running..."
echo ""

if ! docker-compose ps > /dev/null 2>&1; then
    print_warn "Services not running. Start with: make start"
else
    containers=(
        "prometheus"
        "alertmanager"
        "grafana"
        "chromadb"
        "sample-app"
        "runbook-executor"
        "ai-agent"
        "approval-ui"
    )
    
    for container in "${containers[@]}"; do
        print_check "$container"
        if docker ps --format '{{.Names}}' | grep -q "^${container}$"; then
            status=$(docker inspect --format='{{.State.Status}}' "$container")
            if [ "$status" = "running" ]; then
                print_pass
            else
                print_warn "Container status: $status"
            fi
        else
            print_warn "Not running"
        fi
    done
fi

# 6. Check HTTP Endpoints
print_header "6. HTTP ENDPOINTS"

if docker-compose ps > /dev/null 2>&1; then
    endpoints=(
        "Sample App:http://localhost:8080/health"
        "AI Agent:http://localhost:8002/health"
        "Runbook Executor:http://localhost:8001/health"
        "Prometheus:http://localhost:9090/-/healthy"
        "Grafana:http://localhost:3000/api/health"
        "Alertmanager:http://localhost:9093/-/healthy"
        "ChromaDB:http://localhost:8000/api/v1/heartbeat"
        "Approval UI:http://localhost:8501"
    )
    
    for endpoint in "${endpoints[@]}"; do
        name=${endpoint%%:*}
        url=${endpoint##*:}
        
        print_check "$name"
        if timeout 5 curl -f -s "$url" > /dev/null 2>&1; then
            print_pass
        else
            print_warn "Not responding at $url"
        fi
    done
else
    print_info "Services not running - skipping endpoint checks"
fi

# 7. Check Scripts
print_header "7. HELPER SCRIPTS"

scripts=(
    "scripts/trigger_incidents.sh"
    "scripts/monitor_agent.sh"
    "scripts/check_health.sh"
    "scripts/view_incidents.sh"
    "scripts/cleanup.sh"
    "scripts/demo.sh"
    "setup.sh"
)

for script in "${scripts[@]}"; do
    print_check "$script"
    if [ -f "$script" ]; then
        if [ -x "$script" ]; then
            print_pass
        else
            print_warn "Not executable. Run: chmod +x $script"
        fi
    else
        print_fail "Script missing"
    fi
done

# 8. Check Documentation
print_header "8. DOCUMENTATION"

docs=(
    "README.md"
    "QUICKSTART.md"
    "ARCHITECTURE.md"
    "TESTING.md"
    "CONTRIBUTING.md"
    "CHANGELOG.md"
    "PROJECT_SUMMARY.md"
)

for doc in "${docs[@]}"; do
    print_check "$doc"
    if [ -f "$doc" ]; then
        print_pass
    else
        print_warn "Documentation file missing"
    fi
done

# 9. Summary
print_header "VERIFICATION SUMMARY"

echo -e "  ${GREEN}Passed:${NC}   $PASSED"
echo -e "  ${YELLOW}Warnings:${NC} $WARNINGS"
echo -e "  ${RED}Failed:${NC}   $FAILED"
echo ""

if [ $FAILED -eq 0 ]; then
    if [ $WARNINGS -eq 0 ]; then
        echo -e "${GREEN}╔══════════════════════════════════════════════════════╗${NC}"
        echo -e "${GREEN}║  ✓ ALL CHECKS PASSED! System is ready to use.       ║${NC}"
        echo -e "${GREEN}╚══════════════════════════════════════════════════════╝${NC}"
        echo ""
        echo "Next steps:"
        echo "  1. Start services: make start"
        echo "  2. Run demo: make demo"
        echo "  3. Open UI: make open-all"
    else
        echo -e "${YELLOW}╔══════════════════════════════════════════════════════╗${NC}"
        echo -e "${YELLOW}║  ⚠ CHECKS PASSED WITH WARNINGS                      ║${NC}"
        echo -e "${YELLOW}║  System should work but review warnings above.      ║${NC}"
        echo -e "${YELLOW}╚══════════════════════════════════════════════════════╝${NC}"
    fi
    exit 0
else
    echo -e "${RED}╔══════════════════════════════════════════════════════╗${NC}"
    echo -e "${RED}║  ✗ SOME CHECKS FAILED                                ║${NC}"
    echo -e "${RED}║  Review errors above and fix before proceeding.     ║${NC}"
    echo -e "${RED}╚══════════════════════════════════════════════════════╝${NC}"
    exit 1
fi

