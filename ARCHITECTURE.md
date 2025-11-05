# AI SRE Architecture Documentation

## System Overview

The AI SRE system is a distributed, containerized environment that uses artificial intelligence to autonomously handle infrastructure incidents. It combines observability tools, AI decision-making, and automated remediation.

## Components

### 1. Observability Layer

#### Prometheus
- **Purpose**: Metrics collection and alerting engine
- **Port**: 9090
- **Key Responsibilities**:
  - Scrapes metrics from sample app, agent, and runbook executor
  - Evaluates alert rules every 15 seconds
  - Sends alerts to Alertmanager
- **Configuration**: `prometheus/prometheus.yml`, `prometheus/alert.rules.yml`

#### Alertmanager
- **Purpose**: Alert routing and webhook delivery
- **Port**: 9093
- **Key Responsibilities**:
  - Groups related alerts
  - Routes alerts to AI agent via webhook
  - Prevents alert storms with inhibition rules
- **Configuration**: `alertmanager/alertmanager.yml`

#### Grafana
- **Purpose**: Visualization and dashboards
- **Port**: 3000
- **Key Responsibilities**:
  - Displays system health metrics
  - Shows agent performance
  - Tracks learning metrics
- **Configuration**: `grafana/datasources/`, `grafana/dashboards/`

### 2. AI Decision Layer

#### AI Agent
- **Purpose**: Core AI decision-making engine
- **Port**: 8002
- **Technology**: LangChain + Claude 3.5 Sonnet (Anthropic)
- **Key Responsibilities**:
  - Receives alerts from Alertmanager
  - Analyzes historical incidents
  - Calculates confidence scores
  - Selects appropriate runbooks
  - Executes multi-step remediation
  - Performs root cause analysis
  - Generates proactive recommendations

**Key Modules**:

```
agent/
├── main.py       # FastAPI app, alert handling, multi-step resolution
├── tools.py      # Prometheus, runbook executor, approval clients
└── config.py     # Configuration and environment variables
```

**AI Capabilities**:

1. **Context Gathering**
   - Queries Prometheus for metrics
   - Searches vector DB for similar incidents
   - Builds comprehensive context

2. **Decision Making**
   - Calculates confidence scores:
     ```python
     confidence = (0.5 × success_rate) + 
                  (0.3 × recency_weight) + 
                  (0.2 × context_similarity)
     ```
   - Selects runbook with highest confidence
   - Determines if approval needed

3. **Explanation Generation**
   - Uses Claude to generate natural language explanations
   - Shows reasoning for runbook selection
   - Compares alternatives

4. **Multi-Step Resolution**
   - Executes runbooks sequentially
   - Checks metrics after each step
   - Decides next action based on results
   - Stops when resolved or escalation needed

5. **Root Cause Analysis**
   - Analyzes metrics trends
   - Reviews similar past incidents
   - Generates hypothesis about root cause
   - Provides prevention recommendations

6. **Proactive Monitoring**
   - Background job runs every 5 minutes
   - Analyzes metric trends
   - Detects gradual degradation
   - Generates recommendations before incidents

#### ChromaDB
- **Purpose**: Vector database for semantic search
- **Port**: 8000
- **Collections**:
  - `incidents`: Historical incident data
  - `runbook_scores`: Confidence scores and success rates
  - `root_causes`: Root cause analyses
  - `proactive_recommendations`: Proactive alerts

**Data Flow**:
```
Alert → Agent → Generate Embedding → Store in ChromaDB
New Alert → Query Similar → Retrieve Top 5 → Inform Decision
```

### 3. Execution Layer

#### Runbook Executor
- **Purpose**: Safe, sandboxed execution of remediation actions
- **Port**: 8001
- **Technology**: FastAPI + Docker client + Kubernetes client
- **Key Responsibilities**:
  - Parses YAML runbooks
  - Executes shell commands
  - Performs Kubernetes operations
  - Enforces timeouts
  - Returns execution results

**Supported Operations**:

1. **Shell Commands**
   - Docker container operations
   - System diagnostics
   - Log retrieval
   - Cache clearing

2. **Kubernetes Operations**
   - Scale deployments
   - Rolling restarts
   - Pod status checks
   - Rollbacks

**Safety Features**:
- Timeout enforcement (prevents runaway commands)
- Subprocess isolation
- Error capture and logging
- Rollback support

#### Runbook Library
- **Purpose**: Repository of remediation procedures
- **Format**: YAML with Jinja2 templating
- **Location**: `runbooks/library/`

**Runbook Structure**:
```yaml
id: unique-identifier
name: Human-readable name
description: What it does
risk_level: low|medium|high
requires_approval: boolean
type: shell|kubernetes
category: diagnostic|remediation
parameters:
  - name: param_name
    description: What this param does
    required: boolean
    default: value
steps:
  - name: step_name
    action: command with {{ templates }}
    timeout: seconds
    rollback: rollback command
```

**Current Runbooks**:
- Shell: restart_service, check_logs, check_disk_space, clear_cache
- K8s: scale_deployment, restart_pods, check_pod_status

### 4. Human Interaction Layer

#### Approval UI
- **Purpose**: Human-in-the-loop interface
- **Port**: 8501
- **Technology**: Streamlit + FastAPI
- **Key Responsibilities**:
  - Display approval requests
  - Show AI reasoning
  - Allow approve/reject/modify
  - Display proactive recommendations
  - Show approval history

**Pages**:

1. **Pending Approvals**
   - Shows requests awaiting human decision
   - Displays confidence scores
   - Shows similar past incidents
   - Provides approve/reject buttons

2. **Proactive Recommendations**
   - Lists trend-based recommendations
   - Filtered by priority
   - Allows acknowledgment/action

3. **Approval History**
   - Historical approval requests
   - Statistics (approval rate, etc.)
   - Searchable and filterable

4. **System Status**
   - Service health checks
   - Quick links to other UIs
   - System statistics

### 5. Application Layer

#### Sample App
- **Purpose**: Test application for demonstrating AI SRE
- **Port**: 8080
- **Technology**: FastAPI + Prometheus client
- **Key Responsibilities**:
  - Expose realistic metrics
  - Simulate various issues
  - Provide reset capabilities

**Endpoints**:
- `GET /`: Main endpoint
- `GET /health`: Health check
- `GET /metrics`: Prometheus metrics
- `POST /trigger/high-cpu`: Simulate CPU spike
- `POST /trigger/memory-leak`: Leak memory
- `POST /trigger/slow-response`: Add latency
- `POST /trigger/errors`: Return 500 errors
- `POST /reset`: Reset all issues

## Data Flow

### Alert Response Flow

```
1. Sample App → Metrics → Prometheus
2. Prometheus → Alert Evaluation → Alert Fires
3. Prometheus → Alertmanager → Webhook
4. Alertmanager → AI Agent → Receive Alert
5. AI Agent → Prometheus → Query Metrics
6. AI Agent → ChromaDB → Search Similar Incidents
7. AI Agent → Calculate Confidence → Select Runbook
8. AI Agent → Claude → Generate Explanation
9. AI Agent → Approval UI → Request Approval (if needed)
10. AI Agent → Runbook Executor → Execute Runbook
11. Runbook Executor → Docker/K8s → Perform Action
12. AI Agent → Prometheus → Check Metrics
13. AI Agent → Decide Next Action → Continue or Stop
14. AI Agent → Claude → Root Cause Analysis
15. AI Agent → ChromaDB → Store Incident
```

### Learning Flow

```
1. Incident Handled → Store in ChromaDB with embeddings
2. Success/Failure → Update runbook confidence scores
3. Similar Future Alert → Query ChromaDB
4. Retrieve Similar → Use in decision making
5. Higher Confidence → Automatic execution
6. Track Trends → Adjust weights over time
```

### Proactive Monitoring Flow

```
1. Background Job (every 5 min) → Query Prometheus
2. Analyze Trends → Calculate change percentage
3. Detect Anomalies → Generate recommendation
4. Claude → Generate explanation
5. Store in ChromaDB
6. Send to Approval UI
7. Track if prevented incident
```

## Communication Patterns

### REST APIs
- **AI Agent**: Receives webhooks, exposes metrics
- **Runbook Executor**: Executes runbooks via POST
- **Approval UI**: Receives requests, returns decisions
- **Prometheus**: Query API for metrics

### Webhooks
- **Alertmanager → AI Agent**: Alert notifications
- **AI Agent → Approval UI**: Approval requests

### Database
- **ChromaDB**: Vector similarity search
- **Prometheus**: Time-series data storage

## Network Architecture

```
Docker Network: ai-sre-network

prometheus:9090 ←→ sample-app:8080
prometheus:9090 ←→ ai-agent:8002
prometheus:9090 ←→ runbook-executor:8001
alertmanager:9093 ←→ ai-agent:8002
grafana:3000 ←→ prometheus:9090
ai-agent:8002 ←→ chromadb:8000
ai-agent:8002 ←→ runbook-executor:8001
ai-agent:8002 ←→ approval-ui:8501
runbook-executor:8001 ←→ /var/run/docker.sock
```

## Security Considerations

### Current Implementation (PoC)
- API keys in environment variables
- Docker socket mounted (for container operations)
- No authentication on APIs
- No encryption in transit
- In-memory approval storage

### Production Recommendations
- Use secrets management (Vault, AWS Secrets Manager)
- Implement API authentication (JWT, OAuth)
- Use mTLS between services
- Encrypt sensitive data at rest
- Use proper database (not in-memory)
- Implement audit logging
- Rate limiting on APIs
- Principle of least privilege for K8s operations

## Scalability Considerations

### Current Limitations
- Single instance of each service
- In-memory storage in approval UI
- No persistent storage for ChromaDB
- Sequential alert processing

### Scaling Strategy
- Horizontal scaling of AI agent (with load balancer)
- Persistent volume for ChromaDB
- Message queue for alert processing (Kafka, RabbitMQ)
- Distributed tracing (Jaeger, Zipkin)
- Redis for shared state
- Multiple runbook executor instances

## Monitoring & Observability

### Metrics Exposed

**AI Agent**:
- `agent_alerts_received_total`
- `agent_runbook_executions_total`
- `agent_resolution_time_seconds`
- `agent_approval_requests_total`
- `agent_confidence_score`
- `agent_proactive_recommendations_total`

**Runbook Executor**:
- `runbook_executions_total`
- `runbook_execution_duration_seconds`

**Sample App**:
- `http_requests_total`
- `http_request_duration_seconds`
- `process_resident_memory_bytes`
- `process_cpu_seconds_total`

### Logs

Each service logs to stdout/stderr:
- Structured JSON logs (recommended)
- Log levels: DEBUG, INFO, WARNING, ERROR
- Correlation IDs for tracing

### Dashboards

**System Health**:
- Application metrics
- Error rates
- Response times
- Resource usage

**Agent Activity**:
- Alerts processed
- Runbook executions
- Success rates
- Resolution times

## Failure Modes & Resilience

### AI Agent Failure
- Alerts queue in Alertmanager
- Prometheus continues monitoring
- Manual intervention required

### Runbook Executor Failure
- Agent logs error
- Requests approval
- Falls back to manual

### ChromaDB Failure
- Agent continues with reduced context
- No historical learning
- Falls back to rule-based selection

### Approval UI Failure
- Agent waits for timeout
- Falls back to conservative approach
- Logs for later review

## Configuration Management

### Environment Variables
- Centralized in `.env` file
- Loaded by Docker Compose
- Service-specific configs

### YAML Configuration
- Prometheus: Alert rules and scrape configs
- Alertmanager: Routing rules
- Grafana: Datasources and dashboards
- Runbooks: Execution definitions

## Future Architecture Improvements

1. **Event Sourcing**: Store all events for replay
2. **CQRS**: Separate read/write models
3. **Multi-Tenancy**: Support multiple environments
4. **A/B Testing**: Test different strategies
5. **Federated Learning**: Learn across clusters
6. **Graph Database**: Model dependencies
7. **Real-time Streaming**: Process metrics in real-time
8. **Auto-scaling**: Scale based on alert volume

---

This architecture provides a solid foundation for an AI-powered SRE system while remaining flexible for future enhancements.

