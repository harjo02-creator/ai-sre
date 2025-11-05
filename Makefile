# Makefile for AI SRE PoC
# Provides convenient shortcuts for common operations

.PHONY: help setup start stop restart logs health clean test demo

help:
	@echo "AI SRE PoC - Available Commands"
	@echo "================================"
	@echo ""
	@echo "Setup & Start:"
	@echo "  make setup          - Initial setup (create .env, build, start)"
	@echo "  make start          - Start all services"
	@echo "  make build          - Build all containers"
	@echo "  make restart        - Restart all services"
	@echo ""
	@echo "Monitoring:"
	@echo "  make logs           - View all logs"
	@echo "  make logs-agent     - View AI agent logs"
	@echo "  make logs-executor  - View runbook executor logs"
	@echo "  make health         - Check service health"
	@echo "  make status         - Show container status"
	@echo ""
	@echo "Testing:"
	@echo "  make test           - Run health checks"
	@echo "  make demo           - Run interactive demo"
	@echo "  make trigger-error  - Trigger error incident"
	@echo "  make trigger-memory - Trigger memory leak"
	@echo "  make reset          - Reset all issues"
	@echo ""
	@echo "Data:"
	@echo "  make incidents      - View historical incidents"
	@echo "  make metrics        - View agent metrics"
	@echo ""
	@echo "Cleanup:"
	@echo "  make stop           - Stop all services"
	@echo "  make clean          - Remove containers"
	@echo "  make clean-all      - Remove containers and volumes"
	@echo ""
	@echo "URLs:"
	@echo "  make urls           - Show all service URLs"
	@echo "  make open-grafana   - Open Grafana in browser"
	@echo "  make open-ui        - Open Approval UI in browser"
	@echo ""

setup:
	@echo "Setting up AI SRE environment..."
	@chmod +x setup.sh scripts/*.sh
	@./setup.sh

start:
	@echo "Starting services..."
	@docker-compose up -d

build:
	@echo "Building containers..."
	@docker-compose build

restart:
	@echo "Restarting services..."
	@docker-compose restart

stop:
	@echo "Stopping services..."
	@docker-compose stop

logs:
	@docker-compose logs -f

logs-agent:
	@docker-compose logs -f ai-agent

logs-executor:
	@docker-compose logs -f runbook-executor

logs-sample:
	@docker-compose logs -f sample-app

health:
	@chmod +x scripts/check_health.sh
	@./scripts/check_health.sh

status:
	@docker-compose ps

test:
	@chmod +x scripts/check_health.sh
	@./scripts/check_health.sh

demo:
	@chmod +x scripts/demo.sh
	@./scripts/demo.sh

trigger-error:
	@echo "Triggering high error rate..."
	@curl -X POST http://localhost:8080/trigger/errors
	@echo ""
	@echo "Watch with: make logs-agent"

trigger-memory:
	@echo "Triggering memory leak..."
	@curl -X POST http://localhost:8080/trigger/memory-leak
	@curl -X POST http://localhost:8080/trigger/memory-leak
	@curl -X POST http://localhost:8080/trigger/memory-leak
	@echo ""
	@echo "Watch with: make logs-agent"

trigger-slow:
	@echo "Triggering slow response..."
	@curl -X POST http://localhost:8080/trigger/slow-response
	@echo ""

trigger-cpu:
	@echo "Triggering high CPU..."
	@curl -X POST http://localhost:8080/trigger/high-cpu
	@echo ""

reset:
	@echo "Resetting all issues..."
	@curl -X POST http://localhost:8080/reset
	@echo ""

incidents:
	@chmod +x scripts/view_incidents.sh
	@./scripts/view_incidents.sh

metrics:
	@echo "Agent metrics:"
	@curl -s http://localhost:8002/metrics | grep agent_

clean:
	@echo "Cleaning up containers..."
	@docker-compose down

clean-all:
	@echo "Cleaning up containers and volumes..."
	@docker-compose down -v

urls:
	@echo "Service URLs:"
	@echo "  Approval UI:      http://localhost:8501"
	@echo "  Grafana:          http://localhost:3000 (admin/admin)"
	@echo "  Prometheus:       http://localhost:9090"
	@echo "  Alertmanager:     http://localhost:9093"
	@echo "  Sample App:       http://localhost:8080"
	@echo "  AI Agent:         http://localhost:8002"
	@echo "  Runbook Executor: http://localhost:8001"
	@echo "  ChromaDB:         http://localhost:8000"

open-grafana:
	@open http://localhost:3000 2>/dev/null || xdg-open http://localhost:3000 2>/dev/null || echo "Open http://localhost:3000"

open-ui:
	@open http://localhost:8501 2>/dev/null || xdg-open http://localhost:8501 2>/dev/null || echo "Open http://localhost:8501"

open-prometheus:
	@open http://localhost:9090 2>/dev/null || xdg-open http://localhost:9090 2>/dev/null || echo "Open http://localhost:9090"

open-all:
	@make open-ui
	@make open-grafana
	@make open-prometheus

# Development targets
dev-agent:
	@docker-compose restart ai-agent
	@docker-compose logs -f ai-agent

dev-executor:
	@docker-compose restart runbook-executor
	@docker-compose logs -f runbook-executor

dev-ui:
	@docker-compose restart approval-ui
	@docker-compose logs -f approval-ui

# Debugging targets
shell-agent:
	@docker-compose exec ai-agent /bin/bash

shell-executor:
	@docker-compose exec runbook-executor /bin/bash

shell-sample:
	@docker-compose exec sample-app /bin/bash

# Quick start for demos
quickstart: setup
	@echo ""
	@echo "Services started! Opening interfaces..."
	@sleep 5
	@make open-all
	@echo ""
	@echo "Ready! Run 'make demo' for an interactive demo."

