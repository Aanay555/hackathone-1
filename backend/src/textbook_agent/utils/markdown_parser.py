"""Markdown parser for extracting structure and metadata."""

import re
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


@dataclass
class CodeBlock:
    """Code block metadata."""

    language: str
    content: str
    line_start: int
    line_end: int


@dataclass
class Section:
    """Markdown section metadata."""

    level: int
    title: str
    content: str
    subsections: List['Section'] = None


@dataclass
class ParsedMarkdown:
    """Parsed markdown structure."""

    metadata: Dict[str, Any]
    sections: List[Section]
    citations: List[str]
    code_blocks: List[CodeBlock]
    tables: List[str]
    callouts: List[Dict[str, str]]


class MarkdownParser:
    """Parse markdown to extract structure and content."""

    def __init__(self):
        """Initialize parser."""
        pass

    def parse(self, content: str) -> ParsedMarkdown:
        """
        Parse markdown content.

        Args:
            content: Markdown content

        Returns:
            ParsedMarkdown with structure and metadata
        """
        # Extract front-matter and content
        metadata = self._extract_metadata(content)
        markdown_content = self._extract_body(content)

        # Parse structure
        sections = self._parse_sections(markdown_content)
        citations = self._extract_citations(markdown_content)
        code_blocks = self._extract_code_blocks(markdown_content)
        tables = self._extract_tables(markdown_content)
        callouts = self._extract_callouts(markdown_content)

        return ParsedMarkdown(
            metadata=metadata,
            sections=sections,
            citations=citations,
            code_blocks=code_blocks,
            tables=tables,
            callouts=callouts
        )

    def _extract_metadata(self, content: str) -> Dict[str, Any]:
        """Extract YAML front-matter metadata."""
        if not content.startswith("---"):
            return {}

        lines = content.split("\n")
        metadata_lines = []

        for i, line in enumerate(lines[1:], start=1):
            if line.strip() == "---":
                break
            metadata_lines.append(line)

        import yaml
        try:
            metadata = yaml.safe_load("\n".join(metadata_lines))
            return metadata if isinstance(metadata, dict) else {}
        except Exception as e:
            logger.error(f"Error parsing metadata: {e}")
            return {}

    def _extract_body(self, content: str) -> str:
        """Extract markdown body without front-matter."""
        if not content.startswith("---"):
            return content

        lines = content.split("\n")
        delimiter_count = 0

        for i, line in enumerate(lines):
            if line.strip() == "---":
                delimiter_count += 1
                if delimiter_count == 2:
                    return "\n".join(lines[i + 1:])

        return content

    def _parse_sections(self, content: str) -> List[Section]:
        """Parse heading hierarchy to extract sections."""
        lines = content.split("\n")
        sections = []
        current_section = None
        section_content = []

        for line in lines:
            # Check if line is a heading
            heading_match = re.match(r'^(#+)\s+(.+)$', line)

            if heading_match:
                # Save previous section if exists
                if current_section:
                    current_section.content = "\n".join(section_content)
                    sections.append(current_section)

                # Create new section
                level = len(heading_match.group(1))
                title = heading_match.group(2)
                current_section = Section(
                    level=level,
                    title=title,
                    content="",
                    subsections=[]
                )
                section_content = []

            elif current_section:
                section_content.append(line)

        # Save last section
        if current_section:
            current_section.content = "\n".join(section_content)
            sections.append(current_section)

        return sections

    def _extract_citations(self, content: str) -> List[str]:
        """Extract citation references from content."""
        # Match [text][id] or [id] citation format
        citation_pattern = r'\[([^\]]+)\]\s*\[([^\]]+)\]|\[([^\]]+)\](?:\[\])?'
        matches = re.findall(citation_pattern, content)

        citations = []
        for match in matches:
            # Extract citation ID (could be in different groups)
            citation_id = match[1] or match[2]
            if citation_id and citation_id not in citations:
                citations.append(citation_id)

        return citations

    def _extract_code_blocks(self, content: str) -> List[CodeBlock]:
        """Extract code blocks from content."""
        code_blocks = []
        lines = content.split("\n")

        i = 0
        while i < len(lines):
            line = lines[i]

            # Match fenced code block
            if line.startswith("```"):
                language = line[3:].strip()
                block_start = i
                i += 1
                block_lines = []

                # Collect code block lines
                while i < len(lines) and not lines[i].startswith("```"):
                    block_lines.append(lines[i])
                    i += 1

                if i < len(lines):
                    code_blocks.append(
                        CodeBlock(
                            language=language,
                            content="\n".join(block_lines),
                            line_start=block_start,
                            line_end=i
                        )
                    )

            i += 1

        return code_blocks

    def _extract_tables(self, content: str) -> List[str]:
        """Extract GFM tables from content."""
        lines = content.split("\n")
        tables = []
        current_table = []

        for line in lines:
            # Check if line is table (contains |)
            if "|" in line and self._is_table_row(line):
                current_table.append(line)
            else:
                # End of table
                if current_table:
                    tables.append("\n".join(current_table))
                    current_table = []

        # Don't forget last table
        if current_table:
            tables.append("\n".join(current_table))

        return tables

    def _is_table_row(self, line: str) -> bool:
        """Check if line is a GFM table row."""
        # Must have at least 2 pipes and reasonable content
        pipe_count = line.count("|")
        if pipe_count < 2:
            return False

        # Check if it looks like a separator row
        cells = line.split("|")
        for cell in cells[1:-1]:  # Skip first/last empty cells
            cell_stripped = cell.strip()
            # Separator rows are all dashes
            if cell_stripped and not all(c in "-:< " for c in cell_stripped):
                return True

        return len(cells) > 2

    def _extract_callouts(self, content: str) -> List[Dict[str, str]]:
        """Extract Docosaurus callouts from content."""
        callouts = []

        # Match :::type Title ... ::: pattern
        callout_pattern = r':::\s*(\w+)\s+([^\n]*)\n(.*?)\n:::'
        matches = re.finditer(callout_pattern, content, re.DOTALL)

        for match in matches:
            callout_type = match.group(1)
            title = match.group(2)
            body = match.group(3)

            callouts.append({
                "type": callout_type,
                "title": title,
                "content": body
            })

        return callouts

    def extract_terms(self, content: str) -> List[str]:
        """Extract capitalized terms (potential glossary terms)."""
        pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b'
        matches = re.findall(pattern, content)

        # Deduplicate
        return list(set(matches))
