# Implementation Plan: Textbook Generation & Content Management

**Branch**: `001-textbook-generation` | **Date**: 2025-12-15 | **Spec**: [specs/001-textbook-generation/spec.md](spec.md)
**Input**: Feature specification from `specs/001-textbook-generation/spec.md`

## Summary

The **Textbook Generation & Content Management** system is an AI-native agent that synthesizes deterministic, richly-formatted robotics textbook chapters from structured outlines. The system integrates with the RAG Agent for citation retrieval and the Translation Agent for glossary consistency. Core capabilities include: (1) deterministic chapter generation with embedded citations, (2) YAML metadata for RAG chunking, (3) diverse content types (prose, code, diagrams, tables, callouts), (4) markdown validation for Docusaurus export, and (5) content refinement workflow. The design prioritizes hallucination prevention, glossary consistency, and hackathon scoring alignment.

## Technical Context

**Language/Version**: Python 3.11+ (leverages modern async, type hints, LLM integrations)

**Primary Dependencies**:
- LLM: Claude API (Anthropic) or compatible LLM provider with strong domain knowledge
- RAG: Qdrant vector database (pre-populated with robotics domain documents)
- Validation: markdown-it (markdown parsing), pydantic (schema validation)
- Content Generation: jinja2 (template rendering for structured output)
- Export: pathlib, yaml (YAML front-matter), json (metadata serialization)

**Storage**:
- Vector database: Qdrant (RAG knowledge base, pre-populated)
- File system: Docusaurus directory structure (docs/robotics/chapter-name/index.md)
- Metadata: YAML front-matter in generated markdown files
- Glossary: External glossary database (JSON/YAML, consumed from RAG or external source)

**Testing**:
- Unit: pytest (test generation logic, citation validation, metadata serialization)
- Integration: pytest + fixtures (RAG integration, markdown validation, Docusaurus export)
- Contract: pytest (test RAG API contract, glossary consistency)

**Target Platform**: Linux/macOS server (API-driven, no UI in scope); Docusaurus integration (web-based)

**Project Type**: Single Python module (Textbook Agent) with clear contracts for RAG and Translation agents

**Performance Goals**:
- Chapter generation latency: <60 seconds (p95) for 8-12 page equivalent chapters
- Batch processing: 10+ chapters in <10 minutes
- Metadata validation: <100ms per chapter
- Markdown validation: <50ms per chapter

**Constraints**:
- Zero hallucinations without [UNVERIFIED] flag (hard constraint)
- 100% Docusaurus markdown validity (hard constraint)
- 95% glossary coverage (soft constraint, <5% [GLOSSARY_MISMATCH] acceptable)
- ≥90% content preservation on refinement requests (soft constraint)

**Scale/Scope**:
- Initial scope: Single robotics textbook with 10-20 chapters
- User base: Textbook authors (estimated 1-5 concurrent users during hackathon)
- Data volume: ~100-200 indexed documents in RAG, 50-100 glossary entries
- Content volume: 8-12 pages per chapter, ~20 chapters = ~160-240 pages total

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Requirement | Status | Notes |
|-----------|-------------|--------|-------|
| **Deterministic & Structured Outputs** | All outputs (markdown, metadata, citations) must be deterministic; no hallucinations without [UNVERIFIED] flag | ✅ **PASS** | Design includes citation layer, hallucination detection, confidence scores. Metadata is deterministic (same input → same YAML structure). |
| **Modular Multi-Agent Architecture** | Textbook Agent must own chapter generation with clear contracts (inputs, outputs, error handling) | ✅ **PASS** | Agent has clear API contract: input (chapter outline) → output (markdown + citations + metadata). RAG integration via dedicated service. Translation glossary consumed from external source. |
| **Test-First Development** | Every feature must have tests; TDD cycle (write tests → fail → implement → pass) mandatory | ✅ **PASS** | Implementation plan includes unit, integration, contract tests. Each requirement has acceptance criteria. Phase 2 (tasks) will enforce TDD workflow. |
| **RAG Accuracy & Citation Discipline** | Every factual claim must be traceable; hallucination detection mandatory | ✅ **PASS** | Citation layer embeds source document, chunk ID, confidence. [UNVERIFIED] flags unsourced content. RAG integration validates all facts. |
| **Urdu Translation Fidelity** | Metadata must support glossary consistency; no loss of technical terminology | ✅ **PASS** | Metadata includes glossary cross-references. Glossary consistency check prevents [GLOSSARY_MISMATCH]. Translation agent can consume metadata. |
| **Hackathon Scoring Alignment** | All features must tie to rubric metrics (textbook completeness, accuracy, diversity, usability) | ✅ **PASS** | Success criteria directly map to hackathon rubric. Content diversity, citation accuracy, and metadata richness contribute to scoring. |

**Gate Result**: ✅ **PASS** — All constitution principles satisfied. Proceeding to Phase 0 research.

## Project Structure

### Documentation (this feature)

```text
specs/001-textbook-generation/
├── spec.md                 # Feature specification (COMPLETED)
├── plan.md                 # This file (PHASE 1)
├── research.md             # PHASE 0 output (research findings)
├── data-model.md           # PHASE 1 output (entity model)
├── quickstart.md           # PHASE 1 output (developer quickstart)
├── contracts/              # PHASE 1 output (API contracts)
│   ├── textbook-agent-api.openapi.yaml
│   ├── rag-integration.md
│   └── glossary-schema.json
├── checklists/
│   └── requirements.md     # Quality checklist (COMPLETED)
└── tasks.md                # PHASE 2 output (/sp.tasks command)
```

### Source Code (repository root)

```text
# Single Python module (Textbook Agent)

src/
├── textbook_agent/
│   ├── __init__.py                     # Module exports
│   ├── main.py                         # CLI entry point
│   ├── api.py                          # OpenAPI/REST interface
│   ├── core/
│   │   ├── __init__.py
│   │   ├── models.py                   # Pydantic schemas (Chapter, Citation, Metadata, etc.)
│   │   ├── generator.py                # Core chapter generation logic
│   │   ├── citation.py                 # Citation retrieval & validation
│   │   └── validation.py               # Markdown & metadata validation
│   ├── services/
│   │   ├── __init__.py
│   │   ├── rag_integration.py          # Qdrant RAG client
│   │   ├── glossary_service.py         # Glossary lookup & consistency check
│   │   ├── markdown_exporter.py        # Docusaurus export
│   │   └── refinement_service.py       # Content refinement workflow
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── llm_client.py               # LLM API wrapper (Claude)
│   │   ├── markdown_validator.py       # Markdown parsing & validation
│   │   ├── hallucination_detector.py   # Detects unverified claims
│   │   └── logger.py                   # Structured logging
│   └── config.py                       # Configuration & env vars
│
├── config/
│   ├── requirements.txt                # Python dependencies
│   ├── .env.example                    # Environment variables
│   └── docusaurus.config.js            # (External) Docusaurus config

tests/
├── conftest.py                         # pytest fixtures
├── unit/
│   ├── test_models.py                  # Test Pydantic schemas
│   ├── test_generator.py               # Test chapter generation logic
│   ├── test_citation.py                # Test citation retrieval
│   ├── test_validation.py              # Test markdown & metadata validation
│   └── test_refinement.py              # Test refinement workflow
├── integration/
│   ├── test_rag_integration.py         # Test RAG client integration
│   ├── test_glossary_consistency.py    # Test glossary lookup
│   ├── test_docusaurus_export.py       # Test markdown export
│   └── test_end_to_end.py              # End-to-end chapter generation
├── contract/
│   ├── test_rag_contract.py            # RAG API contract tests
│   └── test_glossary_contract.py       # Glossary schema contract tests
└── fixtures/
    ├── sample_outlines.json            # Test chapter outlines
    ├── sample_rag_docs.json            # Mock RAG documents
    └── sample_glossary.json            # Mock glossary entries
```

**Structure Decision**: Single Python module (Textbook Agent) with modular services for RAG integration, glossary consistency, markdown validation, and refinement. Clear separation of concerns: core generation logic, external service integrations, and validation layer. Tests organized by type (unit, integration, contract) with shared fixtures.

## Complexity Tracking

> No violations of Constitution Check; design adheres to all principles.

| Aspect | Justification |
|--------|---------------|
| LLM Dependency | Textbook generation requires strong domain knowledge and structured output; LLM (Claude) is essential for deterministic synthesis. No simpler alternative (templates alone insufficient; no domain-specific generator). |
| Qdrant RAG Integration | Citation discipline (Constitution Principle IV) requires grounding in indexed material. Qdrant provides semantic search + embedding storage. Simpler alternatives (full-text search) lack semantic understanding needed for accurate citations. |
| Pydantic Schemas | Complex nested structures (Metadata, Citations, Content Blocks) require type validation. Pydantic ensures schema consistency across RAG, Translation, and export services. No simpler alternative (manual validation too error-prone). |

## Phase 0: Research (Placeholder)

*Phase 0 research tasks TBD. No NEEDS CLARIFICATION markers in Technical Context above.*

**Key Areas for Verification**:
- LLM prompt engineering for deterministic output (temperature, seed, structured output modes)
- RAG pre-population strategy (which robotics documents to index)
- Markdown validation libraries (markdown-it vs. others)
- Docusaurus compatibility (heading hierarchy, code block syntax, YAML front-matter)
- Glossary schema design (how to link glossary entries to chapter terms)

**Output**: `research.md` with findings on each area.

---

## Phase 1: Design & Contracts

*This section filled after Phase 0 research completes.*

### Data Model

*TBD in Phase 1: `data-model.md` with entity diagrams and validation rules.*

Entities from specification:
- **Textbook**: Root container (title, author, audience, learning outcomes, difficulty progression)
- **Chapter**: Content unit (topic, sections, metadata, citations)
- **Section**: Prose block (heading, content, code, diagrams, citations)
- **Citation**: Fact attribution (document ID, chunk ID, confidence, excerpt)
- **Metadata**: YAML front-matter (topic, difficulty, prerequisites, learning_objectives, estimated_read_time, keywords, sources)
- **Content Block**: Atomic unit (type: prose/code/diagram/table/callout, format, citations)
- **Glossary Entry**: Technical term (definition, aliases, chapter references)

### API Contracts

*TBD in Phase 1: `/contracts/` with OpenAPI schemas and integration contracts.*

#### Input Contract (Chapter Outline)

```json
{
  "title": "Robot Kinematics",
  "sections": [
    {
      "title": "Introduction to Kinematics",
      "learning_objectives": ["Understand DH parameters", "Apply FK equations"],
      "content_types": ["prose", "code", "diagram"],
      "references": ["DH_convention_paper.pdf", "robotics_handbook_ch3"]
    }
  ],
  "target_audience": "engineers",
  "difficulty": "intermediate",
  "estimated_read_time_minutes": 20
}
```

#### Output Contract (Generated Chapter)

```markdown
---
topic: Robot Kinematics
subtopic: DH Parameters
difficulty_level: intermediate
prerequisites: ["Linear Algebra", "Trigonometry"]
learning_objectives:
  - Understand DH parameters
  - Apply FK equations
estimated_read_time_minutes: 20
keywords: ["kinematics", "DH parameters", "forward kinematics"]
sources:
  - {document_id: "paper_123", chunk_id: "chunk_456", confidence: 0.95}
---

# Robot Kinematics

## Introduction to Kinematics
[Prose content with embedded citations]
[Code examples with [CITATION: chunk_789]]
[Diagrams with SVG]
[Tables with data]

## Common Pitfalls
[More content]

## Summary
[Key takeaways]
```

#### RAG Integration Contract

```
Input: chapter_outline → LLM generates section content
Internal: generator requests citations via RAG client
  - Query: (section topic) → Qdrant semantic search
  - Response: [Document ID, Chunk ID, Confidence Score, Excerpt]
Output: citations embedded in markdown + confidence scores
Validation: Every fact claim has citation or [UNVERIFIED] flag
```

#### Glossary Consistency Contract

```
Input: generated_chapter (markdown)
Processing: Extract technical terms → lookup glossary
  - Match: "torque" (chapter) vs. glossary entry → ✅ consistent
  - Mismatch: "angular_velocity" (chapter) not in glossary → [GLOSSARY_MISMATCH]
Output: flagged mismatches for author review
```

### Quickstart

*TBD in Phase 1: `quickstart.md` with developer setup and usage examples.*

Expected structure:
1. Environment setup (Python 3.11+, dependencies, env vars)
2. RAG population (how to index robotics documents)
3. CLI usage (`python -m textbook_agent generate chapter_outline.json`)
4. API usage (REST endpoint `/api/generate-chapter`)
5. Testing (run test suite)

---

## Next Steps

1. **Phase 0 Research**: Verify LLM prompt engineering, RAG pre-population, markdown validation, Docusaurus compatibility, glossary schema.
2. **Phase 1 Design**: Create `data-model.md`, `/contracts/` with detailed schemas, `quickstart.md` with setup instructions.
3. **Phase 1 Agent Context**: Run `update-agent-context.ps1` to register new technologies (Claude API, Qdrant, pydantic, markdown-it).
4. **Phase 2 Tasks**: Generate task breakdown via `/sp.tasks` command with specific implementation work items, test cases, and TDD cycle.

---

## Files to Create During Implementation

- `src/textbook_agent/` module with 15+ files (core, services, utils)
- `tests/` with 20+ test files (unit, integration, contract)
- `research.md` (Phase 0 output)
- `data-model.md` (Phase 1 output)
- `quickstart.md` (Phase 1 output)
- `/contracts/` schemas (Phase 1 output)

**Commit Strategy**: After Phase 0 → commit research findings. After Phase 1 → commit design & contracts. After Phase 2 → commit task breakdown (no implementation code yet).
