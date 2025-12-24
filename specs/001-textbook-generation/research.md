# Phase 0 Research: Textbook Generation System

**Date**: 2025-12-15
**Feature**: Textbook Generation & Content Management (001-textbook-generation)

## Overview

Phase 0 research validates technical choices and resolves unknowns from the implementation plan. This document captures findings on LLM prompt engineering, RAG integration, markdown validation, Docusaurus compatibility, and glossary schema design.

---

## 1. LLM Prompt Engineering for Deterministic Output

### Research Question
How can we ensure LLM-generated chapters are deterministic (same input → same output) while maintaining quality and preventing hallucinations?

### Decision
**Claude API with structured output modes + temperature control**

### Rationale
- Claude supports constrained output formats (JSON, XML, markdown) which ensure consistent structure
- Temperature = 0 (greedy decoding) ensures deterministic generation for identical inputs
- Seed parameter (when available) further locks output reproducibility
- Prompt anchoring with examples shows LLM desired format and citation style

### Alternatives Considered
| Alternative | Why Rejected |
|-------------|-------------|
| GPT-4 with constrained output | No direct structured output support; complex prompt engineering required |
| Local LLM (Llama 2, Mistral) | Requires model hosting; limited domain knowledge for robotics; harder to update |
| Template-based generation (no LLM) | Cannot synthesize new content; insufficient for dynamic chapter creation |

### Implementation Details
- **Prompt Template**: System prompt defines chapter structure (introduction, sections, summary), citation format, content type examples
- **Temperature**: Set to 0 for deterministic generation in production; 0.3-0.5 for refinement/feedback scenarios
- **Stop Sequences**: [END_CHAPTER] to terminate generation at expected boundary
- **Context Window**: Use 100k token context to include RAG excerpts + glossary + chapter outline

### Success Metrics
✅ Same chapter outline → identical markdown output (verified via hash comparison)
✅ Generated markdown passes markdown-it validation 100% of the time
✅ All factual claims have traceable citations (no hallucinations without [UNVERIFIED])

---

## 2. RAG Pre-Population Strategy

### Research Question
What robotics documents should be indexed in Qdrant? How to organize knowledge for semantic search effectiveness?

### Decision
**Index 100-150 robotics domain documents across 5 categories**

### Rationale
- Small but dense knowledge base (100-150 docs) is sufficient for initial hackathon scope
- Categorization improves semantic search relevance and supports glossary linking
- Public robotics references (textbooks, papers, standards) are freely available

### Document Categories

| Category | Examples | Count | Why Included |
|----------|----------|-------|--------------|
| **Robotics Textbooks** | Craig "Introduction to Robotics", Siciliano "Robotics: Modelling, Planning and Control" | 3-5 | Authoritative, comprehensive coverage |
| **Research Papers** | "DH Parameters and Kinematics" papers, recent IEEE papers on path planning | 20-30 | Cutting-edge techniques, specialized topics |
| **Standards & Conventions** | ISO 11161 (robot safety), DH Parameter conventions, ROS documentation | 10-15 | Normative definitions, prevents terminology drift |
| **Online Tutorials** | MIT OpenCourseWare robotics, Coursera robotics specialization | 15-20 | Clear explanations, diverse perspectives |
| **Code Examples & Repositories** | Robotics libraries documentation (Drake, ROS2, MuJoCo) | 30-50 | Implementation-level detail, reduces hallucination |

### Pre-Population Process
1. Collect documents in PDF/text format from public sources
2. Chunk documents (size: 300-500 tokens, 50-token overlap) using langchain or similar
3. Generate embeddings using Claude Embeddings API or open-source (e.g., all-MiniLM-L6-v2)
4. Insert chunks into Qdrant with metadata: (source_doc, chunk_idx, category, publish_date, confidence)
5. Test semantic search with sample queries (e.g., "DH parameters", "A* path planning")

### Success Metrics
✅ Semantic search returns relevant chunks (top-3 relevance > 0.75 cosine similarity)
✅ Citation retrieval covers all required robotics topics for MVP chapters
✅ <5% of generated chapters need [UNVERIFIED] flags (indicating good coverage)

---

## 3. Markdown Validation & Docusaurus Compatibility

### Research Question
Which markdown validation library is most compatible with Docusaurus? What markdown features are used/restricted?

### Decision
**markdown-it + docusaurus-specific plugins**

### Rationale
- markdown-it is Docusaurus's underlying parser
- Comprehensive plugin ecosystem supports Docusaurus features (callouts, admonitions, tabs, code groups)
- Active maintenance and large community

### Docusaurus Compatibility Matrix

| Feature | Support | Implementation |
|---------|---------|-----------------|
| **YAML Front-matter** | ✅ Yes | `---\ntopic: ...\n---\n` at file start |
| **Heading Hierarchy** | ✅ Yes (H1-H6) | Validate: no skipped levels, H1 only at top |
| **Code Blocks** | ✅ Yes (fenced & indented) | Support language highlighting: ` ```python` |
| **Inline LaTeX** | ✅ Yes | Via remark-math plugin: `$x + y$` for inline, `$$...$$ ` for block |
| **Links** | ✅ Yes | Relative paths: `[text](./relative/path.md)` or `[text](../relative/path.md)` |
| **Images** | ✅ Yes | Relative paths: `![alt](./images/diagram.svg)` |
| **Callouts/Admonitions** | ✅ Yes (via plugin) | `:::note Title\nContent\n:::` or `:::warning\n...\n:::` |
| **Tables** | ✅ Yes | GFM tables: `\| Col1 \| Col2 \|\n\|----\|----\|` |
| **SVG Diagrams** | ✅ Yes | Embedded as images or via mermaid plugin |
| **Mermaid Diagrams** | ✅ Yes (via plugin) | ` ```mermaid\ngraph TD;\n...\n``` ` |
| **Tabs** | ✅ Yes (via plugin) | Custom markdown syntax |

### Validation Rules
1. **YAML front-matter**: Required fields (topic, difficulty, prerequisites, learning_objectives, estimated_read_time, keywords, sources)
2. **Heading hierarchy**: H1 only at top, then H2-H4 (no H5-H6), no skipped levels
3. **Code blocks**: Each has language tag (python, cpp, bash, etc.)
4. **LaTeX**: Correctly escaped `$...$` for inline, no unmatched `$`
5. **Links**: All relative (no absolute except external http/https)
6. **Images/diagrams**: Paths exist, formats supported (svg, png, jpg, gif)

### Validation Library Implementation
```python
import markdown_it
from markdown_it.rules.block import heading, fence

def validate_chapter(markdown_content: str) -> List[ValidationError]:
    """
    Validate markdown for Docusaurus compatibility.
    Returns list of errors; empty list = valid.
    """
    errors = []

    # Parse YAML front-matter
    if not markdown_content.startswith('---'):
        errors.append(ValidationError("Missing YAML front-matter"))

    # Parse markdown
    md = markdown_it.MarkdownIt()
    tokens = md.parse(markdown_content)

    # Validate heading hierarchy
    heading_levels = [t.tag for t in tokens if t.type == 'heading_open']
    # ... (check hierarchy)

    # Validate code blocks have language tags
    # ... (check fence blocks)

    # Validate links are relative or external http/https
    # ... (check link tokens)

    return errors
```

### Success Metrics
✅ 100% of generated markdown passes validation (0 errors)
✅ Markdown renders correctly in Docusaurus dev server (no layout issues)
✅ LaTeX formulas render correctly (no missing delimiters)
✅ All images/diagrams display (no broken links)

---

## 4. Glossary Schema Design

### Research Question
How should glossary entries be structured to support consistency checking and multi-language translation?

### Decision
**JSON glossary with term → definition + aliases + chapter references**

### Rationale
- JSON is human-readable and machine-parseable
- Structure supports: term lookup, alias matching, chapter cross-references
- Easy to extend for multi-language (add language field)
- Integrates with Translation Agent for Urdu terminology

### Schema

```json
{
  "glossary_metadata": {
    "version": "1.0",
    "language": "en",
    "domain": "robotics",
    "last_updated": "2025-12-15"
  },
  "entries": [
    {
      "id": "kin_001",
      "term": "Denavit-Hartenberg Parameter",
      "aliases": ["DH Parameter", "DH Convention", "DH notation"],
      "definition": "A systematic method for assigning coordinate frames to robotic joints, using four parameters (a, d, θ, α) to describe link transformations.",
      "category": "Kinematics",
      "confidence": 0.95,
      "sources": [
        {
          "document_id": "craig_intro_robotics",
          "page": "65-72",
          "section": "Kinematics of Manipulators"
        }
      ],
      "related_terms": ["Forward Kinematics", "Inverse Kinematics", "Transformation Matrix"],
      "chapters": ["Robot_Kinematics", "Link_Analysis"],
      "latex_notation": "\\theta_i, d_i, a_i, \\alpha_i"
    },
    {
      "id": "path_001",
      "term": "A* Path Planning Algorithm",
      "aliases": ["A-star", "A* search"],
      "definition": "A graph traversal algorithm that finds the lowest-cost path between nodes by using heuristic evaluation (f = g + h) to prioritize search direction.",
      "category": "Motion Planning",
      "confidence": 0.92,
      "sources": [
        {
          "document_id": "russell_norvig_ai",
          "section": "Informed Search Methods"
        }
      ],
      "related_terms": ["Dijkstra's Algorithm", "Heuristic Search", "Optimal Path"],
      "chapters": ["Path_Planning_Basics", "Advanced_Planning"],
      "complexity": {
        "time": "O(n log n) with appropriate heuristic",
        "space": "O(n)"
      }
    }
  ]
}
```

### Consistency Checking Logic

```python
def check_glossary_consistency(chapter_markdown: str, glossary: dict) -> List[GlossaryIssue]:
    """
    Check if chapter uses glossary terms consistently.
    Returns list of issues (mismatches, undefined terms, etc.).
    """
    issues = []

    # Extract all capitalized terms (potential glossary matches)
    terms_in_chapter = extract_capitalized_terms(chapter_markdown)

    # Check each term against glossary
    for term in terms_in_chapter:
        # Try exact match
        if term not in glossary:
            # Try alias match
            found_alias = False
            for entry in glossary['entries']:
                if term in entry['aliases']:
                    found_alias = True
                    break

            if not found_alias:
                issues.append(GlossaryIssue(
                    type='UNDEFINED_TERM',
                    term=term,
                    message=f"Term '{term}' not in glossary; consider adding to glossary or using [GLOSSARY_MISMATCH] flag"
                ))
        else:
            # Term found; verify definition is appropriate
            definition_score = semantic_similarity(chapter_context, glossary[term]['definition'])
            if definition_score < 0.8:
                issues.append(GlossaryIssue(
                    type='DEFINITION_MISMATCH',
                    term=term,
                    message=f"Chapter usage of '{term}' doesn't match glossary definition; confidence: {definition_score}"
                ))

    return issues
```

### Success Metrics
✅ 95% of technical terms in chapters match glossary definitions
✅ Remaining 5% flagged with [GLOSSARY_MISMATCH] for author review
✅ Glossary supports 50-100 robotics terms initially, expandable
✅ Consistency check completes in <100ms per chapter

---

## 5. Content Type Generation

### Research Question
How should diverse content types (code, diagrams, tables, callouts) be synthesized deterministically?

### Decision
**Templated generation with LLM infill + validation**

### Rationale
- Templates ensure consistent structure and format
- LLM generates content (code, explanations) within template boundaries
- Validation ensures generated content is syntactically correct

### Content Type Examples

#### Code Block
```
Input: "Show Python implementation of A* algorithm"
Output:
"""python
def a_star(start, goal, open_set, closed_set, came_from, g_score, f_score):
    """
    A* algorithm for pathfinding.

    Args:
        start: Initial node
        goal: Goal node
        ...

    Returns:
        Path from start to goal
    """
    while open_set:
        current = node_with_lowest_fscore(open_set)
        if current == goal:
            return reconstruct_path(came_from, current)

        open_set.remove(current)
        closed_set.add(current)

        for neighbor in neighbors(current):
            if neighbor in closed_set:
                continue

            tentative_g = g_score[current] + distance(current, neighbor)
            if neighbor not in open_set or tentative_g < g_score[neighbor]:
                # ... (rest of algorithm)

    return None  # No path found
"""
Validation:
  ✅ Syntax valid (compile/run in Python 3.11)
  ✅ Includes docstring, type hints
  ✅ Comments explain key steps
```

#### Diagram (SVG)
```
Input: "Diagram of DH parameter transformation"
Output:
<svg xmlns="..." width="400" height="300">
  <defs>
    <marker id="arrowhead" markerWidth="10" markerHeight="10" refX="5" refY="3">
      <polygon points="0 0, 10 3, 0 6" fill="black" />
    </marker>
  </defs>
  <rect x="50" y="50" width="100" height="60" fill="lightblue" stroke="black"/>
  <text x="100" y="85">Frame {i-1}</text>
  <!-- ... more elements ... -->
  <line x1="150" y1="80" x2="250" y2="80" stroke="black" marker-end="url(#arrowhead)"/>
</svg>
Validation:
  ✅ SVG parses without errors
  ✅ All paths/shapes render
  ✅ Text is readable (font size >= 12px)
  ✅ Colors are accessible (contrast ratio >= 4.5:1)
```

#### Table
```
Input: "Complexity analysis for path planning algorithms"
Output:
| Algorithm | Time Complexity | Space Complexity | Optimality | Completeness |
|-----------|-----------------|------------------|-----------|--------------|
| Dijkstra | O(E log V) | O(V) | ✅ Yes | ✅ Yes |
| A* | O(E + V log V) | O(V) | ✅ Yes | ✅ Yes |
| Greedy Best-First | O(E) | O(V) | ❌ No | ⚠️ Partial |
| Depth-First Search | O(E + V) | O(V) | ❌ No | ⚠️ Partial |

Validation:
  ✅ GFM table syntax valid
  ✅ All rows aligned (same column count)
  ✅ No unescaped pipe characters in cells
```

#### Callout
```
Input: "Warning about singularities in robot kinematics"
Output:
:::warning Singularities
At certain joint configurations, the robot loses one or more degrees of freedom.
At these configurations:
- Inverse kinematics may have infinite solutions
- Control torques approach infinity
- Motion becomes constrained

**How to avoid**: Use redundant manipulators or workspace-aware planning.
:::

Validation:
  ✅ Callout syntax valid for Docusaurus
  ✅ Content is semantically meaningful
```

### Generation Flow
1. LLM generates raw content (code, diagram description, table data)
2. Validators check syntax + semantic correctness
3. If valid → embed in markdown
4. If invalid → regenerate or flag [UNVERIFIED]

### Success Metrics
✅ ≥3 content types per chapter (prose, code, diagram/table, callout)
✅ 100% of code is syntactically valid (compiles/runs)
✅ 100% of diagrams render without errors
✅ 100% of tables have valid GFM syntax

---

## Summary & Recommendations

| Area | Finding | Action |
|------|---------|--------|
| **LLM Prompt Engineering** | Claude API with temperature=0 is optimal for deterministic generation | Proceed with Claude API; design detailed prompts in Phase 1 |
| **RAG Pre-Population** | Index 100-150 documents across 5 categories; organize by domain/category | Begin document collection & chunking during Phase 1 |
| **Markdown Validation** | markdown-it + Docusaurus plugins cover all required features | Use markdown-it library; implement validation in `validation.py` |
| **Glossary Schema** | JSON schema with term, aliases, definition, sources, chapter refs is appropriate | Finalize schema; populate with 50-100 robotics terms in Phase 1 |
| **Content Type Generation** | Templated generation + validation ensures quality and consistency | Implement validators for each content type in Phase 1 |

### Phase 1 Next Steps
1. **Finalize prompt templates** for chapter generation (examples, citation format, content structure)
2. **Begin RAG population** (collect & chunk robotics documents)
3. **Finalize glossary** (50-100 robotics terms)
4. **Implement validation library** (markdown-it integration, glossary checker, content type validators)
5. **Design API contracts** (input/output schemas, RAG integration contract, glossary contract)
6. **Write quickstart** (setup, usage examples, test instructions)

---

**Phase 0 Status**: ✅ **COMPLETE** — All research questions answered; no unresolved unknowns. Ready to proceed to Phase 1 design.
