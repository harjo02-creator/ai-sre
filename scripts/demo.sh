#!/bin/bash

# Interactive demo script
# Usage: ./demo.sh

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

pause() {
    echo ""
    echo -e "${CYAN}Press Enter to continue...${NC}"
    read
}

print_step() {
    echo ""
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}  STEP $1: $2${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo ""
}

print_info() {
    echo -e "${CYAN}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

echo -e "${CYAN}"
cat << "EOF"
    ___    ____   _____ ____  ______   ____                     
   /   |  /  _/  / ___// __ \/ ____/  / __ \____  _____         
  / /| |  / /    \__ \/ /_/ / __/    / / / / __ \/ ___/         
 / ___ |_/ /    ___/ / _, _/ /___   / /_/ / /_/ / /__           
/_/  |_/___/   /____/_/ |_/_____/  /_____/\____/\___/           
                                                                  
      Interactive Demo - Proof of Concept                        
EOF
echo -e "${NC}"

print_info "This demo will walk you through the AI SRE system capabilities"
pause

# Step 1: Check health
print_step 1 "Verify System Health"
print_info "Checking if all services are running..."
./scripts/check_health.sh
pause

# Step 2: Open interfaces
print_step 2 "Open Web Interfaces"
print_info "Opening web interfaces in your browser..."
echo ""
echo "Please open these URLs in your browser:"
echo "  • Grafana:     http://localhost:3000 (admin/admin)"
echo "  • Prometheus:  http://localhost:9090"
echo "  • Approval UI: http://localhost:8501"
pause

# Step 3: Show current state
print_step 3 "Current System State"
print_info "Viewing current state..."
curl -s http://localhost:8080/status | jq '.'
print_success "No active incidents"
pause

# Step 4: Trigger first incident
print_step 4 "Trigger High Error Rate Incident"
print_info "Simulating application errors..."
curl -X POST http://localhost:8080/trigger/errors
echo ""
print_success "Errors triggered!"
echo ""
print_warning "Watch for:"
echo "  • Alert in Prometheus (http://localhost:9090/alerts) in ~30 seconds"
echo "  • Agent processing in logs"
echo "  • Metrics spike in Grafana"
pause

# Step 5: Monitor agent response
print_step 5 "Monitor AI Agent Response"
print_info "Watching agent logs (Ctrl+C to continue)..."
echo ""
print_warning "Look for:"
echo "  • Alert received"
echo "  • Similar incidents searched"
echo "  • Runbook selected with confidence score"
echo "  • Explanation generated"
echo ""
timeout 60 docker-compose logs -f ai-agent || true
pause

# Step 6: Check Grafana
print_step 6 "View Dashboards"
print_info "Check the Grafana dashboards now:"
echo ""
echo "  • System Health: See error rate spike"
echo "  • Agent Activity: See alert processed, runbook executed"
pause

# Step 7: Reset incident
print_step 7 "Resolve Incident"
print_info "Resetting the issue..."
curl -X POST http://localhost:8080/reset
echo ""
print_success "Issue resolved!"
echo ""
print_info "The alert should clear in Prometheus shortly"
pause

# Step 8: Trigger second incident (learning)
print_step 8 "Demonstrate Learning"
print_info "Triggering the same type of incident again..."
echo ""
echo "This time, watch for:"
echo "  • Agent finds similar past incident"
echo "  • Higher confidence score"
echo "  • Faster response"
pause

curl -X POST http://localhost:8080/trigger/errors
echo ""
print_success "Errors triggered again!"
print_info "Waiting for agent to process (30 seconds)..."
sleep 30

echo ""
print_info "Checking logs for learning indicators..."
docker-compose logs --tail=50 ai-agent | grep -i "similar\|confidence" || echo "Processing..."
pause

curl -X POST http://localhost:8080/reset
echo ""
print_success "Second incident resolved"
pause

# Step 9: View historical data
print_step 9 "View Historical Incidents"
print_info "Viewing stored incidents..."
./scripts/view_incidents.sh 5
pause

# Step 10: Proactive monitoring
print_step 10 "Proactive Monitoring Demo"
print_info "Creating gradual memory degradation..."
echo ""
echo "This will take a few minutes. The AI agent's proactive monitoring"
echo "should detect the trend and generate a recommendation BEFORE an alert fires."
echo ""
print_warning "Skip this? (y/N):"
read -n 1 -r
echo

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    print_info "Allocating memory gradually..."
    for i in {1..3}; do
        echo "Memory leak $i/3..."
        curl -s -X POST http://localhost:8080/trigger/memory-leak > /dev/null
        echo ""
        sleep 30
    done
    
    print_success "Memory degradation complete"
    print_info "Check Approval UI -> Proactive Recommendations for suggestions"
    pause
    
    curl -X POST http://localhost:8080/reset
    echo ""
fi

# Step 11: Multi-step resolution
print_step 11 "Multi-Step Resolution Demo"
print_info "Triggering complex scenario with multiple issues..."
curl -X POST http://localhost:8080/trigger/errors
sleep 2
curl -X POST http://localhost:8080/trigger/slow-response
echo ""
print_success "Multiple issues triggered!"
echo ""
print_info "The agent will execute multiple diagnostic and remediation steps"
print_warning "Watch logs for multi-step execution (30 seconds)..."
sleep 30

docker-compose logs --tail=100 ai-agent | grep -i "step\|multi" || echo "Processing..."
pause

curl -X POST http://localhost:8080/reset
echo ""

# Final summary
print_step "DEMO COMPLETE" "Summary"
echo ""
echo -e "${GREEN}✅ Demo completed successfully!${NC}"
echo ""
echo "You've seen:"
echo "  ✅ Alert detection and response"
echo "  ✅ Runbook selection with confidence scoring"
echo "  ✅ Learning from historical incidents"
echo "  ✅ Natural language explanations"
echo "  ✅ Proactive monitoring and recommendations"
echo "  ✅ Multi-step resolution"
echo ""
echo "Next steps:"
echo "  • Explore the Approval UI: http://localhost:8501"
echo "  • View Grafana dashboards: http://localhost:3000"
echo "  • Review TESTING.md for more scenarios"
echo "  • Customize runbooks in runbooks/library/"
echo "  • Add custom alerts in prometheus/alert.rules.yml"
echo ""
echo "Useful commands:"
echo "  • Trigger incidents:  ./scripts/trigger_incidents.sh"
echo "  • Monitor agent:      ./scripts/monitor_agent.sh"
echo "  • Check health:       ./scripts/check_health.sh"
echo "  • View incidents:     ./scripts/view_incidents.sh"
echo ""
print_success "Thank you for trying the AI SRE PoC! 🚀"
echo ""

