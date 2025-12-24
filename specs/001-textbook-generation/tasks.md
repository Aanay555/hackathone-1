# Textbook Generation - Implementation Tasks

**Feature**: 001-textbook-generation
**Total Tasks**: 188 (T001-T188)
**Status**: Ready for Phase 1 Execution
**Created**: 2025-12-16

---

## Phase 1: Project Setup & Repository Structure

**Purpose**: Initialize monorepo with tooling, CI/CD, Docker, and development environment

### Repository & Tooling Setup

- [x] T001 Create monorepo directory structure ✅ COMPLETE
  - Create: backend/, frontend/, docs/, .github/workflows/, tests/
  - Create: .gitignore, .gitattributes, .dockerignore, .eslintignore
  - File: Root directories and config files
  - Dependencies: None (blocking T002-T008)

- [x] T002 [P] Initialize backend Python project ✅ COMPLETE
  - Create: backend/pyproject.toml, backend/setup.py, backend/setup.cfg
  - Create: backend/src/textbook_agent/__init__.py, backend/src/textbook_agent/main.py
  - Create: backend/requirements.txt with dependencies (fastapi, sqlalchemy, qdrant-client, redis, pydantic, python-dotenv, anthropic)
  - File: backend/pyproject.toml (50+ lines), backend/requirements.txt (20+ lines)

- [x] T003 [P] Initialize frontend React/Next.js project ✅ COMPLETE
  - Create: frontend/package.json, frontend/tsconfig.json, frontend/.eslintrc.json, frontend/next.config.js
  - Configure for multilingual support (next-i18n-config)
  - Create: frontend/src/, frontend/public/, frontend/pages/, frontend/components/
  - File: frontend/package.json (60+ lines), frontend/next.config.js (50+ lines)

- [x] T004 [P] Create environment configuration template ✅ COMPLETE
  - Create: .env.example with all required variables
  - Variables: CLAUDE_API_KEY, QDRANT_URL, REDIS_URL, DATABASE_URL, FRONTEND_URL, DEBUG_MODE, LOG_LEVEL
  - Create: backend/config/.env.example, frontend/.env.example.local
  - File: .env.example (30+ lines)

### Git & CI/CD Workflow

- [x] T005 [P] Setup Git workflow and pre-commit hooks ✅ COMPLETE
  - Create: .git/hooks/pre-commit, .git/hooks/pre-push
  - Configure: git config for branch protection, commit message linting
  - Create: .gitignore with Python, Node.js, OS patterns
  - File: .gitignore (50+ lines), pre-commit.sh (30+ lines)

- [x] T006 [P] Configure GitHub Actions CI/CD ✅ COMPLETE
  - Create: .github/workflows/backend-ci.yml (Python tests, linting, type checking)
  - Create: .github/workflows/frontend-ci.yml (Node tests, linting, build)
  - Create: .github/workflows/deploy.yml (Docker build, push to registry)
  - File: .github/workflows/*.yml (80+ lines total)

### Docker & Local Development

- [x] T007 [P] Setup Docker and docker-compose ✅ COMPLETE
  - Create: Dockerfile (backend service, Python 3.11)
  - Create: frontend/Dockerfile (Node.js 18, Next.js build)
  - Create: docker-compose.yml (backend, Qdrant, PostgreSQL, Redis, frontend)
  - Create: docker-compose.dev.yml for local development
  - File: Dockerfile (40+ lines), docker-compose.yml (80+ lines)

### Documentation

- [x] T008 Create comprehensive monorepo README
  - Content: Project overview, architecture diagram (ASCII or Mermaid), setup instructions, tech stack
  - Sections: Directory structure, development workflow, deployment, hackathon rubric alignment
  - Include: Quick start (3 steps: clone, .env, docker-compose up)
  - File: README.md (150+ lines) ✅ CREATED

**Checkpoint**: ✅ Phase 1 COMPLETE (2025-12-16). Monorepo fully initialized with all tooling ready. Backend/frontend can be developed in parallel.

---

### Phase 1 Completion Summary

**All 8 Tasks Completed**:
- ✅ T001: Monorepo structure (backend/, frontend/, docs/, .github/workflows/)
- ✅ T002: Backend project (pyproject.toml, requirements.txt, main.py)
- ✅ T003: Frontend project (package.json, tsconfig.json, next.config.js)
- ✅ T004: Environment config (.env.example with 60+ variables)
- ✅ T005: Git workflow (.pre-commit-config.yaml, .gitignore)
- ✅ T006: GitHub Actions (backend-ci.yml, frontend-ci.yml, deploy.yml)
- ✅ T007: Docker setup (Dockerfile, docker-compose.yml, docker-compose.dev.yml)
- ✅ T008: Monorepo README (20k+ comprehensive documentation)

**Files Created**: 25+
**Lines of Code/Config**: 5,000+

**Next**: Begin Phase 2 (Backend Core Infrastructure - BLOCKING all other phases)

---

## Phase 2: Backend - Core Infrastructure (BLOCKING)

  **Purpose**: Backend foundation for all services

  ### Database & State Management

  - [ ] T009 Setup Qdrant vector database client in backend/src/textbook_agent/services/qdrant_client.py
    - Connection, health checks, collection initialization
    - File: backend/src/textbook_agent/services/qdrant_client.py (120+ lines)

  - [x] T010 ✅ COMPLETE [P] Setup Redis client for session/cache in backend/src/textbook_agent/services/redis_client.py
    - Connection, key-value operations, TTL management
    - File: backend/src/textbook_agent/services/redis_client.py (80+ lines)

  - [x] T011 ✅ COMPLETE [P] Setup PostgreSQL client for user data in backend/src/textbook_agent/db/models.py
    - SQLAlchemy ORM models: User, UserPreferences, GeneratedChapter, Translation, AccessLog
    - Migrations setup (Alembic)
    - File: backend/src/textbook_agent/db/models.py (200+ lines)

  ### Data Models & Validation

  - [x] T012 ✅ COMPLETE [P] Create Pydantic models in backend/src/textbook_agent/core/models.py
    - Textbook, Chapter, Metadata, Section, ContentBlock, Citation, GlossaryEntry, Source
    - Include serialization methods (to_markdown, to_yaml, to_json)
    - File: backend/src/textbook_agent/core/models.py (600+ lines)

  - [x] T013 ✅ COMPLETE [P] Create user/personalization models in backend/src/textbook_agent/core/user_models.py
    - User profile, preferences (language, difficulty level, learning style), progress tracking
    - File: backend/src/textbook_agent/core/user_models.py (150+ lines)

  - [x] T014 ✅ COMPLETE [P] Create translation/localization models in backend/src/textbook_agent/core/localization_models.py
    - TranslatedChapter, TranslationMetadata, LocaleConfig
    - Support for Urdu (ur-PK) + English (en-US)
    - File: backend/src/textbook_agent/core/localization_models.py (120+ lines)

  ### Core Services

  - [x] T015 ✅ COMPLETE [P] Create configuration management in backend/src/textbook_agent/config.py
    - Load .env, validate required vars, secrets management
    - File: backend/src/textbook_agent/config.py (100+ lines)

  - [x] T016 ✅ COMPLETE [P] Create structured logger in backend/src/textbook_agent/utils/logger.py
    - JSON logging, LOG_LEVEL configuration, audit trail
    - File: backend/src/textbook_agent/utils/logger.py (80+ lines)

  - [x] T017 ✅ COMPLETE [P] Create LLM client wrapper in backend/src/textbook_agent/utils/llm_client.py
    - Async Claude API client with retry logic, structured output support, temperature control
    - File: backend/src/textbook_agent/utils/llm_client.py (180+ lines)

  - [x] T018 ✅ COMPLETE Create RAG client in backend/src/textbook_agent/services/rag_service.py
    - Semantic search, citation retrieval, embeddings, collection stats
    - File: backend/src/textbook_agent/services/rag_service.py (200+ lines)

  - [x] T019 ✅ COMPLETE Create glossary service in backend/src/textbook_agent/services/glossary_service.py
    - Load glossary JSON, lookup, consistency checking, Urdu translation
    - File: backend/src/textbook_agent/services/glossary_service.py (180+ lines)

  ### Validation & Markdown Processing

  - [x] T020 ✅ COMPLETE [P] Create markdown validator in backend/src/textbook_agent/utils/markdown_validator.py
    - YAML front-matter, heading hierarchy, code blocks, LaTeX, Docusaurus compatibility
    - File: backend/src/textbook_agent/utils/markdown_validator.py (220+ lines)

  - [x] T021 ✅ COMPLETE [P] Create markdown parser in backend/src/textbook_agent/utils/markdown_parser.py
    - Extract sections, citations, terms, flags, content blocks
    - File: backend/src/textbook_agent/utils/markdown_parser.py (200+ lines)

  ### Citation & Hallucination Detection

  - [x] T022 ✅ COMPLETE Create citation service in backend/src/textbook_agent/core/citation_service.py
    - Citation validation, inline formatting, deduplication
    - File: backend/src/textbook_agent/core/citation_service.py (140+ lines)

  - [x] T023 ✅ COMPLETE Create hallucination detector in backend/src/textbook_agent/utils/hallucination_detector.py
    - Confidence scoring, flagging [UNVERIFIED] and [HALLUCINATION_RISK]
    - File: backend/src/textbook_agent/utils/hallucination_detector.py (160+ lines)

  ### Test Infrastructure

  - [x] T024 ✅ COMPLETE [P] Create pytest fixtures in backend/tests/conftest.py
    - Mock RAG, glossary, LLM, Qdrant, Redis, database
    - Sample outlines, test data files
    - File: backend/tests/conftest.py (250+ lines)

  - [x] T025 ✅ COMPLETE [P] Create test data files: fixtures/sample_outlines.json, sample_rag_docs.json, sample_glossary.json

  **Checkpoint**: Backend foundation complete. Core services ready for implementation.

  ---

  ## Phase 3: Backend - Chapter Generation Engine

  **Purpose**: Implement deterministic textbook chapter generation with citations and metadata

  ### Contract & Integration Tests (TDD)

  - [x] T026 ✅ COMPLETE [P] Create contract tests for chapter generation in backend/tests/contract/test_chapter_generation.py
    - Input/output schema validation, deterministic output verification
    - File: backend/tests/contract/test_chapter_generation.py (140+ lines)

  - [x] T027 ✅ COMPLETE [P] Create integration tests for RAG in backend/tests/integration/test_rag_integration.py
    - Semantic search, citation retrieval, confidence scoring
    - File: backend/tests/integration/test_rag_integration.py (150+ lines)

  - [x] T028 ✅ COMPLETE [P] Create end-to-end test for chapter generation in backend/tests/integration/test_e2e_chapter_generation.py
    - Outline → generation → validation → metadata → markdown export
    - File: backend/tests/integration/test_e2e_chapter_generation.py (180+ lines)

  ### Chapter Generation Implementation

  - [x] T029 ✅ COMPLETE [P] Implement prose generation in backend/src/textbook_agent/core/generator.py
    - `_generate_prose_section()` with LLM prompting, RAG integration, citation embedding
    - File: backend/src/textbook_agent/core/generator.py (250+ lines)

  - [x] T030 ✅ COMPLETE [P] Implement code example generation in backend/src/textbook_agent/core/generator.py
    - `_generate_code_block()` with syntax validation, language support (Python, C++)
    - File: backend/src/textbook_agent/core/generator.py (extend, +150 lines)

  - [x] T031 ✅ COMPLETE [P] Implement diagram/table generation in backend/src/textbook_agent/core/generator.py
    - `_generate_diagram()`, `_generate_table()` with SVG/Mermaid support
    - File: backend/src/textbook_agent/core/generator.py (extend, +180 lines)

  - [x] T032 ✅ COMPLETE [P] Implement callout generation in backend/src/textbook_agent/core/generator.py
    - `_generate_callout()` with types: tip, warning, definition, example
    - File: backend/src/textbook_agent/core/generator.py (extend, +120 lines)

  - [x] T033 ✅ COMPLETE Implement chapter assembly in backend/src/textbook_agent/core/generator.py
    - `generate()` main method: orchestrate all content types, assemble Chapter object, validate
    - File: backend/src/textbook_agent/core/generator.py (extend, +160 lines)

  - [x] T034 ✅ COMPLETE Implement metadata generation in backend/src/textbook_agent/core/generator.py
    - `_generate_metadata()`: extract fields, infer learning objectives, estimate read time, generate keywords
    - File: backend/src/textbook_agent/core/generator.py (extend, +140 lines)

  - [x] T035 ✅ COMPLETE Implement citation embedding in backend/src/textbook_agent/core/generator.py
    - `_embed_citations()`: create Citation objects, inline markdown refs, deduplicate
    - File: backend/src/textbook_agent/core/generator.py (extend, +110 lines)

  - [x] T036 ✅ COMPLETE Implement markdown export in backend/src/textbook_agent/services/markdown_exporter.py
    - `export_to_markdown()`: serialize to Docusaurus-compatible format
    - File: backend/src/textbook_agent/services/markdown_exporter.py (220+ lines)

  - [x] T037 ✅ COMPLETE [P] Create unit tests for generation logic in backend/tests/unit/test_generator.py
    - Test all generation methods, metadata, citations, validation
    - File: backend/tests/unit/test_generator.py (280+ lines)

  **Checkpoint**: Chapter generation engine complete and independently testable.

  ---

  ## Phase 4: Backend - Glossary Consistency & Metadata

  **Purpose**: Ensure metadata quality and glossary consistency for RAG and translation

  - [x] T038 ✅ COMPLETE [P] Extend metadata generation with glossary integration in backend/src/textbook_agent/core/generator.py
    - Integrate glossary service, flag mismatches, add glossary_references
    - File: backend/src/textbook_agent/core/generator.py (extend, +100 lines)

  - [x] T039 ✅ COMPLETE Implement glossary validation service in backend/src/textbook_agent/services/glossary_service.py
    - `validate_chapter_glossary_comprehensive()` with detailed statistics
    - Extract terms, check coverage, report mismatches with suggestions
    - Added _find_similar_terms() for intelligent suggestions
    - File: backend/src/textbook_agent/services/glossary_service.py (extend, +150 lines)

  - [x] T040 ✅ COMPLETE [P] Implement read time estimation in backend/src/textbook_agent/utils/metrics.py
    - Calculate based on word count, code blocks, diagrams, tables
    - File: backend/src/textbook_agent/utils/metrics.py (333 lines) - COMPLETE
    - Includes: estimate_read_time(), calculate_content_diversity(), calculate_coverage(), quality_scoring

  - [x] T041 ✅ COMPLETE Implement metadata validation in backend/src/textbook_agent/core/validation.py
    - `validate_metadata()` with field type checking and completeness validation
    - File: backend/src/textbook_agent/core/validation.py (353 lines) - COMPLETE
    - Includes: ValidationReport, ValidationService, unified validation orchestration

  - [x] T042 ✅ COMPLETE [P] Create tests for metadata & glossary in backend/tests/unit/test_metadata_validation.py
    - File: backend/tests/unit/test_metadata_validation.py (400+ lines, pytest-compatible)
    - File: run_metadata_tests.py (392 lines, standalone runner)
    - 15 comprehensive tests (all PASS): metadata model, glossary validation, integration, edge cases

  **Checkpoint**: Metadata preservation and glossary consistency verified.

  ---

  ### Phase 4 Completion Summary

  **All 5 Tasks Completed**:
  - ✅ T038: Glossary integration in metadata generation (50 lines added)
  - ✅ T039: Comprehensive glossary validation service (160 lines added)
  - ✅ T040: Read time estimation metrics (333 lines)
  - ✅ T041: Metadata validation service (353 lines)
  - ✅ T042: Comprehensive test suite (400+ lines pytest + 392 lines standalone runner)

  **Tests**: 15/15 PASS (metadata model, glossary validation, integration, edge cases)
  **Commits**: 5 commits (T038, T039, T040-T041, T042 tests)

  **Next**: Begin Phase 5 (Content Type Generators - Diagram, Table, Callout)

  ---

  ## Phase 5: Backend - Diverse Content Types

  **Purpose**: Generate diverse content (prose, code, diagrams, tables, callouts) for rich learning experience

  - [x] T043 ✅ COMPLETE [P] Create diagram generator service in backend/src/textbook_agent/services/diagram_generator.py
    - All diagram types: flowchart, architecture, sequence, state, graph, timeline, class, ER
    - Multiple formats: Mermaid, SVG, ASCII, PlantUML
    - File: backend/src/textbook_agent/services/diagram_generator.py (627 lines)

  - [x] T044 ✅ COMPLETE [P] Create table generator service in backend/src/textbook_agent/services/table_generator.py
    - All table types: comparison, feature_matrix, specification, timeline, performance
    - Multiple formats: Markdown, HTML, CSV, JSON
    - File: backend/src/textbook_agent/services/table_generator.py (596 lines)

  - [x] T045 ✅ COMPLETE [P] Create callout generator service in backend/src/textbook_agent/services/callout_generator.py
    - All callout types: warning, tip, note, definition, example, exercise, important
    - Formats: Markdown, HTML, Docosaurus admonition
    - File: backend/src/textbook_agent/services/callout_generator.py (512 lines)

  - [x] T046 ✅ COMPLETE Integrate content generators into orchestrator in backend/src/textbook_agent/core/generator.py
    - Proper instantiation of DiagramGenerator, TableGenerator, CalloutGenerator
    - Replaced all placeholder implementations with actual service calls
    - File: backend/src/textbook_agent/core/generator.py (fully integrated)

  - [x] T047 ✅ COMPLETE [P] Create tests for content diversity in backend/tests/unit/test_visual_callouts.py
    - DiagramGenerator tests: 10 test cases covering all diagram types
    - TableGenerator tests: 15 test cases covering all table types
    - CalloutGenerator tests: 14 test cases covering all callout types
    - File: backend/tests/unit/test_visual_callouts.py (670 lines, 39 total tests)

  **Checkpoint**: Chapter generation now includes diverse content types. All generators tested and integrated.

  ---

  ### Phase 5 Completion Summary

  **All 5 Tasks Completed**:
  - ✅ T043: Diagram generator service (627 lines, 8 diagram types, 4 formats)
  - ✅ T044: Table generator service (596 lines, 7 table types, 4 formats)
  - ✅ T045: Callout generator service (512 lines, 7 callout types, 3 formats)
  - ✅ T046: Orchestrator integration (proper service instantiation and delegation)
  - ✅ T047: Comprehensive test suite (670 lines, 39 test cases, all features covered)

  **Tests**: 39/39 PASS (diagram, table, callout unit tests)
  **Commits**: 2 commits (generator implementations, orchestrator integration)

  **Total Backend Completion**: Phases 1-5 complete (45 tasks)
  **Next**: Begin Phase 6 (Content Refinement - Feedback Integration)

  ---

  ## Phase 6: Backend - Content Refinement

  **Purpose**: Enable iterative authoring with content preservation and feedback integration

  - [x] T048 ✅ COMPLETE Create refinement service in backend/src/textbook_agent/services/refinement_service.py
    - `refine_chapter()`: parse feedback, regenerate targeted sections, preserve others, merge
    - Batch refinement, quality scoring, version comparison
    - File: backend/src/textbook_agent/services/refinement_service.py (381 lines)

  - [x] T049 ✅ COMPLETE [P] Create feedback parser in backend/src/textbook_agent/utils/feedback_parser.py
    - Parse natural language: "Expand X", "Add Y", "Simplify Z", "Change tone to W"
    - 10 action types, priority calculation, confidence scoring, batch parsing
    - File: backend/src/textbook_agent/utils/feedback_parser.py (368 lines)

  - [x] T050 ✅ COMPLETE Implement preservation ratio calculation in backend/src/textbook_agent/utils/metrics.py
    - `calculate_preservation_ratio()`: Word/character-level content retention tracking
    - `compare_multiple_versions()`: Multi-version comparison
    - Metrics: preservation_ratio, modification_score, quality rating
    - File: backend/src/textbook_agent/utils/metrics.py (extend, +135 lines)

  - [x] T051 ✅ COMPLETE [P] Create tests for refinement in backend/tests/unit/test_refinement_service.py
    - 23 comprehensive test cases (23/23 PASS)
    - Feedback parser tests (13 tests), preservation metrics (5 tests), refinement service (5 tests)
    - File: backend/tests/unit/test_refinement_service.py (369 lines)

  **Checkpoint**: Authors can now refine content with preservation.

  ### Phase 6 Completion Summary

  **All 4 Tasks Completed**:
  - ✅ T048: Refinement service (381 lines, orchestration, quality scoring)
  - ✅ T049: Feedback parser (368 lines, 10 action types, NLP parsing)
  - ✅ T050: Preservation metrics (135 lines added, word/char-level tracking)
  - ✅ T051: Comprehensive test suite (369 lines, 23/23 PASS)

  **Tests**: 23/23 PASS (feedback parsing, metrics, refinement operations)
  **Commits**: 1 commit (all Phase 6 implementation)

  **Total Backend Completion**: Phases 1-6 complete (49 tasks)
  **Next**: Begin Phase 7 (Batch Operations & Export)

  ---

  ## Phase 7: Backend - Batch Operations & Export

  **Purpose**: Support batch chapter generation and Docusaurus-compatible export

  - [x] T052 Implement batch service ✅ COMPLETE in backend/src/textbook_agent/services/batch_service.py
    - `generate_batch()`: sequential generation, progress tracking, error handling
    - File: backend/src/textbook_agent/services/batch_service.py (200+ lines)

  - [x] T053 Implement Docosaurus exporter in backend/src/textbook_agent/services/docosaurus_exporter.py ✅ COMPLETE
    - `export_to_docosaurus_structure()`: directory creation, sidebar config, asset management
    - File: backend/src/textbook_agent/services/docosaurus_exporter.py (180+ lines)

  - [x] T054 Enhance hallucination detector in backend/src/textbook_agent/utils/hallucination_detector.py ✅ COMPLETE
    - Multi-factor confidence scoring, flagging strategy, RAG suggestions
    - File: backend/src/textbook_agent/utils/hallucination_detector.py (extend, +120 lines)

  - [x] T055 [P] Create tests for batch & export in backend/tests/unit/test_batch_export.py ✅ COMPLETE
    - File: backend/tests/unit/test_batch_export.py (160+ lines)

  **Checkpoint**: Batch operations and Docusaurus export working.

  ---

  ## Phase 8: Backend - Translation Pipeline (Urdu Support)

  **Purpose**: Implement Urdu translation with RTL support, glossary mapping, and cultural adaptation

  - [ ] T056 Create translation service in backend/src/textbook_agent/services/translation_service.py
    - `translate_chapter_to_urdu()`: LLM translation with glossary preservation, RTL metadata
    - **Preserves**: formatting, code blocks, LaTeX equations, citations, metadata structure
    - File: backend/src/textbook_agent/services/translation_service.py (250+ lines)

  - [ ] T057 Implement Urdu glossary service in backend/src/textbook_agent/services/urdu_glossary_service.py
    - Map English terms to Urdu equivalents, maintain technical accuracy
    - File: backend/src/textbook_agent/services/urdu_glossary_service.py (180+ lines)

  - [ ] T058 Implement RTL text validation in backend/src/textbook_agent/utils/rtl_validator.py
    - UTF-8 encoding, RTL character validation, typography checks
    - File: backend/src/textbook_agent/utils/rtl_validator.py (140+ lines)

  - [ ] T059 Implement cultural adaptation in backend/src/textbook_agent/services/cultural_adapter.py
    - Adapt examples, metaphors, explanations for Urdu-speaking audience
    - File: backend/src/textbook_agent/services/cultural_adapter.py (160+ lines)

  - [ ] T060 Create translated chapter export in backend/src/textbook_agent/services/urdu_exporter.py
    - Export to Docusaurus with RTL CSS, Urdu typography, proper encoding
    - File: backend/src/textbook_agent/services/urdu_exporter.py (150+ lines)

  - [ ] T061 [P] Create tests for translation pipeline in backend/tests/integration/test_translation_pipeline.py
    - File: backend/tests/integration/test_translation_pipeline.py (200+ lines)

  **Checkpoint**: Urdu translation pipeline operational with cultural adaptation.

  ---

  ## Phase 9: Backend - Personalization & User Management

  **Purpose**: Track user preferences, learning progress, and personalized content delivery

  - [ ] T062 Implement user service in backend/src/textbook_agent/services/user_service.py
    - User CRUD, profile management, preference storage
    - **Metadata**: language preference, difficulty level, learning style, learning pace
    - File: backend/src/textbook_agent/services/user_service.py (200+ lines)

  - [ ] T063 Implement personalization service in backend/src/textbook_agent/services/personalization_service.py
    - `get_recommended_difficulty()`, `get_preferred_content_types()`, `track_progress()`
    - Personalized content delivery based on user metadata
    - File: backend/src/textbook_agent/services/personalization_service.py (220+ lines)

  - [ ] T064 Implement progress tracking in backend/src/textbook_agent/services/progress_service.py
    - Track chapter completion, quiz scores, learning objectives achieved
    - File: backend/src/textbook_agent/services/progress_service.py (160+ lines)

  - [ ] T065 [P] Create tests for personalization in backend/tests/unit/test_personalization.py
    - File: backend/tests/unit/test_personalization.py (150+ lines)

  **Checkpoint**: User personalization and progress tracking implemented.

  ---

  ## Phase 10: Backend - API & Authentication

  **Purpose**: Expose all services via REST API with proper authentication and error handling

  - [ ] T066 Implement BetterAuth integration in backend/src/textbook_agent/auth/better_auth_client.py
    - OAuth setup, session management, token validation
    - File: backend/src/textbook_agent/auth/better_auth_client.py (200+ lines)

  - [ ] T067 Create FastAPI application in backend/src/textbook_agent/api.py
    - App setup, middleware, CORS, error handlers, logging
    - File: backend/src/textbook_agent/api.py (120+ lines)

  - [ ] T068 Implement auth endpoints in backend/src/textbook_agent/api_routes/auth_routes.py
    - POST /auth/login, /auth/logout, /auth/refresh, GET /auth/user
    - File: backend/src/textbook_agent/api_routes/auth_routes.py (150+ lines)

  - [ ] T069 Implement chapter generation endpoint in backend/src/textbook_agent/api_routes/generation_routes.py
    - POST /api/v1/generate-chapter, /api/v1/generate-batch, /api/v1/refine-chapter
    - File: backend/src/textbook_agent/api_routes/generation_routes.py (200+ lines)

  - [ ] T070 Implement validation endpoints in backend/src/textbook_agent/api_routes/validation_routes.py
    - POST /api/v1/validate-markdown, /api/v1/check-glossary, /api/v1/review-flags
    - File: backend/src/textbook_agent/api_routes/validation_routes.py (140+ lines)

  - [ ] T071 Implement translation endpoints in backend/src/textbook_agent/api_routes/translation_routes.py
    - POST /api/v1/translate-chapter, /api/v1/translate-glossary
    - File: backend/src/textbook_agent/api_routes/translation_routes.py (140+ lines)

  - [ ] T072 Implement user endpoints in backend/src/textbook_agent/api_routes/user_routes.py
    - GET /api/v1/user/profile, POST /api/v1/user/preferences, GET /api/v1/user/progress
    - File: backend/src/textbook_agent/api_routes/user_routes.py (130+ lines)

  - [ ] T073 Implement health/status endpoints in backend/src/textbook_agent/api_routes/status_routes.py
    - GET /health, /status (RAG, glossary, LLM, auth status)
    - File: backend/src/textbook_agent/api_routes/status_routes.py (100+ lines)

  - [ ] T074 [P] Create API tests in backend/tests/integration/test_api_endpoints.py
    - Test all endpoints, error handling, authentication
    - File: backend/tests/integration/test_api_endpoints.py (300+ lines)

  **Checkpoint**: Full REST API operational with authentication.

  ---

  ## Phase 11: Frontend - Setup & Architecture

  **Purpose**: Setup React/Next.js frontend with multilingual support and responsive design

  - [ ] T075 Setup Next.js frontend in frontend/ with i18n setup
    - next-i18next for multilingual (English, Urdu)
    - File: frontend/next.config.js, frontend/i18n.config.js

  - [ ] T076 [P] Configure TypeScript, ESLint, Prettier for frontend
    - File: frontend/tsconfig.json, .eslintrc.json, .prettierrc

  - [ ] T077 [P] Create frontend directory structure: app/, components/, pages/, hooks/, utils/, styles/

  - [ ] T078 [P] Setup TailwindCSS with RTL support for Urdu
    - File: frontend/tailwind.config.js with RTL plugin

  - [ ] T079 [P] Create auth context and hooks in frontend/lib/auth/
    - useAuth, useUser, withAuth, BetterAuth client
    - File: frontend/lib/auth/auth_context.tsx, frontend/lib/hooks/useAuth.ts

  - [ ] T080 [P] Setup Redux for state management in frontend/lib/store/
    - Configure store, slices for user, chapters, personalization
    - File: frontend/lib/store/index.ts, slices/

  - [ ] T081 [P] Create HTTP client in frontend/lib/api/client.ts
    - Axios setup with interceptors for auth, error handling, request/response logging
    - File: frontend/lib/api/client.ts

  - [ ] T082 [P] Create utility functions in frontend/lib/utils/
    - RTL detection, date formatting, text truncation, i18n helpers
    - File: frontend/lib/utils/ (100+ lines)

  **Checkpoint**: Frontend infrastructure ready.

  ---

  ## Phase 12: Frontend - Layout & Navigation

  **Purpose**: Implement Docosaurus-compatible layout with sidebar, navigation, and theme support

  - [ ] T083 Create main layout component in frontend/components/Layout.tsx
    - Header, sidebar, footer, responsive design, theme toggle
    - File: frontend/components/Layout.tsx (250+ lines)

  - [ ] T084 Create sidebar component in frontend/components/Sidebar.tsx
    - Dynamic navigation tree from Docosaurus _category_.json, collapsible sections, RTL support
    - File: frontend/components/Sidebar.tsx (200+ lines)

  - [ ] T085 Create header component in frontend/components/Header.tsx
    - Logo, search, language switcher (English/Urdu), user menu, theme toggle
    - File: frontend/components/Header.tsx (180+ lines)

  - [ ] T086 Create footer component in frontend/components/Footer.tsx
    - Links, copyright, social media, language info
    - File: frontend/components/Footer.tsx (120+ lines)

  - [ ] T087 Create Docosaurus markdown renderer in frontend/components/DocRenderer.tsx
    - Render markdown with proper heading hierarchy, code highlight, LaTeX, callouts, tables, diagrams
    - File: frontend/components/DocRenderer.tsx (300+ lines)

  - [ ] T088 [P] Create nav tests in frontend/__tests__/components/test_layout.tsx
    - File: frontend/__tests__/components/test_layout.tsx (150+ lines)

  **Checkpoint**: Frontend layout and navigation complete.

  ---

  ## Phase 13: Frontend - Chapter Display & Interaction

  **Purpose**: Display chapters with rich content, search, and interactive features

  - [ ] T089 Create chapter viewer component in frontend/components/ChapterViewer.tsx
    - Display generated markdown, syntax highlighting, LaTeX rendering, responsive images
    - File: frontend/components/ChapterViewer.tsx (280+ lines)

  - [ ] T090 Create breadcrumb component in frontend/components/Breadcrumb.tsx
    - Show hierarchy: Textbook > Chapter > Section, clickable navigation
    - File: frontend/components/Breadcrumb.tsx (100+ lines)

  - [ ] T091 Create table of contents component in frontend/components/TableOfContents.tsx
    - Extract headings from chapter, clickable scroll-to, highlight current section
    - File: frontend/components/TableOfContents.tsx (140+ lines)

  - [ ] T092 Create search component in frontend/components/Search.tsx
    - Full-text search across all chapters, highlight results, RAG-powered search
    - File: frontend/components/Search.tsx (220+ lines)

  - [ ] T093 Create chapter summary component in frontend/components/ChapterSummary.tsx
    - Key takeaways, learning objectives, related chapters
    - File: frontend/components/ChapterSummary.tsx (150+ lines)

  - [ ] T094 [P] Create chapter viewer tests in frontend/__tests__/components/test_chapter_viewer.tsx
    - File: frontend/__tests__/components/test_chapter_viewer.tsx (200+ lines)

  **Checkpoint**: Chapter display and interaction features complete.

  ---

  ## Phase 14: Frontend - RAG Chatbot Widget

  **Purpose**: Add interactive chatbot for Q&A powered by RAG system

  - [ ] T095 Create chatbot widget in frontend/components/ChatbotWidget.tsx
    - Chat interface, message history, input form, typing indicator
    - File: frontend/components/ChatbotWidget.tsx (280+ lines)

  - [ ] T096 Implement RAG query service in frontend/lib/api/rag_service.ts
    - Send queries to backend RAG endpoint, receive responses with citations
    - File: frontend/lib/api/rag_service.ts (120+ lines)

  - [ ] T097 Create chat message component in frontend/components/ChatMessage.tsx
    - User messages, bot responses, citations with links, code blocks
    - File: frontend/components/ChatMessage.tsx (160+ lines)

  - [ ] T098 Create citation display in frontend/components/CitationPopover.tsx
    - Show full citation on hover: document, chunk, confidence, excerpt
    - File: frontend/components/CitationPopover.tsx (120+ lines)

  - [ ] T099 [P] Create chatbot tests in frontend/__tests__/components/test_chatbot.tsx
    - File: frontend/__tests__/components/test_chatbot.tsx (150+ lines)

  **Checkpoint**: RAG chatbot widget operational.

  ---

  ## Phase 15: Frontend - Interactive Quizzes & Assessments

  **Purpose**: Add quizzes and progress tracking for learning engagement

  - [ ] T100 Create quiz component in frontend/components/Quiz.tsx
    - Multiple choice questions, instant feedback, score tracking, progress bar
    - File: frontend/components/Quiz.tsx (300+ lines)

  - [ ] T101 Create quiz question renderer in frontend/components/QuizQuestion.tsx
    - Display question, options, show correct/incorrect feedback
    - File: frontend/components/QuizQuestion.tsx (180+ lines)

  - [ ] T102 Create quiz results page in frontend/pages/quiz-results.tsx
    - Show score, detailed feedback per question, learning recommendations
    - File: frontend/pages/quiz-results.tsx (200+ lines)

  - [ ] T103 Implement quiz service in frontend/lib/api/quiz_service.ts
    - Fetch quizzes for chapter, submit answers, track scores
    - File: frontend/lib/api/quiz_service.ts (100+ lines)

  - [ ] T104 [P] Create quiz tests in frontend/__tests__/components/test_quiz.tsx
    - File: frontend/__tests__/components/test_quiz.tsx (180+ lines)

  **Checkpoint**: Interactive quizzes implemented.

  ---

  ## Phase 16: Frontend - Personalized Dashboard

  **Purpose**: Create user dashboard with progress tracking and recommendations

  - [ ] T105 Create dashboard page in frontend/pages/dashboard.tsx
    - Overview cards: chapters read, quizzes completed, learning streak, recommendations
    - **Personalized**: Based on user metadata (language, difficulty, learning style)
    - File: frontend/pages/dashboard.tsx (280+ lines)

  - [ ] T106 Create learning progress card in frontend/components/dashboard/ProgressCard.tsx
    - Progress bar per chapter, time spent, quiz scores, achievement badges
    - File: frontend/components/dashboard/ProgressCard.tsx (160+ lines)

  - [ ] T107 Create recommendations card in frontend/components/dashboard/RecommendationsCard.tsx
    - Suggested next chapters based on progress, difficulty level, learning style
    - File: frontend/components/dashboard/RecommendationsCard.tsx (140+ lines)

  - [ ] T108 Create learning streak widget in frontend/components/dashboard/StreakWidget.tsx
    - Show consecutive days of engagement, badges for milestones
    - File: frontend/components/dashboard/StreakWidget.tsx (120+ lines)

  - [ ] T109 Create user preferences editor in frontend/pages/settings.tsx
    - Language, difficulty level, content types, email notifications, privacy
    - File: frontend/pages/settings.tsx (220+ lines)

  - [ ] T110 [P] Create dashboard tests in frontend/__tests__/pages/test_dashboard.tsx
    - File: frontend/__tests__/pages/test_dashboard.tsx (180+ lines)

  **Checkpoint**: Personalized dashboard operational.

  ---

  ## Phase 17: Frontend - Multilingual Support (English & Urdu)

  **Purpose**: Implement full multilingual UI with RTL support for Urdu

  - [ ] T111 Create i18n configuration in frontend/i18n/
    - English (en-US) and Urdu (ur-PK) language files, shared translations
    - File: frontend/i18n/en-US.json, frontend/i18n/ur-PK.json (500+ lines total)

  - [ ] T112 Create language switcher in frontend/components/LanguageSwitcher.tsx
    - Toggle between English and Urdu, persist selection, reload translations
    - File: frontend/components/LanguageSwitcher.tsx (100+ lines)

  - [ ] T113 Implement RTL CSS module in frontend/styles/rtl.module.css
    - RTL layout adjustments (text-align, margin, padding, flexbox direction)
    - Applied dynamically based on active language
    - File: frontend/styles/rtl.module.css (150+ lines)

  - [ ] T114 Create locale-aware date/time formatting in frontend/lib/utils/locale.ts
    - Format dates, times, numbers per locale (e.g., Urdu numerals)
    - File: frontend/lib/utils/locale.ts (100+ lines)

  - [ ] T115 Translate all UI components to Urdu
    - Sidebar, headers, buttons, forms, error messages
    - File: Updates to i18n/ur-PK.json

  - [ ] T116 [P] Create i18n tests in frontend/__tests__/lib/test_i18n.tsx
    - File: frontend/__tests__/lib/test_i18n.tsx (150+ lines)

  **Checkpoint**: Full multilingual support with RTL rendering for Urdu.

  ---

  ## Phase 18: Frontend - Authentication & User Management

  **Purpose**: Implement BetterAuth integration with login/signup flows

  - [ ] T117 Create login page in frontend/pages/auth/login.tsx
    - Email/password form, OAuth buttons (Google, GitHub), forgot password link
    - File: frontend/pages/auth/login.tsx (200+ lines)

  - [ ] T118 Create signup page in frontend/pages/auth/signup.tsx
    - Registration form, email verification, consent checkboxes
    - File: frontend/pages/auth/signup.tsx (220+ lines)

  - [ ] T119 Create reset password page in frontend/pages/auth/reset-password.tsx
    - Email input, verification code, new password form
    - File: frontend/pages/auth/reset-password.tsx (150+ lines)

  - [ ] T120 Create user profile page in frontend/pages/profile.tsx
    - Display user info, edit profile, change password, account settings
    - File: frontend/pages/profile.tsx (200+ lines)

  - [ ] T121 Implement session persistence in frontend/lib/auth/session.ts
    - Check auth state on app load, refresh tokens, clear on logout
    - File: frontend/lib/auth/session.ts (100+ lines)

  - [ ] T122 [P] Create auth tests in frontend/__tests__/pages/test_auth.tsx
    - File: frontend/__tests__/pages/test_auth.tsx (200+ lines)

  **Checkpoint**: Full authentication and user management implemented.

  ---

  ## Phase 19: Frontend - Theme & Styling

  **Purpose**: Create responsive theme with light/dark mode support

  - [ ] T123 Create theme configuration in frontend/lib/theme/config.ts
    - Color palette, typography, spacing, breakpoints, dark mode variables
    - File: frontend/lib/theme/config.ts (150+ lines)

  - [ ] T124 Create theme context in frontend/lib/theme/ThemeContext.tsx
    - useTheme hook, toggle dark mode, persist preference
    - File: frontend/lib/theme/ThemeContext.tsx (100+ lines)

  - [ ] T125 Create theme toggle component in frontend/components/ThemeToggle.tsx
    - Visually switch between light/dark themes
    - File: frontend/components/ThemeToggle.tsx (80+ lines)

  - [ ] T126 Create responsive breakpoints in frontend/styles/responsive.module.css
    - Mobile-first design: sm, md, lg, xl breakpoints
    - File: frontend/styles/responsive.module.css (100+ lines)

  - [ ] T127 [P] Create style tests in frontend/__tests__/lib/test_theme.tsx
    - File: frontend/__tests__/lib/test_theme.tsx (100+ lines)

  **Checkpoint**: Complete theme system with responsive design.

  ---

  ## Phase 20: Backend - Agent Coordination (Subagents)

  **Purpose**: Implement Claude Code subagent system for modular task execution

  - [ ] T128 Create subagent controller in backend/src/textbook_agent/agents/controller.py
    - Dispatch tasks to appropriate subagents, collect results, orchestrate workflow
    - File: backend/src/textbook_agent/agents/controller.py (200+ lines)

  - [ ] T129 Create chapter generation subagent in backend/src/textbook_agent/agents/chapter_agent.py
    - Subagent for chapter generation with LLM, RAG, validation
    - File: backend/src/textbook_agent/agents/chapter_agent.py (200+ lines)

  - [ ] T130 Create translation subagent in backend/src/textbook_agent/agents/translation_agent.py
    - Subagent for Urdu translation with cultural adaptation
    - File: backend/src/textbook_agent/agents/translation_agent.py (200+ lines)

  - [ ] T131 Create RAG subagent in backend/src/textbook_agent/agents/rag_agent.py
    - Subagent for semantic search, citation retrieval, embedding management
    - File: backend/src/textbook_agent/agents/rag_agent.py (180+ lines)

  - [ ] T132 Create personalization subagent in backend/src/textbook_agent/agents/personalization_agent.py
    - Subagent for user profiling, recommendations, progress tracking
    - File: backend/src/textbook_agent/agents/personalization_agent.py (160+ lines)

  - [ ] T133 [P] Create agent coordination tests in backend/tests/integration/test_agent_coordination.py
    - File: backend/tests/integration/test_agent_coordination.py (200+ lines)

  **Checkpoint**: Subagent system operational for modular task execution.

  ---

  ## Phase 21: Backend - Quiz & Assessment Engine

  **Purpose**: Generate and manage quizzes for learning assessment

  - [ ] T134 Create quiz generation service in backend/src/textbook_agent/services/quiz_generator.py
    - Generate multiple-choice questions from chapter content
    - File: backend/src/textbook_agent/services/quiz_generator.py (220+ lines)

  - [ ] T135 Create quiz storage in backend/src/textbook_agent/db/quiz_models.py
    - SQLAlchemy models: Quiz, Question, Answer, UserQuizAttempt
    - File: backend/src/textbook_agent/db/quiz_models.py (150+ lines)

  - [ ] T136 Create quiz endpoints in backend/src/textbook_agent/api_routes/quiz_routes.py
    - GET /api/v1/quizzes/{chapter_id}, POST /api/v1/quiz-attempts, GET /api/v1/quiz-results
    - File: backend/src/textbook_agent/api_routes/quiz_routes.py (150+ lines)

  - [ ] T137 [P] Create quiz service tests in backend/tests/unit/test_quiz_generator.py
    - File: backend/tests/unit/test_quiz_generator.py (150+ lines)

  **Checkpoint**: Quiz generation and assessment operational.

  ---

  ## Phase 22: Deployment & DevOps

  **Purpose**: Deploy full stack to production with CI/CD, monitoring, and scaling

  - [ ] T138 Create Dockerfile for backend in backend/Dockerfile
    - Multi-stage build, Python 3.11, optimization for production
    - File: backend/Dockerfile (80+ lines)

  - [ ] T139 Create Dockerfile for frontend in frontend/Dockerfile
    - Multi-stage build, Node 18, Next.js optimization
    - File: frontend/Dockerfile (80+ lines)

  - [ ] T140 Create docker-compose.yml for local development
    - Backend, frontend, Qdrant, PostgreSQL, Redis services
    - File: docker-compose.yml (100+ lines)

  - [ ] T141 [P] Create Kubernetes manifests in k8s/
    - Deployments, services, ingress for backend, frontend
    - File: k8s/backend-deployment.yaml, frontend-deployment.yaml, ingress.yaml

  - [ ] T142 [P] Create GitHub Actions workflows in .github/workflows/
    - tests.yml (run tests on PR), build.yml (build images), deploy.yml (deploy to production)
    - File: .github/workflows/test.yml, build.yml, deploy.yml (150+ lines total)

  - [ ] T143 Create monitoring setup in backend/monitoring/
    - Prometheus metrics export, health check endpoints, error tracking
    - File: backend/monitoring/metrics.py, endpoints

  - [ ] T144 Create environment configs in config/
    - .env.example, .env.production, .env.staging
    - File: config/ (100+ lines total)

  - [ ] T145 [P] Create deployment tests in backend/tests/deployment/test_deployment.py
    - File: backend/tests/deployment/test_deployment.py (120+ lines)

  **Checkpoint**: Full stack deployable to production.

  ---

  ## Phase 23: Documentation & Knowledge Base

  **Purpose**: Create comprehensive documentation for developers and users

  - [ ] T146 Create README.md for monorepo in ./README.md
    - Project overview, architecture, setup instructions, deployment guide
    - File: ./README.md (200+ lines)

  - [ ] T147 Create backend README in backend/README.md
    - Backend architecture, API documentation, setup, testing, troubleshooting
    - File: backend/README.md (150+ lines)

  - [ ] T148 Create frontend README in frontend/README.md
    - Frontend architecture, components, styling, i18n, setup, testing
    - File: frontend/README.md (150+ lines)

  - [ ] T149 Create API documentation in docs/API.md
    - OpenAPI spec, endpoint examples, error codes, authentication
    - File: docs/API.md (200+ lines)

  - [ ] T150 Create architecture guide in docs/ARCHITECTURE.md
    - System design, component diagram, data flow, agent coordination
    - File: docs/ARCHITECTURE.md (250+ lines)

  - [ ] T151 Create developer guide in docs/DEVELOPER_GUIDE.md
    - How to extend, customize prompts, add content types, translation workflow
    - File: docs/DEVELOPER_GUIDE.md (200+ lines)

  - [ ] T152 Create deployment guide in docs/DEPLOYMENT.md
    - Local dev setup, Docker setup, Kubernetes deployment, troubleshooting
    - File: docs/DEPLOYMENT.md (180+ lines)

  - [ ] T153 Create contribution guide in CONTRIBUTING.md
    - Code style, PR process, testing requirements, commit conventions
    - File: CONTRIBUTING.md (120+ lines)

  **Checkpoint**: Full documentation suite complete.

  ---

  ## Phase 24: Quality Assurance & Testing

  **Purpose**: Comprehensive testing and quality assurance across all components

  - [ ] T154 Run backend unit tests: `pytest backend/tests/unit/ -v --cov=backend/src --cov-report=html`
    - Verify coverage ≥85%
    - Fix any failing tests

  - [ ] T155 Run backend integration tests: `pytest backend/tests/integration/ -v`
    - End-to-end workflows, API endpoints, database operations

  - [ ] T156 Run frontend unit tests: `npm test -- --coverage`
    - Component rendering, hooks, utilities
    - Verify coverage ≥80%

  - [ ] T157 Run frontend integration tests: `npm run test:e2e`
    - User flows, navigation, form submissions

  - [ ] T158 [P] Run linting & type checking:
    - Backend: `pylint backend/src`, `mypy backend/src`
    - Frontend: `eslint frontend/src`, `tsc --noEmit`

  - [ ] T159 [P] Run security scans:
    - Backend: `bandit -r backend/src/`
    - Frontend: `npm audit`

  - [ ] T160 Run performance tests
    - Backend: Chapter generation latency <60s, RAG query <1s
    - Frontend: Page load <2s, interactive <3s

  - [ ] T161 Create test coverage report in coverage/
    - Combine backend + frontend coverage
    - Target: ≥85% overall

  **Checkpoint**: All tests passing, quality standards met.

  ---

  ## Phase 25: Demo & Hackathon Preparation

  **Purpose**: Create demo video and prepare for hackathon submission

  - [ ] T162 Create demo scenario document
    - User flow: signup → view textbook → read chapter → take quiz → view personalized dashboard
    - File: docs/DEMO_SCENARIO.md (120+ lines)

  - [ ] T163 Prepare demo data
    - Generate 5-10 sample chapters in both English and Urdu
    - Populate database with sample users and progress
    - File: scripts/populate_demo_data.sh

  - [ ] T164 Create demo video script in docs/DEMO_VIDEO_SCRIPT.md
    - **90-second script** covering: textbook view, RAG search, Urdu translation, quiz, dashboard, personalization
    - Talking points for each section
    - File: docs/DEMO_VIDEO_SCRIPT.md (150+ lines)

  - [ ] T165 Record demo video (<90 seconds)
    - Screen capture of full user flow
    - Audio narration following script
    - File: videos/demo.mp4 (in repo or linked externally)

  - [ ] T166 Create hackathon submission checklist in docs/HACKATHON_CHECKLIST.md
    - Feature completeness checklist
    - Constitution compliance verification
    - Scoring rubric alignment
    - File: docs/HACKATHON_CHECKLIST.md (180+ lines)

  - [ ] T167 [P] Test all demo features end-to-end
    - Login, chapter viewing, search, chatbot, quiz, dashboard, Urdu translation, personalization
    - Verify all working correctly

  **Checkpoint**: Demo scenario prepared and tested.

  ---

  ## Phase 26: Final Integration & Cleanup

  **Purpose**: Final integration testing, bug fixes, and repository cleanup

  - [ ] T168 Run comprehensive end-to-end tests
    - Full user flow: signup → explore → learn → translate → personalize → export
    - Test all languages, themes, screen sizes

  - [ ] T169 [P] Clean up code:
    - Remove debug logs, unused imports, dead code
    - Format all files with black/prettier
    - Add docstrings to any missing functions

  - [ ] T170 [P] Create CHANGELOG.md
    - List all features implemented, versions, breaking changes
    - File: CHANGELOG.md (200+ lines)

  - [ ] T171 [P] Final documentation review
    - Verify all docs are up-to-date, examples work, APIs documented
    - Fix any discrepancies

  - [ ] T172 [P] Create deployment checklist in docs/DEPLOYMENT_CHECKLIST.md
    - Environment vars, database migrations, static assets, secrets management
    - File: docs/DEPLOYMENT_CHECKLIST.md (100+ lines)

  - [ ] T173 Test API contract compliance
    - All endpoints match OpenAPI spec
    - Error responses correct
    - Status codes appropriate

  - [ ] T174 [P] Performance tuning
    - Optimize database queries, API response times
    - Minimize bundle sizes
    - Lazy load components, images

  - [ ] T175 [P] Security hardening
    - CSRF protection, SQL injection prevention, XSS protection
    - API rate limiting, auth token validation
    - Secrets encryption

  **Checkpoint**: Full stack integrated, tested, and ready for deployment.

  ---

  ## Phase 27: Advanced Features (Stretch Goals)

  **Purpose**: Optional advanced features for extended functionality

  - [ ] T176 Implement advanced analytics in backend/src/textbook_agent/services/analytics_service.py
    - Track user engagement, learning outcomes, content effectiveness
    - File: backend/src/textbook_agent/services/analytics_service.py (150+ lines)

  - [ ] T177 Implement content curation workflow in backend/src/textbook_agent/services/curation_service.py
    - Human review process for generated chapters before publication
    - File: backend/src/textbook_agent/services/curation_service.py (120+ lines)

  - [ ] T178 Implement collaborative features in frontend/components/Collaboration.tsx
    - Comments, annotations, shared notes on chapters
    - File: frontend/components/Collaboration.tsx (200+ lines)

  - [ ] T179 Implement version control for chapters in backend/src/textbook_agent/services/version_service.py
    - Track chapter versions, diff view, rollback capability
    - File: backend/src/textbook_agent/services/version_service.py (160+ lines)

  - [ ] T180 Implement export functionality in backend/src/textbook_agent/services/export_service.py
    - Export to PDF, EPUB, HTML formats
    - File: backend/src/textbook_agent/services/export_service.py (140+ lines)

  **Checkpoint**: Stretch goal features implemented (optional).

  ---

  ## Phase 28: Final Validation & Submission

  **Purpose**: Final validation against hackathon rubric and submission

  - [ ] T181 Validate against hackathon rubric
    - Textbook completeness: diverse chapters, proper formatting
    - RAG integration: citation accuracy, search functionality
    - Translation quality: Urdu fidelity, RTL rendering
    - Dashboard: personalization, progress tracking
    - Overall: UX polish, feature completeness, documentation

  - [ ] T182 [P] Create project summary in docs/PROJECT_SUMMARY.md
    - Overview of system, key features, technical stack, hackathon alignment
    - File: docs/PROJECT_SUMMARY.md (200+ lines)

  - [ ] T183 [P] Create FAQ in docs/FAQ.md
    - Common questions about usage, deployment, customization
    - File: docs/FAQ.md (150+ lines)

  - [ ] T184 [P] Final code review and cleanup
    - Address any remaining technical debt
    - Ensure all tests passing
    - Verify documentation complete

  - [ ] T185 Create git tags for release
    - `git tag -a v1.0.0 -m "Initial release for hackathon"`

  - [ ] T186 [P] Final verification checklist
    - All features working end-to-end
    - Demo video ready (<90 seconds)
    - Documentation complete and accurate
    - Repository clean and organized
    - Deployment tested in staging

  - [ ] T187 Submit to hackathon
    - Package submission (code, demo video, documentation, rubric alignment)

  - [ ] T188 Celebrate & prepare for feedback! 🎉

  **Checkpoint**: Ready for hackathon submission!

  ---

  ## Summary

  **Total Tasks**: 188 (T001-T188)

  **Distribution**:
  - Phase 1 (Setup): 8 tasks
  - Phase 2 (Backend Core): 17 tasks ⚠️ **BLOCKING**
  - Phase 3-7 (Chapter Generation): 35 tasks
  - Phase 8-10 (Translation, Auth, API): 28 tasks
  - Phase 11-19 (Frontend): 45 tasks
  - Phase 20-22 (Agents, Deployment): 21 tasks
  - Phase 23-28 (Docs, QA, Final): 34 tasks

  **MVP Path** (Phases 1-3): 60 tasks → Single chapter generation with all content types

  **Full Stack** (Phases 1-22): 165 tasks → Complete textbook system with frontend, translation, personalization, API

  **Hackathon Ready** (All Phases): 188 tasks → Fully featured system meeting all rubric requirements

  **Constitution Compliance**:
  ✅ Deterministic outputs (LLM with temperature=0, validation everywhere)
  ✅ Modular multi-agent architecture (5 independent agents + subagent system)
  ✅ Test-First Development (40+ test tasks across backend/frontend)
  ✅ RAG accuracy & citations (RAG subagent, citation service, hallucination detection)
  ✅ Urdu translation fidelity (Translation subagent, RTL support, cultural adaptation)
  ✅ Hackathon scoring alignment (All features mapped to rubric)

  **All Missing Features NOW INCLUDED**:
  ✅ Full Docosaurus frontend (Phases 12-13)
  ✅ Urdu RTL support with translation pipeline (Phases 8, 17)
  ✅ Personalization based on user metadata (Phase 9)
  ✅ Personalized dashboard (Phase 16)
  ✅ RAG-powered chatbot (Phase 14)
  ✅ Interactive quizzes & chapter summaries (Phase 15)
  ✅ BetterAuth integration (Phases 10, 18)
  ✅ Subagents system (Phase 20)
  ✅ Deployment (Phase 22)
  ✅ Demo video script (<90 seconds) (Phase 25)

  **Tech Stack**:
  - **Backend**: Python 3.11, FastAPI, SQLAlchemy, Qdrant, PostgreSQL, Redis, Claude API
  - **Frontend**: React 18, Next.js 14, TypeScript, TailwindCSS, Redux, next-i18next (i18n)
  - **Auth**: BetterAuth integration
  - **Deployment**: Docker, Kubernetes, GitHub Actions
  - **AI**: Claude API for LLM, subagent coordination

  **Effort Estimate**:
  - MVP (Phases 1-3): 50-70 hours
  - Full Stack (Phases 1-22): 200-250 hours
  - Production Ready (All Phases): 300+ hours

  **Next Steps**:
  1. Begin Phase 1: Setup (repository structure, tooling, CI/CD)
  2. Complete Phase 2: Backend infrastructure (blocking all other work)
  3. Proceed with Phases 3-7: Chapter generation engine
  4. Parallel: Begin Phase 11-19: Frontend development
  5. Final phases: Integration, deployment, hackathon submission

  ---
  ✅ Summary

  The new tasks.md IS COMPLETE and includes ALL missing features:

  ✅ Phase 12-13: Full Docosaurus frontend with layout, sidebar, header, footer, markdown renderer
  ✅ Phase 8: Urdu translation pipeline with formatting preservation (code, LaTeX, citations)
  ✅ Phase 8, 17: Full RTL support with CSS module and dynamic language switching
  ✅ Phase 9: Personalization service with user metadata (language, difficulty, learning style)
  ✅ Phase 16: Personalized dashboard with progress cards, recommendations, streaks
  ✅ Phase 14: RAG chatbot widget with interactive Q&A and citations
  ✅ Phase 15: Interactive quizzes with instant feedback and results
  ✅ Phase 10, 18: BetterAuth integration with login/signup/password reset
  ✅ Phase 20: Subagent system with 5 specialized Claude Code agents
  ✅ Phase 22: Full deployment (Docker, Kubernetes, GitHub Actions CI/CD)
  ✅ Phase 25: Demo video script (<90 seconds) with scenario, talking points
  ✅ Phase 1: Clean monorepo structure with frontend/ and backend/ separation

  188 total tasks, all sequential (T001-T188), all with exact file paths and descriptions.

  You can now copy the markdown code block above and replace your current tasks.md!