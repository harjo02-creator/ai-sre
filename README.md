# AI SRE - Proof of Concept

An intelligent Site Reliability Engineering (SRE) system powered by AI that autonomously responds to alerts, executes runbooks, learns from outcomes, and provides proactive recommendations.

## 🎯 Features

### Core Capabilities
- **Autonomous Alert Response**: AI agent receives Prometheus alerts and responds automatically
- **Intelligent Runbook Selection**: Uses historical data and confidence scores to select appropriate runbooks
- **Human-in-the-Loop**: Approval interface for high-risk actions
- **Multi-Step Resolution**: Executes complex remediation workflows with conditional logic
- **Root Cause Analysis**: Automatically analyzes incidents to determine root causes
- **Proactive Monitoring**: Detects trends and makes recommendations before issues occur

### Learning & Intelligence
- **Historical Learning**: Stores all incidents in vector database for semantic search
- **Reinforcement Learning**: Tracks success rates and adjusts confidence scores over time
- **Context-Aware Decision Making**: Uses similar past incidents to inform current decisions
- **Natural Language Explanations**: Generates human-readable explanations for all actions

## 🏗️ Architecture

```
┌─────────────────┐     ┌──────────────┐     ┌────────────────┐
│   Sample App    │────▶│  Prometheus  │────▶│  Alertmanager  │
└─────────────────┘     └──────────────┘     └────────┬───────┘
                                                       │
                                                       ▼
┌─────────────────┐     ┌──────────────┐     ┌────────────────┐
│   Approval UI   │◀───▶│  AI Agent    │◀───▶│    ChromaDB    │
└─────────────────┘     └──────┬───────┘     └────────────────┘
                               │
                               ▼
                        ┌──────────────┐
                        │   Runbook    │
                        │   Executor   │
                        └──────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Anthropic API key (Claude)
- At least 4GB RAM available for containers

### Setup

1. **Clone or navigate to the repository**
   ```bash
   cd "AI SRE"
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   ```

3. **Edit `.env` and add your Anthropic API key**
   ```bash
   # Open .env in your editor
   ANTHROPIC_API_KEY=your_actual_api_key_here
   ```

4. **Start all services**
   ```bash
   docker-compose up -d
   ```

5. **Wait for services to initialize** (30-60 seconds)
   ```bash
   docker-compose logs -f ai-agent
   # Wait until you see "AI Agent started successfully"
   # Press Ctrl+C to exit logs
   ```

6. **Access the interfaces**
   - Approval UI: http://localhost:8501
   - Grafana: http://localhost:3000 (admin/admin)
   - Prometheus: http://localhost:9090
   - Sample App: http://localhost:8080

## 📊 Testing the System

### Trigger a Test Incident

1. **Cause high error rate**
   ```bash
   curl -X POST http://localhost:8080/trigger/errors
   ```

2. **Watch the AI agent respond**
   - Check logs: `docker-compose logs -f ai-agent`
   - Monitor Grafana dashboards
   - Review approval requests in UI

3. **Reset the issue**
   ```bash
   curl -X POST http://localhost:8080/reset
   ```

### Available Test Scenarios

```bash
# High CPU usage
curl -X POST http://localhost:8080/trigger/high-cpu

# Memory leak
curl -X POST http://localhost:8080/trigger/memory-leak

# Slow response times
curl -X POST http://localhost:8080/trigger/slow-response

# Server errors
curl -X POST http://localhost:8080/trigger/errors

# Check status
curl http://localhost:8080/status

# Reset all issues
curl -X POST http://localhost:8080/reset
```

## 📚 Components

### Sample Application (`sample-app/`)
- FastAPI application with Prometheus metrics
- Endpoints to simulate various issues
- Instrumented with error rates, response times, memory, CPU metrics

### AI Agent (`agent/`)
- Built with LangChain and Claude (Anthropic)
- Receives alerts from Alertmanager
- Performs:
  - Alert analysis
  - Historical incident search
  - Confidence score calculation
  - Runbook selection
  - Multi-step execution
  - Root cause analysis
  - Proactive monitoring

### Runbook Executor (`runbooks/executor/`)
- Executes runbooks defined in YAML
- Supports shell commands and Kubernetes operations
- Sandboxed execution with timeouts
- Rollback capabilities

### Runbook Library (`runbooks/library/`)
Pre-defined runbooks:
- **Shell Operations**: restart_service, check_logs, check_disk_space, clear_cache
- **Kubernetes Operations**: scale_deployment, restart_pods, check_pod_status

### Approval UI (`approval-ui/`)
- Streamlit-based interface
- Review and approve/reject agent actions
- View proactive recommendations
- Approval history and statistics

### Observability Stack
- **Prometheus**: Metrics collection and alerting
- **Grafana**: Dashboards for system health and agent activity
- **Alertmanager**: Alert routing to AI agent

### Vector Database
- **ChromaDB**: Stores incident history, runbook scores, root causes
- Enables semantic search for similar past incidents

## 🎓 How It Works

### Alert Response Flow

1. **Alert Triggers**: Prometheus detects an issue and fires an alert
2. **Alert Routing**: Alertmanager sends webhook to AI agent
3. **Context Gathering**: Agent queries Prometheus for current metrics
4. **Historical Analysis**: Searches vector DB for similar past incidents
5. **Runbook Selection**: Calculates confidence scores for available runbooks
6. **Explanation Generation**: Creates natural language explanation of decision
7. **Approval Check**: Requests human approval if needed (high risk or low confidence)
8. **Multi-Step Execution**: Executes runbooks with conditional logic
9. **Verification**: Checks if metrics returned to normal
10. **Root Cause Analysis**: Generates analysis of why incident occurred
11. **Storage**: Stores incident data for future learning

### Learning Mechanism

The agent learns through:

1. **Vector Similarity**: Finds similar past incidents using embeddings
2. **Success Tracking**: Records whether each runbook execution succeeded
3. **Confidence Scoring**: Combines success rate, recency, and context similarity
   ```
   confidence = (0.5 × success_rate) + (0.3 × recency_weight) + (0.2 × context_similarity)
   ```
4. **Automatic Approval**: High-confidence + low-risk actions execute automatically
5. **Trend Analysis**: Background job analyzes metrics for proactive recommendations

## 📈 Dashboards

### System Health Dashboard
- Request rates and error rates
- Response time percentiles
- Memory and CPU usage
- Service health status

### Agent Activity Dashboard
- Alerts received by severity
- Runbook executions by status
- Success rate over time
- Average resolution time
- Approval request statistics

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ANTHROPIC_API_KEY` | Claude API key (required) | - |
| `PROMETHEUS_URL` | Prometheus endpoint | `http://prometheus:9090` |
| `CHROMADB_HOST` | ChromaDB endpoint | `http://chromadb:8000` |
| `CONFIDENCE_THRESHOLD` | Min confidence for auto-execution | `0.7` |
| `LOG_LEVEL` | Logging level | `INFO` |

### Runbook Configuration

Create custom runbooks in `runbooks/library/` using YAML:

```yaml
id: my-runbook
name: My Custom Runbook
description: Does something useful
risk_level: low|medium|high
requires_approval: true|false
type: shell|kubernetes
parameters:
  - name: param_name
    required: true
    default: value
steps:
  - name: step_name
    action: command or k8s action
    timeout: 30
```

## 🐛 Troubleshooting

### Check Service Health
```bash
# View all container status
docker-compose ps

# Check specific service logs
docker-compose logs ai-agent
docker-compose logs runbook-executor
docker-compose logs sample-app

# Restart specific service
docker-compose restart ai-agent
```

### Common Issues

**Agent not responding to alerts**
- Check `ANTHROPIC_API_KEY` is set correctly in `.env`
- Verify agent logs: `docker-compose logs ai-agent`
- Check Prometheus alerts are firing: http://localhost:9090/alerts

**Runbooks not executing**
- Check runbook executor logs: `docker-compose logs runbook-executor`
- Verify runbook YAML syntax
- Ensure Docker socket is mounted (for shell commands)

**No historical data**
- System needs time to accumulate incidents
- Manually trigger several test scenarios
- Check ChromaDB: http://localhost:8000

## 📊 Metrics

The AI agent exposes Prometheus metrics:

- `agent_alerts_received_total`: Alerts received by severity
- `agent_runbook_executions_total`: Runbook executions by status
- `agent_resolution_time_seconds`: Time to resolve incidents
- `agent_approval_requests_total`: Approval requests by status
- `agent_confidence_score`: Confidence scores per runbook
- `agent_proactive_recommendations_total`: Proactive recommendations by type

## 🔮 Future Enhancements

- Slack/Teams integration for notifications
- Multi-cloud support (AWS, GCP, Azure)
- Enhanced Kubernetes integration
- Federated learning across multiple clusters
- Natural language interface for querying incidents
- Automated runbook generation
- Integration with incident management tools (PagerDuty, Opsgenie)

## 🧪 Development

### Project Structure
```
AI SRE/
├── agent/              # AI agent service
├── runbooks/
│   ├── executor/       # Runbook execution service
│   └── library/        # Runbook definitions
├── sample-app/         # Test application
├── approval-ui/        # Approval interface
├── prometheus/         # Prometheus config
├── grafana/           # Grafana dashboards
├── alertmanager/      # Alertmanager config
└── docker-compose.yml
```

### Adding New Runbooks

1. Create YAML file in `runbooks/library/`
2. Define parameters and steps
3. Restart runbook-executor: `docker-compose restart runbook-executor`
4. Test with agent

### Extending the Agent

The agent is built with LangChain and can be extended with:
- New tools (add to `agent/tools.py`)
- Custom prompts (modify `agent/main.py`)
- Additional learning algorithms (enhance confidence scoring)

## 📝 License

This is a proof of concept for demonstration purposes.

## 🤝 Contributing

This is a PoC project. Feel free to fork and customize for your needs.

## ⚠️ Important Notes

- This is a **proof of concept** - not production-ready
- Always review AI decisions before deploying to production
- Requires valid Anthropic API key (costs may apply)
- Docker socket access required for some runbooks
- Kubernetes runbooks require cluster access

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review container logs
3. Verify configuration

## 🎯 Success Criteria

You'll know the system is working when:
- ✅ Alerts trigger in Prometheus
- ✅ AI agent receives and processes alerts
- ✅ Runbooks execute successfully
- ✅ Incidents are stored in ChromaDB
- ✅ Approval UI shows requests
- ✅ Grafana dashboards display metrics
- ✅ Proactive recommendations appear over time

Enjoy your AI SRE agent! 🚀

---
*Last verified: January 2026*

