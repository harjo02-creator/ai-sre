# Persona Model

## Overview

The AI Operations Cockpit adapts its behavior based on user personas. This document defines the persona model and how it affects system behavior.

## Persona Definitions

### L1 Production Support

**Role Description**: First-line support handling initial alert triage and basic troubleshooting. Follows established procedures and escalates complex issues.

**Characteristics**:
- May have limited deep technical knowledge
- Follows runbooks and procedures
- Works under time pressure during incidents
- Needs clear, actionable guidance

**System Adaptations**:
- Simplified language in AI responses
- Step-by-step runbook presentation
- Clear escalation guidance
- Limited to low-risk automated actions
- Prominent "escalate" options

**Permitted Actions**:
- View alerts and incidents
- Acknowledge alerts
- Run diagnostic health checks
- Execute low-risk runbooks (with guidance)
- Escalate to L2

**Restricted Actions**:
- Execute high-risk runbooks
- Approve automated remediations
- Modify system configurations

### L2 Production Support

**Role Description**: Second-line support with deeper technical expertise. Handles escalations from L1 and performs more complex troubleshooting.

**Characteristics**:
- Strong technical knowledge in specific domains
- Can interpret diagnostic data
- Makes judgment calls on remediation approaches
- May specialize in specific platforms

**System Adaptations**:
- Technical detail in AI responses
- Access to raw diagnostic data
- Correlation analysis visibility
- Medium-risk action capabilities

**Permitted Actions**:
- All L1 actions
- Execute medium-risk runbooks
- View detailed diagnostic data
- Access change correlation analysis
- Approve L1 runbook executions

**Restricted Actions**:
- Execute high-risk runbooks without approval
- Make infrastructure changes
- Modify runbooks

### SRE (Site Reliability Engineer)

**Role Description**: Responsible for system reliability, automation, and incident response. Designs and maintains operational procedures.

**Characteristics**:
- Deep technical expertise across platforms
- Focus on automation and efficiency
- Incident command capabilities
- Designs runbooks and procedures

**System Adaptations**:
- Full technical detail
- Access to all diagnostic and correlation data
- Automation management capabilities
- Incident command view

**Permitted Actions**:
- All L2 actions
- Execute high-risk runbooks (with approval workflow)
- Create and modify runbooks
- Approve automated remediations
- Access incident command features
- View and export audit logs

**Restricted Actions**:
- Bypass approval workflows
- Direct infrastructure access (must use runbooks)

### Platform Engineer

**Role Description**: Responsible for platform infrastructure and tooling. Manages the underlying systems that applications run on.

**Characteristics**:
- Deep expertise in specific platforms (K8s, cloud, etc.)
- Infrastructure-focused perspective
- Capacity planning and optimization focus

**System Adaptations**:
- Platform-specific views and metrics
- Infrastructure health emphasis
- Capacity and performance data

**Permitted Actions**:
- All SRE actions
- Platform-specific administrative actions
- Infrastructure runbook management

### Mainframe Support

**Role Description**: Specialized support for mainframe systems including batch processing, CICS, and DB2.

**Characteristics**:
- Deep mainframe expertise
- Batch job management focus
- Legacy system knowledge

**System Adaptations**:
- Mainframe-specific terminology
- Batch job status prominence
- CICS/DB2 health visibility
- JCL and mainframe command context

**Permitted Actions**:
- Mainframe-specific health checks
- Batch job management runbooks
- Mainframe diagnostic procedures

### OpenShift/Kubernetes Support

**Role Description**: Specialized support for container platforms and orchestration.

**Characteristics**:
- Container and orchestration expertise
- Deployment and scaling focus
- Cloud-native troubleshooting skills

**System Adaptations**:
- Kubernetes-native terminology
- Pod/deployment/service views
- Container-specific diagnostics

**Permitted Actions**:
- Container platform health checks
- Kubernetes runbooks (scale, restart, rollback)
- Deployment management

### Batch Processing Support

**Role Description**: Specialized support for batch job scheduling and execution across platforms.

**Characteristics**:
- Batch scheduling expertise
- Job dependency understanding
- Cross-platform batch coordination

**System Adaptations**:
- Batch job timeline views
- Job dependency visualization
- Schedule and SLA tracking

**Permitted Actions**:
- Batch job status monitoring
- Job restart and recovery runbooks
- Schedule adjustment (within limits)

### Middleware/Integration Support

**Role Description**: Specialized support for middleware, messaging, and integration platforms.

**Characteristics**:
- Integration platform expertise
- Message flow understanding
- API and service connectivity focus

**System Adaptations**:
- Integration flow views
- Message queue status
- API health and latency

**Permitted Actions**:
- Middleware health checks
- Integration restart procedures
- Queue management runbooks

### Incident Commander

**Role Description**: Leads incident response during major incidents. Coordinates across teams and manages communication.

**Characteristics**:
- Broad situational awareness
- Communication and coordination focus
- Decision-making authority during incidents

**System Adaptations**:
- Incident command dashboard
- Cross-team visibility
- Communication tools integration
- Timeline and status tracking

**Permitted Actions**:
- All viewing capabilities
- Incident status management
- Team coordination features
- Approve escalated actions

## Persona Assignment

### Primary Persona

Each user has a primary persona assigned based on their role in the organization. This is typically set during user provisioning from the identity provider.

### Context-Based Adaptation

The system may further adapt based on:
- Current incident context
- Time of day (on-call vs. business hours)
- Specific system being viewed
- Escalation state

### Persona Override

Users with multiple roles may switch personas when needed (e.g., an SRE acting as Incident Commander).

## AI Response Adaptation

### Language Complexity

| Persona | Language Level |
|---------|---------------|
| L1 Support | Simple, jargon-free |
| L2 Support | Technical, domain-specific |
| SRE/Platform | Highly technical |
| Incident Commander | Executive summary + detail |

### Detail Level

| Persona | Detail Level |
|---------|-------------|
| L1 Support | Essential information only |
| L2 Support | Detailed with context |
| SRE/Platform | Comprehensive with raw data |
| Incident Commander | Summary with drill-down |

### Suggested Actions

Actions suggested by the AI are filtered based on:
1. User's permitted actions
2. Current incident severity
3. Time sensitivity
4. Risk level of the action

## Permission Matrix

_Detailed permission matrix to be defined based on discovery phase findings_
