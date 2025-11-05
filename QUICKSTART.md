# Quick Start Guide

Get up and running with the AI SRE PoC in 5 minutes.

## Prerequisites

- Docker and Docker Compose installed
- Anthropic API key ([get one here](https://console.anthropic.com/))
- 4GB+ RAM available

## Installation

### Option 1: Automated Setup (Recommended)

```bash
# Make setup script executable
chmod +x setup.sh

# Run setup
./setup.sh
```

The script will:
- Check prerequisites
- Create .env file
- Prompt for API key
- Build and start all services
- Verify health

### Option 2: Manual Setup

```bash
# 1. Create environment file
cp .env.example .env

# 2. Edit .env and add your API key
# ANTHROPIC_API_KEY=your_key_here

# 3. Start services
docker-compose up -d --build

# 4. Wait for services (30-60 seconds)
docker-compose logs -f ai-agent
# Wait for "AI Agent started successfully"
```

## Access Points

Once running, access these URLs:

| Service | URL | Credentials |
|---------|-----|-------------|
| **Approval UI** | http://localhost:8501 | None |
| **Grafana** | http://localhost:3000 | admin / admin |
| **Prometheus** | http://localhost:9090 | None |
| **Sample App** | http://localhost:8080 | None |

## First Test

### 1. Trigger an Incident

```bash
curl -X POST http://localhost:8080/trigger/errors
```

### 2. Watch the AI Respond

```bash
docker-compose logs -f ai-agent
```

You should see:
- Alert received
- Similar incidents searched
- Runbook selected with confidence score
- Explanation generated
- Runbook executed

### 3. View in Dashboards

**Grafana**: http://localhost:3000
- Navigate to "AI Agent Activity" dashboard
- See real-time metrics

**Approval UI**: http://localhost:8501
- Check "Pending Approvals" (if approval was needed)
- View "Approval History"

### 4. Check Prometheus

**Prometheus**: http://localhost:9090/alerts
- See the HighErrorRate alert
- Watch it resolve

### 5. Reset

```bash
curl -X POST http://localhost:8080/reset
```

## Common Test Scenarios

### High Error Rate
```bash
curl -X POST http://localhost:8080/trigger/errors
# Wait 2 minutes
curl -X POST http://localhost:8080/reset
```

### Memory Leak
```bash
curl -X POST http://localhost:8080/trigger/memory-leak
curl -X POST http://localhost:8080/trigger/memory-leak
# Wait 2 minutes
curl -X POST http://localhost:8080/reset
```

### Slow Response
```bash
curl -X POST http://localhost:8080/trigger/slow-response
# Wait 1 minute
curl -X POST http://localhost:8080/reset
```

### High CPU
```bash
curl -X POST http://localhost:8080/trigger/high-cpu
# Wait 1 minute
curl -X POST http://localhost:8080/reset
```

## Verify Learning

Run the same incident type 3 times:

```bash
for i in {1..3}; do
  echo "Incident $i"
  curl -X POST http://localhost:8080/trigger/errors
  sleep 120
  curl -X POST http://localhost:8080/reset
  sleep 30
done
```

Watch the agent logs - you should see:
- First time: Moderate confidence (~0.5)
- Second time: Higher confidence, mentions similar incidents
- Third time: Even higher confidence, more context

## Explore Features

### 1. View Historical Incidents

```bash
curl http://localhost:8002/incidents | jq
```

### 2. List Available Runbooks

```bash
curl http://localhost:8001/runbooks | jq
```

### 3. Check Service Health

```bash
curl http://localhost:8080/health  # Sample app
curl http://localhost:8002/health  # AI agent
curl http://localhost:8001/health  # Runbook executor
```

### 4. View Metrics

```bash
curl http://localhost:8002/metrics  # AI agent metrics
curl http://localhost:8001/metrics  # Runbook executor metrics
curl http://localhost:8080/metrics  # Sample app metrics
```

## Dashboard Tour

### Grafana Dashboards

1. **System Health - Sample App**
   - Request rates
   - Error rates
   - Response times
   - Memory usage

2. **AI Agent Activity**
   - Alerts received
   - Runbook executions
   - Success rates
   - Resolution times

### Approval UI Pages

1. **Pending Approvals**
   - Active requests
   - Alert details
   - AI reasoning
   - Approve/reject buttons

2. **Proactive Recommendations**
   - Trend-based alerts
   - Prevention suggestions
   - Priority filtering

3. **Approval History**
   - Past decisions
   - Statistics
   - Trends

4. **System Status**
   - Service health
   - Quick links

## Troubleshooting

### Services won't start

```bash
# Check Docker resources
docker system df

# Clean up if needed
docker system prune

# Restart
docker-compose restart
```

### Agent not responding

```bash
# Check API key
docker-compose exec ai-agent env | grep ANTHROPIC

# View logs
docker-compose logs ai-agent

# Restart agent
docker-compose restart ai-agent
```

### Alerts not firing

```bash
# Check Prometheus
open http://localhost:9090/alerts

# Check Alertmanager
open http://localhost:9093

# Verify sample app
curl http://localhost:8080/status
```

### No similar incidents found

This is normal for first few incidents. The system needs to accumulate history.

## Next Steps

1. **Read the full docs**
   - [README.md](README.md) - Complete overview
   - [TESTING.md](TESTING.md) - Comprehensive testing
   - [ARCHITECTURE.md](ARCHITECTURE.md) - System design

2. **Customize runbooks**
   - Edit files in `runbooks/library/`
   - Create new YAML files
   - Restart runbook-executor

3. **Add custom alerts**
   - Edit `prometheus/alert.rules.yml`
   - Reload Prometheus config

4. **Explore the code**
   - Agent logic: `agent/main.py`
   - Tools: `agent/tools.py`
   - Executor: `runbooks/executor/executor.py`

5. **Monitor learning**
   - Watch confidence scores increase
   - See root cause analyses
   - Track proactive recommendations

## Useful Commands

```bash
# View all logs
docker-compose logs -f

# View specific service
docker-compose logs -f ai-agent

# Restart everything
docker-compose restart

# Stop everything
docker-compose stop

# Remove everything
docker-compose down -v

# Rebuild and restart
docker-compose up -d --build

# Check status
docker-compose ps
```

## Support

If you encounter issues:

1. Check logs: `docker-compose logs [service]`
2. Verify health endpoints
3. Review environment variables
4. See TESTING.md for detailed scenarios
5. Check ARCHITECTURE.md for system details

## Demo Script

For a quick demo:

```bash
# 1. Open these in browser tabs
open http://localhost:8501  # Approval UI
open http://localhost:3000  # Grafana
open http://localhost:9090  # Prometheus

# 2. Trigger incident
curl -X POST http://localhost:8080/trigger/errors

# 3. Show logs in terminal
docker-compose logs -f ai-agent

# 4. Point out:
# - Alert firing in Prometheus
# - Agent processing in logs
# - Metrics in Grafana
# - Approval request in UI (if any)

# 5. Reset
curl -X POST http://localhost:8080/reset
```

Enjoy exploring your AI SRE agent! 🚀

