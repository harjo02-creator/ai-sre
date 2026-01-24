# Shared Schemas

This directory contains shared data schemas used across the AI Operations Cockpit.

## Schema Types

### API Schemas

OpenAPI/JSON Schema definitions for API request/response objects.

### Event Schemas

Schema definitions for events published to the message bus.

### Database Schemas

Database entity definitions and migrations.

### Integration Schemas

Normalized schemas for data from external systems.

## Schema Versioning

Schemas are versioned to support backward compatibility:
- Major version changes indicate breaking changes
- Minor version changes indicate additive changes
- Schemas include version field for runtime validation

## Schema Validation

All incoming data is validated against schemas at API boundaries.

## Files

_Schema files will be added during implementation phase_
