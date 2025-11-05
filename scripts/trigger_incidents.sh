#!/bin/bash

# Script to trigger various test incidents
# Usage: ./trigger_incidents.sh [scenario]

set -e

SAMPLE_APP_URL="http://localhost:8080"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_header() {
    echo -e "\n${BLUE}=== $1 ===${NC}\n"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check if sample app is accessible
if ! curl -f -s "$SAMPLE_APP_URL/health" > /dev/null 2>&1; then
    print_error "Sample app is not accessible at $SAMPLE_APP_URL"
    exit 1
fi

show_menu() {
    echo -e "${BLUE}AI SRE Incident Simulator${NC}"
    echo ""
    echo "Select a scenario to trigger:"
    echo "  1) High Error Rate (500 errors)"
    echo "  2) High Memory Usage (memory leak)"
    echo "  3) Slow Response Time"
    echo "  4) High CPU Usage"
    echo "  5) Service Down (stop container)"
    echo "  6) Multiple Issues (chaos)"
    echo "  7) Gradual Degradation (memory leak over time)"
    echo "  8) Reset All Issues"
    echo "  9) Show Current Status"
    echo "  0) Exit"
    echo ""
}

trigger_errors() {
    print_header "Triggering High Error Rate"
    curl -X POST "$SAMPLE_APP_URL/trigger/errors"
    echo ""
    print_success "Errors triggered - sample app will return 500 errors"
    print_warning "Alert 'HighErrorRate' should fire in ~30 seconds"
    echo ""
    echo "Monitor with:"
    echo "  docker-compose logs -f ai-agent"
    echo "  open http://localhost:9090/alerts"
}

trigger_memory_leak() {
    print_header "Triggering Memory Leak"
    echo "Allocating memory (3x 50MB)..."
    for i in {1..3}; do
        curl -X POST "$SAMPLE_APP_URL/trigger/memory-leak"
        echo ""
        sleep 1
    done
    print_success "Memory leak triggered - 150MB allocated"
    print_warning "Alert 'HighMemoryUsage' should fire in ~2 minutes"
    echo ""
    echo "Monitor with:"
    echo "  watch -n 5 'curl -s http://localhost:8080/status | jq'"
}

trigger_slow_response() {
    print_header "Triggering Slow Response Times"
    curl -X POST "$SAMPLE_APP_URL/trigger/slow-response"
    echo ""
    print_success "Slow response triggered - requests will take 2-5 seconds"
    print_warning "Alert 'HighResponseTime' should fire in ~1 minute"
    echo ""
    echo "Test with:"
    echo "  time curl http://localhost:8080/"
}

trigger_high_cpu() {
    print_header "Triggering High CPU Usage"
    curl -X POST "$SAMPLE_APP_URL/trigger/high-cpu"
    echo ""
    print_success "High CPU triggered - will burn CPU for 60 seconds"
    print_warning "Alert 'HighCPUUsage' should fire in ~2 minutes"
    echo ""
    echo "Monitor with:"
    echo "  docker stats sample-app"
}

trigger_service_down() {
    print_header "Simulating Service Down"
    print_warning "This will stop the sample-app container"
    read -p "Are you sure? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        docker-compose stop sample-app
        print_success "Sample app stopped"
        print_warning "Alert 'ServiceDown' should fire in ~30 seconds"
        echo ""
        echo "Restart with:"
        echo "  docker-compose start sample-app"
    else
        print_warning "Cancelled"
    fi
}

trigger_chaos() {
    print_header "Triggering Multiple Issues (Chaos Mode)"
    print_warning "This will trigger errors, slow response, and CPU spike"
    
    curl -X POST "$SAMPLE_APP_URL/trigger/errors"
    echo ""
    sleep 1
    
    curl -X POST "$SAMPLE_APP_URL/trigger/slow-response"
    echo ""
    sleep 1
    
    curl -X POST "$SAMPLE_APP_URL/trigger/high-cpu"
    echo ""
    
    print_success "Multiple issues triggered!"
    print_warning "Multiple alerts will fire - watch the AI agent handle them"
    echo ""
    echo "Monitor with:"
    echo "  docker-compose logs -f ai-agent"
}

trigger_gradual_degradation() {
    print_header "Triggering Gradual Memory Degradation"
    print_warning "This will slowly leak memory over 10 minutes"
    echo ""
    
    for i in {1..10}; do
        echo "Leak $i/10..."
        curl -s -X POST "$SAMPLE_APP_URL/trigger/memory-leak" > /dev/null
        echo ""
        
        if [ $i -lt 10 ]; then
            echo "Waiting 60 seconds before next leak..."
            sleep 60
        fi
    done
    
    print_success "Gradual degradation complete"
    print_warning "Watch for proactive recommendations before alerts fire"
}

reset_all() {
    print_header "Resetting All Issues"
    curl -X POST "$SAMPLE_APP_URL/reset"
    echo ""
    print_success "All issues reset"
    echo ""
    show_status
}

show_status() {
    print_header "Current Status"
    curl -s "$SAMPLE_APP_URL/status" | jq '.'
    echo ""
}

# Main logic
if [ $# -eq 0 ]; then
    # Interactive mode
    while true; do
        show_menu
        read -p "Enter choice: " choice
        
        case $choice in
            1) trigger_errors ;;
            2) trigger_memory_leak ;;
            3) trigger_slow_response ;;
            4) trigger_high_cpu ;;
            5) trigger_service_down ;;
            6) trigger_chaos ;;
            7) trigger_gradual_degradation ;;
            8) reset_all ;;
            9) show_status ;;
            0) echo "Goodbye!"; exit 0 ;;
            *) print_error "Invalid choice" ;;
        esac
        
        echo ""
        read -p "Press Enter to continue..."
    done
else
    # Command line mode
    case $1 in
        errors) trigger_errors ;;
        memory) trigger_memory_leak ;;
        slow) trigger_slow_response ;;
        cpu) trigger_high_cpu ;;
        down) trigger_service_down ;;
        chaos) trigger_chaos ;;
        gradual) trigger_gradual_degradation ;;
        reset) reset_all ;;
        status) show_status ;;
        *) 
            echo "Usage: $0 [errors|memory|slow|cpu|down|chaos|gradual|reset|status]"
            exit 1
            ;;
    esac
fi

