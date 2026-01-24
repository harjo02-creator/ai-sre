# Reference Architecture - Accountability & Reuse Guide

## Purpose

This document provides a clear reference for all lines of business and corporate entities to understand:
1. What they are accountable for
2. What they can reuse from others
3. What is foundational and must be used by all

## Architecture Layers

```
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                              REFERENCE ARCHITECTURE LAYERS                                   │
│                                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────────────────────┐   │
│  │  LAYER 4: LINE OF BUSINESS EXTENSIONS                                                │   │
│  │  ─────────────────────────────────────                                               │   │
│  │  Owner: Individual LOB Teams                                                          │   │
│  │  Governance: LOB-specific, follows platform standards                                │   │
│  │                                                                                        │   │
│  │  • LOB-specific runbooks          • Custom health checks                             │   │
│  │  • Platform-specific adapters     • Business-specific alert rules                    │   │
│  │  • Application documentation      • Team-specific dashboards                         │   │
│  └─────────────────────────────────────────────────────────────────────────────────────┘   │
│                                              │                                              │
│                                              ▼                                              │
│  ┌─────────────────────────────────────────────────────────────────────────────────────┐   │
│  │  LAYER 3: CORE OPERATIONS SERVICES                                                   │   │
│  │  ─────────────────────────────────────                                               │   │
│  │  Owner: SRE/Platform Team                                                             │   │
│  │  Governance: Enterprise standards, change-controlled                                 │   │
│  │                                                                                        │   │
│  │  • Alert Management Service       • Incident Management Service                      │   │
│  │  • Runbook Execution Engine       • Change Correlation Service                       │   │
│  │  • Health Check Framework         • Correlation Engine                               │   │
│  └─────────────────────────────────────────────────────────────────────────────────────┘   │
│                                              │                                              │
│                                              ▼                                              │
│  ┌─────────────────────────────────────────────────────────────────────────────────────┐   │
│  │  LAYER 2: AI/ML SERVICES                                                             │   │
│  │  ───────────────────────                                                             │   │
│  │  Owner: AI/ML Team                                                                    │   │
│  │  Governance: Model governance, AI ethics review                                      │   │
│  │                                                                                        │   │
│  │  • RAG Engine                     • Persona Adaptation                               │   │
│  │  • Embedding Service              • Action Planning                                  │   │
│  │  • LLM Orchestration              • Citation Tracking                                │   │
│  └─────────────────────────────────────────────────────────────────────────────────────┘   │
│                                              │                                              │
│                                              ▼                                              │
│  ┌─────────────────────────────────────────────────────────────────────────────────────┐   │
│  │  LAYER 1: FOUNDATIONAL PLATFORM                                                      │   │
│  │  ──────────────────────────────                                                      │   │
│  │  Owner: Platform Team                                                                 │   │
│  │  Governance: Enterprise architecture review, security review                         │   │
│  │                                                                                        │   │
│  │  • Identity & Access Management   • Audit & Compliance Logging                       │   │
│  │  • Integration Framework          • Event Bus Infrastructure                         │   │
│  │  • Core Adapters (BigPanda, ServiceNow, Okta)                                        │   │
│  │  • Shared Kernel (common types, interfaces)                                          │   │
│  └─────────────────────────────────────────────────────────────────────────────────────┘   │
│                                                                                              │
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

## Accountability Matrix

### Platform Team Accountability

| Component | Responsibility | SLA | Escalation Path |
|-----------|---------------|-----|-----------------|
| Identity & Access | Authentication, Authorization, RBAC | 99.99% | Platform Lead → CTO |
| Audit Logging | Compliance logging, 30-day retention | 99.99% | Platform Lead → Compliance |
| Integration Framework | Adapter standards, core adapters | 99.9% | Platform Lead → Architecture |
| Event Bus | Event delivery, ordering guarantees | 99.9% | Platform Lead → Architecture |
| Shared Kernel | Common types, base interfaces | N/A (library) | Platform Lead |

**Platform Team Must:**
- Maintain foundational services with enterprise-grade reliability
- Provide clear APIs and documentation for all foundational services
- Review and approve new integration adapters
- Ensure security and compliance of foundational layer
- Provide 24/7 on-call support for foundational services

### SRE/Platform Team Accountability

| Component | Responsibility | SLA | Escalation Path |
|-----------|---------------|-----|-----------------|
| Alert Management | Alert ingestion, normalization, lifecycle | 99.9% | SRE Lead → Platform Lead |
| Incident Management | Incident lifecycle, ServiceNow sync | 99.9% | SRE Lead → Platform Lead |
| Runbook Engine | Execution orchestration, approval workflow | 99.9% | SRE Lead → Platform Lead |
| Change Correlation | Change ingestion, correlation | 99.5% | SRE Lead → Platform Lead |
| Health Check Framework | Framework availability, core checks | 99.5% | SRE Lead → Platform Lead |
| Correlation Engine | Correlation algorithms, accuracy | 99.5% | SRE Lead → Platform Lead |

**SRE/Platform Team Must:**
- Maintain core operations services
- Define and enforce runbook standards
- Provide health check framework and templates
- Support LOB teams in creating extensions
- Monitor and improve correlation accuracy
- Provide training on platform capabilities

### AI/ML Team Accountability

| Component | Responsibility | SLA | Escalation Path |
|-----------|---------------|-----|-----------------|
| RAG Engine | Retrieval accuracy, response quality | 99.5% | AI Lead → Platform Lead |
| Embedding Service | Embedding generation, vector storage | 99.5% | AI Lead → Platform Lead |
| LLM Orchestration | Response generation, persona adaptation | 99.5% | AI Lead → Platform Lead |
| Action Planning | Action recommendations, risk assessment | 99.5% | AI Lead → Platform Lead |

**AI/ML Team Must:**
- Maintain AI service availability and quality
- Continuously improve model accuracy
- Ensure all responses include citations
- Adapt responses appropriately for personas
- Monitor for hallucinations and incorrect recommendations
- Provide feedback mechanisms for continuous improvement

### LOB Team Accountability

| Component | Responsibility | SLA | Escalation Path |
|-----------|---------------|-----|-----------------|
| LOB Runbooks | Create, maintain, test runbooks | N/A | LOB Lead → SRE Lead |
| LOB Health Checks | Create platform-specific diagnostics | N/A | LOB Lead → SRE Lead |
| LOB Adapters | Create, maintain custom adapters | N/A | LOB Lead → Platform Lead |
| Knowledge Content | Maintain documentation, playbooks | N/A | LOB Lead → AI Lead |

**LOB Teams Must:**
- Create and maintain runbooks for their platforms/applications
- Keep documentation current and accurate
- Follow platform standards for extensions
- Participate in runbook testing and validation
- Provide feedback on AI recommendations
- Respond to escalations within defined SLAs

## Reuse Guidelines

### Mandatory Reuse (Must Use)

All teams MUST use these foundational components:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        MANDATORY REUSE COMPONENTS                            │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  IDENTITY & ACCESS                                                   │   │
│  │  • Use Okta/AD integration for authentication                       │   │
│  │  • Use platform RBAC for authorization                              │   │
│  │  • Use persona model for UI adaptation                              │   │
│  │  DO NOT: Create separate auth systems, bypass RBAC                  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  AUDIT LOGGING                                                       │   │
│  │  • Use AuditLogger for all actions                                  │   │
│  │  • Include required context (user, action, resource)                │   │
│  │  DO NOT: Create separate audit logs, skip logging                   │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  EVENT BUS                                                           │   │
│  │  • Publish domain events to central bus                             │   │
│  │  • Subscribe to events from other domains                           │   │
│  │  DO NOT: Use direct service-to-service calls for events             │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  SHARED KERNEL                                                       │   │
│  │  • Use common types (UserId, Timestamp, etc.)                       │   │
│  │  • Implement standard interfaces (AggregateRoot, Entity, etc.)      │   │
│  │  DO NOT: Create duplicate type definitions                          │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Recommended Reuse (Should Use)

Teams SHOULD use these components unless there's a documented exception:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       RECOMMENDED REUSE COMPONENTS                           │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  ALERT MANAGEMENT                                                    │   │
│  │  • Route alerts through central Alert Service                       │   │
│  │  • Use standard alert schema                                        │   │
│  │  • Leverage existing BigPanda integration                           │   │
│  │  Exception: Legacy systems with incompatible alert formats          │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  RUNBOOK FRAMEWORK                                                   │   │
│  │  • Use standard runbook format                                      │   │
│  │  • Use approval workflow engine                                     │   │
│  │  • Use Ansible integration for automation                           │   │
│  │  Exception: Mainframe-specific automation tools                     │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  HEALTH CHECK FRAMEWORK                                              │   │
│  │  • Use standard health check interface                              │   │
│  │  • Store results in central repository                              │   │
│  │  • Use AI interpretation service                                    │   │
│  │  Exception: Real-time checks requiring sub-second response          │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  AI SERVICES                                                         │   │
│  │  • Use RAG engine for knowledge retrieval                           │   │
│  │  • Use AI chat for operator assistance                              │   │
│  │  • Contribute knowledge to central repository                       │   │
│  │  Exception: None - all teams should leverage AI capabilities        │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Optional Reuse (May Use)

Teams MAY use these components based on their needs:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        OPTIONAL REUSE COMPONENTS                             │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  EXISTING ADAPTERS                                                   │   │
│  │  • Prometheus adapter for metrics                                   │   │
│  │  • Splunk adapter for logs                                          │   │
│  │  • AppDynamics adapter for APM                                      │   │
│  │  • OpenShift adapter for container operations                       │   │
│  │  Teams may create new adapters following standards                  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  CORRELATION ENGINE                                                  │   │
│  │  • Use for alert-change correlation                                 │   │
│  │  • Use for root cause analysis                                      │   │
│  │  Teams may implement domain-specific correlation rules              │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  NOTIFICATION ADAPTERS                                               │   │
│  │  • xMatters for paging                                              │   │
│  │  • Teams for collaboration                                          │   │
│  │  Teams may use based on their escalation needs                      │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Extension Guidelines

### How to Extend the Platform

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         EXTENSION PROCESS                                    │
│                                                                              │
│  STEP 1: IDENTIFY NEED                                                       │
│  ─────────────────────                                                       │
│  • Document the business requirement                                        │
│  • Check if existing components can meet the need                           │
│  • Identify which extension type is needed                                  │
│                                                                              │
│  STEP 2: DESIGN REVIEW                                                       │
│  ────────────────────                                                        │
│  • Submit design to appropriate team:                                       │
│    - Runbooks → SRE/Platform Team                                           │
│    - Health Checks → SRE/Platform Team                                      │
│    - Adapters → Platform Team                                               │
│  • Receive feedback and approval                                            │
│                                                                              │
│  STEP 3: IMPLEMENT                                                           │
│  ────────────────                                                            │
│  • Follow platform standards and templates                                  │
│  • Use shared kernel types                                                  │
│  • Implement required interfaces                                            │
│  • Include audit logging                                                    │
│                                                                              │
│  STEP 4: TEST                                                                │
│  ─────────                                                                   │
│  • Unit tests for business logic                                            │
│  • Integration tests with platform services                                 │
│  • Security review for adapters                                             │
│                                                                              │
│  STEP 5: DEPLOY                                                              │
│  ────────────                                                                │
│  • Register with platform (runbooks, health checks)                         │
│  • Deploy adapter to platform infrastructure                                │
│  • Update documentation                                                     │
│                                                                              │
│  STEP 6: MAINTAIN                                                            │
│  ────────────────                                                            │
│  • Monitor usage and errors                                                 │
│  • Keep documentation current                                               │
│  • Respond to platform team requests                                        │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Extension Templates

**Runbook Template:**
```yaml
runbook:
  id: "RB-{LOB}-{NUMBER}"
  name: "{Descriptive Name}"
  version: "1.0.0"
  owner: "{Team Name}"
  platform: "{MAINFRAME|OPENSHIFT|DISTRIBUTED|MIDDLEWARE}"
  riskLevel: "{LOW|MEDIUM|HIGH|CRITICAL}"
  
  description: |
    {What this runbook does}
  
  preconditions:
    - {Condition that must be true before execution}
  
  parameters:
    - name: "{param_name}"
      type: "{string|number|boolean}"
      required: true
      description: "{What this parameter is for}"
  
  steps:
    - name: "{Step Name}"
      action: "{manual|ansible|script}"
      target: "{system or service}"
      instructions: |
        {Detailed instructions}
  
  postconditions:
    - {Expected state after successful execution}
  
  rollback:
    - {Steps to undo if needed}
```

**Health Check Template:**
```yaml
healthCheck:
  id: "HC-{LOB}-{NUMBER}"
  name: "{Descriptive Name}"
  owner: "{Team Name}"
  platform: "{MAINFRAME|OPENSHIFT|DISTRIBUTED|MIDDLEWARE}"
  targetSystem: "{System ID}"
  
  description: |
    {What this health check validates}
  
  steps:
    - name: "{Check Name}"
      action: "{query|command|api_call}"
      target: "{endpoint or system}"
      expectedResult: "{What indicates healthy}"
  
  thresholds:
    - metric: "{metric_name}"
      warning: {value}
      critical: {value}
  
  interpretation:
    healthy: "{What healthy means}"
    degraded: "{What degraded means}"
    unhealthy: "{What unhealthy means}"
```

**Adapter Interface:**
```typescript
interface PlatformAdapter {
  // Required methods
  healthCheck(): Promise<HealthStatus>;
  getCapabilities(): Capability[];
  
  // Error handling
  translateError(externalError: any): DomainError;
  handleRateLimit(): Promise<void>;
  
  // Lifecycle
  initialize(config: AdapterConfig): Promise<void>;
  shutdown(): Promise<void>;
}
```

## Governance Model

### Decision Rights

| Decision Type | Decision Maker | Consulted | Informed |
|--------------|----------------|-----------|----------|
| Foundational architecture changes | Platform Team + Architecture Review | All teams | Enterprise |
| Core operations service changes | SRE/Platform Team | Affected LOBs | All teams |
| AI model changes | AI/ML Team | SRE Team | All teams |
| New LOB runbook | LOB Team | SRE Team | - |
| New LOB health check | LOB Team | SRE Team | - |
| New adapter | LOB Team | Platform Team | SRE Team |
| Emergency changes | Incident Commander | On-call teams | Management |

### Change Control

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         CHANGE CONTROL MATRIX                                │
│                                                                              │
│  LAYER 1 (Foundational)                                                      │
│  ──────────────────────                                                      │
│  • Change Advisory Board approval required                                  │
│  • Security review required                                                 │
│  • 2-week notice for breaking changes                                       │
│  • Backward compatibility required for 6 months                             │
│                                                                              │
│  LAYER 2 (AI/ML)                                                             │
│  ────────────────                                                            │
│  • AI governance review for model changes                                   │
│  • A/B testing required for major changes                                   │
│  • Rollback plan required                                                   │
│                                                                              │
│  LAYER 3 (Core Operations)                                                   │
│  ─────────────────────────                                                   │
│  • SRE team approval required                                               │
│  • Impact assessment for affected LOBs                                      │
│  • 1-week notice for interface changes                                      │
│                                                                              │
│  LAYER 4 (LOB Extensions)                                                    │
│  ─────────────────────────                                                   │
│  • LOB team approval sufficient                                             │
│  • Must follow platform standards                                           │
│  • Registration with platform required                                      │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Service Catalog

### Foundational Services

| Service | Description | API | Documentation |
|---------|-------------|-----|---------------|
| Auth Service | Authentication and token management | `/api/v1/auth/*` | [Auth Docs] |
| Authorization Service | Permission checking | `/api/v1/authz/*` | [Authz Docs] |
| Audit Service | Action logging | `/api/v1/audit/*` | [Audit Docs] |
| Event Bus | Event publishing/subscription | Event SDK | [Event Docs] |

### Core Operations Services

| Service | Description | API | Documentation |
|---------|-------------|-----|---------------|
| Alert Service | Alert management | `/api/v1/alerts/*` | [Alert Docs] |
| Incident Service | Incident management | `/api/v1/incidents/*` | [Incident Docs] |
| Runbook Service | Runbook execution | `/api/v1/runbooks/*` | [Runbook Docs] |
| Change Service | Change correlation | `/api/v1/changes/*` | [Change Docs] |
| Health Service | Health checks | `/api/v1/health/*` | [Health Docs] |
| Correlation Service | Correlation analysis | `/api/v1/correlations/*` | [Correlation Docs] |

### AI Services

| Service | Description | API | Documentation |
|---------|-------------|-----|---------------|
| Chat Service | AI chat interface | `/api/v1/ai/chat/*` | [Chat Docs] |
| RAG Service | Knowledge retrieval | `/api/v1/ai/rag/*` | [RAG Docs] |
| Action Service | Action recommendations | `/api/v1/ai/actions/*` | [Action Docs] |

## Quick Reference

### "Who Do I Contact?"

| I need to... | Contact | Channel |
|--------------|---------|---------|
| Report a platform outage | Platform Team | #platform-oncall |
| Request a new adapter | Platform Team | #platform-requests |
| Get help with runbooks | SRE Team | #sre-support |
| Report AI issues | AI/ML Team | #ai-support |
| Request new AI capability | AI/ML Team | #ai-requests |
| Escalate an incident | Incident Commander | #incident-bridge |

### "What Standards Apply?"

| I'm creating... | Standards to follow |
|-----------------|---------------------|
| A new runbook | Runbook Template, Risk Assessment Guide |
| A new health check | Health Check Template, Threshold Guide |
| A new adapter | Adapter Interface, Security Checklist |
| New documentation | Knowledge Base Standards |

### "How Do I Get Started?"

1. **New to the platform?** Start with the Onboarding Guide
2. **Creating a runbook?** Use the Runbook Template and submit to SRE Team
3. **Creating a health check?** Use the Health Check Template
4. **Need AI assistance?** Access the AI Chat from the dashboard
5. **Have questions?** Ask in #ops-cockpit-help

## Summary

This reference architecture establishes clear boundaries:

**Platform Team** owns and operates foundational services that ALL teams must use. They set standards and review extensions.

**SRE/Platform Team** owns core operations services. They support LOB teams in creating runbooks and health checks.

**AI/ML Team** owns AI services. They consume knowledge from all teams and provide AI capabilities to all.

**LOB Teams** extend the platform with their specific runbooks, health checks, and adapters while following platform standards.

This model ensures consistency across the enterprise while allowing teams to customize for their specific needs.
