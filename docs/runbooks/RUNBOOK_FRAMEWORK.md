# Runbook Framework

## Overview

This document defines the runbook framework for the AI Operations Cockpit, including structure, execution model, and safety controls.

## Runbook Types

### Human-Readable Runbooks

Documentation-style runbooks intended for human operators to follow manually.

**Characteristics**:
- Written in natural language
- Step-by-step instructions
- Decision points and branching logic
- Troubleshooting guidance
- Escalation criteria

### Machine-Executable Runbooks

Structured runbooks that can be executed automatically by the system.

**Characteristics**:
- Defined in YAML/JSON format
- Parameterized steps
- Automated execution
- Rollback capabilities
- Success/failure criteria

### Hybrid Runbooks

Runbooks that combine automated steps with human decision points.

**Characteristics**:
- Mix of automated and manual steps
- Pause points for human review
- Conditional automation based on context
- Human approval gates

## Runbook Structure

### Metadata

```yaml
id: unique-identifier
name: Human-readable name
version: 1.0.0
description: What this runbook does
author: Who created it
last_updated: 2024-01-01
category: diagnostic | remediation | maintenance | recovery
applicable_platforms:
  - mainframe
  - kubernetes
  - cloud
  - distributed
applicable_alerts:
  - alert_type_1
  - alert_type_2
risk_level: low | medium | high
estimated_duration: 5m
requires_approval: true | false
approval_roles:
  - SRE
  - Platform Engineer
execution_roles:
  - L2 Support
  - SRE
```

### Parameters

```yaml
parameters:
  - name: service_name
    type: string
    required: true
    description: Name of the service to restart
    validation: "^[a-z0-9-]+$"
  - name: timeout
    type: integer
    required: false
    default: 300
    description: Timeout in seconds
    min: 60
    max: 3600
```

### Pre-Conditions

```yaml
preconditions:
  - name: Service exists
    check: service_exists({{ service_name }})
    failure_action: abort
  - name: No active deployment
    check: no_active_deployment({{ service_name }})
    failure_action: warn
```

### Steps

```yaml
steps:
  - order: 1
    name: Check current status
    type: automated
    action: kubectl get pods -l app={{ service_name }}
    timeout: 30
    capture_output: current_status
    
  - order: 2
    name: Confirm restart
    type: approval
    message: "About to restart {{ service_name }}. Current status: {{ current_status }}"
    required_role: L2 Support
    
  - order: 3
    name: Restart service
    type: automated
    action: kubectl rollout restart deployment/{{ service_name }}
    timeout: 60
    rollback: kubectl rollout undo deployment/{{ service_name }}
    
  - order: 4
    name: Wait for rollout
    type: automated
    action: kubectl rollout status deployment/{{ service_name }} --timeout=300s
    timeout: 330
    success_criteria: "successfully rolled out"
    
  - order: 5
    name: Verify health
    type: automated
    action: health_check({{ service_name }})
    timeout: 60
    success_criteria: status == "healthy"
```

### Post-Conditions

```yaml
postconditions:
  - name: Service healthy
    check: service_healthy({{ service_name }})
    on_failure: escalate
```

## Execution Model

### Execution States

1. **Pending**: Runbook execution requested, awaiting start
2. **Awaiting Approval**: Paused at approval gate
3. **Running**: Currently executing steps
4. **Paused**: Paused at human decision point
5. **Completed**: All steps completed successfully
6. **Failed**: Execution failed at a step
7. **Rolled Back**: Failure occurred and rollback executed
8. **Aborted**: Manually aborted by operator

### Execution Flow

```
Request → Validate Parameters → Check Preconditions → 
[Approval if required] → Execute Steps → 
Check Postconditions → Complete/Fail
```

### Step Execution

For each step:
1. Log step start
2. Execute action with timeout
3. Capture output
4. Evaluate success criteria
5. On failure: attempt rollback if defined
6. Log step completion

### Approval Gates

When a step requires approval:
1. Pause execution
2. Notify approvers
3. Display context and proposed action
4. Wait for approval/rejection
5. On approval: continue execution
6. On rejection: abort with reason

## Safety Controls

### Risk Levels

| Level | Description | Controls |
|-------|-------------|----------|
| Low | Read-only or minimal impact | No approval required |
| Medium | Service impact possible | L2+ approval required |
| High | Significant impact possible | SRE approval + confirmation |

### Guardrails

- **Timeout enforcement**: All steps have maximum execution time
- **Blast radius limits**: Runbooks specify affected scope
- **Concurrent execution limits**: Prevent multiple high-risk runbooks simultaneously
- **Change freeze awareness**: Block non-emergency runbooks during freeze periods
- **Dependency checks**: Verify dependent services before execution

### Rollback Strategy

- Each modifying step should define a rollback action
- Rollback is attempted automatically on step failure
- Manual rollback option always available
- Rollback actions are also logged and audited

## Runbook Discovery

### Search Capabilities

- Full-text search on name, description, steps
- Filter by category, platform, risk level
- Filter by applicable alert types
- AI-assisted runbook recommendation

### AI Recommendation

The AI assistant recommends runbooks based on:
- Current alert context
- Historical success rates
- Similar past incidents
- User's permission level

## Audit Trail

Every runbook execution records:
- Who requested execution
- Who approved (if applicable)
- Parameters used
- Each step's start/end time
- Each step's output
- Success/failure status
- Any rollback actions

## Runbook Lifecycle

### Creation

1. Author drafts runbook
2. Peer review
3. Test in non-production
4. Security review (for high-risk)
5. Approval and publication

### Maintenance

- Version control for all changes
- Change history tracking
- Periodic review schedule
- Deprecation process

### Retirement

1. Mark as deprecated
2. Notification period
3. Archive (not delete)
4. Redirect to replacement if applicable
