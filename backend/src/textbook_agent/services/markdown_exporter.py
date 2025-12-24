"""Markdown exporter for serializing chapters to Docosaurus-compatible format.

Handles:
- YAML front-matter generation with Docosaurus metadata
- Markdown content serialization with proper heading hierarchy
- Citation reference formatting
- Code block formatting with language tags
- Table and diagram serialization
- Callout box formatting
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import asdict

from src.textbook_agent.core.models import (
    Chapter, Section, ContentBlock, Citation, Metadata,
    DifficultyLevel, ContentType, CalloutType
)

logger = logging.getLogger(__name__)


class MarkdownExporter:
    """Export Chapter objects to Docosaurus-compatible Markdown.

    Features:
    - YAML front-matter with required Docosaurus fields
    - Proper heading hierarchy (H1 for title, H2-H4 for sections)
    - Citation references with confidence scores
    - Code blocks with language tags
    - Mermaid diagrams and GFM tables
    - Docosaurus callout syntax (:::tip, :::warning, etc.)
    """

    # Docosaurus callout type mapping
    CALLOUT_TYPE_MAPPING = {
        "tip": "tip",
        "warning": "warning",
        "info": "info",
        "definition": "info",
        "example": "info",
    }

    # Content type labels for metadata
    CONTENT_TYPE_LABELS = {
        ContentType.PROSE: "Prose",
        ContentType.CODE: "Code",
        ContentType.DIAGRAM: "Diagram",
        ContentType.TABLE: "Table",
        ContentType.CALLOUT: "Callout",
        ContentType.MATH: "Math",
    }

    def export(self, chapter: Chapter) -> str:
        """Export chapter to Docosaurus-compatible Markdown.

        Args:
            chapter: Chapter object to export

        Returns:
            Markdown string with front-matter and content
        """
        logger.info(f"Exporting chapter: {chapter.title}")

        # Generate front-matter
        front_matter = self._generate_front_matter(chapter)

        # Generate content
        content = self._generate_content(chapter)

        # Generate references section
        references = self._generate_references(chapter)

        # Combine all sections
        markdown = f"{front_matter}\n\n{content}"

        if references:
            markdown += f"\n\n{references}"

        logger.info(f"Chapter export complete: {chapter.title}")
        return markdown

    def _generate_front_matter(self, chapter: Chapter) -> str:
        """Generate YAML front-matter for Docosaurus.

        Args:
            chapter: Chapter to extract metadata from

        Returns:
            YAML front-matter string
        """
        metadata = chapter.metadata

        # Build front-matter dictionary
        front_matter_dict = {
            "title": chapter.title,
            "topic": metadata.topic,
            "difficulty": metadata.difficulty.value,
            "prerequisites": metadata.prerequisites,
            "learning_objectives": metadata.learning_objectives,
            "estimated_read_time": metadata.estimated_read_time,
            "keywords": metadata.keywords,
            "content_types": metadata.content_types or [],
            "sources": [c.source for c in chapter.citations] if chapter.citations else [],
            "last_updated": datetime.now().isoformat(),
            "quality_score": chapter.quality_score or 0,
        }

        # Build YAML string
        yaml_lines = ["---"]

        for key, value in front_matter_dict.items():
            if isinstance(value, list):
                if not value:
                    yaml_lines.append(f"{key}: []")
                else:
                    yaml_lines.append(f"{key}:")
                    for item in value:
                        yaml_lines.append(f"  - {self._escape_yaml_string(str(item))}")
            elif isinstance(value, str):
                yaml_lines.append(f'{key}: "{self._escape_yaml_string(value)}"')
            elif isinstance(value, (int, float)):
                yaml_lines.append(f"{key}: {value}")
            elif isinstance(value, bool):
                yaml_lines.append(f"{key}: {str(value).lower()}")

        yaml_lines.append("---")

        return "\n".join(yaml_lines)

    def _generate_content(self, chapter: Chapter) -> str:
        """Generate chapter content with proper heading hierarchy.

        Args:
            chapter: Chapter to serialize

        Returns:
            Markdown content string
        """
        lines = []

        # Chapter title (H1)
        lines.append(f"# {chapter.title}")
        lines.append("")

        # Introduction/overview
        if chapter.metadata.learning_objectives:
            lines.append("## Learning Objectives")
            lines.append("")
            for obj in chapter.metadata.learning_objectives:
                lines.append(f"- {obj}")
            lines.append("")

        # Prerequisites
        if chapter.metadata.prerequisites:
            lines.append("## Prerequisites")
            lines.append("")
            for prereq in chapter.metadata.prerequisites:
                lines.append(f"- {prereq}")
            lines.append("")

        # Sections
        for section in chapter.sections:
            lines.extend(self._serialize_section(section))
            lines.append("")

        return "\n".join(lines)

    def _serialize_section(self, section: Section) -> List[str]:
        """Serialize a section with its content blocks.

        Args:
            section: Section to serialize

        Returns:
            List of markdown lines
        """
        lines = []

        # Section heading (H2-H4 based on level)
        heading_prefix = "#" * section.level
        lines.append(f"{heading_prefix} {section.title}")
        lines.append("")

        # Section learning objectives if present
        if section.learning_objectives:
            lines.append(f"{heading_prefix}# Key Concepts")
            lines.append("")
            for obj in section.learning_objectives:
                lines.append(f"- {obj}")
            lines.append("")

        # Content blocks
        for block in section.content_blocks:
            lines.extend(self._serialize_content_block(block))
            lines.append("")

        return lines

    def _serialize_content_block(self, block: ContentBlock) -> List[str]:
        """Serialize a single content block based on type.

        Args:
            block: ContentBlock to serialize

        Returns:
            List of markdown lines
        """
        lines = []

        if block.type == ContentType.PROSE:
            lines.append(block.content)

            # Add citation references if present
            if block.citations:
                lines.append("")
                lines.append("**Sources:**")
                for citation in block.citations:
                    lines.append(f"- [{citation.title}][{citation.source_id}]")

        elif block.type == ContentType.CODE:
            # Code block with language tag
            language = block.language or "python"
            lines.append(f"```{language}")
            lines.append(block.content)
            lines.append("```")

            # Add title/description if present
            if block.title:
                lines.insert(0, f"**{block.title}**")
                lines.insert(1, "")

        elif block.type == ContentType.CALLOUT:
            # Docosaurus callout syntax
            callout_type = block.metadata.get("callout_type", "info") if block.metadata else "info"
            docosaurus_type = self.CALLOUT_TYPE_MAPPING.get(callout_type, "info")

            lines.append(f":::{docosaurus_type}")
            if block.title:
                lines.append(f"**{block.title}**")
                lines.append("")
            lines.append(block.content)
            lines.append(":::")

        elif block.type == ContentType.DIAGRAM:
            # Mermaid diagram with title
            if block.title:
                lines.append(f"**{block.title}**")
                lines.append("")

            diagram_format = block.metadata.get("format", "mermaid") if block.metadata else "mermaid"

            if diagram_format == "mermaid":
                lines.append("```mermaid")
                lines.append(block.content)
                lines.append("```")
            else:
                # SVG or other format
                lines.append(block.content)

        elif block.type == ContentType.TABLE:
            # GFM table
            if block.title:
                lines.append(f"**{block.title}**")
                lines.append("")

            lines.append(block.content)

        elif block.type == ContentType.MATH:
            # LaTeX math
            if block.metadata and block.metadata.get("display_mode"):
                lines.append(f"$${block.content}$$")
            else:
                lines.append(f"${block.content}$")

        return lines

    def _generate_references(self, chapter: Chapter) -> str:
        """Generate references section from citations.

        Args:
            chapter: Chapter with citations

        Returns:
            References section markdown string, or empty if no citations
        """
        if not chapter.citations:
            return ""

        lines = ["## References", ""]

        # Group citations by source
        citations_by_source = {}
        for citation in chapter.citations:
            source_key = citation.source_id
            if source_key not in citations_by_source:
                citations_by_source[source_key] = citation

        # Format each citation
        for source_id, citation in citations_by_source.items():
            lines.append(f"[{source_id}]: ")
            lines.append(f"  - **{citation.title}**")

            if citation.source:
                lines.append(f"  - Source: {citation.source}")

            if citation.content:
                lines.append(f"  - Summary: {citation.content[:200]}...")

            if hasattr(citation, 'confidence') and citation.confidence:
                confidence_pct = int(citation.confidence * 100)
                lines.append(f"  - Confidence: {confidence_pct}%")

            lines.append("")

        return "\n".join(lines)

    @staticmethod
    def _escape_yaml_string(s: str) -> str:
        """Escape special characters in YAML strings.

        Args:
            s: String to escape

        Returns:
            Escaped string safe for YAML
        """
        # Escape quotes and backslashes
        s = s.replace("\\", "\\\\")
        s = s.replace('"', '\\"')

        # Escape newlines
        s = s.replace("\n", "\\n")
        s = s.replace("\r", "\\r")

        return s

    def export_to_file(
        self,
        chapter: Chapter,
        filepath: str,
        overwrite: bool = False
    ) -> bool:
        """Export chapter to a file.

        Args:
            chapter: Chapter to export
            filepath: Output file path
            overwrite: Whether to overwrite existing file

        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if file exists
            import os
            if os.path.exists(filepath) and not overwrite:
                logger.warning(f"File already exists: {filepath}")
                return False

            # Generate markdown
            markdown = self.export(chapter)

            # Write to file
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(markdown)

            logger.info(f"Chapter exported to: {filepath}")
            return True

        except Exception as e:
            logger.error(f"Failed to export chapter: {e}")
            return False

    def export_batch(
        self,
        chapters: List[Chapter],
        output_dir: str,
        overwrite: bool = False
    ) -> Dict[str, bool]:
        """Export multiple chapters to files.

        Args:
            chapters: List of chapters to export
            output_dir: Output directory path
            overwrite: Whether to overwrite existing files

        Returns:
            Dictionary mapping chapter titles to export success status
        """
        import os

        results = {}

        # Create output directory if needed
        try:
            os.makedirs(output_dir, exist_ok=True)
        except Exception as e:
            logger.error(f"Failed to create output directory: {e}")
            return results

        # Export each chapter
        for chapter in chapters:
            # Generate filename from chapter title
            filename = f"{chapter.title.lower().replace(' ', '_')}.md"
            filepath = os.path.join(output_dir, filename)

            success = self.export_to_file(chapter, filepath, overwrite)
            results[chapter.title] = success

        return results
