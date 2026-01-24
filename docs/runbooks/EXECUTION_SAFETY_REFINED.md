# Runbook Execution Safety Model - Refined Based on Discovery

## Overview

This document defines the safety model for runbook execution, tailored to the discovered approval structure where L2 can approve all changes and emergency mode provides a fast-path for declared incidents.

## Risk Classification

### Risk Levels

| Level | Description | Examples | L1 Approve | L2 Approve | Emergency L1 |
|-------|-------------|----------|------------|------------|--------------|
| LOW | Read-only or easily reversible | View logs, restart single pod, page on-call | Yes | Yes | Yes |
| MEDIUM | Service impact, reversible | Restart service, scale deployment, restart batch job | No | Yes | Yes |
| HIGH | Significant impact, complex rollback | Rollback deployment, failover, config change | No | Approval workflow | Approval workflow |
| CRITICAL | Major impact, requires planning | Database changes, infrastructure changes | No | No (requires CAB) | No |

### Risk Assessment Criteria

Each runbook is classified based on:

1. **Blast Radius**: How many systems/users affected?
2. **Reversibility**: How easily can the action be undone?
3. **Data Impact**: Does it modify or delete data?
4. **Service Impact**: Does it cause downtime?
5. **Historical Success Rate**: How often does this runbook succeed?

## Approval Workflows

### Standard Mode

```
┌─────────────────────────────────────────────────────────────────┐
│                    STANDARD APPROVAL FLOW                        │
│                                                                  │
│  ┌─────────┐     ┌─────────────────────────────────────────┐   │
│  │ L1 User │────►│ Request: Execute Runbook                 │   │
│  └─────────┘     └──────────────────┬──────────────────────┘   │
│                                     │                           │
│                                     ▼                           │
│                  ┌─────────────────────────────────────────┐   │
│                  │ Risk Assessment                          │   │
│                  │ • Check runbook risk level               │   │
│                  │ • Check user permission tier             │   │
│                  │ • Check current system state             │   │
│                  └──────────────────┬──────────────────────┘   │
│                                     │                           │
│                    ┌────────────────┼────────────────┐         │
│                    ▼                ▼                ▼         │
│              ┌──────────┐    ┌──────────┐    ┌──────────┐     │
│              │   LOW    │    │  MEDIUM  │    │   HIGH   │     │
│              │          │    │          │    │          │     │
│              │ L1 can   │    │ L2 must  │    │ Approval │     │
│              │ approve  │    │ approve  │    │ workflow │     │
│              └────┬─────┘    └────┬─────┘    └────┬─────┘     │
│                   │               │               │            │
│                   ▼               ▼               ▼            │
│              ┌──────────┐    ┌──────────┐    ┌──────────┐     │
│              │ Execute  │    │ Notify   │    │ Create   │     │
│              │ Directly │    │ L2 for   │    │ Approval │     │
│              │          │    │ Approval │    │ Request  │     │
│              └──────────┘    └──────────┘    └──────────┘     │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Emergency Mode

```
┌─────────────────────────────────────────────────────────────────┐
│                    EMERGENCY APPROVAL FLOW                       │
│                                                                  │
│  [P1 Incident Declared - Emergency Mode Active]                 │
│                                                                  │
│  ┌─────────┐     ┌─────────────────────────────────────────┐   │
│  │ L1 User │────►│ Request: Execute Runbook                 │   │
│  └─────────┘     └──────────────────┬──────────────────────┘   │
│                                     │                           │
│                                     ▼                           │
│                  ┌─────────────────────────────────────────┐   │
│                  │ Emergency Risk Assessment                │   │
│                  │ • L1 elevated to approve LOW + MEDIUM    │   │
│                  │ • Approval timeout: 5 minutes            │   │
│                  │ • Auto-escalate if no response           │   │
│                  └──────────────────┬──────────────────────┘   │
│                                     │                           │
│                    ┌────────────────┼────────────────┐         │
│                    ▼                ▼                ▼         │
│              ┌──────────┐    ┌──────────┐    ┌──────────┐     │
│              │LOW/MEDIUM│    │   HIGH   │    │ CRITICAL │     │
│              │          │    │          │    │          │     │
│              │ L1 can   │    │ Fast     │    │ Still    │     │
│              │ approve  │    │ approval │    │ requires │     │
│              │          │    │ (5 min)  │    │ CAB      │     │
│              └────┬─────┘    └────┬─────┘    └────┬─────┘     │
│                   │               │               │            │
│                   ▼               ▼               ▼            │
│              ┌──────────┐    ┌──────────┐    ┌──────────┐     │
│              │ Execute  │    │ Page L2  │    │ Escalate │     │
│              │ with     │    │ 5 min    │    │ to       │     │
│              │ logging  │    │ timeout  │    │ Incident │     │
│              └──────────┘    └──────────┘    │ Commander│     │
│                                              └──────────┘     │
│                                                                 │
│  All actions automatically linked to incident and emergency    │
│  change in ServiceNow                                          │
└─────────────────────────────────────────────────────────────────┘
```

## Execution Safeguards

### Pre-Execution Checks

Before any runbook execution:

1. **Precondition Validation**
   - Verify target system is reachable
   - Check current system state matches expected state
   - Validate all parameters

2. **Conflict Detection**
   - Check for other runbooks in progress on same target
   - Check for active changes on same system
   - Verify no maintenance windows in effect

3. **Approval Verification**
   - Confirm approval is valid and not expired
   - Verify approver has authority
   - Check approval matches requested action

### During Execution

1. **Progress Monitoring**
   - Real-time status updates
   - Output capture and logging
   - Timeout enforcement

2. **Failure Detection**
   - Monitor for error conditions
   - Check success criteria at each step
   - Automatic pause on unexpected state

3. **Abort Capability**
   - User can abort at any time
   - Automatic abort on critical errors
   - Graceful cleanup on abort

### Post-Execution

1. **Success Verification**
   - Verify postconditions met
   - Check system health after action
   - Validate expected outcome

2. **Audit Logging**
   - Complete execution log
   - All parameters and outputs
   - Approver and executor recorded

3. **ServiceNow Update**
   - Add work notes to incident
   - Update change record if applicable
   - Link execution to ticket

## Runbook Structure for Safety

Each executable runbook must define:

```yaml
metadata:
  id: RB-PAY-003
  name: Restart Payment Service Pods
  version: 2.1
  risk_level: MEDIUM
  last_updated: 2026-01-15
  owner: platform-team
  success_rate: 94%  # Historical

permissions:
  min_approval_tier: L2
  emergency_approval_tier: L1
  platforms: [openshift]
  
preconditions:
  - check: openshift_cluster_healthy
    description: "OpenShift cluster must be accessible"
  - check: pods_exist
    target: "{{ namespace }}/payment-service"
    description: "Payment service pods must exist"

parameters:
  - name: namespace
    type: string
    required: true
    default: "production"
  - name: rolling_restart
    type: boolean
    default: true
    description: "Use rolling restart to minimize downtime"

steps:
  - name: verify_current_state
    action: get_pod_status
    target: "{{ namespace }}/payment-service"
    save_as: initial_state
    
  - name: perform_restart
    action: restart_deployment
    target: "{{ namespace }}/payment-service"
    params:
      rolling: "{{ rolling_restart }}"
    timeout: 300s
    
  - name: wait_for_ready
    action: wait_for_pods_ready
    target: "{{ namespace }}/payment-service"
    timeout: 180s
    
  - name: verify_health
    action: health_check
    target: "{{ namespace }}/payment-service"
    expected: healthy

postconditions:
  - check: pods_running
    target: "{{ namespace }}/payment-service"
    count: "{{ initial_state.replica_count }}"
  - check: service_healthy
    target: "{{ namespace }}/payment-service"

rollback:
  automatic: false
  steps:
    - name: scale_to_previous
      action: scale_deployment
      target: "{{ namespace }}/payment-service"
      params:
        replicas: "{{ initial_state.replica_count }}"

notifications:
  on_start: [teams_channel, incident_timeline]
  on_success: [teams_channel, incident_timeline, servicenow_worknotes]
  on_failure: [teams_channel, incident_timeline, page_l2]
```

## Blast Radius Control

### Scope Limiting

- Runbooks target specific systems, not broad categories
- Parameters must be explicit, not wildcards
- Maximum affected systems enforced per risk level

| Risk Level | Max Affected Systems | Max Affected Users |
|------------|---------------------|-------------------|
| LOW | 1 | 100 |
| MEDIUM | 5 | 1,000 |
| HIGH | 20 | 10,000 |
| CRITICAL | Unlimited | Unlimited |

### Staged Execution

For high-impact runbooks:

1. **Canary**: Execute on single instance first
2. **Verify**: Check health before proceeding
3. **Expand**: Gradually increase scope
4. **Complete**: Full execution only after verification

## Rollback Strategy

### Automatic Rollback Triggers

- Postcondition check fails
- Health check fails after execution
- Error rate exceeds threshold
- User-initiated abort

### Rollback Execution

1. Rollback steps defined in runbook
2. Same approval requirements as forward action
3. Full audit logging
4. Notification to all stakeholders

## Integration with ServiceNow

### Change Management

For MEDIUM and HIGH risk runbooks:

1. **Standard Mode**: Requires existing approved CHG
2. **Emergency Mode**: Auto-creates emergency change

```
┌─────────────────────────────────────────────────────────────────┐
│                 SERVICENOW INTEGRATION                           │
│                                                                  │
│  Runbook Execution Request                                      │
│           │                                                      │
│           ▼                                                      │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Check for linked change                                  │   │
│  └──────────────────────────┬──────────────────────────────┘   │
│                             │                                    │
│           ┌─────────────────┼─────────────────┐                 │
│           ▼                 ▼                 ▼                 │
│    ┌────────────┐   ┌────────────┐   ┌────────────┐            │
│    │ CHG Exists │   │ Emergency  │   │ No CHG     │            │
│    │ & Approved │   │ Mode       │   │            │            │
│    └─────┬──────┘   └─────┬──────┘   └─────┬──────┘            │
│          │                │                │                    │
│          ▼                ▼                ▼                    │
│    ┌────────────┐   ┌────────────┐   ┌────────────┐            │
│    │ Proceed    │   │ Auto-create│   │ Block      │            │
│    │            │   │ Emergency  │   │ Execution  │            │
│    │            │   │ CHG        │   │            │            │
│    └────────────┘   └────────────┘   └────────────┘            │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Work Notes

All executions add work notes to linked incident:

```
[AI Operations Cockpit - Automated Entry]
Runbook Executed: RB-PAY-003 - Restart Payment Service Pods
Executed by: john.smith@company.com (L1)
Approved by: jane.doe@company.com (L2)
Status: SUCCESS
Duration: 2m 34s
Output: 3 pods restarted successfully

Linked Change: CHG0012350
```

## Audit Requirements

Every execution records:

| Field | Description | Retention |
|-------|-------------|-----------|
| execution_id | Unique identifier | 30 days |
| runbook_id | Runbook executed | 30 days |
| runbook_version | Version at execution time | 30 days |
| requested_by | User who requested | 30 days |
| approved_by | User who approved | 30 days |
| approval_time | When approved | 30 days |
| execution_start | Start timestamp | 30 days |
| execution_end | End timestamp | 30 days |
| status | SUCCESS/FAILURE/ABORTED | 30 days |
| parameters | All input parameters | 30 days |
| output | Execution output | 30 days |
| linked_incident | ServiceNow incident | 30 days |
| linked_change | ServiceNow change | 30 days |
| emergency_mode | Was emergency mode active | 30 days |

## Metrics and Monitoring

Track for continuous improvement:

- Runbook success rate by runbook
- Average execution time
- Approval wait time
- Emergency mode usage frequency
- Rollback frequency
- Time from alert to resolution
