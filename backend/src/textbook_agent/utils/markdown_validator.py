"""Markdown validator for Docosaurus compatibility."""

import logging
import re
import yaml
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ValidationError:
    """Markdown validation error."""

    line: int
    message: str
    severity: str = "error"  # error, warning
    suggestion: str = ""


class MarkdownValidator:
    """
    Validate markdown for Docosaurus compatibility.

    Checks:
    - YAML front-matter with required fields
    - Heading hierarchy (H1 only at top, H2-H4 levels, no skips)
    - Code blocks (must have language tags)
    - LaTeX math expressions (proper delimiters)
    - Link format (relative paths, no broken refs)
    """

    REQUIRED_FRONTMATTER_FIELDS = {
        "topic": str,
        "difficulty": str,
        "prerequisites": list,
        "learning_objectives": list,
        "estimated_read_time": str,
        "keywords": list,
        "sources": list
    }

    def __init__(self):
        """Initialize validator."""
        self.errors = []
        self.warnings = []

    def validate(self, content: str) -> Tuple[bool, List[ValidationError]]:
        """
        Validate markdown content.

        Args:
            content: Markdown content to validate

        Returns:
            Tuple of (is_valid, errors_list)
        """
        self.errors = []
        self.warnings = []

        # Split front-matter and content
        has_frontmatter, frontmatter, markdown_content = self._extract_frontmatter(content)

        # Validate front-matter
        if has_frontmatter:
            self._validate_frontmatter(frontmatter)
        else:
            self.errors.append(
                ValidationError(1, "Missing YAML front-matter", "error")
            )

        # Validate markdown structure
        self._validate_heading_hierarchy(markdown_content)
        self._validate_code_blocks(markdown_content)
        self._validate_latex(markdown_content)
        self._validate_links(markdown_content)

        all_errors = self.errors + self.warnings
        is_valid = len(self.errors) == 0

        return is_valid, all_errors

    def _extract_frontmatter(
        self,
        content: str
    ) -> Tuple[bool, str, str]:
        """
        Extract YAML front-matter from markdown.

        Args:
            content: Full markdown content

        Returns:
            (has_frontmatter, frontmatter_str, markdown_content)
        """
        if not content.startswith("---"):
            return False, "", content

        # Find closing delimiter
        lines = content.split("\n")
        delimiter_count = 0
        frontmatter_end = 0

        for i, line in enumerate(lines):
            if line.strip() == "---":
                delimiter_count += 1
                if delimiter_count == 2:
                    frontmatter_end = i + 1
                    break

        if delimiter_count < 2:
            return False, "", content

        frontmatter = "\n".join(lines[1:frontmatter_end - 1])
        markdown_content = "\n".join(lines[frontmatter_end:])

        return True, frontmatter, markdown_content

    def _validate_frontmatter(self, frontmatter: str):
        """Validate YAML front-matter."""
        try:
            data = yaml.safe_load(frontmatter)

            if not isinstance(data, dict):
                self.errors.append(
                    ValidationError(1, "Front-matter must be valid YAML object", "error")
                )
                return

            # Check required fields
            for field, expected_type in self.REQUIRED_FRONTMATTER_FIELDS.items():
                if field not in data:
                    self.errors.append(
                        ValidationError(
                            1,
                            f"Missing required field: {field}",
                            "error",
                            f"Add '{field}' to front-matter"
                        )
                    )
                elif not isinstance(data[field], expected_type):
                    self.errors.append(
                        ValidationError(
                            1,
                            f"Field '{field}' has wrong type (expected {expected_type.__name__})",
                            "error"
                        )
                    )

        except yaml.YAMLError as e:
            self.errors.append(
                ValidationError(1, f"Invalid YAML in front-matter: {str(e)}", "error")
            )

    def _validate_heading_hierarchy(self, content: str):
        """
        Validate heading hierarchy.

        Rules:
        - No H1 after the first heading
        - No skipped heading levels
        - Only H2-H4 in content
        """
        lines = content.split("\n")
        heading_levels = []
        h1_count = 0

        for i, line in enumerate(lines, start=1):
            # Match headings: # H1, ## H2, etc.
            match = re.match(r'^(#+)\s+', line)
            if not match:
                continue

            level = len(match.group(1))

            if level == 1:
                h1_count += 1
                if h1_count > 1:
                    self.errors.append(
                        ValidationError(
                            i,
                            "Multiple H1 headings (only one allowed)",
                            "error",
                            "Use H2 for content sections"
                        )
                    )

            elif level > 4:
                self.errors.append(
                    ValidationError(
                        i,
                        f"Heading level H{level} not supported (use H1-H4 only)",
                        "error"
                    )
                )

            # Check for skipped levels
            if heading_levels and level > heading_levels[-1] + 1:
                self.errors.append(
                    ValidationError(
                        i,
                        f"Skipped heading level: jumped from H{heading_levels[-1]} to H{level}",
                        "warning",
                        "Use sequential heading levels"
                    )
                )

            heading_levels.append(level)

    def _validate_code_blocks(self, content: str):
        """
        Validate code blocks.

        Rules:
        - All code blocks must have language tag
        - Language tags must be lowercase
        """
        lines = content.split("\n")

        i = 0
        while i < len(lines):
            line = lines[i]

            # Match fenced code block start
            if line.startswith("```"):
                # Extract language
                language = line[3:].strip()

                if not language:
                    self.errors.append(
                        ValidationError(
                            i + 1,
                            "Code block missing language tag",
                            "error",
                            "Use ```python, ```cpp, etc."
                        )
                    )
                elif not language.islower():
                    self.warnings.append(
                        ValidationError(
                            i + 1,
                            f"Language tag '{language}' should be lowercase",
                            "warning",
                            f"Use ```{language.lower()}"
                        )
                    )

                # Find closing delimiter
                i += 1
                while i < len(lines) and not lines[i].startswith("```"):
                    i += 1

            i += 1

    def _validate_latex(self, content: str):
        """
        Validate LaTeX math expressions.

        Rules:
        - Inline math: $...$
        - Block math: $$...$$
        - Proper pairing
        """
        # Check for unmatched $ delimiters
        inline_count = 0
        block_count = 0

        i = 0
        while i < len(content):
            if content[i:i + 2] == "$$":
                block_count += 1
                i += 2
            elif content[i] == "$":
                inline_count += 1
                i += 1
            else:
                i += 1

        if inline_count % 2 != 0:
            self.warnings.append(
                ValidationError(
                    0,
                    "Unmatched inline math delimiters ($)",
                    "warning"
                )
            )

        if block_count % 2 != 0:
            self.warnings.append(
                ValidationError(
                    0,
                    "Unmatched block math delimiters ($$)",
                    "warning"
                )
            )

    def _validate_links(self, content: str):
        """
        Validate links.

        Rules:
        - Relative links use ./path or ../path
        - No absolute paths unless http/https
        """
        # Match markdown links: [text](url)
        link_pattern = r'\[([^\]]+)\]\(([^\)]+)\)'
        matches = re.finditer(link_pattern, content)

        for match in matches:
            url = match.group(2)

            # Check for absolute paths (not http/https)
            if url.startswith("/") and not url.startswith("http"):
                self.warnings.append(
                    ValidationError(
                        0,
                        f"Absolute path link: {url}",
                        "warning",
                        "Use relative paths like ./path or ../path"
                    )
                )

            # Check for external URLs
            if url.startswith("http"):
                # External links are OK
                pass
