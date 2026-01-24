# Discovery Questions

This document tracks the structured discovery process for the AI Operations Cockpit.

## Phase A - Environment & Tooling

### Monitoring & Observability

**Tools in use:**
- Grafana - dashboards and visualization
- Splunk - log aggregation and alerting
- AppDynamics - APM
- Prometheus - metrics collection

**Alert Pipeline:**
- Alerts generated from various sources (Splunk alerts, Prometheus, etc.)
- Events sent to BigPanda event pipeline
- L1 teams use BigPanda dashboards to view incoming events

### ITSM & Incident Systems

**Platform:** ServiceNow

**Incident Creation:** Incidents are typically created automatically from events in BigPanda

### CI/CD & Change Management

**CI/CD:** Jenkins

**Change Management:** 
- Changes manually created by development teams in ServiceNow
- Uses premade templates that generate dependencies and all associated approvals needed

### Mainframe Tooling

**Batch Scheduling:** CA7

**Online Monitoring:**
- CICS CWS Direct
- Grafana for monitoring online mainframe transactions

### Container & Cloud Platforms

**Container Platform:** OpenShift (on-premises)

**Cloud:** On-premises infrastructure

### Identity & Access Management

**Identity Provider:** Okta + Active Directory

**RBAC:** No existing RBAC model for operations tools (opportunity to define one)

## Phase B - Support Model

### L1 vs L2 Capabilities

**L1 Teams:**
- First response to alerts
- Take actions based on predefined, predetermined runbooks
- Acknowledge alerts, restart services, run basic diagnostics
- Escalate to L2 in absence of a defined actionable runbook

**L2 Teams:**
- Deeper troubleshooting and config changes
- Access to more systems and application logs
- Uses more judgment and advanced troubleshooting tools
- Much deeper domain experience and knowledge

**Team Structure:**
- 1 L1 team for mainframe
- 1 L2 team for mainframe
- Other teams aligned by line of business with mixed, cross-trained experience
- Example: Transaction Processing team supports distributed, OpenShift, middleware, etc.

### Approval & Change Controls

**Change Approvals:**
- Formal approvals occur in ServiceNow
- CHGs reviewed for implementation plans, tasks, testing confirmation, approvals

**Break Glass Procedure:**
- Requires emergency change request
- Break glass password requested with emergency change or incident number

**Approval Authority:**
- L2 can approve all changes

### Runbook Format & Automation

**Runbook Storage:**
- L1 runbooks (procedures and escalations) are in ServiceNow
- Playbooks (broader processes, decision trees, reference info, escalations) scattered across:
  - Confluence
  - SharePoint
  - Tribal knowledge

**Format:** Mostly human-readable, some Ansible scripts for automation

**Automation Level:** Approximately 70% of first response incidents are automated

## Phase C - AI Involvement Boundaries

### AI Suggest vs Execute

**AI Suggestion Mode (Initially):**
- AI should suggest all production changes until higher confidence levels are achieved
- Human confirmation required before execution

**AI Auto-Execute (No Approval):**
- All read-only diagnostics
- Gathering logs, signals, runbooks
- Generated responses should include references/links to sources

**AI Auto-Execute L1 Runbooks:**
- Yes, AI can auto-execute L1-level runbooks if confidence is high

### Human Approval Requirements

**Approval Tiers:**
- L1 can approve: Low-risk, repeatable scenarios (job restarts, remove host from route, etc.)
- L2 required: Higher risk actions

**Emergency/Incident Mode:**
- Emergency changes should be used for declared incidents
- "Fast path" to create and execute changes quickly
- Minimal admin overhead and friction
- Standard changes require extensive approvals and take too long for incidents

### Audit & Logging Expectations

**What to Log:**
- All AI suggestions
- All actions taken
- All approvals
- All user queries

**Retention:** 30 days

**Regulatory:** Assume regulatory requirements (SOX, PCI, etc.) handled outside scope of this effort

## Phase D - UX & Workflow

### Incident Workflow

**Current L1 Process:**
1. L1 logs into multiple dashboards and tools (BigPanda, ServiceNow)
2. Alert creates a ServiceNow incident
3. Predefined alerts are enriched with predefined ServiceNow runbook
4. L1 reads runbook and executes steps which may include:
   - Manual tasks (pull logs and email someone)
   - Initiate Ansible script to take action
   - Additional manual steps (page someone out, create Teams chat, etc.)
5. Once action taken, add notes to ServiceNow record
6. If automated response, validate complete

**Most Urgent Needs:** Access to runbooks and access to tools

### Escalation Flow

**Methods (varies):**
- xMatters to page out a person
- Post response in Teams chat
- Send email

**Escalation Time:**
- 30-60 minutes typical
- Up to several hours if waiting on email or off-hours from support teams

**Information Passed:** Alert info, runbook, sometimes logs

### Current Tooling Pain Points

**Major Frustrations:**
- Very manual processes
- Fragmented and stale documentation
- Inconsistent runbooks
- Runbooks and reference information lack meaningful domain or business context

**Longest Steps:**
1. Engagement and triage to determine root cause (longest)
2. From root cause determination to action (second longest)

**#1 Thing to Fix:**
From alert to action - having all available signals, business and technical context consolidated and presented for consumption as fast as possible. Currently requires many people on Teams calls to verbally share information, track down SMEs, and organically interpret the environment and actions to take.

---

## Discovery Status

- [x] Phase A - Environment & Tooling
- [x] Phase B - Support Model
- [x] Phase C - AI Involvement Boundaries
- [x] Phase D - UX & Workflow
