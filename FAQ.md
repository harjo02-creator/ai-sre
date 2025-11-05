# Frequently Asked Questions (FAQ)

## General Questions

### What is this project?

This is a Proof of Concept (PoC) AI-powered Site Reliability Engineering (SRE) system. It demonstrates how AI can autonomously respond to infrastructure incidents, learn from past experiences, and provide proactive recommendations.

### Is this production-ready?

No, this is a PoC designed for demonstration, learning, and experimentation. For production use, you would need to add:
- Authentication and authorization
- High availability
- Security hardening
- Persistent storage
- Comprehensive error handling
- Audit logging

### What AI model does it use?

Claude 3.5 Sonnet from Anthropic via their API.

### Can I use a different LLM?

Yes! The agent code is designed to be model-agnostic. You could swap Claude for:
- OpenAI GPT-4
- Local models via Ollama
- Azure OpenAI
- Other LangChain-supported models

### How much does it cost to run?

Costs depend on:
- **Anthropic API**: ~$0.003-0.015 per API call (varies by usage)
- **Infrastructure**: Free (runs locally with Docker)
- **Typical usage**: ~$1-5/day for testing

### Can I run this without an API key?

No, the AI agent requires an Anthropic API key. However, you could modify it to use a local LLM.

---

## Setup & Installation

### What are the system requirements?

- **OS**: Windows, macOS, or Linux
- **RAM**: 4GB+ available
- **Disk**: 10GB+ free space
- **Software**: Docker, Docker Compose
- **Network**: Internet access for pulling images

### Setup fails with "API key not set"

Edit your `.env` file and add your Anthropic API key:
```bash
ANTHROPIC_API_KEY=your_actual_key_here
```

### Docker Compose fails to start services

Common causes:
1. **Port conflicts**: Another service using 3000, 8080, 8501, etc.
   - Solution: Stop conflicting services or change ports in docker-compose.yml

2. **Insufficient resources**: Docker needs more RAM
   - Solution: Increase Docker Desktop memory allocation

3. **Old images**: Cached images causing issues
   - Solution: `docker-compose down -v && docker-compose build --no-cache`

### Services start but are not healthy

Wait 30-60 seconds for initialization. If still unhealthy:
```bash
# Check specific service logs
docker-compose logs [service-name]

# Restart specific service
docker-compose restart [service-name]
```

---

## Usage Questions

### How do I trigger a test incident?

```bash
# Option 1: Using script (interactive menu)
./scripts/trigger_incidents.sh

# Option 2: Direct curl command
curl -X POST http://localhost:8080/trigger/errors

# Option 3: Using Makefile
make trigger-error
```

### The agent received the alert but did nothing

Check:
1. **API key is valid**: `docker-compose exec ai-agent env | grep ANTHROPIC`
2. **Agent logs**: `docker-compose logs ai-agent`
3. **Runbook executor is running**: `docker-compose ps runbook-executor`
4. **ChromaDB is accessible**: `curl http://localhost:8000/api/v1/heartbeat`

### How do I see what the agent is thinking?

```bash
# Enable debug logging in .env
LOG_LEVEL=DEBUG

# Restart agent
docker-compose restart ai-agent

# Watch logs
docker-compose logs -f ai-agent
```

### Where are incidents stored?

In ChromaDB vector database. View them:
```bash
./scripts/view_incidents.sh
# or
curl http://localhost:8002/incidents
```

### How do I add a custom runbook?

1. Create YAML file in `runbooks/library/`:
```yaml
id: my-custom-runbook
name: My Custom Action
description: What it does
risk_level: low
requires_approval: false
type: shell
parameters:
  - name: param1
    required: true
steps:
  - name: step1
    action: echo "Hello"
    timeout: 10
```

2. Restart executor:
```bash
docker-compose restart runbook-executor
```

### How do I add a custom alert?

Edit `prometheus/alert.rules.yml`:
```yaml
- alert: MyCustomAlert
  expr: my_metric > threshold
  for: 1m
  labels:
    severity: warning
  annotations:
    description: "My alert description"
    runbook_hint: "my-custom-runbook"
```

Reload Prometheus:
```bash
curl -X POST http://localhost:9090/-/reload
```

---

## Monitoring & Observability

### How do I access Grafana?

Open http://localhost:3000
- Username: `admin`
- Password: `admin`

### Prometheus shows no data

1. Check targets: http://localhost:9090/targets
2. All should be "UP"
3. If down, check service logs

### Grafana dashboards are empty

1. Wait 2-3 minutes for data to accumulate
2. Check Prometheus datasource is configured
3. Verify time range in dashboard (last 15 minutes)

### How do I export metrics?

```bash
# Prometheus metrics
curl http://localhost:9090/api/v1/query?query=up

# Agent metrics
curl http://localhost:8002/metrics

# Sample app metrics
curl http://localhost:8080/metrics
```

---

## AI & Learning

### How does the AI learn?

1. Every incident is stored in ChromaDB with embeddings
2. When new alerts arrive, agent searches for similar past incidents
3. Confidence scores incorporate historical success rates
4. Better decisions made over time based on outcomes

### How long until it "learns"?

- **Immediate context**: Similar incidents found after 1-2 occurrences
- **Confidence improvement**: Noticeable after 3-5 similar incidents
- **Proactive recommendations**: After ~10 incidents and trend data

### Can I reset the learning?

```bash
# Nuclear option - deletes all data
docker-compose down -v

# Or restart ChromaDB
docker-compose restart chromadb
```

### Does it learn from failed runbooks?

Yes! Failed executions lower confidence scores for that runbook-alert pair, making the agent less likely to use it again.

### How is confidence calculated?

```
confidence = (0.5 × success_rate) + 
             (0.3 × recency_weight) + 
             (0.2 × context_similarity)
```

Where:
- **success_rate**: Historical success of this runbook for this alert
- **recency_weight**: Exponential decay favoring recent successes
- **context_similarity**: How similar current incident is to past uses

---

## Troubleshooting

### "Connection refused" errors

Service not ready yet. Wait 30 seconds and retry. Check:
```bash
docker-compose ps
./scripts/check_health.sh
```

### Agent logs show "API rate limit exceeded"

You've hit Anthropic's rate limit. Options:
1. Wait a few minutes
2. Reduce alert frequency
3. Upgrade API plan

### ChromaDB connection errors

```bash
# Check if running
docker-compose ps chromadb

# Restart
docker-compose restart chromadb ai-agent

# Check logs
docker-compose logs chromadb
```

### High memory usage

Normal for vector database and AI operations. If problematic:
1. Increase Docker memory limit
2. Reduce number of stored incidents
3. Stop unused services

### Runbook execution fails

Check executor logs:
```bash
docker-compose logs runbook-executor
```

Common issues:
- **Docker socket not mounted**: Check docker-compose.yml volumes
- **Permissions**: Executor needs access to Docker socket
- **Timeout**: Increase timeout in runbook YAML

### Alerts not firing

1. Check Prometheus rules: http://localhost:9090/rules
2. Verify rules syntax in `prometheus/alert.rules.yml`
3. Reload Prometheus: `curl -X POST http://localhost:9090/-/reload`
4. Trigger condition: Ensure metric values meet threshold

---

## Development

### How do I modify the agent code?

1. Edit files in `agent/`
2. Restart agent: `docker-compose restart ai-agent`
3. For hot reload, use docker-compose.override.yml

### How do I add debug breakpoints?

Use docker-compose.override.yml:
```yaml
services:
  ai-agent:
    command: python -m debugpy --listen 0.0.0.0:5678 main.py
    ports:
      - "5678:5678"
```

Then connect with VS Code or PyCharm.

### How do I run tests?

```bash
# Health checks
make test

# End-to-end test
./scripts/demo.sh

# Manual scenarios
see TESTING.md
```

### Can I contribute?

Yes! See CONTRIBUTING.md for guidelines.

---

## Performance

### How fast does it respond?

Typical timeline:
- Alert detection: 30 seconds
- Agent decision: 10-30 seconds  
- Runbook execution: 10-60 seconds
- **Total**: < 2 minutes

### Can it handle multiple alerts simultaneously?

Currently processes alerts sequentially. For concurrent processing, you'd need:
- Message queue (Kafka, RabbitMQ)
- Multiple agent instances
- Load balancer

### What's the maximum scale?

PoC limitations:
- Single instance of each service
- In-memory approval storage
- No horizontal scaling

For production scale, see TODO.md for enhancements.

---

## Integration

### Can I integrate with Slack?

Not built-in, but you can add it:
1. Modify `agent/tools.py` to add Slack client
2. Send notifications on incidents
3. Receive approvals via Slack commands

### Can I use with real Kubernetes?

Yes! The Kubernetes runbooks will work if:
1. Agent has kubeconfig access
2. RBAC permissions configured
3. Kubernetes context set

### Can I monitor real applications?

Yes! Point Prometheus at your app's metrics endpoint:
1. Edit `prometheus/prometheus.yml`
2. Add scrape target
3. Create appropriate alert rules

### Can I use with AWS/GCP/Azure?

Yes, you can add runbooks for cloud providers:
1. Install cloud CLI in executor container
2. Create YAML runbooks with cloud commands
3. Configure credentials

---

## Data & Privacy

### Where is data stored?

- **Incidents**: ChromaDB (in Docker volume)
- **Metrics**: Prometheus (in Docker volume)
- **Approvals**: In-memory (lost on restart)
- **Logs**: Docker logs

### Is data encrypted?

No encryption in PoC. For production:
- Use encrypted volumes
- Enable TLS/mTLS
- Encrypt data at rest

### Can I export all data?

```bash
# Export incidents
./scripts/view_incidents.sh > incidents.txt

# Export metrics
curl http://localhost:9090/api/v1/query?query=up > metrics.json

# Backup volumes
docker-compose down
docker run --rm -v ai-sre_chromadb-data:/data -v $(pwd):/backup ubuntu tar czf /backup/chromadb-backup.tar.gz /data
```

---

## Production Considerations

### What needs to be added for production?

See TODO.md, but critically:
- Authentication (OAuth, JWT)
- Authorization (RBAC)
- Secrets management (Vault)
- High availability
- Monitoring of the monitor
- Audit logging
- Disaster recovery
- Security scanning

### How do I secure this?

Minimum steps:
1. Add API authentication
2. Use HTTPS/TLS everywhere
3. Implement RBAC
4. Move secrets to vault
5. Network segmentation
6. Regular security audits

### Can I deploy to Kubernetes?

Yes, you'd need to:
1. Create Kubernetes manifests
2. Use Helm chart
3. Configure ingress
4. Set up persistent volumes
5. Implement proper security

See TODO.md for Kubernetes operator plan.

---

## Getting Help

### Where can I find more information?

- **Quick Start**: QUICKSTART.md
- **Architecture**: ARCHITECTURE.md
- **Testing**: TESTING.md
- **Contributing**: CONTRIBUTING.md
- **Troubleshooting**: This FAQ

### Something is broken, what do I do?

1. Check logs: `docker-compose logs [service]`
2. Run health check: `./scripts/check_health.sh`
3. Review documentation
4. Check GitHub issues (if applicable)

### How do I report a bug?

1. Run verification: `./scripts/verify_setup.sh`
2. Collect logs: `docker-compose logs > logs.txt`
3. Document steps to reproduce
4. Check TODO.md to see if it's a known limitation

---

## Miscellaneous

### Why Claude and not GPT-4?

Personal preference for this PoC. The architecture supports any LangChain-compatible LLM.

### Can I use this commercially?

Check the LICENSE file and third-party licenses. The code is MIT licensed, but you'll need your own API keys and must comply with service provider terms.

### How long did this take to build?

This PoC represents a complete, production-quality architecture built from scratch with all documentation and tooling.

### What's next for this project?

See TODO.md for roadmap. Key areas:
- Production hardening
- Advanced learning algorithms
- Multi-cloud support
- Enhanced security
- Community contributions

---

**Still have questions? Check the other documentation files or explore the code!**

