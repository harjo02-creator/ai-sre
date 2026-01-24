# RAG Architecture

## Overview

This document describes the Retrieval-Augmented Generation (RAG) architecture that powers the AI assistant's contextual responses.

## RAG Pipeline

### High-Level Flow

```
User Query → Query Processing → Retrieval → Context Assembly → 
LLM Generation → Response Post-Processing → User Response
```

### Components

#### Query Processor

Transforms user queries for optimal retrieval:
- Query expansion
- Intent classification
- Entity extraction
- Query rewriting

#### Vector Store

Stores embeddings for semantic search:
- Document embeddings
- Incident embeddings
- Runbook embeddings
- Alert pattern embeddings

#### Retriever

Finds relevant context for queries:
- Semantic similarity search
- Keyword matching
- Metadata filtering
- Hybrid retrieval

#### Context Assembler

Combines retrieved information:
- Relevance ranking
- Deduplication
- Context window management
- Source attribution

#### LLM Interface

Generates responses using context:
- Prompt construction
- Model invocation
- Response parsing
- Error handling

## Knowledge Bases

### Runbook Knowledge Base

**Content**:
- Runbook definitions
- Step-by-step procedures
- Success criteria
- Historical execution data

**Indexing**:
- Full-text on name, description, steps
- Semantic embeddings for similarity
- Metadata: category, risk level, applicable systems

**Update Frequency**: On runbook change

### Incident Knowledge Base

**Content**:
- Incident descriptions
- Resolution steps taken
- Root cause analyses
- Lessons learned

**Indexing**:
- Semantic embeddings of incident summaries
- Metadata: severity, affected systems, resolution time
- Temporal indexing for recency

**Update Frequency**: Real-time on incident updates

### System Documentation

**Content**:
- Architecture documents
- Service descriptions
- Dependency maps
- Configuration guides

**Indexing**:
- Chunked documents with overlap
- Hierarchical structure preservation
- Cross-references

**Update Frequency**: Weekly sync from documentation sources

### Alert Patterns

**Content**:
- Common alert types
- Typical causes
- Recommended responses
- False positive indicators

**Indexing**:
- Alert signature matching
- Semantic similarity
- Temporal patterns

**Update Frequency**: Daily aggregation

## Embedding Strategy

### Embedding Model

- Model: Enterprise-grade embedding model (e.g., OpenAI ada-002, Cohere embed)
- Dimension: 1536 (configurable)
- Normalization: L2 normalized

### Chunking Strategy

| Content Type | Chunk Size | Overlap |
|--------------|------------|---------|
| Runbooks | Whole document | N/A |
| Incidents | Summary + resolution | N/A |
| Documentation | 512 tokens | 50 tokens |
| Alerts | Per alert | N/A |

### Metadata Enrichment

Each chunk includes:
- Source document ID
- Document type
- Creation/update timestamp
- Relevance tags
- Access control tags

## Retrieval Strategy

### Hybrid Retrieval

Combines multiple retrieval methods:

1. **Semantic Search**: Vector similarity for conceptual matches
2. **Keyword Search**: BM25 for exact term matches
3. **Metadata Filter**: Structured filtering on attributes

**Fusion**: Reciprocal Rank Fusion (RRF) to combine results

### Query-Time Filtering

Filters applied at query time:
- User permission level
- Applicable systems
- Time range
- Document type

### Retrieval Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| top_k | 10 | Number of results to retrieve |
| similarity_threshold | 0.7 | Minimum similarity score |
| rerank | true | Apply reranking model |
| max_context_tokens | 4000 | Maximum context size |

## Context Assembly

### Relevance Ranking

Retrieved documents are ranked by:
1. Semantic similarity score
2. Recency (for incidents)
3. Success rate (for runbooks)
4. User feedback history

### Context Window Management

When context exceeds limits:
1. Prioritize most relevant chunks
2. Summarize less relevant content
3. Preserve source attribution
4. Indicate truncation

### Source Attribution

Each piece of context includes:
- Source type (runbook, incident, doc)
- Source ID for linking
- Confidence score
- Retrieval reason

## Prompt Engineering

### System Prompt

Defines AI behavior:
- Role and capabilities
- Response format guidelines
- Safety constraints
- Persona adaptation rules

### Context Injection

Retrieved context is injected with structure:
```
<context>
  <runbooks>
    <runbook id="..." relevance="0.92">
      ...
    </runbook>
  </runbooks>
  <incidents>
    <incident id="..." relevance="0.88">
      ...
    </incident>
  </incidents>
</context>
```

### User Query

Includes:
- Original query
- User persona
- Current context (alert, incident being viewed)
- Conversation history

## Response Generation

### LLM Configuration

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Temperature | 0.3 | Factual, consistent responses |
| Max tokens | 1000 | Reasonable response length |
| Top P | 0.9 | Focused but not deterministic |

### Response Format

Structured response includes:
- Main answer
- Suggested actions (with risk levels)
- Source references
- Confidence indicator

### Post-Processing

- Extract structured actions
- Validate action permissions
- Add UI elements (buttons, links)
- Format for persona

## Performance Optimization

### Caching

- Query embedding cache
- Frequent query result cache
- Document chunk cache

### Async Processing

- Background embedding updates
- Parallel retrieval from multiple sources
- Streaming response generation

### Monitoring

- Retrieval latency
- Generation latency
- Cache hit rates
- Relevance scores

## Quality Assurance

### Evaluation Metrics

- Retrieval precision/recall
- Response relevance
- Factual accuracy
- User satisfaction

### Continuous Improvement

- A/B testing of retrieval strategies
- User feedback integration
- Regular embedding model evaluation
- Prompt optimization

## Security Considerations

### Data Access Control

- Embeddings inherit source document permissions
- Query-time permission filtering
- Audit logging of all retrievals

### Data Isolation

- Tenant isolation in multi-tenant deployments
- Encryption at rest and in transit
- Secure embedding storage
