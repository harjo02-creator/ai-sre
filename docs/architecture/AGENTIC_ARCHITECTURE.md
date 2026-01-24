# Agentic Architecture - MCP Servers & A2A Agent Cards

## Overview

This document defines how the DDD bounded contexts interconnect in an agentic framework using two complementary protocols:

1. **MCP (Model Context Protocol)** - Anthropic's open standard for connecting AI models to tools and data sources. Each bounded context exposes its capabilities as an MCP server.

2. **A2A (Agent-to-Agent Protocol)** - Google's open protocol for agent-to-agent communication. Each bounded context has an Agent Card for discovery and inter-agent collaboration.

Together, these protocols enable a multi-agent architecture where domain agents can discover each other, negotiate capabilities, and collaborate on complex workflows while maintaining human-in-the-loop controls.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                              AGENTIC ARCHITECTURE - MULTI-AGENT SYSTEM                               │
│                                                                                                      │
│  ┌─────────────────────────────────────────────────────────────────────────────────────────────┐   │
│  │                              ORCHESTRATION LAYER                                              │   │
│  │                                                                                               │   │
│  │   ┌─────────────────────────────────────────────────────────────────────────────────────┐  │   │
│  │   │                         SUPERVISOR AGENT (Orchestrator)                              │  │   │
│  │   │                                                                                       │  │   │
│  │   │  • Discovers available domain agents via Agent Registry                              │  │   │
│  │   │  • Plans multi-step workflows across domains                                         │  │   │
│  │   │  • Coordinates human-in-the-loop approvals                                           │  │   │
│  │   │  • Manages conversation context and persona adaptation                               │  │   │
│  │   │  • Routes requests to appropriate domain agents                                      │  │   │
│  │   └─────────────────────────────────────────────────────────────────────────────────────┘  │   │
│  │                                              │                                              │   │
│  │                                              ▼                                              │   │
│  │   ┌─────────────────────────────────────────────────────────────────────────────────────┐  │   │
│  │   │                              AGENT REGISTRY                                          │  │   │
│  │   │                                                                                       │  │   │
│  │   │  • Stores Agent Cards for all domain agents                                          │  │   │
│  │   │  • Provides discovery via well-known URIs and search                                 │  │   │
│  │   │  • Tracks agent health and availability                                              │  │   │
│  │   │  • Manages agent versioning and capabilities                                         │  │   │
│  │   └─────────────────────────────────────────────────────────────────────────────────────┘  │   │
│  └─────────────────────────────────────────────────────────────────────────────────────────────┘   │
│                                              │                                                      │
│                                              ▼                                                      │
│  ┌─────────────────────────────────────────────────────────────────────────────────────────────┐   │
│  │                              DOMAIN AGENT LAYER                                              │   │
│  │                                                                                               │   │
│  │   Each bounded context is BOTH an MCP Server AND an A2A Agent                               │   │
│  │                                                                                               │   │
│  │   ┌───────────────┐  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐              │   │
│  │   │   Identity    │  │    Audit      │  │  Integration  │  │    Alert      │              │   │
│  │   │    Agent      │  │    Agent      │  │    Agent      │  │    Agent      │              │   │
│  │   │               │  │               │  │               │  │               │              │   │
│  │   │ MCP + A2A     │  │ MCP + A2A     │  │ MCP + A2A     │  │ MCP + A2A     │              │   │
│  │   └───────────────┘  └───────────────┘  └───────────────┘  └───────────────┘              │   │
│  │                                                                                               │   │
│  │   ┌───────────────┐  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐              │   │
│  │   │   Incident    │  │   Runbook     │  │    Change     │  │  Correlation  │              │   │
│  │   │    Agent      │  │    Agent      │  │    Agent      │  │    Agent      │              │   │
│  │   │               │  │               │  │               │  │               │              │   │
│  │   │ MCP + A2A     │  │ MCP + A2A     │  │ MCP + A2A     │  │ MCP + A2A     │              │   │
│  │   └───────────────┘  └───────────────┘  └───────────────┘  └───────────────┘              │   │
│  │                                                                                               │   │
│  │   ┌───────────────┐  ┌───────────────┐                                                      │   │
│  │   │  Health Check │  │ AI Knowledge  │                                                      │   │
│  │   │    Agent      │  │    Agent      │                                                      │   │
│  │   │               │  │               │                                                      │   │
│  │   │ MCP + A2A     │  │ MCP + A2A     │                                                      │   │
│  │   └───────────────┘  └───────────────┘                                                      │   │
│  └─────────────────────────────────────────────────────────────────────────────────────────────┘   │
│                                              │                                                      │
│                                              ▼                                                      │
│  ┌─────────────────────────────────────────────────────────────────────────────────────────────┐   │
│  │                              EVENT BUS (Domain Events)                                       │   │
│  │                                                                                               │   │
│  │   • Agents publish domain events                                                             │   │
│  │   • Agents subscribe to events from other domains                                            │   │
│  │   • Enables reactive, loosely-coupled communication                                          │   │
│  │   • Supports event sourcing for audit trail                                                  │   │
│  └─────────────────────────────────────────────────────────────────────────────────────────────┘   │
│                                                                                                      │
└─────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

## Protocol Roles

### MCP (Model Context Protocol) - Tool Access

MCP enables AI models to access domain capabilities as tools. Each domain agent exposes:

| MCP Primitive | Purpose | Example |
|---------------|---------|---------|
| **Tools** | Executable actions | `acknowledge_alert`, `execute_runbook`, `create_incident` |
| **Resources** | Read-only data access | `alert://active`, `runbook://RB-001`, `incident://INC-123` |
| **Prompts** | Pre-defined interaction templates | `diagnose_alert`, `suggest_runbook`, `summarize_incident` |

### A2A (Agent-to-Agent Protocol) - Agent Collaboration

A2A enables agents to discover and collaborate with each other:

| A2A Concept | Purpose | Example |
|-------------|---------|---------|
| **Agent Card** | Self-description for discovery | JSON document at `/.well-known/agent.json` |
| **Skills** | Capabilities the agent offers | `alert_triage`, `runbook_execution`, `incident_management` |
| **Tasks** | Work items exchanged between agents | `TriageAlertTask`, `ExecuteRunbookTask` |
| **Messages** | Communication during task execution | Status updates, clarification requests |

## Domain Agent Specifications

### 1. Identity & Access Agent

**MCP Server Configuration:**
```yaml
name: identity-access-agent
version: "1.0.0"
description: "Authentication, authorization, and RBAC management"

tools:
  - name: authenticate_user
    description: "Authenticate a user and return session token"
    inputSchema:
      type: object
      properties:
        userId: { type: string }
        method: { type: string, enum: [okta, ad, api_key] }
      required: [userId, method]
    
  - name: check_permission
    description: "Check if user has permission for an action"
    inputSchema:
      type: object
      properties:
        userId: { type: string }
        action: { type: string }
        resource: { type: string }
      required: [userId, action, resource]
    
  - name: get_user_context
    description: "Get user's persona, permissions, and team memberships"
    inputSchema:
      type: object
      properties:
        userId: { type: string }
      required: [userId]
    
  - name: elevate_permissions
    description: "Request temporary permission elevation (emergency mode)"
    inputSchema:
      type: object
      properties:
        userId: { type: string }
        reason: { type: string }
        incidentId: { type: string }
        duration: { type: integer, description: "Minutes" }
      required: [userId, reason, incidentId]

resources:
  - uri: "user://{userId}"
    name: "User Profile"
    description: "User details, persona, and permissions"
    mimeType: "application/json"
    
  - uri: "role://{roleId}"
    name: "Role Definition"
    description: "Role permissions and tier"
    mimeType: "application/json"

prompts:
  - name: explain_permissions
    description: "Explain what actions a user can perform"
    arguments:
      - name: userId
        required: true
```

**A2A Agent Card:**
```json
{
  "name": "Identity & Access Agent",
  "description": "Manages authentication, authorization, and RBAC for the Operations Cockpit",
  "url": "https://ops-cockpit.internal/agents/identity",
  "version": "1.0.0",
  "provider": {
    "organization": "Platform Team",
    "contactEmail": "platform-team@company.com"
  },
  "capabilities": {
    "streaming": false,
    "pushNotifications": true
  },
  "authentication": {
    "schemes": ["Bearer"],
    "credentials": "Required for all operations"
  },
  "skills": [
    {
      "id": "user_authentication",
      "name": "User Authentication",
      "description": "Authenticate users via Okta or Active Directory",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "Authenticate user john.doe@company.com",
        "Validate API key for service account"
      ]
    },
    {
      "id": "permission_check",
      "name": "Permission Verification",
      "description": "Verify if a user has permission to perform an action",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "Can user X execute runbook Y?",
        "Does user have L2 approval rights?"
      ]
    },
    {
      "id": "emergency_elevation",
      "name": "Emergency Permission Elevation",
      "description": "Temporarily elevate permissions during incidents",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "Elevate L1 to L2 for incident INC-123"
      ]
    }
  ]
}
```

### 2. Audit Agent

**MCP Server Configuration:**
```yaml
name: audit-agent
version: "1.0.0"
description: "Compliance logging and audit trail management"

tools:
  - name: log_action
    description: "Log an auditable action"
    inputSchema:
      type: object
      properties:
        actor: { type: object }
        action: { type: string }
        resource: { type: object }
        context: { type: object }
        outcome: { type: string, enum: [SUCCESS, FAILURE, DENIED, TIMEOUT] }
      required: [actor, action, resource, outcome]
    
  - name: query_audit_log
    description: "Query audit entries with filters"
    inputSchema:
      type: object
      properties:
        filters:
          type: object
          properties:
            userId: { type: string }
            action: { type: string }
            resourceType: { type: string }
            startTime: { type: string, format: date-time }
            endTime: { type: string, format: date-time }
        pagination:
          type: object
          properties:
            limit: { type: integer }
            offset: { type: integer }
    
  - name: export_compliance_report
    description: "Export audit log for compliance"
    inputSchema:
      type: object
      properties:
        startDate: { type: string, format: date }
        endDate: { type: string, format: date }
        format: { type: string, enum: [json, csv, pdf] }
      required: [startDate, endDate, format]

resources:
  - uri: "audit://entry/{entryId}"
    name: "Audit Entry"
    description: "Single audit log entry"
    mimeType: "application/json"
    
  - uri: "audit://summary/{date}"
    name: "Daily Audit Summary"
    description: "Summary of audit activity for a date"
    mimeType: "application/json"
```

**A2A Agent Card:**
```json
{
  "name": "Audit Agent",
  "description": "Manages compliance logging and audit trail for all operations",
  "url": "https://ops-cockpit.internal/agents/audit",
  "version": "1.0.0",
  "provider": {
    "organization": "Platform Team",
    "contactEmail": "platform-team@company.com"
  },
  "capabilities": {
    "streaming": false,
    "pushNotifications": false
  },
  "authentication": {
    "schemes": ["Bearer"],
    "credentials": "Required for all operations"
  },
  "skills": [
    {
      "id": "action_logging",
      "name": "Action Logging",
      "description": "Log auditable actions from any domain",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"]
    },
    {
      "id": "audit_query",
      "name": "Audit Query",
      "description": "Query audit trail with filters",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"]
    },
    {
      "id": "compliance_export",
      "name": "Compliance Export",
      "description": "Export audit data for compliance reporting",
      "inputModes": ["application/json"],
      "outputModes": ["application/json", "text/csv", "application/pdf"]
    }
  ]
}
```

### 3. Alert Management Agent

**MCP Server Configuration:**
```yaml
name: alert-management-agent
version: "1.0.0"
description: "Alert ingestion, normalization, and lifecycle management"

tools:
  - name: get_active_alerts
    description: "Get all active alerts with optional filters"
    inputSchema:
      type: object
      properties:
        severity: { type: string, enum: [CRITICAL, HIGH, MEDIUM, LOW, INFO] }
        source: { type: string }
        affectedSystem: { type: string }
        limit: { type: integer, default: 50 }
    
  - name: get_alert_details
    description: "Get detailed information about a specific alert"
    inputSchema:
      type: object
      properties:
        alertId: { type: string }
      required: [alertId]
    
  - name: acknowledge_alert
    description: "Acknowledge an alert"
    inputSchema:
      type: object
      properties:
        alertId: { type: string }
        userId: { type: string }
        notes: { type: string }
      required: [alertId, userId]
    
  - name: escalate_alert
    description: "Escalate an alert to L2"
    inputSchema:
      type: object
      properties:
        alertId: { type: string }
        userId: { type: string }
        reason: { type: string }
        targetTeam: { type: string }
      required: [alertId, userId, reason]
    
  - name: resolve_alert
    description: "Mark an alert as resolved"
    inputSchema:
      type: object
      properties:
        alertId: { type: string }
        userId: { type: string }
        resolution: { type: string }
        rootCause: { type: string }
      required: [alertId, userId, resolution]
    
  - name: enrich_alert
    description: "Add enrichment data to an alert"
    inputSchema:
      type: object
      properties:
        alertId: { type: string }
        enrichmentType: { type: string }
        data: { type: object }
      required: [alertId, enrichmentType, data]

resources:
  - uri: "alert://{alertId}"
    name: "Alert Details"
    description: "Full alert information including timeline"
    mimeType: "application/json"
    
  - uri: "alert://active"
    name: "Active Alerts"
    description: "List of all active alerts"
    mimeType: "application/json"
    
  - uri: "alert://source/{source}"
    name: "Alerts by Source"
    description: "Alerts from a specific monitoring source"
    mimeType: "application/json"

prompts:
  - name: triage_alert
    description: "Guide through alert triage process"
    arguments:
      - name: alertId
        required: true
        
  - name: summarize_alert_context
    description: "Summarize alert with related context"
    arguments:
      - name: alertId
        required: true
```

**A2A Agent Card:**
```json
{
  "name": "Alert Management Agent",
  "description": "Manages alert lifecycle from ingestion through resolution",
  "url": "https://ops-cockpit.internal/agents/alerts",
  "version": "1.0.0",
  "provider": {
    "organization": "SRE/Platform Team",
    "contactEmail": "sre-team@company.com"
  },
  "capabilities": {
    "streaming": true,
    "pushNotifications": true
  },
  "authentication": {
    "schemes": ["Bearer"],
    "credentials": "Required for all operations"
  },
  "skills": [
    {
      "id": "alert_triage",
      "name": "Alert Triage",
      "description": "Triage incoming alerts, determine severity and routing",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "Triage alert ALT-12345",
        "What's the severity of this CPU alert?"
      ]
    },
    {
      "id": "alert_lifecycle",
      "name": "Alert Lifecycle Management",
      "description": "Acknowledge, escalate, or resolve alerts",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "Acknowledge alert ALT-12345",
        "Escalate to L2 mainframe team"
      ]
    },
    {
      "id": "alert_enrichment",
      "name": "Alert Enrichment",
      "description": "Enrich alerts with additional context",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "Add runbook reference to alert",
        "Link alert to recent change"
      ]
    }
  ]
}
```

### 4. Incident Management Agent

**MCP Server Configuration:**
```yaml
name: incident-management-agent
version: "1.0.0"
description: "Incident lifecycle and ServiceNow synchronization"

tools:
  - name: get_active_incidents
    description: "Get all active incidents"
    inputSchema:
      type: object
      properties:
        priority: { type: string, enum: [P1, P2, P3, P4] }
        status: { type: string }
        assignee: { type: string }
        limit: { type: integer, default: 50 }
    
  - name: get_incident_details
    description: "Get detailed incident information"
    inputSchema:
      type: object
      properties:
        incidentId: { type: string }
      required: [incidentId]
    
  - name: create_incident
    description: "Create a new incident"
    inputSchema:
      type: object
      properties:
        title: { type: string }
        description: { type: string }
        priority: { type: string, enum: [P1, P2, P3, P4] }
        category: { type: string }
        affectedServices: { type: array, items: { type: string } }
        linkedAlerts: { type: array, items: { type: string } }
      required: [title, description, priority]
    
  - name: update_incident
    description: "Update incident status or details"
    inputSchema:
      type: object
      properties:
        incidentId: { type: string }
        status: { type: string }
        notes: { type: string }
        assignee: { type: string }
      required: [incidentId]
    
  - name: link_to_incident
    description: "Link alerts, changes, or runbook executions to incident"
    inputSchema:
      type: object
      properties:
        incidentId: { type: string }
        linkType: { type: string, enum: [alert, change, runbook_execution] }
        linkedId: { type: string }
      required: [incidentId, linkType, linkedId]
    
  - name: enable_emergency_mode
    description: "Enable emergency mode for faster approvals"
    inputSchema:
      type: object
      properties:
        incidentId: { type: string }
        reason: { type: string }
        requestedBy: { type: string }
      required: [incidentId, reason, requestedBy]
    
  - name: sync_to_servicenow
    description: "Sync incident to ServiceNow"
    inputSchema:
      type: object
      properties:
        incidentId: { type: string }
      required: [incidentId]

resources:
  - uri: "incident://{incidentId}"
    name: "Incident Details"
    description: "Full incident information with timeline"
    mimeType: "application/json"
    
  - uri: "incident://active"
    name: "Active Incidents"
    description: "List of all active incidents"
    mimeType: "application/json"

prompts:
  - name: summarize_incident
    description: "Summarize incident status and timeline"
    arguments:
      - name: incidentId
        required: true
        
  - name: suggest_resolution
    description: "Suggest resolution steps based on incident context"
    arguments:
      - name: incidentId
        required: true
```

**A2A Agent Card:**
```json
{
  "name": "Incident Management Agent",
  "description": "Manages incident lifecycle and ServiceNow integration",
  "url": "https://ops-cockpit.internal/agents/incidents",
  "version": "1.0.0",
  "provider": {
    "organization": "SRE/Platform Team",
    "contactEmail": "sre-team@company.com"
  },
  "capabilities": {
    "streaming": true,
    "pushNotifications": true
  },
  "authentication": {
    "schemes": ["Bearer"],
    "credentials": "Required for all operations"
  },
  "skills": [
    {
      "id": "incident_management",
      "name": "Incident Lifecycle Management",
      "description": "Create, update, and resolve incidents",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "Create P2 incident for database outage",
        "Update incident status to investigating"
      ]
    },
    {
      "id": "emergency_mode",
      "name": "Emergency Mode Activation",
      "description": "Enable emergency mode for faster approvals",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "Enable emergency mode for INC-123"
      ]
    },
    {
      "id": "servicenow_sync",
      "name": "ServiceNow Synchronization",
      "description": "Sync incidents bidirectionally with ServiceNow",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"]
    }
  ]
}
```

### 5. Runbook Agent

**MCP Server Configuration:**
```yaml
name: runbook-agent
version: "1.0.0"
description: "Runbook repository and execution engine"

tools:
  - name: search_runbooks
    description: "Search for runbooks by keyword or criteria"
    inputSchema:
      type: object
      properties:
        query: { type: string }
        platform: { type: string, enum: [MAINFRAME, OPENSHIFT, DISTRIBUTED, MIDDLEWARE] }
        riskLevel: { type: string, enum: [LOW, MEDIUM, HIGH, CRITICAL] }
        tags: { type: array, items: { type: string } }
        limit: { type: integer, default: 10 }
    
  - name: get_runbook
    description: "Get runbook details and steps"
    inputSchema:
      type: object
      properties:
        runbookId: { type: string }
      required: [runbookId]
    
  - name: validate_runbook_preconditions
    description: "Check if runbook preconditions are met"
    inputSchema:
      type: object
      properties:
        runbookId: { type: string }
        parameters: { type: object }
      required: [runbookId]
    
  - name: request_runbook_execution
    description: "Request runbook execution (may require approval)"
    inputSchema:
      type: object
      properties:
        runbookId: { type: string }
        parameters: { type: object }
        requestedBy: { type: string }
        linkedIncident: { type: string }
        linkedChange: { type: string }
        emergencyMode: { type: boolean, default: false }
      required: [runbookId, requestedBy]
    
  - name: approve_runbook_execution
    description: "Approve a pending runbook execution"
    inputSchema:
      type: object
      properties:
        executionId: { type: string }
        approvedBy: { type: string }
        notes: { type: string }
      required: [executionId, approvedBy]
    
  - name: get_execution_status
    description: "Get status of a runbook execution"
    inputSchema:
      type: object
      properties:
        executionId: { type: string }
      required: [executionId]
    
  - name: abort_execution
    description: "Abort a running execution"
    inputSchema:
      type: object
      properties:
        executionId: { type: string }
        abortedBy: { type: string }
        reason: { type: string }
      required: [executionId, abortedBy, reason]

resources:
  - uri: "runbook://{runbookId}"
    name: "Runbook Definition"
    description: "Full runbook with steps and parameters"
    mimeType: "application/json"
    
  - uri: "runbook://platform/{platform}"
    name: "Runbooks by Platform"
    description: "All runbooks for a specific platform"
    mimeType: "application/json"
    
  - uri: "execution://{executionId}"
    name: "Execution Details"
    description: "Runbook execution status and results"
    mimeType: "application/json"

prompts:
  - name: suggest_runbook
    description: "Suggest appropriate runbook for an alert or incident"
    arguments:
      - name: alertId
        required: false
      - name: incidentId
        required: false
      - name: symptoms
        required: false
        
  - name: explain_runbook_steps
    description: "Explain runbook steps in context of current situation"
    arguments:
      - name: runbookId
        required: true
      - name: persona
        required: true
```

**A2A Agent Card:**
```json
{
  "name": "Runbook Agent",
  "description": "Manages runbook repository and orchestrates execution with approvals",
  "url": "https://ops-cockpit.internal/agents/runbooks",
  "version": "1.0.0",
  "provider": {
    "organization": "SRE/Platform Team",
    "contactEmail": "sre-team@company.com"
  },
  "capabilities": {
    "streaming": true,
    "pushNotifications": true
  },
  "authentication": {
    "schemes": ["Bearer"],
    "credentials": "Required for all operations"
  },
  "skills": [
    {
      "id": "runbook_search",
      "name": "Runbook Search",
      "description": "Search and recommend runbooks based on context",
      "inputModes": ["application/json", "text/plain"],
      "outputModes": ["application/json"],
      "examples": [
        "Find runbook for CA7 job restart",
        "What runbook handles database connection issues?"
      ]
    },
    {
      "id": "runbook_execution",
      "name": "Runbook Execution",
      "description": "Execute runbooks with approval workflow",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "Execute RB-MF-001 for job BATCH123",
        "Run health check runbook for OpenShift cluster"
      ]
    },
    {
      "id": "execution_monitoring",
      "name": "Execution Monitoring",
      "description": "Monitor and control runbook executions",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "What's the status of execution EX-456?",
        "Abort execution EX-789"
      ]
    }
  ]
}
```

### 6. Change Management Agent

**MCP Server Configuration:**
```yaml
name: change-management-agent
version: "1.0.0"
description: "Change tracking and correlation"

tools:
  - name: get_recent_changes
    description: "Get recent changes within a time window"
    inputSchema:
      type: object
      properties:
        startTime: { type: string, format: date-time }
        endTime: { type: string, format: date-time }
        affectedSystem: { type: string }
        changeType: { type: string, enum: [STANDARD, NORMAL, EMERGENCY] }
        limit: { type: integer, default: 50 }
    
  - name: get_change_details
    description: "Get detailed change information"
    inputSchema:
      type: object
      properties:
        changeId: { type: string }
      required: [changeId]
    
  - name: find_changes_for_system
    description: "Find changes affecting a specific system"
    inputSchema:
      type: object
      properties:
        systemId: { type: string }
        hoursBack: { type: integer, default: 24 }
      required: [systemId]
    
  - name: create_emergency_change
    description: "Create an emergency change record"
    inputSchema:
      type: object
      properties:
        title: { type: string }
        description: { type: string }
        affectedSystems: { type: array, items: { type: string } }
        linkedIncident: { type: string }
        implementedBy: { type: string }
      required: [title, description, linkedIncident, implementedBy]
    
  - name: sync_from_servicenow
    description: "Sync changes from ServiceNow"
    inputSchema:
      type: object
      properties:
        since: { type: string, format: date-time }

resources:
  - uri: "change://{changeId}"
    name: "Change Details"
    description: "Full change record with tasks and approvals"
    mimeType: "application/json"
    
  - uri: "change://recent"
    name: "Recent Changes"
    description: "Changes in the last 24 hours"
    mimeType: "application/json"
    
  - uri: "change://window/{date}"
    name: "Change Window"
    description: "Changes scheduled for a specific date"
    mimeType: "application/json"
```

**A2A Agent Card:**
```json
{
  "name": "Change Management Agent",
  "description": "Tracks changes and correlates with incidents and alerts",
  "url": "https://ops-cockpit.internal/agents/changes",
  "version": "1.0.0",
  "provider": {
    "organization": "SRE/Platform Team",
    "contactEmail": "sre-team@company.com"
  },
  "capabilities": {
    "streaming": false,
    "pushNotifications": true
  },
  "authentication": {
    "schemes": ["Bearer"],
    "credentials": "Required for all operations"
  },
  "skills": [
    {
      "id": "change_tracking",
      "name": "Change Tracking",
      "description": "Track and query changes from ServiceNow",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "What changes happened in the last 4 hours?",
        "Show changes affecting PROD-DB-01"
      ]
    },
    {
      "id": "emergency_change",
      "name": "Emergency Change Creation",
      "description": "Create emergency change records for incidents",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "Create emergency change for incident INC-123"
      ]
    }
  ]
}
```

### 7. Correlation Agent

**MCP Server Configuration:**
```yaml
name: correlation-agent
version: "1.0.0"
description: "Alert-change-incident correlation and root cause analysis"

tools:
  - name: correlate_alert
    description: "Find correlations for an alert"
    inputSchema:
      type: object
      properties:
        alertId: { type: string }
        includeChanges: { type: boolean, default: true }
        includeRelatedAlerts: { type: boolean, default: true }
        timeWindowHours: { type: integer, default: 4 }
      required: [alertId]
    
  - name: find_probable_cause
    description: "Analyze probable root cause for an incident"
    inputSchema:
      type: object
      properties:
        incidentId: { type: string }
        confidenceThreshold: { type: number, default: 0.7 }
      required: [incidentId]
    
  - name: get_correlation_group
    description: "Get a correlation group and its members"
    inputSchema:
      type: object
      properties:
        groupId: { type: string }
      required: [groupId]
    
  - name: create_correlation
    description: "Manually create a correlation between items"
    inputSchema:
      type: object
      properties:
        primaryType: { type: string, enum: [alert, incident, change] }
        primaryId: { type: string }
        relatedType: { type: string, enum: [alert, incident, change] }
        relatedId: { type: string }
        correlationType: { type: string }
        confidence: { type: number }
      required: [primaryType, primaryId, relatedType, relatedId]

resources:
  - uri: "correlation://group/{groupId}"
    name: "Correlation Group"
    description: "Group of correlated items"
    mimeType: "application/json"
    
  - uri: "correlation://alert/{alertId}"
    name: "Alert Correlations"
    description: "All correlations for an alert"
    mimeType: "application/json"

prompts:
  - name: explain_correlation
    description: "Explain why items are correlated"
    arguments:
      - name: groupId
        required: true
        
  - name: root_cause_analysis
    description: "Perform root cause analysis for incident"
    arguments:
      - name: incidentId
        required: true
```

**A2A Agent Card:**
```json
{
  "name": "Correlation Agent",
  "description": "Correlates alerts, changes, and incidents to identify root causes",
  "url": "https://ops-cockpit.internal/agents/correlation",
  "version": "1.0.0",
  "provider": {
    "organization": "SRE/Platform Team",
    "contactEmail": "sre-team@company.com"
  },
  "capabilities": {
    "streaming": false,
    "pushNotifications": true
  },
  "authentication": {
    "schemes": ["Bearer"],
    "credentials": "Required for all operations"
  },
  "skills": [
    {
      "id": "correlation_analysis",
      "name": "Correlation Analysis",
      "description": "Find correlations between alerts, changes, and incidents",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "What changes might have caused this alert?",
        "Are these alerts related?"
      ]
    },
    {
      "id": "root_cause_analysis",
      "name": "Root Cause Analysis",
      "description": "Identify probable root cause for incidents",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "What's the probable cause of incident INC-123?"
      ]
    }
  ]
}
```

### 8. Health Check Agent

**MCP Server Configuration:**
```yaml
name: health-check-agent
version: "1.0.0"
description: "On-demand diagnostics and health checks"

tools:
  - name: list_health_checks
    description: "List available health checks"
    inputSchema:
      type: object
      properties:
        platform: { type: string, enum: [MAINFRAME, OPENSHIFT, DISTRIBUTED, MIDDLEWARE] }
        targetSystem: { type: string }
    
  - name: run_health_check
    description: "Execute a health check"
    inputSchema:
      type: object
      properties:
        checkId: { type: string }
        targetSystem: { type: string }
        parameters: { type: object }
        requestedBy: { type: string }
      required: [checkId, requestedBy]
    
  - name: get_health_check_result
    description: "Get results of a health check execution"
    inputSchema:
      type: object
      properties:
        resultId: { type: string }
      required: [resultId]
    
  - name: get_system_health_summary
    description: "Get overall health summary for a system"
    inputSchema:
      type: object
      properties:
        systemId: { type: string }
      required: [systemId]

resources:
  - uri: "healthcheck://{checkId}"
    name: "Health Check Definition"
    description: "Health check configuration and thresholds"
    mimeType: "application/json"
    
  - uri: "healthcheck://result/{resultId}"
    name: "Health Check Result"
    description: "Results of a health check execution"
    mimeType: "application/json"
    
  - uri: "healthcheck://system/{systemId}"
    name: "System Health"
    description: "Current health status of a system"
    mimeType: "application/json"

prompts:
  - name: interpret_health_results
    description: "Interpret health check results for the user's persona"
    arguments:
      - name: resultId
        required: true
      - name: persona
        required: true
        
  - name: suggest_health_checks
    description: "Suggest relevant health checks for a situation"
    arguments:
      - name: alertId
        required: false
      - name: symptoms
        required: false
```

**A2A Agent Card:**
```json
{
  "name": "Health Check Agent",
  "description": "Executes on-demand diagnostics and health checks across platforms",
  "url": "https://ops-cockpit.internal/agents/healthcheck",
  "version": "1.0.0",
  "provider": {
    "organization": "SRE/Platform Team",
    "contactEmail": "sre-team@company.com"
  },
  "capabilities": {
    "streaming": true,
    "pushNotifications": true
  },
  "authentication": {
    "schemes": ["Bearer"],
    "credentials": "Required for all operations"
  },
  "skills": [
    {
      "id": "health_check_execution",
      "name": "Health Check Execution",
      "description": "Run diagnostic health checks on systems",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "Run health check on PROD-DB-01",
        "Check OpenShift cluster health"
      ]
    },
    {
      "id": "health_interpretation",
      "name": "Health Result Interpretation",
      "description": "Interpret health check results with AI assistance",
      "inputModes": ["application/json"],
      "outputModes": ["application/json", "text/plain"],
      "examples": [
        "What do these health check results mean?",
        "Is this system healthy?"
      ]
    }
  ]
}
```

### 9. Integration Agent (Anti-Corruption Layer)

**MCP Server Configuration:**
```yaml
name: integration-agent
version: "1.0.0"
description: "External system adapters and anti-corruption layer"

tools:
  - name: query_bigpanda
    description: "Query BigPanda for events"
    inputSchema:
      type: object
      properties:
        query: { type: string }
        timeRange: { type: object }
        limit: { type: integer }
    
  - name: query_servicenow
    description: "Query ServiceNow for records"
    inputSchema:
      type: object
      properties:
        table: { type: string }
        query: { type: string }
        fields: { type: array, items: { type: string } }
    
  - name: query_splunk
    description: "Execute Splunk search"
    inputSchema:
      type: object
      properties:
        search: { type: string }
        earliest: { type: string }
        latest: { type: string }
    
  - name: query_prometheus
    description: "Query Prometheus metrics"
    inputSchema:
      type: object
      properties:
        query: { type: string }
        start: { type: string }
        end: { type: string }
        step: { type: string }
    
  - name: query_grafana
    description: "Query Grafana dashboards"
    inputSchema:
      type: object
      properties:
        dashboardId: { type: string }
        panelId: { type: integer }
        timeRange: { type: object }
    
  - name: execute_ansible
    description: "Execute Ansible playbook"
    inputSchema:
      type: object
      properties:
        playbookId: { type: string }
        inventory: { type: string }
        extraVars: { type: object }
        requestedBy: { type: string }
      required: [playbookId, requestedBy]
    
  - name: query_openshift
    description: "Query OpenShift cluster"
    inputSchema:
      type: object
      properties:
        cluster: { type: string }
        resource: { type: string }
        namespace: { type: string }
        name: { type: string }

resources:
  - uri: "adapter://bigpanda/status"
    name: "BigPanda Adapter Status"
    mimeType: "application/json"
    
  - uri: "adapter://servicenow/status"
    name: "ServiceNow Adapter Status"
    mimeType: "application/json"
    
  - uri: "adapter://all/status"
    name: "All Adapter Status"
    mimeType: "application/json"
```

**A2A Agent Card:**
```json
{
  "name": "Integration Agent",
  "description": "Provides unified access to external systems via adapters",
  "url": "https://ops-cockpit.internal/agents/integration",
  "version": "1.0.0",
  "provider": {
    "organization": "Platform Team",
    "contactEmail": "platform-team@company.com"
  },
  "capabilities": {
    "streaming": true,
    "pushNotifications": false
  },
  "authentication": {
    "schemes": ["Bearer"],
    "credentials": "Required for all operations"
  },
  "skills": [
    {
      "id": "bigpanda_integration",
      "name": "BigPanda Integration",
      "description": "Query and interact with BigPanda event management",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"]
    },
    {
      "id": "servicenow_integration",
      "name": "ServiceNow Integration",
      "description": "Query and update ServiceNow records",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"]
    },
    {
      "id": "observability_integration",
      "name": "Observability Integration",
      "description": "Query Splunk, Prometheus, Grafana, AppDynamics",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"]
    },
    {
      "id": "automation_integration",
      "name": "Automation Integration",
      "description": "Execute Ansible playbooks and scripts",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"]
    }
  ]
}
```

### 10. AI Knowledge Agent

**MCP Server Configuration:**
```yaml
name: ai-knowledge-agent
version: "1.0.0"
description: "RAG engine, knowledge retrieval, and AI-assisted responses"

tools:
  - name: search_knowledge
    description: "Semantic search across knowledge base"
    inputSchema:
      type: object
      properties:
        query: { type: string }
        sources: { type: array, items: { type: string } }
        limit: { type: integer, default: 5 }
      required: [query]
    
  - name: get_contextual_answer
    description: "Get AI-generated answer with citations"
    inputSchema:
      type: object
      properties:
        question: { type: string }
        context: { type: object }
        persona: { type: string }
      required: [question]
    
  - name: suggest_actions
    description: "Get AI-suggested actions for a situation"
    inputSchema:
      type: object
      properties:
        alertId: { type: string }
        incidentId: { type: string }
        symptoms: { type: string }
        persona: { type: string }
    
  - name: explain_for_persona
    description: "Explain technical content adapted for persona"
    inputSchema:
      type: object
      properties:
        content: { type: string }
        persona: { type: string }
        detailLevel: { type: string, enum: [brief, standard, detailed] }
      required: [content, persona]
    
  - name: start_conversation
    description: "Start a new AI conversation"
    inputSchema:
      type: object
      properties:
        userId: { type: string }
        persona: { type: string }
        initialContext: { type: object }
      required: [userId, persona]
    
  - name: continue_conversation
    description: "Continue an existing conversation"
    inputSchema:
      type: object
      properties:
        conversationId: { type: string }
        message: { type: string }
      required: [conversationId, message]

resources:
  - uri: "knowledge://document/{documentId}"
    name: "Knowledge Document"
    description: "A document in the knowledge base"
    mimeType: "application/json"
    
  - uri: "knowledge://search/{query}"
    name: "Knowledge Search Results"
    description: "Search results for a query"
    mimeType: "application/json"
    
  - uri: "conversation://{conversationId}"
    name: "Conversation History"
    description: "AI conversation history"
    mimeType: "application/json"

prompts:
  - name: incident_assistant
    description: "AI assistant for incident response"
    arguments:
      - name: incidentId
        required: true
      - name: persona
        required: true
        
  - name: runbook_guide
    description: "Guide through runbook execution"
    arguments:
      - name: runbookId
        required: true
      - name: persona
        required: true
```

**A2A Agent Card:**
```json
{
  "name": "AI Knowledge Agent",
  "description": "Provides AI-powered knowledge retrieval, responses, and action suggestions",
  "url": "https://ops-cockpit.internal/agents/ai-knowledge",
  "version": "1.0.0",
  "provider": {
    "organization": "AI/ML Team",
    "contactEmail": "ai-team@company.com"
  },
  "capabilities": {
    "streaming": true,
    "pushNotifications": false
  },
  "authentication": {
    "schemes": ["Bearer"],
    "credentials": "Required for all operations"
  },
  "skills": [
    {
      "id": "knowledge_retrieval",
      "name": "Knowledge Retrieval",
      "description": "Semantic search across runbooks, playbooks, and documentation",
      "inputModes": ["application/json", "text/plain"],
      "outputModes": ["application/json"],
      "examples": [
        "How do I restart a CA7 job?",
        "What's the procedure for database failover?"
      ]
    },
    {
      "id": "contextual_assistance",
      "name": "Contextual Assistance",
      "description": "AI-powered assistance adapted to user persona",
      "inputModes": ["application/json", "text/plain"],
      "outputModes": ["application/json", "text/plain"],
      "examples": [
        "Help me troubleshoot this alert",
        "What should I do next?"
      ]
    },
    {
      "id": "action_suggestion",
      "name": "Action Suggestion",
      "description": "Suggest next actions based on context",
      "inputModes": ["application/json"],
      "outputModes": ["application/json"],
      "examples": [
        "What actions should I take for this incident?",
        "Suggest a runbook for this alert"
      ]
    }
  ]
}
```

## Agent Discovery & Registry

### Agent Registry Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                              AGENT REGISTRY                                                  │
│                                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────────────────────┐   │
│  │                              DISCOVERY MECHANISMS                                     │   │
│  │                                                                                        │   │
│  │   1. WELL-KNOWN URI                                                                   │   │
│  │      Each agent hosts: https://{agent-url}/.well-known/agent.json                    │   │
│  │      Supervisor can discover agents by domain URL                                     │   │
│  │                                                                                        │   │
│  │   2. CENTRAL REGISTRY                                                                 │   │
│  │      https://ops-cockpit.internal/registry/agents                                    │   │
│  │      - Lists all registered agents                                                    │   │
│  │      - Provides search by skill, capability, domain                                   │   │
│  │      - Tracks agent health and availability                                           │   │
│  │                                                                                        │   │
│  │   3. EVENT-BASED ANNOUNCEMENT                                                         │   │
│  │      Agents publish AgentRegistered/AgentUpdated events                              │   │
│  │      Registry subscribes and updates catalog                                          │   │
│  └─────────────────────────────────────────────────────────────────────────────────────┘   │
│                                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────────────────────┐   │
│  │                              REGISTRY API                                             │   │
│  │                                                                                        │   │
│  │   GET  /registry/agents                    List all agents                           │   │
│  │   GET  /registry/agents/{agentId}          Get agent card                            │   │
│  │   GET  /registry/agents?skill={skill}      Find agents by skill                      │   │
│  │   GET  /registry/agents?domain={domain}    Find agents by domain                     │   │
│  │   POST /registry/agents                    Register new agent                        │   │
│  │   PUT  /registry/agents/{agentId}          Update agent card                         │   │
│  │   GET  /registry/agents/{agentId}/health   Get agent health status                   │   │
│  └─────────────────────────────────────────────────────────────────────────────────────┘   │
│                                                                                              │
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

### Agent Registration Flow

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  New Agent   │     │   Registry   │     │  Event Bus   │     │  Supervisor  │
│   Starts     │     │              │     │              │     │    Agent     │
└──────┬───────┘     └──────┬───────┘     └──────┬───────┘     └──────┬───────┘
       │                    │                    │                    │
       │  1. POST /register │                    │                    │
       │───────────────────►│                    │                    │
       │                    │                    │                    │
       │  2. Validate card  │                    │                    │
       │    Store in DB     │                    │                    │
       │                    │                    │                    │
       │  3. 201 Created    │                    │                    │
       │◄───────────────────│                    │                    │
       │                    │                    │                    │
       │                    │  4. Publish        │                    │
       │                    │  AgentRegistered   │                    │
       │                    │───────────────────►│                    │
       │                    │                    │                    │
       │                    │                    │  5. Notify         │
       │                    │                    │  subscribers       │
       │                    │                    │───────────────────►│
       │                    │                    │                    │
       │                    │                    │  6. Fetch card     │
       │                    │◄───────────────────────────────────────│
       │                    │                    │                    │
       │                    │  7. Agent card     │                    │
       │                    │───────────────────────────────────────►│
       │                    │                    │                    │
       │                    │                    │  8. Update         │
       │                    │                    │  available agents  │
       │                    │                    │                    │
```

## Inter-Agent Communication Patterns

### Pattern 1: Synchronous Request-Response (A2A Tasks)

Used for direct agent-to-agent requests where immediate response is needed.

```
┌──────────────┐                    ┌──────────────┐
│  Supervisor  │                    │   Runbook    │
│    Agent     │                    │    Agent     │
└──────┬───────┘                    └──────┬───────┘
       │                                   │
       │  1. Create Task                   │
       │   {                               │
       │     "skill": "runbook_search",    │
       │     "input": {                    │
       │       "query": "CA7 job restart"  │
       │     }                             │
       │   }                               │
       │──────────────────────────────────►│
       │                                   │
       │                                   │  2. Process
       │                                   │     request
       │                                   │
       │  3. Task Result                   │
       │   {                               │
       │     "status": "completed",        │
       │     "output": {                   │
       │       "runbooks": [...]           │
       │     }                             │
       │   }                               │
       │◄──────────────────────────────────│
       │                                   │
```

### Pattern 2: Event-Driven (Domain Events)

Used for loosely-coupled communication where agents react to events.

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│    Alert     │     │  Event Bus   │     │  Incident    │     │ Correlation  │
│    Agent     │     │              │     │    Agent     │     │    Agent     │
└──────┬───────┘     └──────┬───────┘     └──────┬───────┘     └──────┬───────┘
       │                    │                    │                    │
       │  1. Publish        │                    │                    │
       │  AlertCreated      │                    │                    │
       │───────────────────►│                    │                    │
       │                    │                    │                    │
       │                    │  2. Deliver to     │                    │
       │                    │  subscribers       │                    │
       │                    │───────────────────►│                    │
       │                    │───────────────────────────────────────►│
       │                    │                    │                    │
       │                    │                    │  3. Check if       │
       │                    │                    │  incident needed   │
       │                    │                    │                    │
       │                    │                    │                    │  4. Find
       │                    │                    │                    │  correlations
       │                    │                    │                    │
       │                    │  5. Publish        │                    │
       │                    │  CorrelationFound  │                    │
       │                    │◄───────────────────────────────────────│
       │                    │                    │                    │
```

### Pattern 3: Orchestrated Workflow (Multi-Agent)

Used for complex workflows requiring coordination across multiple agents.

```
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│                              ORCHESTRATED WORKFLOW: Alert Response                        │
│                                                                                           │
│  User: "Help me with alert ALT-12345"                                                    │
│                                                                                           │
│  ┌─────────────┐                                                                         │
│  │  Supervisor │                                                                         │
│  │    Agent    │                                                                         │
│  └──────┬──────┘                                                                         │
│         │                                                                                │
│         │  Step 1: Get alert details                                                     │
│         │  ┌─────────────────────────────────────────────────────────────────────┐      │
│         │  │  Alert Agent.get_alert_details(alertId: "ALT-12345")                │      │
│         │  │  → Returns: { severity: "HIGH", source: "BigPanda", ... }           │      │
│         │  └─────────────────────────────────────────────────────────────────────┘      │
│         │                                                                                │
│         │  Step 2: Check for correlations                                                │
│         │  ┌─────────────────────────────────────────────────────────────────────┐      │
│         │  │  Correlation Agent.correlate_alert(alertId: "ALT-12345")            │      │
│         │  │  → Returns: { relatedChanges: ["CHG-789"], confidence: 0.85 }       │      │
│         │  └─────────────────────────────────────────────────────────────────────┘      │
│         │                                                                                │
│         │  Step 3: Find relevant runbooks                                                │
│         │  ┌─────────────────────────────────────────────────────────────────────┐      │
│         │  │  Runbook Agent.suggest_runbook(alertId: "ALT-12345")                │      │
│         │  │  → Returns: { suggested: ["RB-MF-001"], confidence: 0.92 }          │      │
│         │  └─────────────────────────────────────────────────────────────────────┘      │
│         │                                                                                │
│         │  Step 4: Get AI-assisted explanation                                           │
│         │  ┌─────────────────────────────────────────────────────────────────────┐      │
│         │  │  AI Knowledge Agent.explain_for_persona(                            │      │
│         │  │    content: {alert, correlations, runbook},                         │      │
│         │  │    persona: "L1_MAINFRAME"                                          │      │
│         │  │  )                                                                   │      │
│         │  │  → Returns: { explanation: "...", suggestedActions: [...] }         │      │
│         │  └─────────────────────────────────────────────────────────────────────┘      │
│         │                                                                                │
│         │  Step 5: Present to user with action options                                   │
│         ▼                                                                                │
│                                                                                           │
└──────────────────────────────────────────────────────────────────────────────────────────┘
```

## Human-in-the-Loop Patterns

### Approval Workflow

```
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│                              HUMAN-IN-THE-LOOP: Runbook Approval                          │
│                                                                                           │
│  ┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐            │
│  │  Supervisor │     │   Runbook   │     │  Identity   │     │    Human    │            │
│  │    Agent    │     │    Agent    │     │    Agent    │     │   (L1/L2)   │            │
│  └──────┬──────┘     └──────┬──────┘     └──────┬──────┘     └──────┬──────┘            │
│         │                   │                   │                   │                    │
│         │  1. Request       │                   │                   │                    │
│         │  execution        │                   │                   │                    │
│         │──────────────────►│                   │                   │                    │
│         │                   │                   │                   │                    │
│         │                   │  2. Check risk    │                   │                    │
│         │                   │  level & user     │                   │                    │
│         │                   │  permissions      │                   │                    │
│         │                   │──────────────────►│                   │                    │
│         │                   │                   │                   │                    │
│         │                   │  3. Risk=MEDIUM,  │                   │                    │
│         │                   │  User=L1          │                   │                    │
│         │                   │  → Needs L2       │                   │                    │
│         │                   │◄──────────────────│                   │                    │
│         │                   │                   │                   │                    │
│         │  4. Approval      │                   │                   │                    │
│         │  required         │                   │                   │                    │
│         │◄──────────────────│                   │                   │                    │
│         │                   │                   │                   │                    │
│         │  5. Request approval from L2          │                   │                    │
│         │───────────────────────────────────────────────────────────►│                    │
│         │                   │                   │                   │                    │
│         │                   │                   │                   │  6. Review &       │
│         │                   │                   │                   │  approve           │
│         │                   │                   │                   │                    │
│         │  7. Approval granted                  │                   │                    │
│         │◄───────────────────────────────────────────────────────────│                    │
│         │                   │                   │                   │                    │
│         │  8. Execute with  │                   │                   │                    │
│         │  approval         │                   │                   │                    │
│         │──────────────────►│                   │                   │                    │
│         │                   │                   │                   │                    │
│         │  9. Execution     │                   │                   │                    │
│         │  result           │                   │                   │                    │
│         │◄──────────────────│                   │                   │                    │
│         │                   │                   │                   │                    │
└──────────────────────────────────────────────────────────────────────────────────────────┘
```

### Emergency Mode

```
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│                              EMERGENCY MODE: Fast-Path Approvals                          │
│                                                                                           │
│  When emergency mode is active for an incident:                                          │
│                                                                                           │
│  NORMAL MODE                          EMERGENCY MODE                                      │
│  ───────────────────────────────────  ───────────────────────────────────                │
│  LOW risk    → L1 can approve         LOW risk    → L1 can approve                       │
│  MEDIUM risk → L2 must approve        MEDIUM risk → L1 can approve (elevated)            │
│  HIGH risk   → Approval workflow      HIGH risk   → L2 can approve (fast-path)           │
│  CRITICAL    → CAB approval           CRITICAL    → L2 + IC can approve                  │
│                                                                                           │
│  Approval timeout: 30 minutes         Approval timeout: 5 minutes                        │
│  Auto-escalate: No                    Auto-escalate: Yes, after timeout                  │
│                                                                                           │
│  All emergency actions are:                                                              │
│  • Logged with emergency flag                                                            │
│  • Linked to incident                                                                    │
│  • Subject to post-incident review                                                       │
│                                                                                           │
└──────────────────────────────────────────────────────────────────────────────────────────┘
```

## Security & Authorization

### Agent-to-Agent Authentication

```yaml
# Each agent authenticates using service accounts
authentication:
  # Option 1: Mutual TLS
  mtls:
    enabled: true
    certPath: /etc/certs/agent.crt
    keyPath: /etc/certs/agent.key
    caPath: /etc/certs/ca.crt
    
  # Option 2: OAuth2 Client Credentials
  oauth2:
    tokenEndpoint: https://okta.company.com/oauth2/token
    clientId: ${AGENT_CLIENT_ID}
    clientSecret: ${AGENT_CLIENT_SECRET}
    scopes:
      - agent:read
      - agent:write
      
  # Option 3: API Keys (for internal agents)
  apiKey:
    header: X-Agent-API-Key
    keyPath: /etc/secrets/agent-api-key
```

### Authorization Model

```
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│                              AGENT AUTHORIZATION MODEL                                   │
│                                                                                          │
│  Each agent request includes:                                                           │
│  • Agent identity (who is the calling agent)                                            │
│  • User context (on whose behalf)                                                       │
│  • Action requested                                                                     │
│  • Resource being accessed                                                              │
│                                                                                          │
│  Authorization checks:                                                                  │
│  1. Is the calling agent authorized to call this agent?                                │
│  2. Is the user authorized for this action?                                            │
│  3. Does the action require additional approval?                                        │
│                                                                                          │
│  ┌─────────────────────────────────────────────────────────────────────────────────┐   │
│  │  AGENT PERMISSION MATRIX                                                         │   │
│  │                                                                                   │   │
│  │  Calling Agent    │ Can Call                                                     │   │
│  │  ─────────────────┼──────────────────────────────────────────────────────────   │   │
│  │  Supervisor       │ All agents                                                   │   │
│  │  Alert            │ Incident, Correlation, Integration, AI Knowledge            │   │
│  │  Incident         │ Alert, Runbook, Change, Correlation, AI Knowledge           │   │
│  │  Runbook          │ Integration, Identity, Audit                                 │   │
│  │  Change           │ Correlation, Integration                                     │   │
│  │  Correlation      │ Alert, Incident, Change, Integration                        │   │
│  │  Health Check     │ Integration, AI Knowledge                                    │   │
│  │  AI Knowledge     │ All agents (read-only for context)                          │   │
│  │  Integration      │ None (leaf node, only responds)                             │   │
│  │  Identity         │ Audit                                                        │   │
│  │  Audit            │ None (leaf node, only receives)                             │   │
│  └─────────────────────────────────────────────────────────────────────────────────┘   │
│                                                                                          │
└─────────────────────────────────────────────────────────────────────────────────────────┘
```

## Implementation Recommendations

### Technology Stack

| Component | Recommended Technology | Rationale |
|-----------|----------------------|-----------|
| MCP Server Runtime | Python (mcp-python-sdk) or TypeScript (mcp-typescript-sdk) | Official SDKs with full protocol support |
| A2A Implementation | Python or Go | Good HTTP/JSON support, async capabilities |
| Agent Registry | PostgreSQL + Redis | Persistent storage + fast lookups |
| Event Bus | Apache Kafka or Redis Streams | Reliable event delivery, replay capability |
| Service Mesh | Istio or Linkerd | mTLS, observability, traffic management |
| API Gateway | Kong or Envoy | Rate limiting, auth, routing |

### Deployment Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│                              KUBERNETES DEPLOYMENT                                       │
│                                                                                          │
│  ┌─────────────────────────────────────────────────────────────────────────────────┐   │
│  │  Namespace: ops-cockpit-agents                                                   │   │
│  │                                                                                   │   │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐            │   │
│  │  │ supervisor  │  │   alert     │  │  incident   │  │  runbook    │            │   │
│  │  │   agent     │  │   agent     │  │   agent     │  │   agent     │            │   │
│  │  │  (2 pods)   │  │  (3 pods)   │  │  (3 pods)   │  │  (3 pods)   │            │   │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘            │   │
│  │                                                                                   │   │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐            │   │
│  │  │   change    │  │ correlation │  │ healthcheck │  │    ai       │            │   │
│  │  │   agent     │  │   agent     │  │   agent     │  │  knowledge  │            │   │
│  │  │  (2 pods)   │  │  (2 pods)   │  │  (3 pods)   │  │  (3 pods)   │            │   │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘            │   │
│  │                                                                                   │   │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                              │   │
│  │  │  identity   │  │   audit     │  │ integration │                              │   │
│  │  │   agent     │  │   agent     │  │   agent     │                              │   │
│  │  │  (2 pods)   │  │  (2 pods)   │  │  (3 pods)   │                              │   │
│  │  └─────────────┘  └─────────────┘  └─────────────┘                              │   │
│  │                                                                                   │   │
│  │  ┌─────────────────────────────────────────────────────────────────────────┐   │   │
│  │  │  Shared Infrastructure                                                   │   │   │
│  │  │  • Agent Registry (PostgreSQL + Redis)                                  │   │   │
│  │  │  • Event Bus (Kafka)                                                     │   │   │
│  │  │  • Vector DB (Pinecone/Weaviate)                                        │   │   │
│  │  └─────────────────────────────────────────────────────────────────────────┘   │   │
│  └─────────────────────────────────────────────────────────────────────────────────┘   │
│                                                                                          │
└─────────────────────────────────────────────────────────────────────────────────────────┘
```

### Phased Implementation

**Phase 1: Foundation (Weeks 1-4)**
- Implement Agent Registry
- Create MCP server template
- Create A2A agent card template
- Deploy Identity and Audit agents

**Phase 2: Core Agents (Weeks 5-8)**
- Deploy Alert Management agent
- Deploy Incident Management agent
- Deploy Integration agent (adapters)
- Implement event bus integration

**Phase 3: Operations Agents (Weeks 9-12)**
- Deploy Runbook agent
- Deploy Change Management agent
- Deploy Correlation agent
- Deploy Health Check agent

**Phase 4: AI & Orchestration (Weeks 13-16)**
- Deploy AI Knowledge agent
- Deploy Supervisor agent
- Implement orchestrated workflows
- End-to-end testing

## Summary

This agentic architecture maps each DDD bounded context to both an MCP server and an A2A agent:

| Bounded Context | MCP Server | A2A Agent | Primary Role |
|-----------------|------------|-----------|--------------|
| Identity & Access | Yes | Yes | Authentication, authorization |
| Audit | Yes | Yes | Compliance logging |
| Integration | Yes | Yes | External system adapters |
| Alert Management | Yes | Yes | Alert lifecycle |
| Incident Management | Yes | Yes | Incident lifecycle |
| Runbook | Yes | Yes | Runbook execution |
| Change Management | Yes | Yes | Change tracking |
| Correlation | Yes | Yes | Root cause analysis |
| Health Check | Yes | Yes | Diagnostics |
| AI Knowledge | Yes | Yes | RAG, AI assistance |

The architecture enables:
- **Discoverability**: Agents find each other via registry and well-known URIs
- **Interoperability**: Standard protocols (MCP, A2A) enable cross-agent communication
- **Human-in-the-loop**: Approval workflows ensure safety for production actions
- **Extensibility**: New agents can be added by registering with the registry
- **Observability**: All agent interactions are logged and traceable
