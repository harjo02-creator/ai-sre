# Permission Tiers

## Overview

This document defines the permission tier model for the AI Operations Cockpit. Permissions control what users can view and what actions they can perform.

## Permission Categories

### View Permissions

Control what data and views users can access.

| Permission | Description |
|------------|-------------|
| VIEW_ALERTS | View alert list and details |
| VIEW_INCIDENTS | View incident list and details |
| VIEW_CHANGES | View change records |
| VIEW_RUNBOOKS | View runbook definitions |
| VIEW_HEALTH | View system health dashboards |
| VIEW_AUDIT | View audit logs |
| VIEW_CORRELATIONS | View alert/change correlations |
| VIEW_RAW_DIAGNOSTICS | View raw diagnostic output |

### Action Permissions

Control what actions users can perform.

| Permission | Description |
|------------|-------------|
| ACK_ALERTS | Acknowledge alerts |
| ESCALATE | Escalate to higher tier |
| RUN_HEALTH_CHECK | Execute health checks |
| EXEC_RUNBOOK_LOW | Execute low-risk runbooks |
| EXEC_RUNBOOK_MEDIUM | Execute medium-risk runbooks |
| EXEC_RUNBOOK_HIGH | Execute high-risk runbooks |
| APPROVE_RUNBOOK | Approve runbook executions |
| MANAGE_RUNBOOKS | Create/edit runbooks |
| MANAGE_INCIDENTS | Create/update incidents |

### AI Permissions

Control AI assistant capabilities.

| Permission | Description |
|------------|-------------|
| AI_QUERY | Ask questions to AI assistant |
| AI_SUGGEST_LOW | Receive low-risk action suggestions |
| AI_SUGGEST_MEDIUM | Receive medium-risk action suggestions |
| AI_SUGGEST_HIGH | Receive high-risk action suggestions |
| AI_AUTO_LOW | AI can auto-execute low-risk actions |
| AI_AUTO_MEDIUM | AI can auto-execute medium-risk actions |

## Tier Definitions

### Tier 1: Observer

Read-only access for monitoring and awareness.

**Permissions**:
- VIEW_ALERTS
- VIEW_INCIDENTS
- VIEW_HEALTH
- AI_QUERY

**Use Cases**:
- Management dashboards
- Stakeholder visibility
- Training/shadowing

### Tier 2: L1 Operator

Basic operational capabilities for first-line support.

**Permissions**:
- All Tier 1 permissions
- VIEW_CHANGES
- VIEW_RUNBOOKS
- ACK_ALERTS
- ESCALATE
- RUN_HEALTH_CHECK
- EXEC_RUNBOOK_LOW
- AI_SUGGEST_LOW

**Use Cases**:
- L1 Production Support
- NOC operators
- On-call first responders

### Tier 3: L2 Operator

Advanced operational capabilities for second-line support.

**Permissions**:
- All Tier 2 permissions
- VIEW_CORRELATIONS
- VIEW_RAW_DIAGNOSTICS
- EXEC_RUNBOOK_MEDIUM
- APPROVE_RUNBOOK (for Tier 2 executions)
- MANAGE_INCIDENTS
- AI_SUGGEST_MEDIUM

**Use Cases**:
- L2 Production Support
- Platform specialists
- Application support

### Tier 4: Engineer

Full operational capabilities for SREs and platform engineers.

**Permissions**:
- All Tier 3 permissions
- VIEW_AUDIT
- EXEC_RUNBOOK_HIGH
- APPROVE_RUNBOOK (for all executions)
- MANAGE_RUNBOOKS
- AI_SUGGEST_HIGH
- AI_AUTO_LOW

**Use Cases**:
- Site Reliability Engineers
- Platform Engineers
- Senior support engineers

### Tier 5: Administrator

System administration and configuration.

**Permissions**:
- All Tier 4 permissions
- AI_AUTO_MEDIUM
- System configuration
- User management
- Integration management

**Use Cases**:
- Platform administrators
- Security administrators

## Role to Tier Mapping

| Role | Default Tier |
|------|-------------|
| L1 Production Support | Tier 2 |
| L2 Production Support | Tier 3 |
| Mainframe Support L1 | Tier 2 |
| Mainframe Support L2 | Tier 3 |
| OpenShift Support L1 | Tier 2 |
| OpenShift Support L2 | Tier 3 |
| Batch Support | Tier 3 |
| Middleware Support | Tier 3 |
| SRE | Tier 4 |
| Platform Engineer | Tier 4 |
| Incident Commander | Tier 4 |
| Administrator | Tier 5 |

## Approval Workflows

### Runbook Execution Approval

| Runbook Risk | Executor Tier | Approval Required |
|--------------|---------------|-------------------|
| Low | Tier 2+ | No |
| Medium | Tier 3+ | No |
| Medium | Tier 2 | Yes (Tier 3+) |
| High | Tier 4+ | Yes (Tier 4+) |
| High | Tier 3 | Yes (Tier 4+) |
| High | Tier 2 | Not permitted |

### AI Auto-Execution Approval

| Action Risk | Required Tier | Additional Approval |
|-------------|---------------|---------------------|
| Low | Tier 4+ | None (auto-approved) |
| Medium | Tier 5 | None (auto-approved) |
| Medium | Tier 4 | Tier 4+ approval |
| High | Any | Always requires approval |

## Emergency Override

In declared emergency situations, designated incident commanders may temporarily elevate permissions. All overrides are:
- Time-limited
- Fully audited
- Require post-incident review

## Permission Inheritance

Permissions are inherited from lower tiers. A Tier 4 user has all permissions from Tiers 1-3 plus Tier 4 specific permissions.

## Custom Permissions

Organizations may define custom permission sets for specific roles or situations. Custom permissions must be:
- Documented
- Approved by security
- Auditable
