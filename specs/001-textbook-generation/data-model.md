# Phase 1 Data Model: Textbook Generation System

**Date**: 2025-12-15
**Feature**: Textbook Generation & Content Management (001-textbook-generation)

## Overview

This document defines the core data entities, their relationships, validation rules, and state transitions. All entities are modeled using Pydantic v2 for type safety and schema validation.

---

## Entity Diagram

```
┌─────────────────────────────────────────────────────┐
│                    Textbook                         │
│  (title, author, audience, learning_outcomes)       │
│                                                     │
│  hasMany ──────────────────────────────────────────>│
└─────────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────┐
│                    Chapter                          │
│  (topic, difficulty, prerequisites, metadata)      │
│                                                     │
│  hasMany sections ────────┐                         │
│  hasMany citations ───────┼─────────────────────────>│
│  hasMetadata ──────────────┤                         │
└─────────────────────────────────────────────────────┘
        │                   │
        ▼                   ▼
┌──────────────┐     ┌──────────────────┐
│   Section    │     │     Metadata     │
│ (prose,      │     │ (YAML front-     │
│  heading,    │     │  matter fields)  │
│  content_)   │     └──────────────────┘
│  blocks)     │
└──────────────┘
        │
        ▼
┌──────────────────────────────────────────────────────┐
│                  Content Block                      │
│  (type: prose/code/diagram/table/callout)           │
│  (format, content, citations)                       │
└──────────────────────────────────────────────────────┘
        │
        ▼
┌──────────────────────────────────────────────────────┐
│                    Citation                         │
│  (document_id, chunk_id, confidence, excerpt)       │
└──────────────────────────────────────────────────────┘

GlossaryEntry (standalone)
├── term (primary key)
├── aliases (list)
├── definition
├── sources (list)
└── chapters (references to Chapter entities)
```

---

## Entities

### 1. Textbook

**Purpose**: Root container for a collection of chapters.

```python
class Textbook(BaseModel):
    """
    Represents a complete textbook with multiple chapters.
    """
    id: str = Field(default_factory=lambda: uuid4().hex, description="Unique textbook ID")
    title: str = Field(..., min_length=1, max_length=200, description="Textbook title")
    author: str = Field(..., min_length=1, max_length=100, description="Primary author")
    target_audience: str = Field(..., description="e.g., 'students', 'engineers', 'researchers'")
    learning_outcomes: List[str] = Field(..., min_items=1, description="Key learning objectives for textbook")
    difficulty_progression: str = Field(..., description="e.g., 'beginner->intermediate->advanced'")
    domain: str = Field(default="robotics", description="Subject domain")
    chapters: List['Chapter'] = Field(default_factory=list, description="Collection of chapters")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "id": "textbook_001",
                "title": "Introduction to Robotics",
                "author": "John Doe",
                "target_audience": "engineers",
                "learning_outcomes": ["Understand robot kinematics", "Implement path planning"],
                "difficulty_progression": "beginner->intermediate",
                "domain": "robotics",
                "chapters": []
            }
        }

    # Validation
    @field_validator('title')
    @classmethod
    def title_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError("Title cannot be empty")
        return v

    @field_validator('learning_outcomes')
    @classmethod
    def learning_outcomes_not_empty(cls, v):
        if not v or all(not outcome.strip() for outcome in v):
            raise ValueError("At least one learning outcome required")
        return [outcome.strip() for outcome in v]
```

**State Transitions**: None (Textbook is a container; state is tracked at Chapter level)

---

### 2. Chapter

**Purpose**: Represents a single chapter with content, metadata, and citations.

```python
class Chapter(BaseModel):
    """
    Represents a single chapter within a textbook.
    """
    id: str = Field(default_factory=lambda: uuid4().hex, description="Unique chapter ID")
    textbook_id: str = Field(..., description="Reference to parent Textbook")
    topic: str = Field(..., min_length=1, max_length=100, description="Chapter topic")
    subtopic: Optional[str] = Field(None, max_length=100, description="Optional subtopic")
    difficulty: Literal["beginner", "intermediate", "advanced"] = Field(...)
    prerequisites: List[str] = Field(default_factory=list, description="Topics needed before this chapter")
    sections: List['Section'] = Field(..., min_items=1, description="Ordered list of sections")
    metadata: 'Metadata' = Field(..., description="YAML front-matter metadata")
    citations: List['Citation'] = Field(default_factory=list, description="All citations in chapter")
    glossary_references: List[str] = Field(default_factory=list, description="Glossary term IDs used in chapter")
    status: Literal["draft", "review", "published"] = Field(default="draft")
    hallucination_flags: List[str] = Field(default_factory=list, description="[UNVERIFIED] and [HALLUCINATION_RISK] flags")
    glossary_mismatches: List[str] = Field(default_factory=list, description="[GLOSSARY_MISMATCH] flags")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    generated_markdown: Optional[str] = Field(None, description="Final generated markdown")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "chapter_001",
                "textbook_id": "textbook_001",
                "topic": "Robot Kinematics",
                "difficulty": "intermediate",
                "prerequisites": ["Linear Algebra"],
                "sections": [],
                "metadata": {},
                "status": "draft"
            }
        }

    # Validation
    @field_validator('sections')
    @classmethod
    def sections_not_empty(cls, v):
        if not v:
            raise ValueError("Chapter must have at least one section")
        return v

    @field_validator('glossary_mismatches')
    @classmethod
    def validate_glossary_mismatches(cls, v):
        if v and any(not term.strip() for term in v):
            raise ValueError("Glossary mismatch terms cannot be empty")
        return v

    # State transitions
    def mark_for_review(self) -> None:
        """Transition from draft to review."""
        if self.status == "draft":
            self.status = "review"
        else:
            raise ValueError(f"Cannot move to review from status={self.status}")

    def publish(self) -> None:
        """Transition from review to published."""
        if self.status == "review":
            self.status = "published"
        else:
            raise ValueError(f"Cannot publish from status={self.status}")
```

**State Transitions**:
- `draft` → `review` (author submits for review)
- `review` → `published` (approved by reviewer)
- `review` → `draft` (rejected; return to editing)

---

### 3. Metadata

**Purpose**: YAML front-matter metadata for a chapter (for Docusaurus and downstream agents).

```python
class Metadata(BaseModel):
    """
    YAML front-matter metadata embedded in generated markdown.
    """
    topic: str = Field(..., description="Primary topic")
    subtopic: Optional[str] = Field(None, description="Optional subtopic")
    difficulty_level: Literal["beginner", "intermediate", "advanced"] = Field(...)
    prerequisites: List[str] = Field(default_factory=list, description="Required prior knowledge")
    learning_objectives: List[str] = Field(..., min_items=1, description="Learning goals")
    estimated_read_time_minutes: int = Field(..., gt=0, le=240, description="Time to read in minutes")
    keywords: List[str] = Field(..., min_items=1, description="Searchable keywords")
    sources: List['Source'] = Field(default_factory=list, description="Document sources used")
    custom_fields: Dict[str, str] = Field(default_factory=dict, description="Flexible custom fields")

    class Config:
        json_schema_extra = {
            "example": {
                "topic": "Robot Kinematics",
                "subtopic": "Denavit-Hartenberg Parameters",
                "difficulty_level": "intermediate",
                "prerequisites": ["Linear Algebra", "Trigonometry"],
                "learning_objectives": ["Understand DH parameters", "Apply forward kinematics"],
                "estimated_read_time_minutes": 20,
                "keywords": ["kinematics", "DH parameters", "forward kinematics"],
                "sources": []
            }
        }

    # Validation
    @field_validator('keywords')
    @classmethod
    def keywords_not_empty(cls, v):
        if not v or any(not keyword.strip() for keyword in v):
            raise ValueError("All keywords must be non-empty")
        return [keyword.strip() for keyword in v]

    def to_yaml_frontmatter(self) -> str:
        """Convert to YAML string for markdown front-matter."""
        import yaml
        data = {
            "topic": self.topic,
            "subtopic": self.subtopic,
            "difficulty_level": self.difficulty_level,
            "prerequisites": self.prerequisites,
            "learning_objectives": self.learning_objectives,
            "estimated_read_time_minutes": self.estimated_read_time_minutes,
            "keywords": self.keywords,
            "sources": [s.model_dump() for s in self.sources],
            **self.custom_fields
        }
        return yaml.dump(data, default_flow_style=False, allow_unicode=True)
```

---

### 4. Section

**Purpose**: A single section within a chapter containing prose and content blocks.

```python
class Section(BaseModel):
    """
    Represents a section within a chapter.
    """
    id: str = Field(default_factory=lambda: uuid4().hex)
    chapter_id: str = Field(..., description="Reference to parent Chapter")
    title: str = Field(..., min_length=1, max_length=150, description="Section heading")
    heading_level: Literal[2, 3, 4] = Field(default=2, description="Markdown heading level (H2-H4)")
    order: int = Field(..., ge=0, description="Order within chapter (0-indexed)")
    content_blocks: List['ContentBlock'] = Field(..., min_items=1, description="Ordered content blocks")
    citations: List['Citation'] = Field(default_factory=list, description="Citations in this section")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "section_001",
                "chapter_id": "chapter_001",
                "title": "Introduction to Kinematics",
                "heading_level": 2,
                "order": 0,
                "content_blocks": []
            }
        }

    # Validation
    @field_validator('heading_level')
    @classmethod
    def valid_heading_level(cls, v):
        if v not in [2, 3, 4]:
            raise ValueError("Heading level must be 2, 3, or 4 for Docusaurus")
        return v

    def to_markdown(self) -> str:
        """Convert section to markdown string."""
        heading = "#" * self.heading_level
        md = f"{heading} {self.title}\n\n"
        for block in self.content_blocks:
            md += block.to_markdown() + "\n\n"
        return md
```

---

### 5. ContentBlock

**Purpose**: Atomic unit of content (prose, code, diagram, table, callout).

```python
class ContentBlock(BaseModel):
    """
    Represents a single content block (paragraph, code, diagram, table, or callout).
    """
    id: str = Field(default_factory=lambda: uuid4().hex)
    section_id: str = Field(..., description="Reference to parent Section")
    type: Literal["prose", "code", "diagram", "table", "callout"] = Field(...)
    format: Optional[str] = Field(None, description="For code: language (python, cpp, etc.); for diagram: svg or mermaid")
    content: str = Field(..., min_length=1, description="Raw content (text, code, SVG, table markdown, etc.)")
    citations: List['Citation'] = Field(default_factory=list, description="Citations for this block")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "block_001",
                "section_id": "section_001",
                "type": "prose",
                "format": None,
                "content": "This section introduces...",
                "citations": []
            }
        }

    # Validation
    @field_validator('format')
    @classmethod
    def validate_format(cls, v, info):
        block_type = info.data.get('type')
        if block_type == "code" and v not in ["python", "cpp", "bash", "java", "javascript"]:
            raise ValueError(f"Code format must be a recognized language, got: {v}")
        if block_type == "diagram" and v not in ["svg", "mermaid"]:
            raise ValueError(f"Diagram format must be 'svg' or 'mermaid', got: {v}")
        if block_type in ["prose", "table", "callout"] and v is not None:
            raise ValueError(f"{block_type} blocks should not have a format")
        return v

    def to_markdown(self) -> str:
        """Convert content block to markdown."""
        if self.type == "prose":
            return self.content
        elif self.type == "code":
            return f"```{self.format}\n{self.content}\n```"
        elif self.type == "diagram":
            if self.format == "svg":
                return self.content  # Embedded SVG
            else:  # mermaid
                return f"```mermaid\n{self.content}\n```"
        elif self.type == "table":
            return self.content  # Already markdown table format
        elif self.type == "callout":
            return self.content  # Already callout markdown format
        else:
            raise ValueError(f"Unknown content type: {self.type}")
```

---

### 6. Citation

**Purpose**: Reference to a source document/chunk for a factual claim.

```python
class Citation(BaseModel):
    """
    Represents a citation/reference to indexed knowledge (RAG chunk).
    """
    id: str = Field(default_factory=lambda: uuid4().hex)
    document_id: str = Field(..., description="ID of source document in RAG")
    chunk_id: str = Field(..., description="ID of specific chunk within document")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0-1)")
    excerpt: Optional[str] = Field(None, max_length=500, description="Quoted text from source")
    page_number: Optional[int] = Field(None, ge=1, description="Page number in source document")
    section: Optional[str] = Field(None, description="Section/chapter in source document")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "id": "citation_001",
                "document_id": "craig_intro_robotics",
                "chunk_id": "chunk_123",
                "confidence": 0.95,
                "excerpt": "The Denavit-Hartenberg convention provides...",
                "page_number": 67,
                "section": "Kinematics of Manipulators"
            }
        }

    # Validation
    @field_validator('confidence')
    @classmethod
    def confidence_not_zero(cls, v):
        if v == 0.0:
            raise ValueError("Citation confidence must be > 0")
        return v

    def to_markdown_citation(self) -> str:
        """Convert citation to inline markdown reference."""
        return f"[Citation ID: {self.document_id}/{self.chunk_id}; Confidence: {self.confidence:.2f}]"
```

---

### 7. GlossaryEntry

**Purpose**: Technical term definition with aliases, sources, and chapter references.

```python
class GlossaryEntry(BaseModel):
    """
    Represents a single glossary entry (technical term definition).
    """
    id: str = Field(default_factory=lambda: uuid4().hex, description="Unique glossary entry ID")
    term: str = Field(..., min_length=1, max_length=100, description="Primary term (unique)")
    aliases: List[str] = Field(default_factory=list, description="Alternative names for the term")
    definition: str = Field(..., min_length=10, max_length=1000, description="Clear definition")
    category: str = Field(..., description="e.g., 'Kinematics', 'Motion Planning', 'Control'")
    confidence: float = Field(default=0.95, ge=0.0, le=1.0, description="Definition confidence")
    sources: List['Source'] = Field(default_factory=list, description="Sources for this definition")
    related_terms: List[str] = Field(default_factory=list, description="IDs of related glossary entries")
    chapters: List[str] = Field(default_factory=list, description="Chapter IDs where term appears")
    latex_notation: Optional[str] = Field(None, description="LaTeX notation if applicable")
    complexity: Optional[Dict[str, str]] = Field(None, description="Time/space complexity if applicable")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "kin_001",
                "term": "Denavit-Hartenberg Parameter",
                "aliases": ["DH Parameter", "DH notation"],
                "definition": "A systematic method for assigning coordinate frames...",
                "category": "Kinematics",
                "confidence": 0.95,
                "related_terms": ["Forward Kinematics", "Inverse Kinematics"],
                "chapters": ["chapter_001", "chapter_003"],
                "latex_notation": "\\theta_i, d_i, a_i, \\alpha_i"
            }
        }

    # Validation
    @field_validator('term')
    @classmethod
    def term_not_empty(cls, v):
        if not v.strip():
            raise ValueError("Term cannot be empty")
        return v.strip()

    @field_validator('definition')
    @classmethod
    def definition_long_enough(cls, v):
        if len(v) < 10:
            raise ValueError("Definition must be at least 10 characters")
        return v
```

---

### 8. Source

**Purpose**: Reference to a document source (shared by Citation, Metadata, GlossaryEntry).

```python
class Source(BaseModel):
    """
    Represents a reference to a source document.
    """
    document_id: str = Field(..., description="ID of source document")
    title: Optional[str] = Field(None, description="Document title")
    authors: List[str] = Field(default_factory=list, description="Document authors")
    page_number: Optional[int] = Field(None, ge=1, description="Page or section reference")
    section: Optional[str] = Field(None, description="Section/chapter title")
    publish_date: Optional[str] = Field(None, description="ISO 8601 date")
    url: Optional[str] = Field(None, description="External URL if applicable")

    class Config:
        json_schema_extra = {
            "example": {
                "document_id": "craig_intro_robotics",
                "title": "Introduction to Robotics",
                "authors": ["John J. Craig"],
                "page_number": 67,
                "section": "Kinematics of Manipulators",
                "publish_date": "2005-01-01"
            }
        }
```

---

## Validation Rules

| Entity | Rule | Implementation |
|--------|------|-----------------|
| **Textbook** | Title must be unique within system | Check at creation time (database constraint or in-app check) |
| **Textbook** | Learning outcomes must be non-empty | Pydantic validator on `learning_outcomes` field |
| **Chapter** | Topic must be unique within textbook | Database unique constraint (textbook_id, topic) |
| **Chapter** | Must have ≥1 section | Pydantic validator on `sections` field |
| **Chapter** | Difficulty must be one of: beginner, intermediate, advanced | Literal type constraint |
| **Chapter** | Prerequisites must reference valid topics | Validate against glossary and chapter topics |
| **Section** | Title must be non-empty and < 150 chars | Pydantic validator on `title` field |
| **Section** | Heading level must be 2, 3, or 4 (Docusaurus compatible) | Literal type constraint |
| **Section** | Content blocks must be ordered (order field must be sequential) | Pydantic validator after list insertion |
| **ContentBlock** | Code blocks must have valid language tag | Pydantic validator on `format` field |
| **ContentBlock** | Prose/table/callout blocks should not have format | Pydantic validator on `format` field |
| **Citation** | Document ID and chunk ID must be non-empty | Pydantic validator on both fields |
| **Citation** | Confidence must be > 0.0 and ≤ 1.0 | Pydantic validator with custom error |
| **GlossaryEntry** | Term must be unique (case-insensitive) | Database unique constraint on term (case-insensitive) |
| **GlossaryEntry** | Definition must be ≥10 characters | Pydantic validator on `definition` field |
| **GlossaryEntry** | Related terms must reference valid glossary entries | Validate against glossary entries on insertion |

---

## Relationships

| Source | Relationship | Target | Cardinality | Notes |
|--------|-------------|--------|-------------|-------|
| Textbook | hasMany | Chapter | 1:N | One textbook contains multiple chapters |
| Chapter | hasMany | Section | 1:N | One chapter contains multiple sections (ordered) |
| Chapter | hasMetadata | Metadata | 1:1 | One chapter has exactly one metadata object |
| Chapter | hasCitations | Citation | 1:N | Citations from all content blocks in chapter |
| Section | hasMany | ContentBlock | 1:N | One section contains multiple content blocks (ordered) |
| ContentBlock | hasCitations | Citation | 1:N | Citations for individual content block |
| Chapter | references | GlossaryEntry | N:M | Chapters can reference multiple glossary terms; glossary entries can be used in multiple chapters |
| GlossaryEntry | relatesTo | GlossaryEntry | N:M | Glossary entries can reference related entries |

---

## State Machine (Chapter Lifecycle)

```
                ┌─────────┐
                │  draft  │
                └────┬────┘
                     │
                     │ mark_for_review()
                     ▼
                ┌─────────────┐
                │   review    │
                └┬───────────┬┘
                 │           │
   publish()    │           │ reject()
                │           │
                ▼           ▼
           ┌──────────┐  ┌──────────┐
           │published │  │ draft    │
           └──────────┘  └──────────┘
```

**Transitions**:
- `draft` → `review`: Author submits chapter for review
- `review` → `published`: Reviewer approves and publishes
- `review` → `draft`: Reviewer requests changes; return to editing

---

## Serialization (Markdown Output)

### Complete Example

```yaml
---
topic: Robot Kinematics
subtopic: Denavit-Hartenberg Parameters
difficulty_level: intermediate
prerequisites:
  - Linear Algebra
  - Trigonometry
learning_objectives:
  - Understand DH parameters
  - Apply forward kinematics equations
estimated_read_time_minutes: 20
keywords:
  - kinematics
  - DH parameters
  - forward kinematics
sources:
  - document_id: craig_intro_robotics
    title: Introduction to Robotics
    page_number: 65
    section: Kinematics of Manipulators
---

# Robot Kinematics

## Introduction to Kinematics

Kinematics is the study of motion without considering the forces that cause it. In robotics, kinematics allows us to describe the position and orientation of a robot's end-effector given a set of joint angles. [Citation ID: craig_intro_robotics/chunk_123; Confidence: 0.95]

The Denavit-Hartenberg (DH) convention provides a systematic method for assigning coordinate frames to robotic joints. Using four parameters (a, d, θ, α), we can describe the transformation between adjacent links. [Citation ID: craig_intro_robotics/chunk_124; Confidence: 0.92]

## Forward Kinematics

Forward kinematics solves the problem: given joint angles, what is the end-effector position?

```python
def forward_kinematics(joint_angles, dh_parameters):
    """
    Compute forward kinematics using DH parameters.

    Args:
        joint_angles: List of joint angles (theta)
        dh_parameters: List of (a, d, theta, alpha) tuples

    Returns:
        Homogeneous transformation matrix
    """
    T = np.eye(4)  # Identity matrix
    for i, (a, d, theta, alpha) in enumerate(dh_parameters):
        # Compute transformation matrix for joint i
        Ti = dh_transform(a, d, theta, alpha)
        T = T @ Ti
    return T
```

### DH Parameter Values

| Joint | a (m) | d (m) | θ (deg) | α (deg) |
|-------|-------|-------|---------|---------|
| 1 | 0.0 | 0.0 | 0 | 90 |
| 2 | 0.5 | 0.0 | θ₂ | 0 |
| 3 | 0.4 | 0.0 | θ₃ | 0 |

:::tip Key Point
At singularities, the robot loses degrees of freedom and inverse kinematics may have infinite solutions.
:::

## Summary

In this chapter, we learned:
- The DH convention for systematic link transformation
- How to compute forward kinematics
- Common pitfalls to avoid in practical implementations
```

---

## Summary

The data model defines seven core entities (Textbook, Chapter, Metadata, Section, ContentBlock, Citation, GlossaryEntry) with clear validation rules and relationships. All entities are modeled using Pydantic v2 for type safety, enabling straightforward serialization to JSON/YAML and validation on all inputs. The model supports the full chapter generation workflow: from structured outlines, through citation retrieval and glossary consistency checking, to final markdown export for Docusaurus.

**Status**: ✅ **COMPLETE** — Ready for Phase 1 contract definition and quickstart development.
