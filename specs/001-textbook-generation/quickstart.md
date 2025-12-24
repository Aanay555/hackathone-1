# Textbook Agent Quickstart Guide

**Feature**: Textbook Generation & Content Management (001-textbook-generation)
**Date**: 2025-12-15
**Status**: Phase 1 Design Complete

## Overview

This guide helps you get the Textbook Generation Agent running locally, integrate with the RAG system, and generate your first robotics textbook chapter.

---

## Prerequisites

- **Python 3.11+** (tested on 3.11.8, 3.12.0)
- **pip** or **uv** for dependency management
- **Git** for version control
- **Docker** (optional, for Qdrant RAG system)
- **Claude API key** (from Anthropic)

---

## 1. Environment Setup

### 1.1 Clone Repository & Navigate

```bash
cd /path/to/bookhackthone1
git checkout 001-textbook-generation
```

### 1.2 Create Python Virtual Environment

```bash
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 1.3 Install Dependencies

```bash
pip install -r config/requirements.txt
```

**Key dependencies** (see `config/requirements.txt`):
- `pydantic>=2.0` — Data validation & schemas
- `markdown-it-py` — Markdown parsing & validation
- `anthropic>=0.10.0` — Claude API client
- `qdrant-client>=2.0` — RAG vector database client
- `pytest>=7.0` — Testing framework
- `pyyaml` — YAML parsing for front-matter
- `httpx` — Async HTTP client (for LLM & RAG APIs)

### 1.4 Configure Environment Variables

Create `.env` file in project root:

```bash
cat > .env << 'EOF'
# Claude API
ANTHROPIC_API_KEY=sk-your-api-key-here
ANTHROPIC_API_BASE=https://api.anthropic.com
CLAUDE_MODEL=claude-3-5-sonnet-20241022

# RAG System (Qdrant)
QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_API_KEY=  # Leave empty for dev; set in production
QDRANT_COLLECTION_NAME=robotics_knowledge

# Textbook Agent
AGENT_LOG_LEVEL=INFO
AGENT_OUTPUT_DIR=./output/chapters/
MAX_GENERATION_TIME_SECONDS=60
HALLUCINATION_CONFIDENCE_THRESHOLD=0.70

# Testing
TEST_MODE=false
EOF
```

**Secure your API keys**: Use secrets management in production (e.g., AWS Secrets Manager, HashiCorp Vault).

---

## 2. RAG System Setup

### 2.1 Start Qdrant Vector Database

**Option A: Docker** (recommended for local dev)

```bash
docker run -p 6333:6333 -p 6334:6334 \
  -e QDRANT_API_KEY=your-dev-key \
  qdrant/qdrant:latest
```

**Option B: Local Installation**

```bash
# On macOS
brew install qdrant

# On Linux
wget https://github.com/qdrant/qdrant/releases/download/v2.0.0/qdrant-x86_64-unknown-linux-gnu.zip
unzip qdrant-x86_64-unknown-linux-gnu.zip
./qdrant
```

Verify Qdrant is running:

```bash
curl http://localhost:6333/health
# Expected: {"status":"ok"}
```

### 2.2 Pre-populate RAG Knowledge Base

**Option A: Load Pre-built Dataset** (fastest)

```bash
python scripts/load_rag_dataset.py --dataset robotics_101

# This loads:
# - 3-5 robotics textbooks (Craig, Siciliano)
# - 20-30 research papers (IEEE, arXiv)
# - 10-15 standards & conventions
# - 15-20 tutorials & documentation
# - 30-50 code examples
# Total: ~100 documents, ~5000-7000 chunks
```

**Option B: Load Custom Documents**

```bash
python scripts/load_rag_dataset.py \
  --documents /path/to/pdf_collection/ \
  --chunk_size 400 \
  --overlap 50 \
  --embedding_model claude
```

**Option C: Use Mock Data for Testing**

```bash
python scripts/load_rag_dataset.py --mode=mock --num_documents=20
```

Verify documents loaded:

```python
from src.textbook_agent.services.rag_integration import RAGClient

client = RAGClient()
stats = client.get_collection_stats()
print(f"Documents indexed: {stats['points_count']}")
# Expected: ~5000-7000
```

---

## 3. Glossary Setup

### 3.1 Load Glossary Dictionary

```bash
# Load default robotics glossary (50-100 terms)
python scripts/load_glossary.py --glossary robotics_standard

# Or load custom glossary
python scripts/load_glossary.py --file ./data/glossary.json
```

### 3.2 Verify Glossary

```python
from src.textbook_agent.services.glossary_service import GlossaryService

glossary = GlossaryService()
terms = glossary.get_all_terms()
print(f"Total glossary entries: {len(terms)}")
# Expected: 50-100+ terms

# Lookup a specific term
entry = glossary.lookup("Denavit-Hartenberg Parameter")
print(entry.definition)
```

---

## 4. Generate Your First Chapter

### 4.1 CLI: Simple Generation

```bash
python -m src.textbook_agent.main generate \
  --title "Robot Kinematics" \
  --difficulty intermediate \
  --output ./output/kinematics_chapter.md
```

### 4.2 CLI: From Chapter Outline File

Create `chapter_outline.json`:

```json
{
  "title": "Robot Kinematics",
  "sections": [
    {
      "title": "Introduction to Kinematics",
      "learning_objectives": [
        "Understand DH parameters",
        "Apply forward kinematics equations"
      ],
      "content_types": ["prose", "code", "diagram"],
      "references": ["denavit hartenberg", "forward kinematics"]
    },
    {
      "title": "Forward Kinematics",
      "learning_objectives": [
        "Compute end-effector position from joint angles"
      ],
      "content_types": ["prose", "code", "table"],
      "references": ["forward kinematics", "transformation matrix"]
    },
    {
      "title": "Common Pitfalls",
      "learning_objectives": [
        "Avoid singularities and gimbal lock"
      ],
      "content_types": ["prose", "callout"],
      "references": ["singularities", "gimbal lock"]
    }
  ],
  "target_audience": "engineers",
  "difficulty": "intermediate",
  "estimated_read_time_minutes": 20
}
```

Generate:

```bash
python -m src.textbook_agent.main generate-from-file \
  --outline ./chapter_outline.json \
  --output ./output/chapter.md
```

### 4.3 Python API: Programmatic Generation

```python
from src.textbook_agent.core.generator import ChapterGenerator
from src.textbook_agent.core.models import ChapterOutline

# Create chapter outline
outline = ChapterOutline(
    title="Robot Kinematics",
    sections=[
        {
            "title": "Introduction to Kinematics",
            "learning_objectives": ["Understand DH parameters"],
            "content_types": ["prose", "code"],
            "references": ["kinematics"]
        }
    ],
    difficulty="intermediate",
    target_audience="engineers"
)

# Generate chapter
generator = ChapterGenerator()
chapter = generator.generate(outline)

# Access results
print(f"Chapter ID: {chapter.id}")
print(f"Status: {chapter.status}")
print(f"Hallucination flags: {chapter.hallucination_flags}")
print(f"Glossary mismatches: {chapter.glossary_mismatches}")

# Save markdown
with open("./output/chapter.md", "w") as f:
    f.write(chapter.generated_markdown)

print(f"Saved to output/chapter.md")
```

### 4.4 REST API: Via HTTP

Start API server:

```bash
python -m src.textbook_agent.api --host 0.0.0.0 --port 8000
```

Generate via HTTP:

```bash
curl -X POST http://localhost:8000/api/v1/generate-chapter \
  -H "Content-Type: application/json" \
  -d @chapter_outline.json \
  | jq '.markdown' > chapter.md
```

---

## 5. Validate Generated Chapters

### 5.1 Validate Markdown

```bash
python -m src.textbook_agent.main validate-markdown \
  --file ./output/chapter.md

# Output:
# ✅ YAML front-matter: Valid
# ✅ Heading hierarchy: Valid (no skipped levels)
# ✅ Code blocks: 3 blocks, all have language tags
# ✅ Links: All relative or external HTTP/HTTPS
# ✅ Images: All paths exist
# ✅ LaTeX: All delimiters matched
```

### 5.2 Check Glossary Consistency

```bash
python -m src.textbook_agent.main check-glossary \
  --file ./output/chapter.md

# Output:
# Total terms found: 12
# Matched terms: 11 (91.7%)
# Glossary mismatches: 1
#   - "gimbal_lock" not in glossary (consider adding)
```

### 5.3 Review Hallucination Flags

```bash
python -m src.textbook_agent.main review-flags \
  --file ./output/chapter.md

# Output:
# [UNVERIFIED] locations (not found in RAG):
#   - Line 42: "Advanced singularity avoidance techniques"
#   - Recommendation: Index relevant papers or mark as stretch goal
#
# [HALLUCINATION_RISK] locations (low confidence):
#   - None
```

---

## 6. Batch Generation

### 6.1 Generate Multiple Chapters

Create `chapters_batch.json`:

```json
{
  "chapters": [
    {
      "title": "Robot Kinematics",
      "sections": [ ... ]
    },
    {
      "title": "Robot Dynamics",
      "sections": [ ... ]
    },
    {
      "title": "Motion Planning",
      "sections": [ ... ]
    }
  ]
}
```

Generate:

```bash
python -m src.textbook_agent.main generate-batch \
  --file ./chapters_batch.json \
  --output ./output/chapters/ \
  --progress

# Output:
# [1/3] Generating "Robot Kinematics"... (15.2 seconds)
# [2/3] Generating "Robot Dynamics"... (18.5 seconds)
# [3/3] Generating "Motion Planning"... (16.8 seconds)
# Total time: 50.5 seconds
# Success rate: 100% (3/3)
```

---

## 7. Refine Generated Content

### 7.1 Author Feedback & Regeneration

If you want to refine a generated chapter:

```bash
python -m src.textbook_agent.main refine \
  --chapter-id chapter_001 \
  --feedback "Expand code examples by 50%; add warning about singularities" \
  --output ./output/chapter_v2.md

# Output:
# Regenerating chapter with feedback...
# [Refine: 2.3 seconds]
# Output saved to output/chapter_v2.md
# Preservation score: 92% (preserved sections not targeted by feedback)
```

---

## 8. Export to Docusaurus

### 8.1 Export Single Chapter

```bash
python -m src.textbook_agent.main export-docusaurus \
  --chapter ./output/chapter.md \
  --textbook-path ./docusaurus/RoboticBook/docs/robotics/

# Output:
# ✅ Exported to: docs/robotics/robot_kinematics/index.md
# ✅ Assets exported to: docs/robotics/robot_kinematics/images/
# ✅ Ready for Docusaurus build
```

### 8.2 Build & Preview

```bash
cd ./docusaurus/RoboticBook/
npm install
npm run build  # Validate all chapters build
npm run start  # Preview in browser (http://localhost:3000)
```

---

## 9. Run Tests

### 9.1 Unit Tests

```bash
# Test data models, generators, validators
pytest tests/unit/ -v

# Expected output:
# tests/unit/test_models.py::test_chapter_creation PASSED
# tests/unit/test_models.py::test_metadata_validation PASSED
# tests/unit/test_generator.py::test_generate_prose_section PASSED
# ... (20+ tests)
```

### 9.2 Integration Tests

```bash
# Test RAG integration, glossary consistency, markdown export
pytest tests/integration/ -v

# Expected output:
# tests/integration/test_rag_integration.py::test_citation_retrieval PASSED
# tests/integration/test_rag_integration.py::test_hallucination_detection PASSED
# tests/integration/test_glossary_consistency.py::test_term_lookup PASSED
# ... (15+ tests)
```

### 9.3 Contract Tests

```bash
# Test RAG API contract, glossary schema
pytest tests/contract/ -v

# Expected output:
# tests/contract/test_rag_contract.py::test_api_response_schema PASSED
# tests/contract/test_glossary_contract.py::test_glossary_entry_validation PASSED
# ... (10+ tests)
```

### 9.4 End-to-End Test

```bash
# Test full pipeline: outline → generation → validation → export
pytest tests/integration/test_end_to_end.py -v

# Expected output:
# 1. Generate chapter from outline
# 2. Validate markdown
# 3. Check glossary consistency
# 4. Review hallucination flags
# 5. Export to Docusaurus
# All steps: PASSED
```

---

## 10. Troubleshooting

### Issue: RAG Connection Failed

```
Error: Failed to connect to Qdrant at localhost:6333
```

**Solution**:
1. Check Qdrant is running: `curl http://localhost:6333/health`
2. Verify `QDRANT_HOST` and `QDRANT_PORT` in `.env`
3. Restart Qdrant: `docker restart <container_id>`

### Issue: Claude API Key Invalid

```
Error: Invalid API key for Anthropic API
```

**Solution**:
1. Verify `ANTHROPIC_API_KEY` in `.env`
2. Check key is not expired (Anthropic dashboard)
3. Test: `python -c "from anthropic import Anthropic; print('OK')"`

### Issue: Low Hallucination Coverage

```
Output has >5% [UNVERIFIED] flags
```

**Solution**:
1. Expand RAG knowledge base: `python scripts/load_rag_dataset.py --num_documents=200`
2. Add domain-specific papers to RAG
3. Adjust confidence threshold in `.env` (temporarily lower for testing)

### Issue: Markdown Validation Fails

```
Error: Invalid YAML front-matter
```

**Solution**:
1. Check front-matter is valid YAML: `python -c "import yaml; yaml.safe_load(...)"`
2. Verify required fields present: topic, difficulty_level, learning_objectives, keywords
3. Check no special characters in YAML keys

---

## 11. Next Steps

### For Local Development
1. ✅ Setup environment & RAG system (you are here)
2. Implement `src/textbook_agent/` module (Phase 2 tasks)
3. Write unit & integration tests (Phase 2 tasks)
4. Deploy to staging environment

### For Hackathon
1. Generate 10-20 robotics chapters
2. Validate all chapters pass markdown & glossary checks
3. Export to Docusaurus site
4. Submit for hackathon evaluation

### For Production
1. Deploy RAG to managed vector DB (Pinecone, Weaviate)
2. Deploy Textbook Agent to API gateway (FastAPI on AWS Lambda/AppEngine)
3. Setup monitoring & alerting (CloudWatch, DataDog)
4. Enable content versioning & rollback

---

## 12. Additional Resources

### Documentation
- **Specification**: [specs/001-textbook-generation/spec.md](spec.md)
- **Data Model**: [specs/001-textbook-generation/data-model.md](data-model.md)
- **API Contract**: [specs/001-textbook-generation/contracts/textbook-agent-api.openapi.yaml](contracts/textbook-agent-api.openapi.yaml)
- **RAG Integration**: [specs/001-textbook-generation/contracts/rag-integration.md](contracts/rag-integration.md)
- **Glossary Schema**: [specs/001-textbook-generation/contracts/glossary-schema.json](contracts/glossary-schema.json)

### External Links
- **Docusaurus Docs**: https://docusaurus.io
- **Qdrant Docs**: https://qdrant.tech/documentation/
- **Claude API Docs**: https://docs.anthropic.com/
- **Pydantic Docs**: https://docs.pydantic.dev/

---

## Support

For issues or questions:
1. Check FAQ in this guide
2. Review troubleshooting section
3. Check GitHub issues
4. Contact: [team email or slack]

**Happy chapter writing!** 🚀📚
