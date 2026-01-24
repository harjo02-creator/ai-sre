# Monitoring System Adapters

## Overview

This document describes the adapters for integrating with monitoring and observability systems.

## Prometheus / Alertmanager

### Alert Ingestion

**Method**: Webhook receiver

**Configuration**:
```yaml
alertmanager:
  webhook_url: https://ops-cockpit.internal/api/v1/webhooks/alertmanager
  send_resolved: true
```

**Data Mapping**:
| Alertmanager Field | Internal Field |
|-------------------|----------------|
| alertname | title |
| severity | severity |
| status | status |
| labels | labels |
| annotations | annotations |
| startsAt | created_at |
| endsAt | resolved_at |

### Metrics Query

**Method**: PromQL API

**Capabilities**:
- Query current metric values
- Query metric history
- Execute recording rules

### Health Check

**Method**: API health endpoint

## Datadog

### Alert Ingestion

**Method**: Webhook integration

**Configuration**:
- Create webhook in Datadog
- Configure payload template
- Set up alert notification channel

**Data Mapping**:
| Datadog Field | Internal Field |
|--------------|----------------|
| title | title |
| priority | severity |
| alert_status | status |
| tags | labels |
| body | description |
| date | created_at |

### Metrics Query

**Method**: Datadog API

**Capabilities**:
- Query metrics
- Query logs
- Query APM data

## Splunk

### Alert Ingestion

**Method**: Webhook action

**Configuration**:
- Create alert action in Splunk
- Configure webhook URL
- Define payload format

### Log Query

**Method**: Splunk REST API

**Capabilities**:
- Search logs
- Retrieve saved searches
- Access dashboards

## Dynatrace

### Alert Ingestion

**Method**: Problem notification webhook

**Configuration**:
- Create webhook integration
- Configure problem notification
- Set up alerting profile

**Data Mapping**:
| Dynatrace Field | Internal Field |
|----------------|----------------|
| ProblemTitle | title |
| ProblemSeverity | severity |
| State | status |
| Tags | labels |
| ProblemDetails | description |
| ProblemStartTime | created_at |

### Metrics Query

**Method**: Dynatrace API v2

**Capabilities**:
- Query metrics
- Query entities
- Access Smartscape topology

## Elastic Stack (ELK)

### Alert Ingestion

**Method**: Elasticsearch Watcher webhook

**Configuration**:
- Create watcher with webhook action
- Configure alert conditions
- Set up action throttling

### Log Query

**Method**: Elasticsearch API

**Capabilities**:
- Search logs
- Aggregations
- Access Kibana dashboards

## Grafana

### Alert Ingestion

**Method**: Grafana alerting webhook

**Configuration**:
- Create contact point with webhook
- Configure notification policy
- Set up alert rules

### Dashboard Integration

**Method**: Grafana API

**Capabilities**:
- Embed dashboards
- Query annotations
- Access panel data

## Custom Monitoring Systems

### Generic Webhook Adapter

For systems not explicitly supported:

**Configuration**:
```yaml
custom_adapter:
  name: custom-monitoring
  webhook_path: /api/v1/webhooks/custom
  field_mapping:
    title: "$.alert.name"
    severity: "$.alert.priority"
    status: "$.alert.state"
    description: "$.alert.message"
    labels: "$.alert.tags"
    created_at: "$.alert.timestamp"
  severity_mapping:
    P1: critical
    P2: high
    P3: medium
    P4: low
```

### Generic API Adapter

For polling-based integration:

**Configuration**:
```yaml
custom_api_adapter:
  name: custom-api
  base_url: https://monitoring.internal/api
  auth_type: api_key
  poll_interval: 60s
  endpoints:
    alerts: /alerts
    metrics: /metrics
  field_mapping:
    # Similar to webhook mapping
```

## Adapter Health Monitoring

Each adapter exposes:
- Connection status
- Last successful data received
- Error count and types
- Latency metrics

## Failover and Redundancy

For critical monitoring integrations:
- Multiple webhook endpoints
- Retry with exponential backoff
- Alert on adapter failures
- Manual data entry fallback
