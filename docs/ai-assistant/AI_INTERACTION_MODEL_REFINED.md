# AI Interaction Model - Refined Based on Discovery

## Overview

This document defines how the AI assistant interacts with users, adapted to the discovered environment and requirements.

## Core Principles

1. **Source Citations Required**: Every recommendation must cite its source (runbook, past incident, documentation)
2. **Persona-Aware Responses**: Adapt language and detail level based on user role
3. **Read-Only by Default**: AI auto-executes only read-only operations
4. **Human-in-the-Loop for Actions**: All production changes require human approval
5. **Emergency Fast-Path**: Reduced friction during declared incidents

## Interaction Patterns

### Pattern 1: Alert Context Query

When a user asks about an active alert:

```
User (L1): "What's happening with the payment service alert?"

AI Response Flow:
1. Identify user persona → L1 Distributed
2. Retrieve alert details from BigPanda/internal store
3. Query RAG for:
   - Linked ServiceNow runbook
   - Similar past incidents
   - Related documentation
4. Query live systems (read-only):
   - Current metrics from Prometheus/Grafana
   - Recent logs from Splunk
   - Pod status from OpenShift
5. Check for correlated changes in last 24 hours
6. Generate response adapted for L1

Response:
"The payment-service is experiencing high latency (p99: 2.3s, threshold: 1s).

**Likely Cause**: A deployment (CHG0012345) completed 45 minutes ago. 
Similar issue occurred in INC0011234 last month.

**Recommended Action**: 
Run the 'Payment Service Health Check' to confirm the issue.
[Run Health Check]

**If health check confirms memory issues**:
Execute runbook 'RB-PAY-003: Restart Payment Service Pods'
[View Runbook]

Sources: 
- Alert: BigPanda alert-12345
- Similar incident: INC0011234 (resolved by pod restart)
- Runbook: RB-PAY-003 in ServiceNow"
```

### Pattern 2: Runbook Discovery

When a user needs to find the right runbook:

```
User (L1 Mainframe): "The PAYBATCH01 job failed, what do I do?"

AI Response Flow:
1. Identify persona → L1 Mainframe
2. Search RAG for runbooks matching:
   - Job name: PAYBATCH01
   - Alert type: batch job failure
   - Platform: mainframe/CA7
3. Rank by relevance and recency
4. Check if runbook is executable or human-readable

Response:
"For PAYBATCH01 job failures, use runbook RB-MF-001.

**Quick Steps**:
1. Check CA7 job log for error code
2. If error is 'DB2 TIMEOUT', verify DB2 availability
3. If DB2 is healthy, restart the job

**Full Runbook**: [View RB-MF-001]
**Execute Restart**: [Restart PAYBATCH01] (requires your approval)

This runbook was last updated 2 weeks ago and has been 
used successfully 12 times this month.

Source: ServiceNow KB0012345"
```

### Pattern 3: Guided Troubleshooting

When the situation requires investigation:

```
User (L2): "Payment service is slow but I don't see an obvious cause"

AI Response Flow:
1. Identify persona → L2 (full technical detail)
2. Gather comprehensive diagnostics (read-only):
   - Metrics: latency, error rate, throughput
   - Logs: recent errors from Splunk
   - Infrastructure: pod health, node resources
   - Dependencies: database, downstream services
3. Correlate with recent changes
4. Analyze patterns against historical data
5. Generate detailed technical analysis

Response:
"**Diagnostic Summary**:

Metrics (last 30 min):
- p99 latency: 2.3s → 4.1s (78% increase)
- Error rate: 0.1% → 5.2%
- Throughput: stable at 1.2k req/s

Infrastructure:
- Pods: 3/3 running, 2 OOM restarts in last hour
- Memory: 89% utilized (threshold: 80%)
- CPU: 45% (normal)

Correlated Changes:
- CHG0012345: Deploy payment-service v2.3.1 (45 min ago) - 95% correlation
- No other changes to payment-service or dependencies

Log Analysis:
- 847 'OutOfMemoryError' entries in last hour
- Stack trace points to PaymentProcessor.processQueue()

**Root Cause Assessment**:
High confidence (87%): Memory leak introduced in v2.3.1 deployment.
The processQueue() method appears to be retaining objects.

**Recommended Actions**:
1. [Rollback to v2.2.9] - Historical success: 92% for similar issues
2. [Scale to 5 pods] - Temporary mitigation
3. [Capture heap dump] - For dev team analysis

Sources:
- Metrics: Prometheus payment-service dashboard
- Logs: Splunk index=payment-service
- Change: ServiceNow CHG0012345
- Similar: INC0011234, INC0009876"
```

### Pattern 4: Action Execution Request

When a user wants to execute an action:

```
User (L1): [Clicks "Restart Payment Service Pods"]

AI Response Flow:
1. Identify action: Restart pods
2. Identify runbook: RB-PAY-003
3. Assess risk level: MEDIUM
4. Check user permissions: L1 cannot approve MEDIUM
5. Create approval request

Response:
"This action requires L2 approval.

**Action**: Restart payment-service pods (3 pods)
**Risk Level**: Medium
**Runbook**: RB-PAY-003
**Estimated Duration**: 2-3 minutes
**Impact**: Brief service interruption during rolling restart

I've sent an approval request to the L2 on-call.
[View Approval Status] [Cancel Request]

While waiting, I can:
- [Show current pod status]
- [Prepare rollback if restart fails]"
```

### Pattern 5: Emergency Mode Interaction

During a declared P1 incident:

```
[Emergency Mode Active - INC0012500]

User (L1): "I need to restart the payment pods NOW"

AI Response Flow:
1. Detect emergency mode active
2. Check elevated permissions for L1
3. MEDIUM risk now approvable by L1 in emergency

Response:
"**Emergency Mode Active** - You can approve this action.

**Action**: Restart payment-service pods
**Risk Level**: Medium (L1 can approve in emergency mode)
**Linked Incident**: INC0012500

⚠️ This will cause a brief service interruption.

[Approve and Execute] [Cancel]

All actions will be logged against INC0012500 and the 
emergency change will be updated automatically."
```

## Response Adaptation by Persona

### Language Complexity

| Persona | Technical Depth | Jargon Level | Detail |
|---------|-----------------|--------------|--------|
| L1 Mainframe | Moderate | Mainframe-specific | Step-by-step |
| L2 Mainframe | High | Full mainframe | Comprehensive |
| L1 Distributed | Moderate | Platform-appropriate | Step-by-step |
| L2 Distributed | High | Full technical | Comprehensive |
| SRE | Expert | All platforms | System-wide |
| Incident Commander | Executive + detail on demand | Business + technical | Summary first |

### Information Prioritization

**L1 Users**:
1. What action to take (runbook)
2. How to execute it
3. When to escalate
4. Supporting context

**L2 Users**:
1. Root cause analysis
2. All relevant data
3. Multiple remediation options
4. Historical context

**Incident Commander**:
1. Current status summary
2. Impact assessment
3. Actions in progress
4. Decisions needed

## Tool Use

The AI can invoke these tools:

### Read-Only Tools (Auto-Execute)

| Tool | Description | Data Source |
|------|-------------|-------------|
| `get_alert_details` | Retrieve alert information | BigPanda |
| `get_incident_details` | Retrieve incident information | ServiceNow |
| `get_metrics` | Query current metrics | Prometheus/Grafana |
| `get_logs` | Search recent logs | Splunk |
| `get_pod_status` | Check Kubernetes pod health | OpenShift |
| `get_job_status` | Check batch job status | CA7 |
| `search_runbooks` | Find relevant runbooks | RAG/ServiceNow |
| `search_incidents` | Find similar past incidents | RAG/ServiceNow |
| `get_changes` | Retrieve recent changes | ServiceNow |
| `correlate_events` | Find related alerts/changes | Correlation Engine |

### Action Tools (Require Approval)

| Tool | Risk Level | L1 Approve | L2 Approve | Emergency L1 |
|------|------------|------------|------------|--------------|
| `execute_runbook` | Varies | LOW only | LOW, MED | LOW, MED |
| `restart_service` | MEDIUM | No | Yes | Yes |
| `scale_deployment` | MEDIUM | No | Yes | Yes |
| `rollback_deployment` | HIGH | No | Approval | Approval |
| `restart_batch_job` | LOW | Yes | Yes | Yes |
| `page_oncall` | LOW | Yes | Yes | Yes |
| `create_teams_channel` | LOW | Yes | Yes | Yes |

## Conversation Management

### Context Retention

The AI maintains context within a session:
- Current alert/incident being discussed
- Actions already suggested
- User's recent queries
- Approval requests in progress

### Handoff to Human

The AI explicitly hands off when:
- User requests escalation
- Confidence is below threshold (< 70%)
- Action is outside permitted scope
- Multiple failed attempts at resolution

```
"I'm not confident about the root cause here (confidence: 45%).
I recommend escalating to L2 for deeper investigation.

[Page L2 On-Call] [Create Teams Channel]

I'll prepare a summary of everything we've tried for the L2."
```

## Safety Guardrails

### Query Guardrails

- Refuse to provide information outside user's permission scope
- Redact sensitive data based on persona
- Rate limit queries to prevent abuse

### Action Guardrails

- Never execute without appropriate approval
- Validate all parameters before execution
- Check preconditions before suggesting actions
- Provide rollback options for all changes

### Response Guardrails

- Always cite sources
- Indicate confidence levels for assessments
- Clearly distinguish facts from recommendations
- Flag when information may be stale

## Feedback Loop

After each interaction:

```
Was this helpful?  [Yes] [Partially] [No]

[Report incorrect information]
[Suggest runbook update]
```

Feedback is used to:
- Improve RAG retrieval relevance
- Identify stale documentation
- Train persona adaptation
- Track AI effectiveness metrics
