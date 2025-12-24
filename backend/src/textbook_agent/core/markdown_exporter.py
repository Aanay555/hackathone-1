"""Markdown export service for generating publication-ready textbooks.

Exports chapters to:
- Standard Markdown
- Docosaurus-compatible Markdown
- GitHub-flavored Markdown
- With front-matter, citations, TOC
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from datetime import datetime
from dataclasses import dataclass

from backend.src.textbook_agent.core.models import Chapter, Section, ContentBlock, ContentType

logger = logging.getLogger(__name__)


class MarkdownFlavor(str, Enum):
    """Markdown dialect flavors."""
    STANDARD = "standard"
    DOCOSAURUS = "docosaurus"
    GITHUB = "github"
    CONFLUENCE = "confluence"


@dataclass
class ExportConfig:
    """Configuration for markdown export."""
    flavor: MarkdownFlavor = MarkdownFlavor.STANDARD
    include_toc: bool = True
    include_front_matter: bool = True
    include_citations: bool = True
    include_glossary: bool = False
    line_length: int = 100
    heading_style: str = "atx"  # atx or setext


class MarkdownExporter:
    """Export chapters to publication-ready markdown."""

    def __init__(self, config: Optional[ExportConfig] = None):
        """Initialize markdown exporter.

        Args:
            config: Export configuration
        """
        self.config = config or ExportConfig()

    async def export_chapter(
        self,
        chapter: Chapter,
        flavor: Optional[MarkdownFlavor] = None
    ) -> str:
        """Export chapter to markdown.

        Args:
            chapter: Chapter to export
            flavor: Markdown flavor (uses config default if None)

        Returns:
            Markdown string
        """
        logger.debug(f"Exporting chapter: {chapter.title}")

        flavor = flavor or self.config.flavor
        output = []

        # Add front-matter
        if self.config.include_front_matter:
            front_matter = self._generate_front_matter(chapter)
            output.append(front_matter)

        # Add title
        output.append(f"# {chapter.title}\n")

        # Add table of contents
        if self.config.include_toc:
            toc = self._generate_toc(chapter)
            output.append(toc)

        # Add chapters content
        for section in chapter.sections:
            section_md = await self._export_section(section, flavor)
            output.append(section_md)

        # Add citations section
        if self.config.include_citations and chapter.citations:
            citations_md = self._generate_citations_section(chapter.citations)
            output.append(citations_md)

        markdown = "\n".join(output)
        logger.debug(f"Chapter export complete: {len(markdown)} characters")

        return markdown

    async def _export_section(
        self,
        section: Section,
        flavor: MarkdownFlavor
    ) -> str:
        """Export section to markdown.

        Args:
            section: Section to export
            flavor: Markdown flavor

        Returns:
            Markdown string
        """
        lines = []

        # Heading
        heading_level = "#" * section.level
        lines.append(f"{heading_level} {section.title}\n")

        # Learning objectives
        if section.learning_objectives:
            lines.append("**Learning Objectives:**\n")
            for obj in section.learning_objectives:
                lines.append(f"- {obj}")
            lines.append("")

        # Content blocks
        for block in section.content_blocks:
            block_md = await self._export_content_block(block, flavor)
            lines.append(block_md)

        # Subsections
        for subsection in section.subsections:
            sub_md = await self._export_section(subsection, flavor)
            lines.append(sub_md)

        return "\n".join(lines)

    async def _export_content_block(
        self,
        block: ContentBlock,
        flavor: MarkdownFlavor
    ) -> str:
        """Export content block to markdown.

        Args:
            block: Content block to export
            flavor: Markdown flavor

        Returns:
            Markdown string
        """
        if block.type == ContentType.PROSE:
            return block.content

        elif block.type == ContentType.CODE:
            language = block.language or "python"
            return f"```{language}\n{block.content}\n```"

        elif block.type == ContentType.CALLOUT:
            callout_type = block.metadata.get("callout_type", "info") if block.metadata else "info"

            if flavor == MarkdownFlavor.DOCOSAURUS:
                return f"::::{callout_type}\n{block.content}\n::::"
            else:
                # Standard markdown blockquote
                lines = [f"> **{block.title or callout_type.title()}**"] if block.title else []
                for line in block.content.split("\n"):
                    lines.append(f"> {line}")
                return "\n".join(lines)

        elif block.type == ContentType.DIAGRAM:
            diagram_format = block.metadata.get("format", "mermaid") if block.metadata else "mermaid"

            if diagram_format == "mermaid":
                return f"```mermaid\n{block.content}\n```"
            else:
                return f"```\n{block.content}\n```"

        elif block.type == ContentType.TABLE:
            return block.content

        elif block.type == ContentType.MATH:
            return f"$$\n{block.content}\n$$"

        else:
            return block.content

    def _generate_front_matter(self, chapter: Chapter) -> str:
        """Generate YAML front-matter.

        Args:
            chapter: Chapter object

        Returns:
            YAML front-matter string
        """
        meta = chapter.metadata

        lines = ["---"]
        lines.append(f"title: {chapter.title}")
        lines.append(f"author: Textbook Agent")
        lines.append(f"date: {datetime.now().strftime('%Y-%m-%d')}")
        lines.append(f"topic: {meta.topic}")
        lines.append(f"difficulty: {meta.difficulty.value if meta.difficulty else 'intermediate'}")

        if meta.keywords:
            keywords_str = ", ".join(meta.keywords[:10])
            lines.append(f"keywords: [{keywords_str}]")

        if meta.learning_objectives:
            lines.append("learning_objectives:")
            for obj in meta.learning_objectives:
                lines.append(f"  - {obj}")

        if meta.prerequisites:
            lines.append("prerequisites:")
            for prereq in meta.prerequisites:
                lines.append(f"  - {prereq}")

        lines.append(f"read_time: {meta.estimated_read_time}")
        lines.append("---\n")

        return "\n".join(lines)

    def _generate_toc(self, chapter: Chapter) -> str:
        """Generate table of contents.

        Args:
            chapter: Chapter object

        Returns:
            TOC markdown string
        """
        lines = ["## Table of Contents\n"]

        for i, section in enumerate(chapter.sections, 1):
            indent = "  " * (section.level - 2)
            lines.append(f"{indent}{i}. [{section.title}](#{section.title.lower().replace(' ', '-')})")

        lines.append("")
        return "\n".join(lines)

    def _generate_citations_section(self, citations: List) -> str:
        """Generate citations section.

        Args:
            citations: List of citations

        Returns:
            Citations markdown section
        """
        lines = ["\n## References\n"]

        for i, citation in enumerate(citations, 1):
            source = citation.source or "Unknown"
            title = citation.title or "Untitled"
            lines.append(f"{i}. **{title}** by {source}")

            if hasattr(citation, 'page') and citation.page:
                lines.append(f"   Page: {citation.page}")

            if hasattr(citation, 'confidence') and citation.confidence:
                lines.append(f"   Confidence: {citation.confidence:.2%}")

        lines.append("")
        return "\n".join(lines)

    def validate_markdown(self, markdown: str) -> Tuple[bool, List[str]]:
        """Validate markdown output.

        Args:
            markdown: Markdown content

        Returns:
            Tuple of (is_valid, errors)
        """
        errors = []

        if not markdown or len(markdown.strip()) == 0:
            errors.append("Markdown is empty")
            return False, errors

        # Check for basic markdown structure
        if "# " not in markdown:
            errors.append("No level-1 headings found")

        # Check for unbalanced code blocks
        code_block_count = markdown.count("```")
        if code_block_count % 2 != 0:
            errors.append("Unbalanced code block markers (```)")

        # Check for unbalanced brackets
        if markdown.count("[") != markdown.count("]"):
            errors.append("Unbalanced markdown link brackets")

        return len(errors) == 0, errors

    def estimate_read_time_text(self, markdown: str) -> str:
        """Estimate read time from markdown.

        Args:
            markdown: Markdown content

        Returns:
            Estimated read time as string
        """
        words = len(markdown.split())

        # Average reading speed: 200-250 words per minute
        minutes = max(1, words // 200)

        if minutes < 1:
            return "Less than 1 minute"
        elif minutes < 60:
            return f"{minutes} minutes"
        else:
            hours = minutes // 60
            remaining_mins = minutes % 60
            if remaining_mins == 0:
                return f"{hours} hour{'s' if hours > 1 else ''}"
            else:
                return f"{hours}h {remaining_mins}m"
