# Data Flows

## Overview

This document describes the key data flows within the AI Operations Cockpit, showing how information moves between systems during critical operational scenarios.

## Flow 1: Alert Ingestion and Enrichment

```
┌─────────────┐     ┌─────────────┐     ┌─────────────────────────────────────────┐
│  BigPanda   │────►│  Webhook    │────►│           Alert Service                  │
│  (Events)   │     │  Receiver   │     │                                          │
└─────────────┘     └─────────────┘     │  1. Normalize alert to common schema    │
                                        │  2. Deduplicate against recent alerts    │
                                        │  3. Enrich with system metadata          │
                                        │  4. Trigger correlation engine           │
                                        └──────────────────┬──────────────────────┘
                                                           │
                    ┌──────────────────────────────────────┼──────────────────────┐
                    ▼                                      ▼                      ▼
           ┌─────────────────┐                  ┌─────────────────┐    ┌─────────────────┐
           │   Correlation   │                  │   RAG Engine    │    │   Real-time     │
           │     Engine      │                  │                 │    │   Notification  │
           │                 │                  │ Search similar  │    │                 │
           │ Link to recent  │                  │ past incidents  │    │ Push to UI via  │
           │ changes/alerts  │                  │ & runbooks      │    │ WebSocket       │
           └────────┬────────┘                  └────────┬────────┘    └─────────────────┘
                    │                                    │
                    └────────────────┬───────────────────┘
                                     ▼
                          ┌─────────────────────┐
                          │   Enriched Alert    │
                          │                     │
                          │ • Original alert    │
                          │ • Correlated items  │
                          │ • Similar incidents │
                          │ • Suggested runbooks│
                          │ • Business context  │
                          └─────────────────────┘
```

**Key Points:**
- Alerts from BigPanda are normalized immediately
- Correlation happens in real-time (< 5 seconds)
- RAG engine finds relevant historical context
- Enriched alert is pushed to UI instantly

## Flow 2: AI-Assisted Incident Response

```
┌─────────────┐     ┌─────────────────────────────────────────────────────────────┐
│  L1 User    │────►│                    AI Chat Interface                         │
│  Query      │     │  "What should I do about the payment service alert?"        │
└─────────────┘     └──────────────────────────┬──────────────────────────────────┘
                                               │
                                               ▼
                    ┌─────────────────────────────────────────────────────────────┐
                    │                    AI Orchestration                          │
                    │                                                              │
                    │  1. Identify user persona (L1)                              │
                    │  2. Extract intent and entities                             │
                    │  3. Gather context from current alert/incident              │
                    └──────────────────────────┬──────────────────────────────────┘
                                               │
                    ┌──────────────────────────┼──────────────────────────────────┐
                    ▼                          ▼                                  ▼
           ┌─────────────────┐      ┌─────────────────┐              ┌─────────────────┐
           │   RAG Engine    │      │  Prometheus/    │              │   ServiceNow    │
           │                 │      │  Splunk Query   │              │   Runbook API   │
           │ • Past incidents│      │                 │              │                 │
           │ • Runbooks      │      │ Current metrics │              │ Linked runbook  │
           │ • Documentation │      │ and logs        │              │ for this alert  │
           └────────┬────────┘      └────────┬────────┘              └────────┬────────┘
                    │                        │                                │
                    └────────────────────────┼────────────────────────────────┘
                                             ▼
                    ┌─────────────────────────────────────────────────────────────┐
                    │                    Context Assembly                          │
                    │                                                              │
                    │  Combine: alert details + metrics + logs + runbooks +       │
                    │           similar incidents + business context               │
                    └──────────────────────────┬──────────────────────────────────┘
                                               │
                                               ▼
                    ┌─────────────────────────────────────────────────────────────┐
                    │                    LLM Generation                            │
                    │                                                              │
                    │  Generate response adapted for L1 persona:                  │
                    │  • Simplified language                                       │
                    │  • Step-by-step guidance                                     │
                    │  • Clear escalation criteria                                 │
                    │  • Source citations for all recommendations                  │
                    └──────────────────────────┬──────────────────────────────────┘
                                               │
                                               ▼
                    ┌─────────────────────────────────────────────────────────────┐
                    │                    Response to User                          │
                    │                                                              │
                    │  "Based on the payment-service-high-latency alert and       │
                    │   similar incident INC0012345 from last month, I recommend: │
                    │                                                              │
                    │   1. Run the 'Payment Service Health Check' [Run Now]       │
                    │   2. If health check shows DB connection issues, execute    │
                    │      'Restart Payment DB Pool' runbook [View Runbook]       │
                    │                                                              │
                    │   Sources: Runbook RB-PAY-001, Incident INC0012345"         │
                    └─────────────────────────────────────────────────────────────┘
```

**Key Points:**
- Persona detected from authentication context
- Multiple data sources queried in parallel
- Response includes actionable buttons
- All recommendations cite sources

## Flow 3: Runbook Execution with Approval

```
┌─────────────┐     ┌─────────────────────────────────────────────────────────────┐
│  L1 User    │────►│  Request: Execute "Restart Payment Service" runbook         │
│  Action     │     └──────────────────────────┬──────────────────────────────────┘
└─────────────┘                                │
                                               ▼
                    ┌─────────────────────────────────────────────────────────────┐
                    │                    Runbook Service                           │
                    │                                                              │
                    │  1. Load runbook definition                                  │
                    │  2. Validate parameters                                      │
                    │  3. Check risk level: MEDIUM                                 │
                    │  4. Check user tier: L1                                      │
                    │  5. Decision: L1 cannot approve MEDIUM risk → needs L2      │
                    └──────────────────────────┬──────────────────────────────────┘
                                               │
                                               ▼
                    ┌─────────────────────────────────────────────────────────────┐
                    │                    Approval Request Created                  │
                    │                                                              │
                    │  • Runbook: Restart Payment Service                         │
                    │  • Requested by: L1 User                                    │
                    │  • Risk Level: Medium                                        │
                    │  • Required Approver: L2+                                   │
                    │  • Context: Alert ID, Incident ID, Current metrics          │
                    └──────────────────────────┬──────────────────────────────────┘
                                               │
                    ┌──────────────────────────┼──────────────────────────────────┐
                    ▼                          ▼                                  ▼
           ┌─────────────────┐      ┌─────────────────┐              ┌─────────────────┐
           │  L2 Dashboard   │      │    xMatters     │              │     Teams       │
           │  Notification   │      │    Page-out     │              │   Notification  │
           └────────┬────────┘      └─────────────────┘              └─────────────────┘
                    │
                    ▼
           ┌─────────────────┐
           │  L2 Reviews &   │
           │  Approves       │
           └────────┬────────┘
                    │
                    ▼
                    ┌─────────────────────────────────────────────────────────────┐
                    │                    Runbook Executor                          │
                    │                                                              │
                    │  1. Execute Ansible playbook                                │
                    │  2. Monitor execution                                        │
                    │  3. Capture output                                           │
                    │  4. Verify success criteria                                  │
                    └──────────────────────────┬──────────────────────────────────┘
                                               │
                    ┌──────────────────────────┼──────────────────────────────────┐
                    ▼                          ▼                                  ▼
           ┌─────────────────┐      ┌─────────────────┐              ┌─────────────────┐
           │  Update         │      │  Audit Log      │              │  ServiceNow     │
           │  Incident       │      │  Entry          │              │  Work Notes     │
           └─────────────────┘      └─────────────────┘              └─────────────────┘
```

**Key Points:**
- Risk level determines approval requirements
- Multiple notification channels for approvers
- Execution is fully logged
- Results sync back to ServiceNow

## Flow 4: Change Correlation

```
┌─────────────┐     ┌─────────────────────────────────────────────────────────────┐
│ ServiceNow  │────►│                    Change Service                            │
│ CHG Record  │     │                                                              │
└─────────────┘     │  1. Ingest change record                                    │
                    │  2. Extract affected systems                                 │
                    │  3. Extract implementation window                            │
                    │  4. Store in change database                                 │
                    └──────────────────────────┬──────────────────────────────────┘
                                               │
                                               ▼
                    ┌─────────────────────────────────────────────────────────────┐
                    │                    Correlation Engine                        │
                    │                                                              │
                    │  When new alert arrives:                                    │
                    │  1. Query changes in last 24 hours                          │
                    │  2. Match affected systems                                   │
                    │  3. Calculate correlation score                              │
                    │  4. Attach to alert/incident                                 │
                    └──────────────────────────┬──────────────────────────────────┘
                                               │
                                               ▼
                    ┌─────────────────────────────────────────────────────────────┐
                    │                    Correlated View                           │
                    │                                                              │
                    │  Alert: Payment Service High Latency                        │
                    │  ──────────────────────────────────────                     │
                    │  Potentially Related Changes:                                │
                    │                                                              │
                    │  [95% match] CHG0012345 - Deploy payment-service v2.3.1    │
                    │              Completed: 45 minutes ago                       │
                    │              Affected: payment-service, payment-db          │
                    │                                                              │
                    │  [60% match] CHG0012340 - Update DB connection pool config │
                    │              Completed: 2 hours ago                          │
                    │              Affected: payment-db                            │
                    └─────────────────────────────────────────────────────────────┘
```

**Key Points:**
- Changes ingested from ServiceNow in near real-time
- Correlation happens automatically on new alerts
- Confidence scores help prioritize investigation
- Direct links to change records

## Flow 5: Emergency Fast-Path

```
┌─────────────┐     ┌─────────────────────────────────────────────────────────────┐
│  Declared   │────►│                    Incident Service                          │
│  Incident   │     │                                                              │
└─────────────┘     │  Incident marked as P1/Emergency                            │
                    │  → Activate Emergency Mode                                   │
                    └──────────────────────────┬──────────────────────────────────┘
                                               │
                                               ▼
                    ┌─────────────────────────────────────────────────────────────┐
                    │                    Emergency Mode Active                     │
                    │                                                              │
                    │  Changes to normal workflow:                                │
                    │  • L1 can approve LOW + MEDIUM risk runbooks                │
                    │  • Approval timeout reduced to 5 minutes                    │
                    │  • Auto-escalation if no response                           │
                    │  • All actions tagged with incident number                  │
                    │  • Emergency change auto-created in ServiceNow              │
                    └──────────────────────────┬──────────────────────────────────┘
                                               │
                                               ▼
                    ┌─────────────────────────────────────────────────────────────┐
                    │                    ServiceNow Integration                    │
                    │                                                              │
                    │  1. Create Emergency Change (auto)                          │
                    │  2. Link to incident                                         │
                    │  3. Pre-populate implementation plan                        │
                    │  4. Fast-track approval workflow                            │
                    └─────────────────────────────────────────────────────────────┘
```

**Key Points:**
- Emergency mode reduces friction
- Approval requirements relaxed but not eliminated
- All actions still fully audited
- ServiceNow integration handles change management

## Flow 6: Knowledge Consolidation (Background)

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         KNOWLEDGE INGESTION (Scheduled)                          │
│                                                                                  │
│  ┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐  │
│  │ ServiceNow  │     │ Confluence  │     │ SharePoint  │     │   Ansible   │  │
│  │  Runbooks   │     │  Playbooks  │     │    Docs     │     │  Playbooks  │  │
│  └──────┬──────┘     └──────┬──────┘     └──────┬──────┘     └──────┬──────┘  │
│         │                   │                   │                   │          │
│         └───────────────────┼───────────────────┼───────────────────┘          │
│                             ▼                                                   │
│                  ┌─────────────────────┐                                       │
│                  │  Document Processor │                                       │
│                  │                     │                                       │
│                  │  • Extract content  │                                       │
│                  │  • Parse structure  │                                       │
│                  │  • Identify metadata│                                       │
│                  │  • Detect staleness │                                       │
│                  └──────────┬──────────┘                                       │
│                             │                                                   │
│                             ▼                                                   │
│                  ┌─────────────────────┐                                       │
│                  │  Embedding Service  │                                       │
│                  │                     │                                       │
│                  │  Generate vector    │                                       │
│                  │  embeddings for     │                                       │
│                  │  semantic search    │                                       │
│                  └──────────┬──────────┘                                       │
│                             │                                                   │
│                             ▼                                                   │
│                  ┌─────────────────────┐                                       │
│                  │    Vector Database  │                                       │
│                  │                     │                                       │
│                  │  Unified, searchable│                                       │
│                  │  knowledge base     │                                       │
│                  └─────────────────────┘                                       │
│                                                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

**Key Points:**
- Consolidates scattered documentation
- Runs on schedule (e.g., nightly)
- Detects stale/outdated content
- Enables semantic search across all sources
