# Domain-Driven Design - Reference Architecture

## Overview

This document defines the domain model for the AI Operations Cockpit using Domain-Driven Design principles. It establishes bounded contexts, aggregates, entities, and value objects to create a reference architecture that clarifies ownership, reuse opportunities, and foundational capabilities across the enterprise.

## Strategic Design

### Bounded Contexts Map

```
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                              AI OPERATIONS COCKPIT - BOUNDED CONTEXTS                        │
│                                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────────────────────┐   │
│  │                           FOUNDATIONAL LAYER (Platform Team)                          │   │
│  │                                                                                        │   │
│  │   ┌──────────────────────┐    ┌──────────────────────┐    ┌──────────────────────┐  │   │
│  │   │  IDENTITY & ACCESS   │    │       AUDIT          │    │    INTEGRATION       │  │   │
│  │   │      CONTEXT         │    │      CONTEXT         │    │      CONTEXT         │  │   │
│  │   │                      │    │                      │    │   (Anti-Corruption)  │  │   │
│  │   │  • Authentication    │    │  • Action Logging    │    │                      │  │   │
│  │   │  • Authorization     │    │  • Compliance        │    │  • BigPanda Adapter  │  │   │
│  │   │  • RBAC              │    │  • Retention         │    │  • ServiceNow Adapter│  │   │
│  │   │  • Personas          │    │  • Export            │    │  • Splunk Adapter    │  │   │
│  │   └──────────────────────┘    └──────────────────────┘    │  • Prometheus Adapter│  │   │
│  │                                                            │  • CA7 Adapter       │  │   │
│  │                                                            │  • OpenShift Adapter │  │   │
│  │                                                            └──────────────────────┘  │   │
│  └─────────────────────────────────────────────────────────────────────────────────────┘   │
│                                              │                                              │
│                                              ▼                                              │
│  ┌─────────────────────────────────────────────────────────────────────────────────────┐   │
│  │                            CORE OPERATIONS LAYER (SRE/Platform)                       │   │
│  │                                                                                        │   │
│  │   ┌──────────────────────┐    ┌──────────────────────┐    ┌──────────────────────┐  │   │
│  │   │   ALERT MANAGEMENT   │◄──►│ INCIDENT MANAGEMENT  │◄──►│     CORRELATION      │  │   │
│  │   │      CONTEXT         │    │      CONTEXT         │    │      CONTEXT         │  │   │
│  │   │                      │    │                      │    │                      │  │   │
│  │   │  • Alert Ingestion   │    │  • Incident Lifecycle│    │  • Alert-Change Link │  │   │
│  │   │  • Normalization     │    │  • Timeline Tracking │    │  • Root Cause        │  │   │
│  │   │  • Deduplication     │    │  • Emergency Mode    │    │  • Confidence Scoring│  │   │
│  │   │  • Lifecycle         │    │  • ServiceNow Sync   │    │  • Pattern Detection │  │   │
│  │   └──────────────────────┘    └──────────────────────┘    └──────────────────────┘  │   │
│  │                                                                                        │   │
│  │   ┌──────────────────────┐    ┌──────────────────────┐    ┌──────────────────────┐  │   │
│  │   │  CHANGE MANAGEMENT   │    │    HEALTH CHECK      │    │      RUNBOOK         │  │   │
│  │   │      CONTEXT         │    │      CONTEXT         │    │      CONTEXT         │  │   │
│  │   │                      │    │                      │    │                      │  │   │
│  │   │  • Change Ingestion  │    │  • Diagnostics       │    │  • Repository        │  │   │
│  │   │  • Impact Analysis   │    │  • Platform Checks   │    │  • Execution Engine  │  │   │
│  │   │  • Window Tracking   │    │  • Result Storage    │    │  • Approval Workflow │  │   │
│  │   └──────────────────────┘    └──────────────────────┘    └──────────────────────┘  │   │
│  └─────────────────────────────────────────────────────────────────────────────────────┘   │
│                                              │                                              │
│                                              ▼                                              │
│  ┌─────────────────────────────────────────────────────────────────────────────────────┐   │
│  │                              AI/ML LAYER (AI/ML Team)                                 │   │
│  │                                                                                        │   │
│  │   ┌──────────────────────────────────────────────────────────────────────────────┐  │   │
│  │   │                        AI KNOWLEDGE CONTEXT                                    │  │   │
│  │   │                                                                                │  │   │
│  │   │  • RAG Engine           • Conversation Management    • Persona Adaptation     │  │   │
│  │   │  • Knowledge Ingestion  • Response Generation        • Citation Tracking      │  │   │
│  │   │  • Embedding Service    • Action Planning            • Confidence Scoring     │  │   │
│  │   └──────────────────────────────────────────────────────────────────────────────┘  │   │
│  └─────────────────────────────────────────────────────────────────────────────────────┘   │
│                                                                                              │
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

### Context Relationships

```
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                              CONTEXT MAPPING                                                 │
│                                                                                              │
│                                                                                              │
│    ┌──────────────┐         Shared Kernel          ┌──────────────┐                        │
│    │   Identity   │◄───────────────────────────────►│    Audit     │                        │
│    │   & Access   │                                 │              │                        │
│    └──────┬───────┘                                 └──────┬───────┘                        │
│           │                                                │                                │
│           │ Published Language                             │ Published Language             │
│           │ (Auth Events, User Context)                    │ (Audit Interface)              │
│           │                                                │                                │
│           ▼                                                ▼                                │
│    ┌──────────────────────────────────────────────────────────────────────────────────┐   │
│    │                              ALL DOWNSTREAM CONTEXTS                              │   │
│    │                                                                                    │   │
│    │  Alert Mgmt │ Incident Mgmt │ Runbook │ Change Mgmt │ Health Check │ Correlation │   │
│    └──────────────────────────────────────────────────────────────────────────────────┘   │
│                                                                                              │
│                                                                                              │
│    ┌──────────────┐    Customer-Supplier    ┌──────────────┐                               │
│    │    Alert     │────────────────────────►│   Incident   │                               │
│    │  Management  │                         │  Management  │                               │
│    └──────────────┘                         └──────────────┘                               │
│           │                                        │                                        │
│           │                                        │                                        │
│           │         Partnership                    │         Partnership                    │
│           └────────────────┬───────────────────────┘                                        │
│                            ▼                                                                │
│                     ┌──────────────┐                                                        │
│                     │ Correlation  │                                                        │
│                     └──────────────┘                                                        │
│                            ▲                                                                │
│                            │         Partnership                                            │
│                     ┌──────────────┐                                                        │
│                     │    Change    │                                                        │
│                     │  Management  │                                                        │
│                     └──────────────┘                                                        │
│                                                                                              │
│                                                                                              │
│    ┌──────────────┐    Customer-Supplier    ┌──────────────┐                               │
│    │   Incident   │────────────────────────►│   Runbook    │                               │
│    │  Management  │                         │              │                               │
│    └──────────────┘                         └──────────────┘                               │
│                                                                                              │
│                                                                                              │
│    ┌──────────────┐        Conformist       ┌──────────────┐                               │
│    │     AI       │◄────────────────────────│  All Core    │                               │
│    │  Knowledge   │   (Consumes from all)   │   Contexts   │                               │
│    └──────────────┘                         └──────────────┘                               │
│                                                                                              │
│                                                                                              │
│    ┌──────────────┐   Anti-Corruption Layer ┌──────────────┐                               │
│    │ Integration  │◄────────────────────────│   External   │                               │
│    │   Context    │                         │   Systems    │                               │
│    └──────────────┘                         └──────────────┘                               │
│                                                                                              │
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

## Tactical Design - Domain Models

### 1. Identity & Access Context

**Owner:** Platform Team (Foundational)
**Reusability:** ALL teams consume this context

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     IDENTITY & ACCESS CONTEXT                                │
│                                                                              │
│  AGGREGATES                                                                  │
│  ══════════                                                                  │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  USER (Aggregate Root)                                               │   │
│  │  ─────────────────────                                               │   │
│  │  • userId: UserId                                                    │   │
│  │  • email: Email                                                      │   │
│  │  • displayName: string                                               │   │
│  │  • persona: Persona                                                  │   │
│  │  • permissionTier: PermissionTier                                    │   │
│  │  • teamMemberships: TeamMembership[]                                 │   │
│  │  • lastLogin: Timestamp                                              │   │
│  │                                                                       │   │
│  │  Behaviors:                                                           │   │
│  │  • authenticate(credentials): AuthResult                             │   │
│  │  • hasPermission(action, resource): boolean                          │   │
│  │  • canApprove(riskLevel): boolean                                    │   │
│  │  • getEffectivePermissions(): Permission[]                           │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  ROLE (Aggregate Root)                                               │   │
│  │  ─────────────────────                                               │   │
│  │  • roleId: RoleId                                                    │   │
│  │  • name: string                                                      │   │
│  │  • permissions: Permission[]                                         │   │
│  │  • permissionTier: PermissionTier                                    │   │
│  │                                                                       │   │
│  │  Behaviors:                                                           │   │
│  │  • grantPermission(permission): void                                 │   │
│  │  • revokePermission(permission): void                                │   │
│  │  • includesPermission(action, resource): boolean                     │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ENTITIES                                                                    │
│  ════════                                                                    │
│  • TeamMembership { teamId, role, joinedAt }                                │
│  • Permission { action, resource, conditions }                              │
│                                                                              │
│  VALUE OBJECTS                                                               │
│  ═════════════                                                               │
│  • UserId (UUID)                                                            │
│  • Email (validated email string)                                           │
│  • Persona (enum: L1_MAINFRAME, L2_MAINFRAME, L1_DISTRIBUTED,              │
│             L2_DISTRIBUTED, SRE, INCIDENT_COMMANDER)                        │
│  • PermissionTier (enum: TIER_1, TIER_2, TIER_3, TIER_4)                   │
│  • AuthToken { token, expiresAt, scopes }                                   │
│                                                                              │
│  DOMAIN EVENTS                                                               │
│  ═════════════                                                               │
│  • UserAuthenticated { userId, timestamp, method }                          │
│  • UserPermissionChanged { userId, oldTier, newTier, changedBy }           │
│  • RoleAssigned { userId, roleId, assignedBy }                              │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 2. Audit Context

**Owner:** Platform Team (Foundational)
**Reusability:** ALL teams publish to this context

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           AUDIT CONTEXT                                      │
│                                                                              │
│  AGGREGATES                                                                  │
│  ══════════                                                                  │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  AUDIT_ENTRY (Aggregate Root)                                        │   │
│  │  ────────────────────────────                                        │   │
│  │  • entryId: AuditEntryId                                             │   │
│  │  • timestamp: Timestamp                                              │   │
│  │  • actor: ActorInfo                                                  │   │
│  │  • action: AuditAction                                               │   │
│  │  • resource: ResourceInfo                                            │   │
│  │  • context: AuditContext                                             │   │
│  │  • outcome: ActionOutcome                                            │   │
│  │  • metadata: Map<string, any>                                        │   │
│  │                                                                       │   │
│  │  Invariants:                                                          │   │
│  │  • Entry is immutable once created                                   │   │
│  │  • Timestamp cannot be in the future                                 │   │
│  │  • Actor must be valid user or system                                │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  VALUE OBJECTS                                                               │
│  ═════════════                                                               │
│  • AuditEntryId (UUID)                                                      │
│  • ActorInfo { userId, persona, ipAddress, sessionId }                      │
│  • AuditAction (enum: VIEW, CREATE, UPDATE, DELETE, EXECUTE, APPROVE,      │
│                 REJECT, QUERY, ESCALATE)                                    │
│  • ResourceInfo { type, id, name }                                          │
│  • AuditContext { incidentId?, alertId?, runbookId?, changeId? }           │
│  • ActionOutcome (enum: SUCCESS, FAILURE, DENIED, TIMEOUT)                  │
│                                                                              │
│  DOMAIN SERVICES                                                             │
│  ═══════════════                                                             │
│  • AuditLogger                                                               │
│    - logAction(actor, action, resource, context, outcome): AuditEntryId    │
│    - queryAuditLog(filters, pagination): AuditEntry[]                       │
│    - exportForCompliance(dateRange, format): ExportResult                   │
│                                                                              │
│  RETENTION POLICY                                                            │
│  ════════════════                                                            │
│  • Standard retention: 30 days                                              │
│  • Compliance export: On-demand before deletion                             │
│  • Immutable storage: Write-once, read-many                                 │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 3. Alert Management Context

**Owner:** SRE/Platform Team (Core Operations)
**Reusability:** Provides alerts to Incident, Correlation, AI contexts

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                      ALERT MANAGEMENT CONTEXT                                │
│                                                                              │
│  AGGREGATES                                                                  │
│  ══════════                                                                  │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  ALERT (Aggregate Root)                                              │   │
│  │  ───────────────────────                                             │   │
│  │  • alertId: AlertId                                                  │   │
│  │  • externalId: string (BigPanda ID)                                  │   │
│  │  • source: AlertSource                                               │   │
│  │  • severity: AlertSeverity                                           │   │
│  │  • status: AlertStatus                                               │   │
│  │  • title: string                                                     │   │
│  │  • description: string                                               │   │
│  │  • affectedSystems: SystemId[]                                       │   │
│  │  • metadata: AlertMetadata                                           │   │
│  │  • enrichment: AlertEnrichment                                       │   │
│  │  • timeline: AlertTimelineEntry[]                                    │   │
│  │  • createdAt: Timestamp                                              │   │
│  │  • updatedAt: Timestamp                                              │   │
│  │                                                                       │   │
│  │  Behaviors:                                                           │   │
│  │  • acknowledge(userId): void                                         │   │
│  │  • escalate(userId, reason): void                                    │   │
│  │  • resolve(userId, resolution): void                                 │   │
│  │  • addEnrichment(enrichment): void                                   │   │
│  │  • linkToIncident(incidentId): void                                  │   │
│  │  • linkToChange(changeId, confidence): void                          │   │
│  │                                                                       │   │
│  │  Invariants:                                                          │   │
│  │  • Cannot resolve without acknowledgment                             │   │
│  │  • Severity cannot be downgraded after escalation                    │   │
│  │  • Must have at least one affected system                            │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ENTITIES                                                                    │
│  ════════                                                                    │
│  • AlertTimelineEntry { timestamp, action, actor, details }                 │
│  • AlertEnrichment { suggestedRunbooks, similarIncidents, correlatedChanges,│
│                      businessContext }                                      │
│                                                                              │
│  VALUE OBJECTS                                                               │
│  ═════════════                                                               │
│  • AlertId (UUID)                                                           │
│  • AlertSource (enum: BIGPANDA, PROMETHEUS, SPLUNK, APPDYNAMICS, CA7)      │
│  • AlertSeverity (enum: CRITICAL, HIGH, MEDIUM, LOW, INFO)                 │
│  • AlertStatus (enum: NEW, ACKNOWLEDGED, ESCALATED, RESOLVED, SUPPRESSED)  │
│  • AlertMetadata { tags, labels, rawPayload }                               │
│  • SystemId (string identifier for affected system)                         │
│                                                                              │
│  DOMAIN EVENTS                                                               │
│  ═════════════                                                               │
│  • AlertReceived { alertId, source, severity, affectedSystems }            │
│  • AlertAcknowledged { alertId, userId, timestamp }                        │
│  • AlertEscalated { alertId, userId, reason, newSeverity }                 │
│  • AlertResolved { alertId, userId, resolution, duration }                 │
│  • AlertCorrelated { alertId, correlatedItems, confidence }                │
│                                                                              │
│  DOMAIN SERVICES                                                             │
│  ═══════════════                                                             │
│  • AlertNormalizer - Converts external alert formats to common schema       │
│  • AlertDeduplicator - Identifies and merges duplicate alerts               │
│  • AlertEnricher - Adds context from RAG and correlation engines            │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 4. Incident Management Context

**Owner:** SRE/Platform Team (Core Operations)
**Reusability:** Provides incident context to Runbook, AI contexts

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     INCIDENT MANAGEMENT CONTEXT                              │
│                                                                              │
│  AGGREGATES                                                                  │
│  ══════════                                                                  │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  INCIDENT (Aggregate Root)                                           │   │
│  │  ──────────────────────────                                          │   │
│  │  • incidentId: IncidentId                                            │   │
│  │  • serviceNowId: string (INC number)                                 │   │
│  │  • priority: IncidentPriority                                        │   │
│  │  • status: IncidentStatus                                            │   │
│  │  • category: IncidentCategory                                        │   │
│  │  • title: string                                                     │   │
│  │  • description: string                                               │   │
│  │  • affectedServices: ServiceId[]                                     │   │
│  │  • assignee: UserId                                                  │   │
│  │  • timeline: IncidentTimeline                                        │   │
│  │  • linkedAlerts: AlertId[]                                           │   │
│  │  • linkedChanges: ChangeId[]                                         │   │
│  │  • linkedRunbookExecutions: ExecutionId[]                            │   │
│  │  • emergencyMode: EmergencyModeState                                 │   │
│  │  • createdAt: Timestamp                                              │   │
│  │  • resolvedAt: Timestamp?                                            │   │
│  │                                                                       │   │
│  │  Behaviors:                                                           │   │
│  │  • assign(userId): void                                              │   │
│  │  • escalate(newPriority, reason): void                               │   │
│  │  • declareEmergency(): void                                          │   │
│  │  • endEmergency(): void                                              │   │
│  │  • addTimelineEntry(entry): void                                     │   │
│  │  • linkAlert(alertId): void                                          │   │
│  │  • linkChange(changeId): void                                        │   │
│  │  • resolve(resolution): void                                         │   │
│  │  • syncToServiceNow(): void                                          │   │
│  │                                                                       │   │
│  │  Invariants:                                                          │   │
│  │  • P1 incidents must have assignee within 5 minutes                  │   │
│  │  • Emergency mode only for P1/P2 incidents                           │   │
│  │  • Cannot resolve with open linked alerts                            │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ENTITIES                                                                    │
│  ════════                                                                    │
│  • IncidentTimeline { entries: TimelineEntry[] }                            │
│  • TimelineEntry { timestamp, type, actor, content, source }                │
│  • EmergencyModeState { active, declaredAt, declaredBy, changeId }         │
│                                                                              │
│  VALUE OBJECTS                                                               │
│  ═════════════                                                               │
│  • IncidentId (UUID)                                                        │
│  • IncidentPriority (enum: P1, P2, P3, P4, P5)                             │
│  • IncidentStatus (enum: NEW, IN_PROGRESS, PENDING, RESOLVED, CLOSED)      │
│  • IncidentCategory (enum: AVAILABILITY, PERFORMANCE, SECURITY, DATA,      │
│                      BATCH_FAILURE, INTEGRATION)                            │
│  • ServiceId (string identifier for affected service)                       │
│                                                                              │
│  DOMAIN EVENTS                                                               │
│  ═════════════                                                               │
│  • IncidentCreated { incidentId, priority, affectedServices }              │
│  • IncidentAssigned { incidentId, assigneeId, assignedBy }                 │
│  • IncidentEscalated { incidentId, oldPriority, newPriority, reason }      │
│  • EmergencyModeDeclared { incidentId, declaredBy, changeId }              │
│  • EmergencyModeEnded { incidentId, endedBy, duration }                    │
│  • IncidentResolved { incidentId, resolution, duration, mttr }             │
│                                                                              │
│  DOMAIN SERVICES                                                             │
│  ═══════════════                                                             │
│  • ServiceNowSyncService - Bidirectional sync with ServiceNow              │
│  • EmergencyChangeCreator - Auto-creates emergency CHG in ServiceNow       │
│  • IncidentMetricsCalculator - Calculates MTTR, MTTA, etc.                 │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 5. Runbook Context

**Owner:** SRE/Platform Team (Core Operations)
**Reusability:** LOB teams can extend with platform-specific runbooks

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          RUNBOOK CONTEXT                                     │
│                                                                              │
│  AGGREGATES                                                                  │
│  ══════════                                                                  │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  RUNBOOK (Aggregate Root)                                            │   │
│  │  ────────────────────────                                            │   │
│  │  • runbookId: RunbookId                                              │   │
│  │  • externalId: string (ServiceNow KB ID)                             │   │
│  │  • name: string                                                      │   │
│  │  • description: string                                               │   │
│  │  • version: Version                                                  │   │
│  │  • riskLevel: RiskLevel                                              │   │
│  │  • platform: Platform                                                │   │
│  │  • type: RunbookType                                                 │   │
│  │  • steps: RunbookStep[]                                              │   │
│  │  • preconditions: Precondition[]                                     │   │
│  │  • postconditions: Postcondition[]                                   │   │
│  │  • parameters: ParameterDefinition[]                                 │   │
│  │  • owner: TeamId                                                     │   │
│  │  • tags: string[]                                                    │   │
│  │  • successRate: Percentage                                           │   │
│  │  • lastUpdated: Timestamp                                            │   │
│  │                                                                       │   │
│  │  Behaviors:                                                           │   │
│  │  • validateParameters(params): ValidationResult                      │   │
│  │  • checkPreconditions(): PreconditionResult                          │   │
│  │  • canBeExecutedBy(user): boolean                                    │   │
│  │  • getApprovalRequirement(user, emergencyMode): ApprovalRequirement  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  RUNBOOK_EXECUTION (Aggregate Root)                                  │   │
│  │  ──────────────────────────────────                                  │   │
│  │  • executionId: ExecutionId                                          │   │
│  │  • runbookId: RunbookId                                              │   │
│  │  • runbookVersion: Version                                           │   │
│  │  • requestedBy: UserId                                               │   │
│  │  • approvedBy: UserId?                                               │   │
│  │  • status: ExecutionStatus                                           │   │
│  │  • parameters: Map<string, any>                                      │   │
│  │  • linkedIncident: IncidentId?                                       │   │
│  │  • linkedChange: ChangeId?                                           │   │
│  │  • stepResults: StepResult[]                                         │   │
│  │  • output: ExecutionOutput                                           │   │
│  │  • startedAt: Timestamp                                              │   │
│  │  • completedAt: Timestamp?                                           │   │
│  │  • emergencyMode: boolean                                            │   │
│  │                                                                       │   │
│  │  Behaviors:                                                           │   │
│  │  • requestApproval(): ApprovalRequest                                │   │
│  │  • approve(userId): void                                             │   │
│  │  • reject(userId, reason): void                                      │   │
│  │  • start(): void                                                     │   │
│  │  • recordStepResult(stepId, result): void                            │   │
│  │  • complete(outcome): void                                           │   │
│  │  • abort(reason): void                                               │   │
│  │  • rollback(): void                                                  │   │
│  │                                                                       │   │
│  │  Invariants:                                                          │   │
│  │  • Cannot start without required approval                            │   │
│  │  • Cannot approve own request (unless emergency + L1 LOW risk)       │   │
│  │  • Approval expires after timeout                                    │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ENTITIES                                                                    │
│  ════════                                                                    │
│  • RunbookStep { stepId, name, action, target, params, timeout }           │
│  • StepResult { stepId, status, output, duration, error? }                 │
│  • ApprovalRequest { requestId, requiredTier, requestedAt, expiresAt }     │
│                                                                              │
│  VALUE OBJECTS                                                               │
│  ═════════════                                                               │
│  • RunbookId (UUID)                                                         │
│  • ExecutionId (UUID)                                                       │
│  • Version { major, minor, patch }                                          │
│  • RiskLevel (enum: LOW, MEDIUM, HIGH, CRITICAL)                           │
│  • Platform (enum: MAINFRAME, OPENSHIFT, DISTRIBUTED, MIDDLEWARE, ANY)     │
│  • RunbookType (enum: HUMAN_READABLE, EXECUTABLE, HYBRID)                  │
│  • ExecutionStatus (enum: PENDING_APPROVAL, APPROVED, REJECTED, RUNNING,   │
│                     COMPLETED, FAILED, ABORTED, ROLLED_BACK)               │
│                                                                              │
│  DOMAIN EVENTS                                                               │
│  ═════════════                                                               │
│  • RunbookExecutionRequested { executionId, runbookId, requestedBy }       │
│  • ApprovalRequested { executionId, requiredTier, expiresAt }              │
│  • ApprovalGranted { executionId, approvedBy }                             │
│  • ApprovalRejected { executionId, rejectedBy, reason }                    │
│  • ApprovalExpired { executionId }                                         │
│  • ExecutionStarted { executionId, runbookId }                             │
│  • ExecutionStepCompleted { executionId, stepId, status }                  │
│  • ExecutionCompleted { executionId, outcome, duration }                   │
│  • ExecutionFailed { executionId, error, failedStep }                      │
│  • ExecutionRolledBack { executionId, reason }                             │
│                                                                              │
│  DOMAIN SERVICES                                                             │
│  ═══════════════                                                             │
│  • RunbookExecutor - Orchestrates Ansible/script execution                  │
│  • ApprovalRouter - Routes approval requests based on risk/persona          │
│  • RollbackOrchestrator - Manages rollback procedures                       │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 6. Change Management Context

**Owner:** SRE/Platform Team (Core Operations)
**Reusability:** Provides change data to Correlation, AI contexts

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     CHANGE MANAGEMENT CONTEXT                                │
│                                                                              │
│  AGGREGATES                                                                  │
│  ══════════                                                                  │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  CHANGE (Aggregate Root)                                             │   │
│  │  ───────────────────────                                             │   │
│  │  • changeId: ChangeId                                                │   │
│  │  • serviceNowId: string (CHG number)                                 │   │
│  │  • type: ChangeType                                                  │   │
│  │  • status: ChangeStatus                                              │   │
│  │  • title: string                                                     │   │
│  │  • description: string                                               │   │
│  │  • affectedSystems: SystemId[]                                       │   │
│  │  • implementationWindow: TimeWindow                                  │   │
│  │  • implementedAt: Timestamp?                                         │   │
│  │  • implementedBy: UserId?                                            │   │
│  │  • tasks: ChangeTask[]                                               │   │
│  │  • riskAssessment: RiskAssessment                                    │   │
│  │  • rollbackPlan: string                                              │   │
│  │                                                                       │   │
│  │  Behaviors:                                                           │   │
│  │  • markImplemented(userId): void                                     │   │
│  │  • getAffectedSystemsAtTime(timestamp): SystemId[]                   │   │
│  │  • overlapsWithWindow(start, end): boolean                           │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ENTITIES                                                                    │
│  ════════                                                                    │
│  • ChangeTask { taskId, description, assignee, status, completedAt }       │
│  • RiskAssessment { level, factors, mitigations }                          │
│                                                                              │
│  VALUE OBJECTS                                                               │
│  ═════════════                                                               │
│  • ChangeId (UUID)                                                          │
│  • ChangeType (enum: STANDARD, NORMAL, EMERGENCY, EXPEDITED)               │
│  • ChangeStatus (enum: DRAFT, PENDING_APPROVAL, APPROVED, SCHEDULED,       │
│                  IN_PROGRESS, COMPLETED, FAILED, CANCELLED)                 │
│  • TimeWindow { start: Timestamp, end: Timestamp }                          │
│                                                                              │
│  DOMAIN EVENTS                                                               │
│  ═════════════                                                               │
│  • ChangeIngested { changeId, serviceNowId, affectedSystems }              │
│  • ChangeImplemented { changeId, implementedBy, timestamp }                │
│  • ChangeCorrelatedWithIncident { changeId, incidentId, confidence }       │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 7. Correlation Context

**Owner:** SRE/Platform Team (Core Operations)
**Reusability:** Provides correlation insights to all contexts

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        CORRELATION CONTEXT                                   │
│                                                                              │
│  AGGREGATES                                                                  │
│  ══════════                                                                  │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  CORRELATION_GROUP (Aggregate Root)                                  │   │
│  │  ──────────────────────────────────                                  │   │
│  │  • groupId: CorrelationGroupId                                       │   │
│  │  • type: CorrelationType                                             │   │
│  │  • primaryItem: CorrelatedItem                                       │   │
│  │  • relatedItems: CorrelatedItem[]                                    │   │
│  │  • confidence: ConfidenceScore                                       │   │
│  │  • correlationFactors: CorrelationFactor[]                           │   │
│  │  • createdAt: Timestamp                                              │   │
│  │  • validUntil: Timestamp                                             │   │
│  │                                                                       │   │
│  │  Behaviors:                                                           │   │
│  │  • addRelatedItem(item, confidence): void                            │   │
│  │  • recalculateConfidence(): void                                     │   │
│  │  • getProbableRootCause(): CorrelatedItem?                           │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ENTITIES                                                                    │
│  ════════                                                                    │
│  • CorrelatedItem { type, id, timestamp, affectedSystems }                 │
│  • CorrelationFactor { factor, weight, evidence }                          │
│                                                                              │
│  VALUE OBJECTS                                                               │
│  ═════════════                                                               │
│  • CorrelationGroupId (UUID)                                                │
│  • CorrelationType (enum: ALERT_TO_CHANGE, ALERT_TO_ALERT,                 │
│                     INCIDENT_TO_CHANGE, TEMPORAL, SYSTEM_BASED)            │
│  • ConfidenceScore (0.0 - 1.0)                                              │
│  • ItemType (enum: ALERT, INCIDENT, CHANGE, DEPLOYMENT)                    │
│                                                                              │
│  DOMAIN EVENTS                                                               │
│  ═════════════                                                               │
│  • CorrelationDetected { groupId, primaryItem, relatedItems, confidence }  │
│  • ProbableRootCauseIdentified { groupId, rootCause, confidence }          │
│                                                                              │
│  DOMAIN SERVICES                                                             │
│  ═══════════════                                                             │
│  • CorrelationEngine - Analyzes relationships between items                 │
│  • TemporalAnalyzer - Finds time-based correlations                         │
│  • SystemGraphAnalyzer - Uses dependency graph for correlation              │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 8. Health Check Context

**Owner:** SRE/Platform Team (Core Operations)
**Reusability:** LOB teams can add platform-specific health checks

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       HEALTH CHECK CONTEXT                                   │
│                                                                              │
│  AGGREGATES                                                                  │
│  ══════════                                                                  │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  HEALTH_CHECK (Aggregate Root)                                       │   │
│  │  ───────────────────────────────                                     │   │
│  │  • checkId: HealthCheckId                                            │   │
│  │  • name: string                                                      │   │
│  │  • description: string                                               │   │
│  │  • platform: Platform                                                │   │
│  │  • targetSystem: SystemId                                            │   │
│  │  • steps: DiagnosticStep[]                                           │   │
│  │  • thresholds: Threshold[]                                           │   │
│  │  • owner: TeamId                                                     │   │
│  │                                                                       │   │
│  │  Behaviors:                                                           │   │
│  │  • execute(params): HealthCheckResult                                │   │
│  │  • interpretResult(result): HealthInterpretation                     │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  HEALTH_CHECK_RESULT (Aggregate Root)                                │   │
│  │  ────────────────────────────────────                                │   │
│  │  • resultId: ResultId                                                │   │
│  │  • checkId: HealthCheckId                                            │   │
│  │  • triggeredBy: UserId                                               │   │
│  │  • status: HealthStatus                                              │   │
│  │  • stepResults: StepResult[]                                         │   │
│  │  • metrics: Map<string, MetricValue>                                 │   │
│  │  • interpretation: HealthInterpretation                              │   │
│  │  • executedAt: Timestamp                                             │   │
│  │  • duration: Duration                                                │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  VALUE OBJECTS                                                               │
│  ═════════════                                                               │
│  • HealthCheckId (UUID)                                                     │
│  • HealthStatus (enum: HEALTHY, DEGRADED, UNHEALTHY, UNKNOWN)              │
│  • HealthInterpretation { status, summary, recommendations, confidence }   │
│  • DiagnosticStep { name, action, expectedResult }                         │
│  • Threshold { metric, warning, critical }                                  │
│                                                                              │
│  DOMAIN EVENTS                                                               │
│  ═════════════                                                               │
│  • HealthCheckTriggered { resultId, checkId, triggeredBy }                 │
│  • HealthCheckCompleted { resultId, status, duration }                     │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 9. AI Knowledge Context

**Owner:** AI/ML Team
**Reusability:** Provides AI capabilities to all contexts

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       AI KNOWLEDGE CONTEXT                                   │
│                                                                              │
│  AGGREGATES                                                                  │
│  ══════════                                                                  │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  CONVERSATION (Aggregate Root)                                       │   │
│  │  ─────────────────────────────                                       │   │
│  │  • conversationId: ConversationId                                    │   │
│  │  • userId: UserId                                                    │   │
│  │  • persona: Persona                                                  │   │
│  │  • context: ConversationContext                                      │   │
│  │  • messages: Message[]                                               │   │
│  │  • activeIncident: IncidentId?                                       │   │
│  │  • activeAlert: AlertId?                                             │   │
│  │  • startedAt: Timestamp                                              │   │
│  │  • lastActivityAt: Timestamp                                         │   │
│  │                                                                       │   │
│  │  Behaviors:                                                           │   │
│  │  • addUserMessage(content): void                                     │   │
│  │  • addAssistantMessage(content, citations): void                     │   │
│  │  • setContext(incident?, alert?): void                               │   │
│  │  • getRelevantHistory(): Message[]                                   │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  KNOWLEDGE_DOCUMENT (Aggregate Root)                                 │   │
│  │  ───────────────────────────────────                                 │   │
│  │  • documentId: DocumentId                                            │   │
│  │  • source: KnowledgeSource                                           │   │
│  │  • externalId: string                                                │   │
│  │  • title: string                                                     │   │
│  │  • content: string                                                   │   │
│  │  • chunks: DocumentChunk[]                                           │   │
│  │  • metadata: DocumentMetadata                                        │   │
│  │  • lastSyncedAt: Timestamp                                           │   │
│  │  • stalenessScore: number                                            │   │
│  │                                                                       │   │
│  │  Behaviors:                                                           │   │
│  │  • updateContent(content): void                                      │   │
│  │  • rechunk(): void                                                   │   │
│  │  • calculateStaleness(): number                                      │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ENTITIES                                                                    │
│  ════════                                                                    │
│  • Message { role, content, citations, timestamp }                          │
│  • DocumentChunk { chunkId, content, embedding, position }                  │
│  • Citation { source, documentId, excerpt, relevanceScore }                 │
│                                                                              │
│  VALUE OBJECTS                                                               │
│  ═════════════                                                               │
│  • ConversationId (UUID)                                                    │
│  • DocumentId (UUID)                                                        │
│  • Embedding (float[])                                                      │
│  • KnowledgeSource (enum: SERVICENOW_KB, CONFLUENCE, SHAREPOINT,           │
│                     ANSIBLE_PLAYBOOK, INCIDENT_HISTORY)                     │
│  • ConversationContext { currentView, selectedItems, recentActions }       │
│  • PersonaContext { tier, platform, teamId, preferences }                  │
│                                                                              │
│  DOMAIN EVENTS                                                               │
│  ═════════════                                                               │
│  • QueryReceived { conversationId, query, persona }                        │
│  • ResponseGenerated { conversationId, response, citations, confidence }   │
│  • ActionSuggested { conversationId, action, runbookId?, confidence }      │
│  • KnowledgeDocumentUpdated { documentId, source }                         │
│  • StaleContentDetected { documentId, stalenessScore }                     │
│                                                                              │
│  DOMAIN SERVICES                                                             │
│  ═══════════════                                                             │
│  • RAGEngine - Retrieval-augmented generation                               │
│  • EmbeddingService - Generates vector embeddings                           │
│  • PersonaAdapter - Adjusts responses for persona                           │
│  • ActionPlanner - Determines appropriate actions                           │
│  • CitationTracker - Ensures all recommendations cite sources               │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 10. Integration Context (Anti-Corruption Layer)

**Owner:** Platform Team (Foundational)
**Reusability:** ALL teams use adapters; LOB teams can add new adapters

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       INTEGRATION CONTEXT                                    │
│                        (Anti-Corruption Layer)                               │
│                                                                              │
│  PURPOSE: Isolate internal domain models from external system complexity    │
│                                                                              │
│  ADAPTERS                                                                    │
│  ════════                                                                    │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  BigPandaAdapter                                                     │   │
│  │  • Webhook receiver for alerts                                       │   │
│  │  • Translates BigPanda alert → internal Alert                       │   │
│  │  • Handles deduplication keys                                        │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  ServiceNowAdapter                                                   │   │
│  │  • Incident CRUD operations                                          │   │
│  │  • Change record ingestion                                           │   │
│  │  • Runbook/KB article retrieval                                      │   │
│  │  • Work notes synchronization                                        │   │
│  │  • Emergency change creation                                         │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  PrometheusAdapter                                                   │   │
│  │  • Metric queries                                                    │   │
│  │  • Alert rule evaluation                                             │   │
│  │  • Time-series data retrieval                                        │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  SplunkAdapter                                                       │   │
│  │  • Log search queries                                                │   │
│  │  • Alert ingestion                                                   │   │
│  │  • Dashboard data retrieval                                          │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  CA7Adapter (Mainframe Batch)                                        │   │
│  │  • Job status queries                                                │   │
│  │  • Job restart commands                                              │   │
│  │  • Schedule retrieval                                                │   │
│  │  • Dependency graph                                                  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  OpenShiftAdapter                                                    │   │
│  │  • Pod/deployment status                                             │   │
│  │  • Log retrieval                                                     │   │
│  │  • Scaling operations                                                │   │
│  │  • Rollback operations                                               │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  AnsibleAdapter                                                      │   │
│  │  • Playbook execution                                                │   │
│  │  • Execution status monitoring                                       │   │
│  │  • Output capture                                                    │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  OktaAdapter                                                         │   │
│  │  • OIDC authentication                                               │   │
│  │  • Group membership retrieval                                        │   │
│  │  • Token validation                                                  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  xMattersAdapter                                                     │   │
│  │  • On-call schedule retrieval                                        │   │
│  │  • Page-out triggering                                               │   │
│  │  • Escalation management                                             │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  TeamsAdapter                                                        │   │
│  │  • Channel creation                                                  │   │
│  │  • Message posting                                                   │   │
│  │  • Notification delivery                                             │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ADAPTER INTERFACE                                                           │
│  ═════════════════                                                           │
│  All adapters implement:                                                     │
│  • healthCheck(): HealthStatus                                              │
│  • getCapabilities(): Capability[]                                          │
│  • handleRateLimit(): void                                                  │
│  • translateError(externalError): DomainError                               │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Shared Kernel

Components shared across all bounded contexts:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           SHARED KERNEL                                      │
│                                                                              │
│  COMMON TYPES                                                                │
│  ════════════                                                                │
│  • Timestamp (ISO 8601 datetime)                                            │
│  • Duration (milliseconds)                                                  │
│  • UserId (UUID)                                                            │
│  • SystemId (string identifier)                                             │
│  • TeamId (string identifier)                                               │
│  • Percentage (0-100)                                                       │
│                                                                              │
│  BASE INTERFACES                                                             │
│  ═══════════════                                                             │
│  • AggregateRoot { id, version, domainEvents }                              │
│  • Entity { id }                                                            │
│  • ValueObject { equals(other) }                                            │
│  • DomainEvent { eventId, timestamp, aggregateId }                          │
│                                                                              │
│  COMMON SERVICES                                                             │
│  ═══════════════                                                             │
│  • EventPublisher - Publishes domain events                                 │
│  • AuditLogger - Logs all actions (from Audit context)                      │
│  • AuthorizationService - Checks permissions (from Identity context)        │
│                                                                              │
│  ERROR TYPES                                                                 │
│  ═══════════                                                                 │
│  • DomainError { code, message, context }                                   │
│  • ValidationError extends DomainError                                      │
│  • AuthorizationError extends DomainError                                   │
│  • NotFoundError extends DomainError                                        │
│  • ConflictError extends DomainError                                        │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Reference Architecture - Ownership & Reuse

### Ownership Matrix

| Domain | Owner | Accountable For | Can Extend |
|--------|-------|-----------------|------------|
| **Identity & Access** | Platform Team | Authentication, RBAC, Personas | All teams (add roles) |
| **Audit** | Platform Team | Compliance logging, Retention | None (consume only) |
| **Integration** | Platform Team | Adapter framework, Core adapters | LOB teams (add adapters) |
| **Alert Management** | SRE/Platform | Alert lifecycle, Normalization | LOB teams (add sources) |
| **Incident Management** | SRE/Platform | Incident lifecycle, ServiceNow sync | None (consume only) |
| **Runbook** | SRE/Platform | Execution engine, Approval workflow | LOB teams (add runbooks) |
| **Change Management** | SRE/Platform | Change ingestion, Correlation | None (consume only) |
| **Correlation** | SRE/Platform | Correlation algorithms | None (consume only) |
| **Health Check** | SRE/Platform | Health check framework | LOB teams (add checks) |
| **AI Knowledge** | AI/ML Team | RAG, LLM, Persona adaptation | None (consume only) |

### Reuse Patterns

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         REUSE ARCHITECTURE                                   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                    FOUNDATIONAL (Use As-Is)                          │   │
│  │                                                                       │   │
│  │  These components are provided by Platform Team and used by all:     │   │
│  │                                                                       │   │
│  │  • Authentication/Authorization APIs                                  │   │
│  │  • Audit logging interface                                            │   │
│  │  • Event bus infrastructure                                           │   │
│  │  • Core integration adapters (BigPanda, ServiceNow, Okta)            │   │
│  │  • Shared kernel types and interfaces                                 │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                    CORE OPERATIONS (Use + Configure)                  │   │
│  │                                                                       │   │
│  │  These components are provided by SRE/Platform and configured by LOB:│   │
│  │                                                                       │   │
│  │  • Alert Management (configure alert sources, routing rules)         │   │
│  │  • Incident Management (configure categories, priorities)            │   │
│  │  • Runbook Framework (add runbooks, configure approvals)             │   │
│  │  • Health Check Framework (add platform-specific checks)             │   │
│  │  • Correlation Engine (configure correlation rules)                  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                    EXTENSIBLE (Extend via Plugins)                    │   │
│  │                                                                       │   │
│  │  These components can be extended by LOB teams:                      │   │
│  │                                                                       │   │
│  │  • Integration Adapters (add new external system adapters)           │   │
│  │  • Runbooks (add LOB-specific runbooks)                              │   │
│  │  • Health Checks (add platform-specific diagnostics)                 │   │
│  │  • Alert Sources (add new monitoring integrations)                   │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                    AI SERVICES (Consume Only)                         │   │
│  │                                                                       │   │
│  │  These components are provided by AI/ML Team and consumed as-is:     │   │
│  │                                                                       │   │
│  │  • RAG Engine APIs                                                    │   │
│  │  • AI Chat Interface                                                  │   │
│  │  • Persona Adaptation                                                 │   │
│  │  • Action Planning                                                    │   │
│  │                                                                       │   │
│  │  LOB teams contribute:                                                │   │
│  │  • Knowledge documents (runbooks, playbooks)                         │   │
│  │  • Feedback on AI responses                                           │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### LOB Team Responsibilities

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    LINE OF BUSINESS TEAM RESPONSIBILITIES                    │
│                                                                              │
│  MAINFRAME TEAM                                                              │
│  ══════════════                                                              │
│  Must Provide:                                                               │
│  • Mainframe-specific runbooks (CA7 job restarts, CICS diagnostics)        │
│  • Mainframe health checks                                                  │
│  • CA7 job dependency documentation                                         │
│  • Mainframe alert routing rules                                            │
│                                                                              │
│  Can Extend:                                                                 │
│  • CA7 adapter (additional job operations)                                  │
│  • CICS adapter (additional diagnostics)                                    │
│                                                                              │
│  ─────────────────────────────────────────────────────────────────────────  │
│                                                                              │
│  OPENSHIFT/DISTRIBUTED TEAMS                                                 │
│  ═══════════════════════════                                                 │
│  Must Provide:                                                               │
│  • Application-specific runbooks                                            │
│  • Service health checks                                                    │
│  • Deployment documentation                                                 │
│  • Alert routing rules for their services                                   │
│                                                                              │
│  Can Extend:                                                                 │
│  • OpenShift adapter (custom operations)                                    │
│  • Application-specific adapters                                            │
│                                                                              │
│  ─────────────────────────────────────────────────────────────────────────  │
│                                                                              │
│  MIDDLEWARE TEAM                                                             │
│  ═══════════════                                                             │
│  Must Provide:                                                               │
│  • Middleware-specific runbooks (MQ, ESB, etc.)                            │
│  • Middleware health checks                                                 │
│  • Integration documentation                                                │
│                                                                              │
│  Can Extend:                                                                 │
│  • Middleware adapters (MQ, ESB integrations)                              │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Domain Events Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         DOMAIN EVENTS FLOW                                   │
│                                                                              │
│  Alert Received                                                              │
│       │                                                                      │
│       ├──► AlertReceived ──► Correlation Context                            │
│       │                      (triggers correlation analysis)                 │
│       │                                                                      │
│       ├──► AlertReceived ──► AI Knowledge Context                           │
│       │                      (enriches with similar incidents)               │
│       │                                                                      │
│       └──► AlertReceived ──► Incident Context                               │
│                              (may create incident)                           │
│                                                                              │
│  ─────────────────────────────────────────────────────────────────────────  │
│                                                                              │
│  Runbook Execution Requested                                                 │
│       │                                                                      │
│       ├──► ApprovalRequested ──► Identity Context                           │
│       │                          (validate approver permissions)             │
│       │                                                                      │
│       ├──► ExecutionStarted ──► Audit Context                               │
│       │                         (log execution)                              │
│       │                                                                      │
│       └──► ExecutionCompleted ──► Incident Context                          │
│                                   (update incident timeline)                 │
│                                                                              │
│  ─────────────────────────────────────────────────────────────────────────  │
│                                                                              │
│  Emergency Mode Declared                                                     │
│       │                                                                      │
│       ├──► EmergencyModeDeclared ──► Runbook Context                        │
│       │                              (relax approval requirements)           │
│       │                                                                      │
│       ├──► EmergencyModeDeclared ──► Integration Context                    │
│       │                              (create emergency change)               │
│       │                                                                      │
│       └──► EmergencyModeDeclared ──► Audit Context                          │
│                                      (log emergency declaration)             │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Summary

This domain-driven design establishes clear boundaries and ownership:

**Platform Team (Foundational)**: Identity & Access, Audit, Integration adapters - used by ALL

**SRE/Platform Team (Core Operations)**: Alert, Incident, Runbook, Change, Correlation, Health Check - configurable by LOB teams

**AI/ML Team**: AI Knowledge context - consumed by all, fed by LOB knowledge contributions

**LOB Teams**: Extend runbooks, health checks, and adapters for their specific platforms while consuming core services

This architecture ensures that foundational capabilities are standardized across the enterprise while allowing line-of-business teams to customize and extend for their specific needs.
