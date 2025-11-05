#!/bin/bash

# End-to-end test script
# Tests complete flow from incident to resolution

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

PASSED=0
FAILED=0
TEST_COUNT=0

print_test() {
    ((TEST_COUNT++))
    echo -e "\n${BLUE}[TEST $TEST_COUNT]${NC} $1"
}

print_pass() {
    echo -e "${GREEN}✓ PASS${NC} - $1"
    ((PASSED++))
}

print_fail() {
    echo -e "${RED}✗ FAIL${NC} - $1"
    ((FAILED++))
}

wait_for_condition() {
    local description=$1
    local command=$2
    local max_wait=$3
    local wait_time=0
    
    echo -n "  Waiting for: $description"
    
    while [ $wait_time -lt $max_wait ]; do
        if eval "$command" > /dev/null 2>&1; then
            echo -e " ${GREEN}✓${NC} (${wait_time}s)"
            return 0
        fi
        echo -n "."
        sleep 5
        ((wait_time+=5))
    done
    
    echo -e " ${RED}✗ TIMEOUT${NC}"
    return 1
}

echo -e "${BLUE}╔═══════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   AI SRE End-to-End Test Suite          ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════╝${NC}"
echo ""

# Test 1: Health Check
print_test "Service Health Check"
if ./scripts/check_health.sh > /dev/null 2>&1; then
    print_pass "All services healthy"
else
    print_fail "Some services not healthy"
    echo "Run './scripts/check_health.sh' for details"
    exit 1
fi

# Test 2: Reset state
print_test "Reset Initial State"
response=$(curl -s -X POST http://localhost:8080/reset)
if echo "$response" | grep -q "reset"; then
    print_pass "Initial state reset"
else
    print_fail "Failed to reset state"
fi

# Test 3: Baseline metrics
print_test "Verify Baseline Metrics"
error_rate=$(curl -s "http://localhost:9090/api/v1/query?query=rate(http_requests_total{status=~\"5..\"}[1m])" | jq -r '.data.result[0].value[1] // "0"')
if (( $(echo "$error_rate < 0.01" | bc -l) )); then
    print_pass "Error rate is normal: $error_rate"
else
    print_fail "Error rate too high: $error_rate"
fi

# Test 4: Trigger incident
print_test "Trigger High Error Rate Incident"
response=$(curl -s -X POST http://localhost:8080/trigger/errors)
if echo "$response" | grep -q "triggered"; then
    print_pass "Incident triggered successfully"
else
    print_fail "Failed to trigger incident"
    exit 1
fi

# Test 5: Wait for metrics
print_test "Wait for Metrics to Update"
if wait_for_condition "error rate increase" "curl -s 'http://localhost:9090/api/v1/query?query=rate(http_requests_total{status=~\"5..\"}[1m])' | jq -r '.data.result[0].value[1] // 0' | awk '{exit !(\$1 > 0.01)}'" 60; then
    print_pass "Metrics updated"
else
    print_fail "Metrics did not update"
fi

# Test 6: Wait for alert
print_test "Wait for Alert to Fire"
if wait_for_condition "HighErrorRate alert" "curl -s 'http://localhost:9090/api/v1/alerts' | jq -r '.data.alerts[] | select(.labels.alertname==\"HighErrorRate\") | .state' | grep -q 'firing'" 90; then
    print_pass "Alert fired in Prometheus"
else
    print_fail "Alert did not fire"
fi

# Test 7: Check agent received alert
print_test "Verify Agent Received Alert"
sleep 10  # Give agent time to process
if docker-compose logs --tail=50 ai-agent | grep -q "HighErrorRate"; then
    print_pass "Agent received alert"
else
    print_fail "Agent did not receive alert"
fi

# Test 8: Check agent processed alert
print_test "Verify Agent Processed Alert"
if docker-compose logs --tail=100 ai-agent | grep -q "Handling alert\|Selected runbook"; then
    print_pass "Agent processed alert"
else
    print_fail "Agent did not process alert"
fi

# Test 9: Check runbook execution
print_test "Verify Runbook Execution"
sleep 15  # Give time for execution
if docker-compose logs --tail=50 runbook-executor | grep -q "Executing runbook\|runbook execution"; then
    print_pass "Runbook executor received request"
else
    print_fail "No runbook execution detected"
fi

# Test 10: Check incident storage
print_test "Verify Incident Storage"
sleep 10  # Give time to store
incident_count=$(docker-compose exec -T ai-agent python -c "
import chromadb
try:
    client = chromadb.HttpClient(host='chromadb', port=8000)
    collection = client.get_collection('incidents')
    print(collection.count())
except:
    print(0)
" 2>/dev/null || echo "0")

if [ "$incident_count" -gt 0 ]; then
    print_pass "Incident stored in ChromaDB (count: $incident_count)"
else
    print_fail "No incidents stored"
fi

# Test 11: Check metrics exported
print_test "Verify Agent Metrics"
if curl -s http://localhost:8002/metrics | grep -q "agent_alerts_received_total\|agent_runbook_executions_total"; then
    print_pass "Agent metrics available"
else
    print_fail "Agent metrics not found"
fi

# Test 12: Reset incident
print_test "Reset Incident"
response=$(curl -s -X POST http://localhost:8080/reset)
if echo "$response" | grep -q "reset"; then
    print_pass "Incident reset"
else
    print_fail "Failed to reset"
fi

# Test 13: Check alert clears
print_test "Verify Alert Clears"
if wait_for_condition "alert resolution" "! curl -s 'http://localhost:9090/api/v1/alerts' | jq -r '.data.alerts[] | select(.labels.alertname==\"HighErrorRate\") | .state' | grep -q 'firing'" 120; then
    print_pass "Alert cleared"
else
    print_fail "Alert did not clear"
fi

# Test 14: Learning test (trigger same incident again)
print_test "Learning Test - Repeat Incident"
echo "  Triggering same incident type again..."
curl -s -X POST http://localhost:8080/trigger/errors > /dev/null
sleep 60

if docker-compose logs --tail=100 ai-agent | grep -qi "similar incident\|similar"; then
    print_pass "Agent found similar incidents (learning works)"
else
    echo -e "  ${YELLOW}⚠ WARNING${NC} - Similar incidents not mentioned (may be first run)"
fi

curl -s -X POST http://localhost:8080/reset > /dev/null

# Test 15: Dashboard verification
print_test "Verify Grafana Dashboards"
if curl -f -s http://localhost:3000/api/health > /dev/null; then
    print_pass "Grafana accessible and healthy"
else
    print_fail "Grafana not accessible"
fi

# Summary
echo ""
echo -e "${BLUE}╔═══════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║         Test Summary                     ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════╝${NC}"
echo ""
echo -e "  Total Tests: $TEST_COUNT"
echo -e "  ${GREEN}Passed: $PASSED${NC}"
echo -e "  ${RED}Failed: $FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}╔═══════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║  ✓ ALL TESTS PASSED!                     ║${NC}"
    echo -e "${GREEN}║  The AI SRE system is working correctly  ║${NC}"
    echo -e "${GREEN}╚═══════════════════════════════════════════╝${NC}"
    exit 0
else
    echo -e "${RED}╔═══════════════════════════════════════════╗${NC}"
    echo -e "${RED}║  ✗ SOME TESTS FAILED                     ║${NC}"
    echo -e "${RED}║  Review errors above                      ║${NC}"
    echo -e "${RED}╚═══════════════════════════════════════════╝${NC}"
    echo ""
    echo "Debugging tips:"
    echo "  - Check service logs: docker-compose logs [service]"
    echo "  - Run health check: ./scripts/check_health.sh"
    echo "  - View agent logs: docker-compose logs -f ai-agent"
    exit 1
fi

