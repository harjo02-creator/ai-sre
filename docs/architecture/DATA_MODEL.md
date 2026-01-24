# Data Model

## Overview

This document describes the core data entities and their relationships for the AI Operations Cockpit.

## Core Entities

### Alert

Represents an alert received from a monitoring system.

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Unique identifier |
| external_id | String | ID from source system |
| source_system | String | Monitoring system that generated the alert |
| severity | Enum | Critical, High, Medium, Low, Info |
| status | Enum | Firing, Acknowledged, Resolved, Suppressed |
| title | String | Alert title/summary |
| description | Text | Detailed description |
| labels | Map | Key-value labels from source |
| annotations | Map | Additional metadata |
| affected_systems | Array | Systems/services affected |
| correlation_id | UUID | Link to correlated alert group |
| created_at | Timestamp | When alert was received |
| updated_at | Timestamp | Last update time |
| resolved_at | Timestamp | When alert was resolved |

### AlertCorrelation

Groups related alerts by probable root cause.

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Unique identifier |
| alerts | Array[UUID] | Alert IDs in this group |
| probable_cause | Text | AI-generated probable root cause |
| confidence | Float | Confidence score (0-1) |
| suggested_runbooks | Array[UUID] | Recommended runbooks |
| created_at | Timestamp | When correlation was created |

### Incident

Represents a tracked incident.

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Unique identifier |
| external_id | String | ID from ITSM system |
| title | String | Incident title |
| description | Text | Incident description |
| severity | Enum | Severity level |
| status | Enum | Open, In Progress, Resolved, Closed |
| assigned_to | String | Current assignee |
| related_alerts | Array[UUID] | Associated alerts |
| related_changes | Array[UUID] | Associated changes |
| timeline | Array | Event timeline |
| root_cause | Text | Root cause analysis |
| resolution | Text | Resolution summary |
| created_at | Timestamp | When incident was created |
| resolved_at | Timestamp | When incident was resolved |

### Change

Represents a change record (deployment, config change, etc.).

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Unique identifier |
| external_id | String | ID from change management system |
| type | Enum | Deployment, Config, Infrastructure, Batch, Other |
| title | String | Change title |
| description | Text | Change description |
| affected_systems | Array | Systems affected by change |
| status | Enum | Planned, In Progress, Completed, Rolled Back |
| risk_level | Enum | Low, Medium, High |
| requested_by | String | Who requested the change |
| approved_by | String | Who approved the change |
| implemented_by | String | Who implemented the change |
| scheduled_at | Timestamp | Planned implementation time |
| started_at | Timestamp | Actual start time |
| completed_at | Timestamp | Completion time |

### Runbook

Represents an operational runbook.

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Unique identifier |
| name | String | Runbook name |
| description | Text | What this runbook does |
| category | String | Category (diagnostic, remediation, etc.) |
| applicable_alerts | Array | Alert types this runbook addresses |
| applicable_systems | Array | Systems this runbook applies to |
| risk_level | Enum | Low, Medium, High |
| requires_approval | Boolean | Whether execution requires approval |
| approval_roles | Array | Roles that can approve |
| execution_roles | Array | Roles that can execute |
| steps | Array | Runbook steps (see RunbookStep) |
| human_readable | Text | Human-readable instructions |
| version | String | Version number |
| created_at | Timestamp | Creation time |
| updated_at | Timestamp | Last update time |

### RunbookStep

Individual step within a runbook.

| Field | Type | Description |
|-------|------|-------------|
| order | Integer | Step sequence number |
| name | String | Step name |
| description | Text | What this step does |
| type | Enum | Manual, Automated, Conditional |
| action | Text | Action to perform (command, API call, etc.) |
| parameters | Map | Step parameters |
| timeout | Integer | Timeout in seconds |
| rollback_action | Text | Rollback if step fails |
| success_criteria | Text | How to determine success |

### RunbookExecution

Record of a runbook execution.

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Unique identifier |
| runbook_id | UUID | Runbook that was executed |
| triggered_by | String | User or system that triggered |
| approved_by | String | User who approved (if required) |
| status | Enum | Pending, Approved, Running, Completed, Failed, Rolled Back |
| parameters | Map | Parameters used |
| step_results | Array | Results of each step |
| started_at | Timestamp | Execution start time |
| completed_at | Timestamp | Execution end time |
| outcome | Enum | Success, Partial, Failure |
| notes | Text | Execution notes |

### HealthCheck

Represents a health check definition.

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Unique identifier |
| name | String | Health check name |
| description | Text | What this check verifies |
| target_system | String | System being checked |
| check_type | Enum | Platform type (mainframe, k8s, etc.) |
| execution_method | Text | How to run the check |
| interpretation_guide | Text | How to interpret results |
| schedule | String | Cron schedule for automated runs |

### HealthCheckResult

Result of a health check execution.

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Unique identifier |
| health_check_id | UUID | Health check that was run |
| triggered_by | String | User or schedule |
| status | Enum | Healthy, Degraded, Unhealthy, Unknown |
| raw_output | Text | Raw check output |
| ai_interpretation | Text | AI-generated interpretation |
| executed_at | Timestamp | When check was run |

### User

User profile and preferences.

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Unique identifier |
| external_id | String | ID from identity provider |
| username | String | Username |
| email | String | Email address |
| roles | Array | Assigned roles |
| persona | String | Primary persona for UI adaptation |
| preferences | Map | User preferences |
| last_login | Timestamp | Last login time |

### AuditLog

Audit trail entry.

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Unique identifier |
| timestamp | Timestamp | When action occurred |
| user_id | UUID | User who performed action |
| action | String | Action performed |
| resource_type | String | Type of resource affected |
| resource_id | UUID | ID of resource affected |
| details | Map | Action details |
| ip_address | String | Client IP address |
| user_agent | String | Client user agent |

## Relationships

_Entity relationship diagram to be created after discovery phase_

## Data Retention

_Retention policies to be defined based on enterprise requirements_
