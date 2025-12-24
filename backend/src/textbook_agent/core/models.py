"""Core data models for textbook chapter generation.

Defines Chapter, Section, Citation, and related structures
with serialization methods for markdown, YAML, and JSON export.
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional
from enum import Enum
import json
import yaml


class DifficultyLevel(str, Enum):
    """Difficulty levels for chapters."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class ContentType(str, Enum):
    """Types of content blocks."""
    PROSE = "prose"
    CODE = "code"
    DIAGRAM = "diagram"
    TABLE = "table"
    CALLOUT = "callout"
    MATH = "math"


class CalloutType(str, Enum):
    """Types of callout boxes."""
    TIP = "tip"
    WARNING = "warning"
    DEFINITION = "definition"
    EXAMPLE = "example"
    INFO = "info"


@dataclass
class Citation:
    """Citation reference with source metadata."""
    source_id: str
    document_id: str
    title: str
    content: str
    source: str  # Author/publication info
    page: Optional[str] = None
    url: Optional[str] = None
    confidence: float = 0.85  # 0.0-1.0
    accessed_date: Optional[str] = None

    def to_markdown_reference(self) -> str:
        """Format citation as markdown reference."""
        return f"[{self.title}][{self.source_id}]"

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)

    def to_json(self) -> str:
        """Convert to JSON."""
        return json.dumps(self.to_dict())


@dataclass
class ContentBlock:
    """Single content block (prose, code, diagram, etc.)."""
    type: ContentType
    content: str
    title: Optional[str] = None
    citations: List[Citation] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    language: Optional[str] = None  # For code blocks: python, cpp, bash, etc.

    def to_markdown(self) -> str:
        """Convert block to markdown."""
        if self.type == ContentType.PROSE:
            md = self.content
            # Append citations if present
            if self.citations:
                citation_refs = " ".join([f"[{c.source_id}]" for c in self.citations])
                md += f" {citation_refs}"
            return md

        elif self.type == ContentType.CODE:
            language = self.language or "python"
            return f"```{language}\n{self.content}\n```"

        elif self.type == ContentType.DIAGRAM:
            # SVG or Mermaid diagram
            if "mermaid" in self.content.lower():
                return f"```mermaid\n{self.content}\n```"
            return f"<!-- Diagram: {self.title} -->\n{self.content}"

        elif self.type == ContentType.TABLE:
            return self.content

        elif self.type == ContentType.CALLOUT:
            callout_type = self.metadata.get("callout_type", "info").lower()
            return f":::{callout_type} {self.title}\n{self.content}\n:::"

        elif self.type == ContentType.MATH:
            return f"$$\n{self.content}\n$$"

        return self.content

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "type": self.type.value,
            "content": self.content,
            "title": self.title,
            "citations": [c.to_dict() for c in self.citations],
            "metadata": self.metadata,
            "language": self.language
        }


@dataclass
class Section:
    """Section within a chapter."""
    title: str
    level: int  # 1-3 (h1, h2, h3)
    content_blocks: List[ContentBlock] = field(default_factory=list)
    subsections: List['Section'] = field(default_factory=list)
    learning_objectives: List[str] = field(default_factory=list)

    def to_markdown(self) -> str:
        """Convert section to markdown."""
        heading = "#" * self.level
        md = f"\n{heading} {self.title}\n\n"

        # Add learning objectives if present
        if self.learning_objectives and self.level == 2:
            md += "**Learning Objectives:**\n"
            for obj in self.learning_objectives:
                md += f"- {obj}\n"
            md += "\n"

        # Add content blocks
        for block in self.content_blocks:
            md += block.to_markdown() + "\n\n"

        # Add subsections
        for subsection in self.subsections:
            md += subsection.to_markdown()

        return md

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "title": self.title,
            "level": self.level,
            "content_blocks": [b.to_dict() for b in self.content_blocks],
            "subsections": [s.to_dict() for s in self.subsections],
            "learning_objectives": self.learning_objectives
        }


@dataclass
class Metadata:
    """Chapter metadata for Docosaurus."""
    topic: str
    difficulty: DifficultyLevel
    prerequisites: List[str]
    learning_objectives: List[str]
    estimated_read_time: str  # e.g., "15 minutes"
    keywords: List[str]
    sources: List[str]
    estimated_word_count: Optional[int] = None
    content_types: List[str] = field(default_factory=list)  # "prose", "code", "diagram", etc.
    last_updated: Optional[str] = None
    author: str = "Textbook Generation Engine"
    version: str = "1.0"
    glossary_references: List[str] = field(default_factory=list)  # Glossary terms used
    glossary_matches: List[str] = field(default_factory=list)  # Matched glossary terms
    glossary_mismatches: List[str] = field(default_factory=list)  # Unmatched terms
    glossary_coverage: float = 0.0  # Percentage of glossary matched
    flags: List[str] = field(default_factory=list)  # Quality flags like [GLOSSARY_MISMATCH]

    def to_yaml_frontmatter(self) -> str:
        """Convert to YAML front-matter."""
        data = {
            "topic": self.topic,
            "difficulty": self.difficulty.value,
            "prerequisites": self.prerequisites,
            "learning_objectives": self.learning_objectives,
            "estimated_read_time": self.estimated_read_time,
            "keywords": self.keywords,
            "sources": self.sources
        }
        if self.estimated_word_count:
            data["estimated_word_count"] = self.estimated_word_count
        if self.content_types:
            data["content_types"] = self.content_types
        if self.last_updated:
            data["last_updated"] = self.last_updated

        return "---\n" + yaml.dump(data, default_flow_style=False) + "---"

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "topic": self.topic,
            "difficulty": self.difficulty.value,
            "prerequisites": self.prerequisites,
            "learning_objectives": self.learning_objectives,
            "estimated_read_time": self.estimated_read_time,
            "keywords": self.keywords,
            "sources": self.sources,
            "estimated_word_count": self.estimated_word_count,
            "content_types": self.content_types,
            "last_updated": self.last_updated,
            "author": self.author,
            "version": self.version
        }


@dataclass
class Chapter:
    """Complete textbook chapter."""
    title: str
    metadata: Metadata
    sections: List[Section] = field(default_factory=list)
    citations: List[Citation] = field(default_factory=list)
    glossary_references: List[str] = field(default_factory=list)  # Term IDs
    quality_score: Optional[float] = None  # 0-100 hallucination score
    validation_errors: List[str] = field(default_factory=list)
    validation_warnings: List[str] = field(default_factory=list)

    def add_section(self, section: Section) -> None:
        """Add a section to the chapter."""
        self.sections.append(section)

    def add_citation(self, citation: Citation) -> None:
        """Add a citation to the chapter."""
        if citation not in self.citations:
            self.citations.append(citation)

    def add_glossary_reference(self, term_id: str) -> None:
        """Add glossary term reference."""
        if term_id not in self.glossary_references:
            self.glossary_references.append(term_id)

    def to_markdown(self) -> str:
        """Convert chapter to markdown with front-matter."""
        # Front-matter
        md = self.metadata.to_yaml_frontmatter()
        md += "\n\n"

        # Title
        md += f"# {self.title}\n\n"

        # Sections
        for section in self.sections:
            md += section.to_markdown()

        # Bibliography
        if self.citations:
            md += "\n## References\n\n"
            for citation in self.citations:
                md += f"[{citation.source_id}]: {citation.source}. "
                if citation.page:
                    md += f"Page {citation.page}. "
                if citation.url:
                    md += f"[Link]({citation.url})"
                md += "\n"

        # Glossary references
        if self.glossary_references:
            md += "\n## Glossary Terms Used\n\n"
            for term_id in self.glossary_references:
                md += f"- {term_id}\n"

        return md

    def to_docosaurus_markdown(self) -> str:
        """Export to Docosaurus-compatible markdown."""
        # Identical to to_markdown for now
        # Can be extended with Docosaurus-specific features
        return self.to_markdown()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "title": self.title,
            "metadata": self.metadata.to_dict(),
            "sections": [s.to_dict() for s in self.sections],
            "citations": [c.to_dict() for c in self.citations],
            "glossary_references": self.glossary_references,
            "quality_score": self.quality_score,
            "validation_errors": self.validation_errors,
            "validation_warnings": self.validation_warnings
        }

    def to_json(self) -> str:
        """Convert to JSON."""
        return json.dumps(self.to_dict(), indent=2, default=str)

    def get_word_count(self) -> int:
        """Calculate approximate word count from all sections."""
        word_count = 0
        for section in self.sections:
            for block in section.content_blocks:
                if block.type == ContentType.PROSE:
                    word_count += len(block.content.split())
            for subsection in section.subsections:
                for block in subsection.content_blocks:
                    if block.type == ContentType.PROSE:
                        word_count += len(block.content.split())
        return word_count

    def get_content_types(self) -> List[str]:
        """Get list of content types used in chapter."""
        types = set()
        for section in self.sections:
            for block in section.content_blocks:
                types.add(block.type.value)
            for subsection in section.subsections:
                for block in subsection.content_blocks:
                    types.add(block.type.value)
        return sorted(list(types))

    def is_valid(self) -> bool:
        """Check if chapter passes all validations."""
        return len(self.validation_errors) == 0

    def add_validation_error(self, error: str) -> None:
        """Add validation error."""
        if error not in self.validation_errors:
            self.validation_errors.append(error)

    def add_validation_warning(self, warning: str) -> None:
        """Add validation warning."""
        if warning not in self.validation_warnings:
            self.validation_warnings.append(warning)


@dataclass
class Textbook:
    """Collection of chapters (optional, for multi-chapter export)."""
    title: str
    description: str
    chapters: List[Chapter] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def add_chapter(self, chapter: Chapter) -> None:
        """Add chapter to textbook."""
        self.chapters.append(chapter)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "title": self.title,
            "description": self.description,
            "chapters": [c.to_dict() for c in self.chapters],
            "metadata": self.metadata
        }

    def to_json(self) -> str:
        """Convert to JSON."""
        return json.dumps(self.to_dict(), indent=2, default=str)
