# Persona Model - Refined Based on Discovery

## Overview

This document defines the persona model tailored to the discovered organizational structure: dedicated mainframe L1/L2 teams, and line-of-business aligned teams with cross-trained experience.

## Persona Definitions

### L1 Mainframe Operator

**Role**: First-line support for mainframe systems including batch (CA7) and online (CICS).

**Current Workflow**:
- Monitors BigPanda for mainframe alerts
- Executes predefined runbooks from ServiceNow
- Escalates to L2 Mainframe when no runbook exists

**System Adaptations**:
- Mainframe-specific terminology (JCL, CICS regions, DB2, CA7 jobs)
- Batch job status prominence
- Simplified guidance for runbook execution
- Clear escalation path to L2 Mainframe

**AI Behavior**:
- Use mainframe terminology appropriately
- Reference CA7 job schedules and dependencies
- Suggest mainframe-specific diagnostics
- Provide step-by-step guidance with screenshots/examples

**Permitted Actions**:
- View mainframe alerts and health
- Acknowledge alerts
- Execute LOW risk mainframe runbooks
- Run read-only diagnostics
- Escalate to L2 Mainframe

### L2 Mainframe Support

**Role**: Deep mainframe expertise for complex troubleshooting and remediation.

**Current Workflow**:
- Receives escalations from L1 Mainframe
- Performs deep troubleshooting with CICS CWS Direct, Grafana
- Has access to application logs and system internals
- Can approve and execute higher-risk changes

**System Adaptations**:
- Full technical detail for mainframe systems
- Access to raw diagnostic data
- Batch dependency visualization
- CICS region health details

**AI Behavior**:
- Provide detailed technical analysis
- Show correlation with batch schedules
- Reference historical mainframe incidents
- Suggest advanced diagnostic commands

**Permitted Actions**:
- All L1 Mainframe actions
- Execute MEDIUM risk mainframe runbooks
- Approve L1 runbook executions
- Access detailed logs and diagnostics
- Execute HIGH risk with approval workflow

### L1 Distributed/Platform Support

**Role**: First-line support for distributed systems, OpenShift, middleware. Cross-trained across technologies within their line of business.

**Current Workflow**:
- Monitors BigPanda for alerts across distributed systems
- Supports OpenShift, middleware, and distributed applications
- Executes predefined runbooks, initiates Ansible scripts
- Escalates to L2 when needed

**System Adaptations**:
- Multi-platform view (OpenShift, middleware, distributed)
- Line-of-business context (e.g., Transaction Processing)
- Simplified Kubernetes concepts
- Clear runbook guidance

**AI Behavior**:
- Adapt language based on the specific technology in context
- Provide cross-platform correlation
- Suggest appropriate runbooks for each platform
- Guide through multi-step procedures

**Permitted Actions**:
- View alerts and health across assigned platforms
- Acknowledge alerts
- Execute LOW risk runbooks
- Run read-only diagnostics
- Trigger Ansible scripts (pre-approved)
- Escalate to L2

### L2 Distributed/Platform Support

**Role**: Deep expertise in distributed systems, OpenShift, and middleware. Handles complex troubleshooting and higher-risk changes.

**Current Workflow**:
- Receives escalations from L1
- Performs deep troubleshooting with Splunk, AppDynamics, Grafana
- Has access to application logs, OpenShift internals
- Uses judgment for non-standard situations

**System Adaptations**:
- Full technical detail
- Access to raw logs and metrics
- OpenShift pod/deployment details
- Middleware queue depths and connection pools

**AI Behavior**:
- Provide detailed technical analysis
- Show service dependencies and blast radius
- Reference similar past incidents
- Suggest advanced diagnostic approaches

**Permitted Actions**:
- All L1 Distributed actions
- Execute MEDIUM risk runbooks
- Approve L1 runbook executions
- Access detailed logs and diagnostics
- Execute HIGH risk with approval workflow
- Approve all changes (per discovery)

### SRE / Platform Engineer

**Role**: Responsible for platform reliability, automation, and incident command. Designs and maintains runbooks.

**Current Workflow**:
- Manages platform health across all systems
- Creates and maintains runbooks
- Leads incident response for major incidents
- Drives automation improvements

**System Adaptations**:
- Full platform visibility
- Automation management interface
- Incident command dashboard
- Runbook authoring tools

**AI Behavior**:
- Provide comprehensive technical detail
- Show system-wide correlations
- Suggest automation opportunities
- Support incident command decisions

**Permitted Actions**:
- All L2 actions across platforms
- Create and modify runbooks
- Execute HIGH risk runbooks (with approval)
- Incident command functions
- View and export audit logs
- Configure system settings

### Incident Commander

**Role**: Leads incident response during major incidents. Coordinates across teams.

**Current Workflow**:
- Coordinates response during P1/P2 incidents
- Manages communication across teams
- Makes decisions on remediation approach
- Drives post-incident review

**System Adaptations**:
- Incident command dashboard
- Cross-team visibility
- Communication integration (Teams, xMatters)
- Timeline and status tracking

**AI Behavior**:
- Provide executive summary + detail on demand
- Track all actions across teams
- Suggest communication templates
- Support decision-making with data

**Permitted Actions**:
- All viewing capabilities
- Declare/manage incident status
- Activate emergency mode
- Coordinate across teams
- Approve escalated actions

## Team Structure Mapping

Based on discovery, teams are organized as:

```
┌─────────────────────────────────────────────────────────────────┐
│                     MAINFRAME TEAMS                              │
│  ┌─────────────────────┐    ┌─────────────────────┐            │
│  │   L1 Mainframe      │───►│   L2 Mainframe      │            │
│  │   (First Response)  │    │   (Deep Support)    │            │
│  └─────────────────────┘    └─────────────────────┘            │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│              LINE OF BUSINESS TEAMS (Cross-Trained)              │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Transaction Processing Team                             │   │
│  │  (Distributed + OpenShift + Middleware)                  │   │
│  │  ┌─────────────┐    ┌─────────────┐                     │   │
│  │  │     L1      │───►│     L2      │                     │   │
│  │  └─────────────┘    └─────────────┘                     │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  [Other LOB Teams - Similar Structure]                   │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    PLATFORM / SRE TEAM                           │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  SREs / Platform Engineers / Incident Commanders         │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## Permission Matrix

| Action | L1 MF | L2 MF | L1 Dist | L2 Dist | SRE | IC |
|--------|-------|-------|---------|---------|-----|-----|
| View alerts (own platform) | Y | Y | Y | Y | Y | Y |
| View alerts (all platforms) | - | - | - | - | Y | Y |
| Acknowledge alerts | Y | Y | Y | Y | Y | Y |
| Run diagnostics (read-only) | Y | Y | Y | Y | Y | Y |
| Execute LOW risk runbook | Y | Y | Y | Y | Y | Y |
| Execute MEDIUM risk runbook | - | Y | - | Y | Y | Y |
| Execute HIGH risk runbook | - | Appr | - | Appr | Appr | Appr |
| Approve L1 runbook execution | - | Y | - | Y | Y | Y |
| Approve all changes | - | Y | - | Y | Y | Y |
| Create/modify runbooks | - | - | - | - | Y | - |
| Declare emergency mode | - | - | - | - | Y | Y |
| View audit logs | - | - | - | - | Y | Y |

Legend: Y = Yes, - = No, Appr = With approval workflow

## Emergency Mode Permissions

During declared incidents (emergency mode):

| Action | L1 | L2 | SRE | IC |
|--------|----|----|-----|-----|
| Execute LOW risk | Y | Y | Y | Y |
| Execute MEDIUM risk | Y | Y | Y | Y |
| Execute HIGH risk | - | Appr | Appr | Appr |
| Approval timeout | 5min | 5min | 5min | 5min |

## Persona Detection

Persona is determined by:

1. **Primary**: Okta/AD group membership
2. **Secondary**: User preference setting
3. **Context**: Current incident/alert being viewed

Example Okta groups:
- `ops-l1-mainframe`
- `ops-l2-mainframe`
- `ops-l1-distributed`
- `ops-l2-distributed`
- `ops-sre`
- `ops-incident-commander`

## UI Adaptation Examples

### L1 Mainframe View

```
┌─────────────────────────────────────────────────────────────┐
│  MAINFRAME OPERATIONS                        [L1 Mainframe] │
├─────────────────────────────────────────────────────────────┤
│  Active Alerts: 3                                           │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ [CRITICAL] CA7 Job PAYBATCH01 Failed                │   │
│  │ Runbook: RB-MF-001 - Restart Failed Batch Job       │   │
│  │ [View Runbook] [Execute] [Escalate to L2]           │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  AI Assistant:                                              │
│  "This job failed due to a DB2 connection timeout.         │
│   The runbook will restart the job after verifying          │
│   DB2 availability. Would you like me to check DB2          │
│   status first?"                                            │
│  [Check DB2 Status] [Execute Runbook] [Ask L2]             │
└─────────────────────────────────────────────────────────────┘
```

### L2 Distributed View

```
┌─────────────────────────────────────────────────────────────┐
│  TRANSACTION PROCESSING                     [L2 Distributed]│
├─────────────────────────────────────────────────────────────┤
│  Active Alerts: 5  |  Correlated Changes: 2                 │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ [HIGH] payment-service latency > 2s                  │   │
│  │ Correlation: CHG0012345 deployed 45 min ago (95%)   │   │
│  │ Similar: INC0011234 (resolved by rollback)          │   │
│  │                                                      │   │
│  │ Metrics: p99 latency 2.3s, error rate 5.2%          │   │
│  │ Pods: 3/3 running, 2 restarted in last hour         │   │
│  │                                                      │   │
│  │ [View Logs] [Rollback CHG] [Scale Pods] [Restart]   │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  AI Assistant:                                              │
│  "Analysis suggests the recent deployment introduced a      │
│   memory leak. Pod restarts correlate with OOM events.      │
│   Recommend rollback to v2.2.9. Historical success rate     │
│   for similar issues: 87%."                                 │
│  [Prepare Rollback] [View Detailed Analysis]               │
└─────────────────────────────────────────────────────────────┘
```
