# User Stories

## Overview

This document captures user stories organized by persona and capability area. Stories will be refined during the discovery phase.

## L1 Production Support

### Alert Management

- As an L1 operator, I want to see a consolidated view of all active alerts so that I can quickly assess the current state of production.
- As an L1 operator, I want alerts grouped by probable root cause so that I can focus on the underlying issue rather than individual symptoms.
- As an L1 operator, I want clear guidance on which runbook to execute for a given alert so that I can respond quickly without deep system knowledge.

### Health Checks

- As an L1 operator, I want to trigger standard health checks with one click so that I can verify system status without manual commands.
- As an L1 operator, I want AI-interpreted health check results so that I understand what the output means without being an expert.

### Runbook Execution

- As an L1 operator, I want step-by-step runbook guidance so that I can execute procedures correctly even if I'm unfamiliar with the system.
- As an L1 operator, I want to know when to escalate to L2 so that I don't spend time on issues beyond my scope.

## L2 Production Support

### Incident Investigation

- As an L2 engineer, I want to see correlated changes and incidents so that I can quickly identify if a recent change caused the issue.
- As an L2 engineer, I want access to detailed diagnostic data so that I can perform root cause analysis.
- As an L2 engineer, I want to see similar past incidents so that I can leverage historical resolution patterns.

### Advanced Runbook Execution

- As an L2 engineer, I want to execute automated remediation steps with appropriate approvals so that I can resolve issues faster.
- As an L2 engineer, I want to modify runbook parameters when needed so that I can adapt procedures to specific situations.

## SRE / Platform Engineer

### System Observability

- As an SRE, I want a unified view of system health across all platforms so that I can monitor the entire estate from one place.
- As an SRE, I want to see service dependencies and their health status so that I can understand blast radius of issues.

### Automation Management

- As an SRE, I want to define and manage runbooks so that operational procedures are codified and consistent.
- As an SRE, I want to review and approve automated actions so that I maintain control over production changes.

### Incident Command

- As an incident commander, I want a real-time incident timeline so that I can coordinate response efforts effectively.
- As an incident commander, I want to see all relevant context in one view so that I can make informed decisions quickly.

## Mainframe Support

### Mainframe Health

- As a mainframe operator, I want to see mainframe-specific health metrics so that I can monitor batch jobs, CICS regions, and DB2 status.
- As a mainframe operator, I want alerts translated into mainframe-relevant context so that I understand the impact on mainframe systems.

### Batch Processing

- As a batch support engineer, I want to see batch job status and dependencies so that I can identify and resolve batch failures.
- As a batch support engineer, I want to correlate batch failures with upstream/downstream systems so that I can identify root causes.

## OpenShift / Kubernetes Support

### Container Platform Health

- As an OpenShift operator, I want to see cluster, namespace, and pod health so that I can monitor container workloads.
- As an OpenShift operator, I want to see deployment status and recent changes so that I can correlate issues with deployments.

### Container Remediation

- As an OpenShift operator, I want to execute container-specific runbooks (scale, restart, rollback) so that I can remediate issues quickly.

## Cross-Cutting Stories

### AI Assistant

- As any operator, I want to ask questions in natural language so that I can get help without knowing exact commands or procedures.
- As any operator, I want the AI to adapt its responses to my role so that I get appropriately detailed information.

### Audit & Compliance

- As a compliance officer, I want all actions logged with user identity so that I can audit operational activities.
- As a manager, I want to see who approved what actions so that I can verify proper authorization.

## Stories to Refine

_Additional stories will be added based on discovery phase findings_
