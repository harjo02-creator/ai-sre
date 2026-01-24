# API Design

## Overview

This document outlines the API design principles and key API specifications for the AI Operations Cockpit.

## Design Principles

### RESTful Design

APIs follow REST conventions with resource-oriented URLs, standard HTTP methods, and appropriate status codes.

### Versioning

All APIs are versioned using URL path versioning (e.g., `/api/v1/alerts`). Breaking changes require a new version.

### Authentication

All API requests require authentication via bearer token (JWT) obtained from the identity provider.

### Authorization

Authorization is enforced at the API level based on user roles and resource permissions.

### Pagination

List endpoints support cursor-based pagination with consistent parameters (`limit`, `cursor`).

### Filtering and Sorting

List endpoints support filtering via query parameters and sorting via `sort` and `order` parameters.

### Error Handling

Errors return appropriate HTTP status codes with a consistent error response body:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable message",
    "details": {}
  }
}
```

## Core APIs

### Alert API

#### List Alerts

```
GET /api/v1/alerts
```

Query Parameters:
- `status`: Filter by status (firing, acknowledged, resolved)
- `severity`: Filter by severity
- `source`: Filter by source system
- `from`: Start time (ISO 8601)
- `to`: End time (ISO 8601)
- `limit`: Page size (default 50, max 200)
- `cursor`: Pagination cursor

#### Get Alert

```
GET /api/v1/alerts/{id}
```

#### Acknowledge Alert

```
POST /api/v1/alerts/{id}/acknowledge
```

Body:
```json
{
  "note": "Acknowledgment note"
}
```

#### Get Alert Correlations

```
GET /api/v1/alerts/correlations
```

### Incident API

#### List Incidents

```
GET /api/v1/incidents
```

#### Get Incident

```
GET /api/v1/incidents/{id}
```

#### Get Incident Timeline

```
GET /api/v1/incidents/{id}/timeline
```

#### Add Timeline Entry

```
POST /api/v1/incidents/{id}/timeline
```

### Change API

#### List Changes

```
GET /api/v1/changes
```

Query Parameters:
- `type`: Filter by change type
- `status`: Filter by status
- `affected_system`: Filter by affected system
- `from`: Start time
- `to`: End time

#### Get Change

```
GET /api/v1/changes/{id}
```

#### Correlate Changes with Incident

```
GET /api/v1/changes/correlate?incident_id={id}
```

### Runbook API

#### List Runbooks

```
GET /api/v1/runbooks
```

Query Parameters:
- `category`: Filter by category
- `applicable_system`: Filter by applicable system
- `search`: Full-text search

#### Get Runbook

```
GET /api/v1/runbooks/{id}
```

#### Execute Runbook

```
POST /api/v1/runbooks/{id}/execute
```

Body:
```json
{
  "parameters": {},
  "context": {
    "alert_id": "...",
    "incident_id": "..."
  }
}
```

#### Get Execution Status

```
GET /api/v1/runbooks/executions/{execution_id}
```

#### Approve Execution

```
POST /api/v1/runbooks/executions/{execution_id}/approve
```

#### Reject Execution

```
POST /api/v1/runbooks/executions/{execution_id}/reject
```

Body:
```json
{
  "reason": "Rejection reason"
}
```

### Health Check API

#### List Health Checks

```
GET /api/v1/health-checks
```

#### Get Health Check

```
GET /api/v1/health-checks/{id}
```

#### Run Health Check

```
POST /api/v1/health-checks/{id}/run
```

#### Get Health Check Results

```
GET /api/v1/health-checks/{id}/results
```

### AI Assistant API

#### Send Message

```
POST /api/v1/assistant/chat
```

Body:
```json
{
  "message": "User message",
  "context": {
    "current_view": "alerts",
    "selected_alert_id": "..."
  },
  "conversation_id": "..."
}
```

Response:
```json
{
  "response": "AI response",
  "suggested_actions": [],
  "references": [],
  "conversation_id": "..."
}
```

#### Get Suggestions

```
GET /api/v1/assistant/suggestions
```

Query Parameters:
- `context_type`: Type of context (alert, incident, etc.)
- `context_id`: ID of the context object

### System Health API

#### Get Overall Health

```
GET /api/v1/system-health
```

#### Get Platform Health

```
GET /api/v1/system-health/platforms/{platform}
```

Platforms: mainframe, distributed, cloud, kubernetes

#### Get Service Health

```
GET /api/v1/system-health/services/{service}
```

### Audit API

#### List Audit Logs

```
GET /api/v1/audit-logs
```

Query Parameters:
- `user_id`: Filter by user
- `action`: Filter by action type
- `resource_type`: Filter by resource type
- `from`: Start time
- `to`: End time

## WebSocket APIs

### Real-time Updates

```
WS /api/v1/ws
```

Subscribe to channels:
- `alerts`: Real-time alert updates
- `incidents`: Incident updates
- `executions`: Runbook execution progress
- `health`: Health status changes

## Integration APIs

_Integration-specific APIs to be defined based on discovery phase findings_

## Rate Limiting

| Endpoint Category | Rate Limit |
|-------------------|------------|
| Read operations | 1000/minute |
| Write operations | 100/minute |
| AI Assistant | 30/minute |
| Runbook execution | 10/minute |

## API Security

- All endpoints require authentication
- Sensitive operations require additional authorization checks
- All requests are logged for audit
- Input validation on all parameters
- Output sanitization to prevent data leakage
