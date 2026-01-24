# System Architecture Diagram

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────────┐
│                              AI OPERATIONS COCKPIT                                   │
│                                                                                      │
│  ┌─────────────────────────────────────────────────────────────────────────────┐   │
│  │                         PRESENTATION LAYER                                    │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │   │
│  │  │   Unified    │  │   AI Chat    │  │   Runbook    │  │   Health     │    │   │
│  │  │  Dashboard   │  │  Interface   │  │   Browser    │  │   Console    │    │   │
│  │  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘    │   │
│  │                    Persona-Aware UI Adaptation                              │   │
│  └─────────────────────────────────────────────────────────────────────────────┘   │
│                                        │                                            │
│                                        ▼                                            │
│  ┌─────────────────────────────────────────────────────────────────────────────┐   │
│  │                           API GATEWAY                                         │   │
│  │         Authentication (Okta/AD) │ Authorization │ Rate Limiting             │   │
│  └─────────────────────────────────────────────────────────────────────────────┘   │
│                                        │                                            │
│           ┌────────────────────────────┼────────────────────────────┐              │
│           ▼                            ▼                            ▼              │
│  ┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐            │
│  │  CORE SERVICES  │      │   AI SERVICES   │      │ INTEGRATION SVC │            │
│  │                 │      │                 │      │                 │            │
│  │ • Alert Service │◄────►│ • AI Orchestr.  │◄────►│ • BigPanda      │            │
│  │ • Incident Svc  │      │ • RAG Engine    │      │ • ServiceNow    │            │
│  │ • Runbook Svc   │      │ • Action Plan   │      │ • Splunk        │            │
│  │ • Health Check  │      │ • Persona Adapt │      │ • Prometheus    │            │
│  │ • Change Svc    │      │                 │      │ • Grafana       │            │
│  │ • Correlation   │      │                 │      │ • AppDynamics   │            │
│  └────────┬────────┘      └────────┬────────┘      │ • CA7           │            │
│           │                        │               │ • Jenkins       │            │
│           │                        │               │ • xMatters      │            │
│           ▼                        ▼               │ • Teams         │            │
│  ┌─────────────────────────────────────────┐      └────────┬────────┘            │
│  │              DATA LAYER                  │               │                      │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ │               │                      │
│  │  │PostgreSQL│ │ Vector   │ │  Redis   │ │               │                      │
│  │  │(Ops Data)│ │   DB     │ │ (Cache)  │ │               │                      │
│  │  └──────────┘ └──────────┘ └──────────┘ │               │                      │
│  │  ┌──────────┐ ┌──────────┐              │               │                      │
│  │  │  Audit   │ │  Config  │              │               │                      │
│  │  │   Log    │ │  Store   │              │               │                      │
│  │  └──────────┘ └──────────┘              │               │                      │
│  └─────────────────────────────────────────┘               │                      │
│                                                             │                      │
└─────────────────────────────────────────────────────────────┼──────────────────────┘
                                                              │
                                                              ▼
┌─────────────────────────────────────────────────────────────────────────────────────┐
│                           EXTERNAL SYSTEMS                                           │
│                                                                                      │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐  │
│  │  BigPanda   │ │ ServiceNow  │ │   Splunk    │ │ Prometheus  │ │   Grafana   │  │
│  │  (Events)   │ │(ITSM/Change)│ │   (Logs)    │ │  (Metrics)  │ │ (Dashboards)│  │
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘  │
│                                                                                      │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐  │
│  │ AppDynamics │ │    CA7      │ │   CICS      │ │  OpenShift  │ │   Jenkins   │  │
│  │   (APM)     │ │  (Batch)    │ │ CWS Direct  │ │    (K8s)    │ │   (CI/CD)   │  │
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘  │
│                                                                                      │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐                                   │
│  │  xMatters   │ │   Teams     │ │  Okta/AD    │                                   │
│  │  (Paging)   │ │   (Collab)  │ │ (Identity)  │                                   │
│  └─────────────┘ └─────────────┘ └─────────────┘                                   │
│                                                                                      │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

## Component Descriptions

### Presentation Layer

The unified web interface that adapts based on user persona (L1, L2, SRE, etc.).

**Unified Dashboard**: Single pane of glass showing alerts, incidents, health status, and recent changes. Consolidates what currently requires BigPanda + ServiceNow + multiple tools.

**AI Chat Interface**: Natural language interface for querying system state, finding runbooks, and getting AI-guided troubleshooting. Provides source citations for all responses.

**Runbook Browser**: Searchable repository of all runbooks consolidated from ServiceNow, Confluence, and SharePoint. Includes both human-readable and executable formats.

**Health Console**: On-demand health checks across all platforms (mainframe, OpenShift, distributed) with AI-interpreted results.

### API Gateway

Single entry point handling authentication via Okta/AD integration, authorization based on persona/role, and rate limiting. All requests are logged for audit.

### Core Services

**Alert Service**: Receives normalized alerts from BigPanda, manages alert lifecycle, triggers correlation engine.

**Incident Service**: Bidirectional sync with ServiceNow incidents, manages incident timeline, tracks resolution.

**Runbook Service**: Manages runbook repository, handles execution orchestration, integrates with Ansible for automation.

**Health Check Service**: Orchestrates health checks across platforms, stores results, provides AI interpretation.

**Change Service**: Ingests changes from ServiceNow, correlates with incidents/alerts.

**Correlation Engine**: Links alerts, incidents, and changes to identify probable root cause.

### AI Services

**AI Orchestration**: Coordinates all AI capabilities, manages conversation context, routes queries.

**RAG Engine**: Retrieval-Augmented Generation using vector database of runbooks, incidents, and documentation. Provides source citations.

**Action Planner**: Determines appropriate actions based on context, assesses risk, manages approval workflow.

**Persona Adapter**: Adjusts AI responses based on user role (L1 gets simplified guidance, L2 gets technical detail).

### Integration Services

Adapters for each external system, handling authentication, data normalization, and bidirectional sync where needed.

### Data Layer

**PostgreSQL**: Operational data (alerts, incidents, changes, runbooks, users).

**Vector DB**: Embeddings for semantic search (runbooks, past incidents, documentation).

**Redis**: Caching, real-time features, session management.

**Audit Log**: Immutable log of all actions, suggestions, approvals (30-day retention).

**Config Store**: System configuration, integration credentials (encrypted).

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    OpenShift Cluster                         │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                 ops-cockpit namespace                  │  │
│  │                                                        │  │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐    │  │
│  │  │Frontend │ │API GW   │ │Core Svcs│ │AI Svcs  │    │  │
│  │  │(3 pods) │ │(2 pods) │ │(3 pods) │ │(2 pods) │    │  │
│  │  └─────────┘ └─────────┘ └─────────┘ └─────────┘    │  │
│  │                                                        │  │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐                 │  │
│  │  │Postgres │ │VectorDB │ │ Redis   │                 │  │
│  │  │(HA)     │ │(HA)     │ │(HA)     │                 │  │
│  │  └─────────┘ └─────────┘ └─────────┘                 │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

Deployed on existing OpenShift on-premises infrastructure for consistency with current environment.
