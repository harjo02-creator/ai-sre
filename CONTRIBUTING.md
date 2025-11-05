# Contributing to AI SRE PoC

Thank you for your interest in contributing! This is a proof of concept project, but we welcome improvements and extensions.

## Getting Started

1. **Fork the repository**
2. **Set up development environment**
   ```bash
   make setup
   ```
3. **Make your changes**
4. **Test your changes**
   ```bash
   make test
   ```

## Development Workflow

### Local Development

Use the override file for development:

```bash
cp docker-compose.override.yml.example docker-compose.override.yml
# Edit to enable hot reload and debug mode
docker-compose up -d
```

### Code Style

**Python**:
- Follow PEP 8
- Use type hints where possible
- Add docstrings to functions
- Keep functions focused and small

**YAML**:
- Use 2-space indentation
- Keep runbooks well-documented
- Include all required fields

### Testing Changes

#### Test AI Agent Changes
```bash
# Restart with new code
docker-compose restart ai-agent

# Trigger test incident
make trigger-error

# Watch logs
make logs-agent
```

#### Test Runbook Changes
```bash
# Restart executor
docker-compose restart runbook-executor

# List runbooks
curl http://localhost:8001/runbooks

# Test execution
curl -X POST http://localhost:8001/execute \
  -H "Content-Type: application/json" \
  -d '{"runbook_id":"check-logs","parameters":{"service_name":"sample-app"}}'
```

#### Test Sample App Changes
```bash
docker-compose restart sample-app
curl http://localhost:8080/health
```

## Areas for Contribution

### 1. New Runbooks

Add runbooks in `runbooks/library/`:

```yaml
id: my-new-runbook
name: My New Runbook
description: Does something useful
risk_level: low|medium|high
requires_approval: true|false
type: shell|kubernetes
category: diagnostic|remediation
parameters:
  - name: param1
    required: true
steps:
  - name: step1
    action: command here
    timeout: 30
```

### 2. Enhanced AI Agent

Areas to improve:
- Better confidence scoring algorithms
- More sophisticated multi-step planning
- Improved root cause analysis
- Additional tool integrations
- Better error handling

### 3. Additional Metrics

Add metrics to:
- `sample-app/app.py` - Application metrics
- `agent/main.py` - Agent metrics
- `runbooks/executor/executor.py` - Executor metrics

### 4. Better Dashboards

Enhance Grafana dashboards in `grafana/dashboards/`:
- More detailed visualizations
- Custom queries
- Better layout

### 5. Alert Rules

Add alert rules in `prometheus/alert.rules.yml`:
- New alert conditions
- Better thresholds
- More context in annotations

### 6. UI Improvements

Enhance the Approval UI:
- Better visualization
- More interactive features
- Real-time updates
- Better filtering

### 7. Documentation

- Add examples
- Improve clarity
- Add diagrams
- Fix typos

## Submitting Changes

1. **Create a branch**
   ```bash
   git checkout -b feature/my-feature
   ```

2. **Make changes and commit**
   ```bash
   git add .
   git commit -m "Add: description of changes"
   ```

3. **Test thoroughly**
   ```bash
   make test
   make demo
   ```

4. **Push and create PR**
   ```bash
   git push origin feature/my-feature
   ```

## Commit Message Format

Use clear, descriptive commit messages:

- `Add: new runbook for disk cleanup`
- `Fix: confidence scoring calculation`
- `Update: documentation for setup process`
- `Refactor: agent decision logic`
- `Test: add scenario for memory leak`

## Code Review Process

- All changes should be reviewed
- Ensure tests pass
- Update documentation
- Follow existing patterns
- Keep changes focused

## Debugging Tips

### View Agent Decision Process
```bash
# Enable debug logging
# In .env: LOG_LEVEL=DEBUG
docker-compose restart ai-agent
make logs-agent
```

### Inspect ChromaDB Data
```bash
docker-compose exec ai-agent python
>>> import chromadb
>>> client = chromadb.HttpClient(host='chromadb', port=8000)
>>> collection = client.get_collection('incidents')
>>> collection.count()
>>> collection.peek()
```

### Test Prometheus Queries
```bash
# Direct query
curl -G http://localhost:9090/api/v1/query \
  --data-urlencode 'query=up{job="sample-app"}'
```

### Check Alertmanager
```bash
# View current alerts
curl http://localhost:9093/api/v1/alerts
```

## Common Issues

### Services won't start
```bash
# Check Docker resources
docker system df

# Clean and restart
make clean-all
make setup
```

### Agent not responding
```bash
# Check API key
docker-compose exec ai-agent env | grep ANTHROPIC

# Check logs
make logs-agent

# Restart
docker-compose restart ai-agent
```

### Runbooks failing
```bash
# Check executor logs
make logs-executor

# Test runbook manually
curl http://localhost:8001/runbooks/check-logs
```

## Questions?

- Review existing code and documentation
- Check ARCHITECTURE.md for system design
- Look at TESTING.md for examples
- Open an issue for discussion

## License

This is a proof of concept project for demonstration purposes.

## Thank You!

Your contributions help make this project better for everyone!

