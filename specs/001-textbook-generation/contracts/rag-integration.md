# RAG Integration Contract

**Feature**: Textbook Generation & Content Management (001-textbook-generation)
**Date**: 2025-12-15

## Overview

This document defines the contract between the Textbook Agent and the RAG (Retrieval-Augmented Generation) system. The RAG system provides semantic search and citation retrieval capabilities to ground textbook chapters in verified knowledge.

---

## RAG System Requirements

### Knowledge Base Composition

The RAG system MUST be pre-populated with robotics domain documents organized as follows:

| Category | Document Count | Content Type | Coverage |
|----------|---|---|---|
| **Textbooks** | 3-5 | PDF/Text | Comprehensive robotics fundamentals (Craig, Siciliano) |
| **Research Papers** | 20-30 | PDF/Text | Specialized topics, recent techniques (IEEE, arXiv) |
| **Standards & Conventions** | 10-15 | Text/Markdown | ISO 11161, DH conventions, ROS docs |
| **Online Tutorials** | 15-20 | Text/HTML | MIT OCW, Coursera specialization materials |
| **Code Examples** | 30-50 | Text/Markdown | Robotics libraries (Drake, ROS2, MuJoCo) |
| **TOTAL** | 78-120 | — | All documents chunked (300-500 tokens, 50-token overlap) |

### Chunking Strategy

All documents MUST be chunked as follows:

```
Chunk Size: 300-500 tokens
Overlap: 50 tokens
Embedding Model: Claude Embeddings API (or equivalent)
Metadata per Chunk:
  - source_document_id (string)
  - chunk_index (integer)
  - category (string)
  - publish_date (ISO 8601, optional)
  - confidence (0.0-1.0, default 0.95)
  - excerpt (first 100 characters)
```

### Vector Storage

The RAG system MUST use Qdrant vector database with:

- **Vector dimension**: 1536 (Claude Embeddings)
- **Similarity metric**: Cosine similarity
- **Payload storage**: Document metadata (source_document_id, chunk_index, category, etc.)
- **Index size**: Supports 100-150 documents with 50+ chunks each (~5000-7000 vectors)

---

## API Contract: Citation Retrieval

### Endpoint Specification

**Name**: `retrieve_citations`

**Purpose**: Retrieve relevant chunks from RAG knowledge base for a given topic/query

**Input**:

```json
{
  "query": "Denavit-Hartenberg parameters and forward kinematics",
  "context": "Robot arm kinematics chapter",
  "top_k": 5,
  "min_confidence": 0.80,
  "min_similarity": 0.70
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `query` | string | ✅ | Topic/question to search (50-500 characters) |
| `context` | string | ❌ | Optional additional context (e.g., chapter topic) |
| `top_k` | integer | ❌ | Number of top results (default: 5, max: 10) |
| `min_confidence` | float | ❌ | Minimum confidence score (0-1, default: 0.70) |
| `min_similarity` | float | ❌ | Minimum similarity score (0-1, default: 0.65) |

**Output**:

```json
{
  "citations": [
    {
      "document_id": "craig_intro_robotics_ch2",
      "chunk_id": "chunk_045",
      "similarity_score": 0.92,
      "confidence": 0.95,
      "excerpt": "The Denavit-Hartenberg convention provides a systematic method for assigning coordinate frames to robotic joints, using four parameters: a (link length), d (link offset), θ (joint angle), and α (link twist).",
      "source": {
        "title": "Introduction to Robotics: Mechanics and Control",
        "authors": ["John J. Craig"],
        "page_number": 68,
        "section": "Kinematics of Manipulators",
        "publish_date": "2005-01-01"
      }
    },
    {
      "document_id": "siciliano_robotics_handbook",
      "chunk_id": "chunk_178",
      "similarity_score": 0.87,
      "confidence": 0.92,
      "excerpt": "Forward kinematics computes the end-effector position and orientation given joint angles and DH parameters...",
      "source": {
        "title": "Robotics: Modelling, Planning and Control",
        "authors": ["Bruno Siciliano", "et al."],
        "page_number": 45,
        "section": "Kinematics",
        "publish_date": "2009-01-01"
      }
    }
  ],
  "total_results": 5,
  "search_time_ms": 145
}
```

| Field | Type | Description |
|-------|------|-------------|
| `citations` | array | List of matching chunks (ordered by similarity) |
| `citations[].document_id` | string | Unique document identifier |
| `citations[].chunk_id` | string | Unique chunk identifier within document |
| `citations[].similarity_score` | float | Cosine similarity (0-1, higher is better) |
| `citations[].confidence` | float | Confidence score for this chunk (0-1) |
| `citations[].excerpt` | string | Text excerpt (up to 500 characters) |
| `citations[].source` | object | Metadata about source document |
| `total_results` | integer | Total number of matching chunks (for pagination) |
| `search_time_ms` | integer | Query execution time in milliseconds |

### Constraints & SLAs

| Constraint | Value |
|-----------|-------|
| **Latency (p95)** | <500 ms per query |
| **Availability** | 99.9% uptime |
| **Queries per second** | ≥100 QPS |
| **Result ordering** | Always by similarity_score (descending) |
| **Empty result handling** | Return empty array if no matches meet min_similarity/min_confidence |

### Error Handling

**Timeout Error** (≥1000ms):
```json
{
  "error": "RAG_TIMEOUT",
  "message": "Query processing exceeded 1 second timeout",
  "fallback_action": "return empty citations; mark as [UNVERIFIED]"
}
```

**Knowledge Base Unavailable**:
```json
{
  "error": "RAG_UNAVAILABLE",
  "message": "RAG system is currently unreachable",
  "fallback_action": "return empty citations; mark all claims as [UNVERIFIED]"
}
```

---

## Textbook Agent Responsibilities

### Citation Retrieval & Embedding

1. **For each section of generated chapter**:
   - Extract key topics/claims
   - Query RAG with `retrieve_citations(topic)`
   - Receive top-5 citations
   - Embed citations in markdown as: `[Citation ID: {document_id}/{chunk_id}; Confidence: {confidence:.2f}]`

2. **Hallucination Detection**:
   - If RAG returns zero results (similarity < 0.65):
     - Mark claim with `[UNVERIFIED]`
     - Log as hallucination flag
     - Suggest author add source document to RAG
   - If RAG returns low confidence (< 0.70):
     - Mark with `[UNVERIFIED]` or `[HALLUCINATION_RISK]`
     - Include in chapter.hallucination_flags for author review

3. **Citation Validation**:
   - Verify all returned citations have document_id and chunk_id
   - Verify similarity_score and confidence are reasonable (both > 0)
   - Skip citations with confidence < 0.70 (treat as unverified)

### Example: Citation Embedding

**Generated claim**: "The Denavit-Hartenberg convention uses four parameters: a, d, θ, and α."

**RAG query**: `retrieve_citations("Denavit-Hartenberg parameters four parameters a d theta alpha")`

**RAG response**:
```json
{
  "citations": [
    {
      "document_id": "craig_intro_robotics",
      "chunk_id": "chunk_045",
      "similarity_score": 0.94,
      "confidence": 0.95,
      "excerpt": "The DH convention defines four parameters: a (link length), d (link offset), θ (joint angle), α (link twist)."
    }
  ]
}
```

**Embedded in markdown**:
```markdown
The Denavit-Hartenberg convention uses four parameters: a, d, θ, and α. [Citation ID: craig_intro_robotics/chunk_045; Confidence: 0.95]
```

---

## Backward Compatibility & Fallback

### When RAG is Unavailable

If RAG system is unavailable or times out:

1. Return empty citations
2. Mark all factual claims with `[UNVERIFIED]` or `[HALLUCINATION_RISK]`
3. Log error and request count
4. Allow chapter generation to proceed (graceful degradation)
5. Alert author that citations are missing and RAG should be available

### Confidence Score Interpretation

| Score | Meaning | Action |
|-------|---------|--------|
| ≥0.90 | High confidence | Use without flag |
| 0.80-0.89 | Good confidence | Use without flag |
| 0.70-0.79 | Moderate confidence | Use but consider [UNVERIFIED] for critical claims |
| <0.70 | Low confidence | Mark with [UNVERIFIED]; suggest author review |

---

## Metrics & Monitoring

### Citation Retrieval Metrics

Track and expose the following metrics:

```
- total_queries: Counter of total RAG queries from Textbook Agent
- query_latency_p50, p95, p99: Histogram of query response times
- empty_results: Counter of queries returning zero citations
- low_confidence_results: Counter of citations with confidence < 0.80
- unverified_claims: Counter of chapters with [UNVERIFIED] flags
```

### Success Criteria

| Metric | Target | Notes |
|--------|--------|-------|
| **Citation coverage** | ≥95% | Percentage of factual claims with citations confidence ≥ 0.80 |
| **Query latency (p95)** | <500ms | RAG must respond within 500ms for 95% of queries |
| **Hallucination rate** | <5% | Less than 5% of chapters need [UNVERIFIED] flags (indicates good coverage) |
| **Confidence score avg** | ≥0.85 | Average confidence of returned citations |

---

## Testing & Validation

### Unit Tests (Textbook Agent)

```python
def test_citation_retrieval_successful():
    """Verify agent correctly retrieves and embeds citations."""
    claim = "DH parameters include a, d, theta, alpha"
    citations = rag_client.retrieve_citations(claim)
    assert len(citations) > 0
    assert citations[0].confidence >= 0.80
    assert citations[0].document_id is not None

def test_hallucination_detection():
    """Verify agent flags claims with low/no citations."""
    claim = "Proprietary robot XYZ uses special kinematics"
    citations = rag_client.retrieve_citations(claim)
    assert len(citations) == 0  # Not in knowledge base
    # Claim should be marked [UNVERIFIED]

def test_citation_embedding_format():
    """Verify citations are embedded correctly in markdown."""
    markdown = generate_chapter(outline)
    assert "[Citation ID:" in markdown
    assert "Confidence:" in markdown
```

### Contract Tests (RAG Integration)

```python
def test_rag_api_contract():
    """Verify RAG API returns expected schema."""
    response = rag.retrieve_citations(
        query="kinematics forward",
        top_k=5
    )
    assert "citations" in response
    assert "total_results" in response
    assert "search_time_ms" in response
    assert len(response["citations"]) <= 5

    for citation in response["citations"]:
        assert "document_id" in citation
        assert "chunk_id" in citation
        assert "similarity_score" in citation
        assert "confidence" in citation
        assert 0 <= citation["confidence"] <= 1
        assert 0 <= citation["similarity_score"] <= 1
```

---

## Migration & Versioning

### API Version

Current version: **v1.0.0**

Breaking changes (e.g., removing a required field) will trigger a major version bump (v2.0.0). The Textbook Agent will support v1.x until v2.0 is released, with a 6-month deprecation period.

### Knowledge Base Updates

The RAG knowledge base can be updated without affecting the API contract:
- New documents can be added (increases citation quality)
- Document metadata can be enriched
- Chunks can be re-embedded with improved embeddings
- Outdated documents can be removed

The Textbook Agent will automatically benefit from knowledge base improvements without code changes.

---

## Summary

This contract ensures the Textbook Agent can reliably retrieve citations from a well-curated robotics knowledge base, embed them in generated chapters, and flag potential hallucinations. The contract is designed to be stable (v1.x), with clear error handling and fallback behavior when RAG is unavailable. Success is measured by citation coverage (≥95%), query latency (p95 <500ms), and low hallucination rate (<5%).
