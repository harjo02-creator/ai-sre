# AI SRE System - Sequence Diagram

## Complete Incident Response Flow

```mermaid
sequenceDiagram
    participant User
    participant SampleApp as Sample App<br/>(8080)
    participant Prometheus as Prometheus<br/>(9090)
    participant Alertmanager as Alertmanager<br/>(9093)
    participant AIAgent as AI Agent<br/>(8002)
    participant ChromaDB as ChromaDB<br/>(8000)
    participant Claude as Claude AI<br/>(Anthropic)
    participant RunbookExec as Runbook Executor<br/>(8001)
    participant ApprovalUI as Approval UI<br/>(8501)
    participant Grafana as Grafana<br/>(3001)

    Note over User,Grafana: 1. INCIDENT TRIGGER
    User->>SampleApp: POST /trigger/errors
    SampleApp-->>User: Error mode activated
    User->>SampleApp: GET / (multiple requests)
    SampleApp-->>User: 500 Internal Server Error
    SampleApp->>SampleApp: Expose metrics<br/>(http_requests_total{status="500"})

    Note over User,Grafana: 2. MONITORING & DETECTION
    Prometheus->>SampleApp: Scrape /metrics (every 15s)
    SampleApp-->>Prometheus: Metrics data
    Prometheus->>Prometheus: Evaluate alert rules<br/>rate(http_requests_total{status=~"5.."}) > 0.05
    
    alt Error rate > threshold for 30s
        Prometheus->>Prometheus: Alert: PENDING (30s)
        Prometheus->>Prometheus: Alert: FIRING
        Prometheus->>Alertmanager: Send HighErrorRate alert
    end

    Note over User,Grafana: 3. ALERT ROUTING
    Alertmanager->>Alertmanager: Route alert to webhook
    Alertmanager->>AIAgent: POST /webhook/alerts<br/>{alertname: "HighErrorRate", severity: "critical"}

    Note over User,Grafana: 4. AI ANALYSIS & DECISION
    AIAgent->>AIAgent: Handle alert webhook
    AIAgent->>AIAgent: Create IncidentContext
    
    AIAgent->>Prometheus: Query current metrics<br/>(error_rate, response_time, etc.)
    Prometheus-->>AIAgent: Current metric values
    
    AIAgent->>ChromaDB: Search similar incidents<br/>query: "HighErrorRate"
    ChromaDB-->>AIAgent: Historical incidents (if any)
    
    AIAgent->>AIAgent: Extract runbook hints<br/>from alert annotations<br/>("check-logs, restart-service")
    
    AIAgent->>RunbookExec: GET /runbooks
    RunbookExec-->>AIAgent: Available runbooks list
    
    AIAgent->>AIAgent: Filter runbooks by hints<br/>(check-logs, restart-service)
    
    loop For each matching runbook
        AIAgent->>AIAgent: Calculate confidence score<br/>(success rate + recency + context)
        AIAgent->>ChromaDB: Query historical success<br/>for runbook + alert pair
        ChromaDB-->>AIAgent: Past outcomes
    end
    
    AIAgent->>AIAgent: Select best runbook<br/>(highest confidence)
    
    AIAgent->>Claude: Generate explanation<br/>Why this runbook?
    Claude-->>AIAgent: Natural language explanation
    
    AIAgent->>AIAgent: Log: "Selected runbook: check-logs<br/>(confidence: 0.50 or 0.96)"

    Note over User,Grafana: 5. APPROVAL CHECK
    alt Confidence < threshold OR high risk
        AIAgent->>ApprovalUI: Request human approval
        ApprovalUI->>User: Display approval request
        User->>ApprovalUI: Approve/Reject
        ApprovalUI-->>AIAgent: Approval decision
    else Confidence >= threshold AND low risk
        AIAgent->>AIAgent: Auto-approve execution
    end

    Note over User,Grafana: 6. RUNBOOK EXECUTION
    AIAgent->>RunbookExec: POST /execute<br/>{runbook: "check-logs", params: {container: "sample-app"}}
    RunbookExec->>RunbookExec: Load runbook YAML
    RunbookExec->>RunbookExec: Validate parameters
    
    alt Runbook Type: Shell
        RunbookExec->>SampleApp: docker logs sample-app --tail 100
        SampleApp-->>RunbookExec: Log output
    else Runbook Type: Kubernetes
        RunbookExec->>SampleApp: kubectl get pods
        SampleApp-->>RunbookExec: Pod status
    end
    
    RunbookExec-->>AIAgent: Execution result<br/>{status: "success", output: "..."}
    
    AIAgent->>AIAgent: Record execution metric<br/>agent_runbook_executions_total

    Note over User,Grafana: 7. VERIFICATION
    AIAgent->>Prometheus: Query error rate<br/>rate(http_requests_total{status=~"5.."})
    Prometheus-->>AIAgent: Current error rate
    
    alt Issue resolved
        AIAgent->>AIAgent: Mark resolution_successful = true
    else Issue persists
        AIAgent->>AIAgent: Initiate multi-step resolution
        AIAgent->>Claude: Decide next action
        Claude-->>AIAgent: Next runbook to try
        AIAgent->>RunbookExec: Execute next runbook<br/>(e.g., restart-service)
        RunbookExec-->>AIAgent: Result
    end

    Note over User,Grafana: 8. ROOT CAUSE ANALYSIS
    AIAgent->>Claude: Analyze root cause<br/>(alert data + metrics + logs)
    Claude-->>AIAgent: Root cause hypothesis<br/>+ prevention recommendations
    AIAgent->>AIAgent: Store root cause analysis

    Note over User,Grafana: 9. LEARNING & STORAGE
    AIAgent->>ChromaDB: Store incident<br/>{alert, runbook, outcome, metrics, timestamp}
    ChromaDB-->>AIAgent: Stored with embedding
    
    AIAgent->>ChromaDB: Store root cause analysis
    ChromaDB-->>AIAgent: Stored
    
    AIAgent->>AIAgent: Update metrics<br/>- agent_resolution_time_seconds<br/>- agent_confidence_score

    Note over User,Grafana: 10. MONITORING & VISUALIZATION
    Grafana->>Prometheus: Query metrics for dashboards
    Prometheus-->>Grafana: Metrics data
    Grafana->>User: Display dashboards<br/>- System Health<br/>- Agent Activity
    
    User->>Grafana: View incident resolution<br/>in real-time
    
    Note over User,Grafana: 11. PROACTIVE MONITORING (Background)
    loop Every 5 minutes
        AIAgent->>Prometheus: Query trends<br/>(memory growth, error trends)
        Prometheus-->>AIAgent: Trend data
        
        alt Concerning trend detected
            AIAgent->>Claude: Generate proactive recommendation
            Claude-->>AIAgent: Recommendation
            AIAgent->>ChromaDB: Store recommendation
            AIAgent->>User: Log proactive alert
        end
    end

    Note over User,Grafana: 12. NEXT INCIDENT (Learning Applied)
    User->>SampleApp: Trigger same error again
    Prometheus->>Alertmanager: HighErrorRate (firing)
    Alertmanager->>AIAgent: Same alert
    AIAgent->>ChromaDB: Search similar incidents
    ChromaDB-->>AIAgent: Found previous incident!<br/>check-logs succeeded
    AIAgent->>AIAgent: Calculate confidence: 0.96<br/>(historical success + recency)
    AIAgent->>AIAgent: Higher confidence → Auto-execute
    AIAgent->>RunbookExec: Execute check-logs (faster)
    Note over AIAgent: Continuous improvement!
```

## Key Flows Explained

### Alert Flow (Steps 1-3)
1. User triggers incident or real issue occurs
2. Sample App returns errors and exposes metrics
3. Prometheus scrapes, evaluates rules, fires alert
4. Alertmanager routes to AI Agent webhook

### AI Decision Flow (Step 4)
1. Agent receives alert with context
2. Queries current state from Prometheus
3. Searches historical similar incidents
4. Filters runbooks by hints from alert
5. Calculates confidence for each candidate
6. Selects highest confidence runbook
7. Generates human-readable explanation

### Execution Flow (Steps 5-7)
1. Checks if approval needed (risk + confidence)
2. Executes runbook via executor service
3. Verifies if issue resolved
4. Multi-step if needed

### Learning Flow (Steps 8-9)
1. AI analyzes root cause
2. Stores complete incident in vector DB
3. Updates metrics for observability
4. Next time: Higher confidence!

### Continuous Improvement (Step 12)
- Each incident improves future responses
- Confidence scores increase over time
- Auto-execution happens more often
- Resolution time decreases

## Metrics Flow

```mermaid
graph LR
    A[Sample App] -->|Expose| B[/metrics endpoint]
    C[AI Agent] -->|Expose| D[/metrics endpoint]
    E[Runbook Executor] -->|Expose| F[/metrics endpoint]
    
    B --> G[Prometheus]
    D --> G
    F --> G
    
    G --> H[Grafana]
    H --> I[User Dashboards]
    
    G --> J[Alert Rules]
    J -->|Trigger| K[Alertmanager]
    K -->|Webhook| C
```

## Data Flow

```mermaid
graph TB
    subgraph Input
        A[Alerts]
        B[Metrics]
        C[Logs]
    end
    
    subgraph Processing
        D[AI Agent]
        E[Claude AI]
        F[Vector Search]
    end
    
    subgraph Storage
        G[(ChromaDB)]
        H[(Prometheus)]
    end
    
    subgraph Output
        I[Runbook Execution]
        J[Dashboards]
        K[Explanations]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    D --> F
    F --> G
    E --> K
    
    D --> I
    D --> H
    H --> J
    
    I --> C
    G --> F
```


