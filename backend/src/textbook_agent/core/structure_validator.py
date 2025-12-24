"""Content structure validator for chapter integrity and consistency.

Validates:
- Chapter hierarchy
- Section organization
- Content block integrity
- Citation references
- Metadata consistency
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass

from backend.src.textbook_agent.core.models import (
    Chapter, Section, ContentBlock, ContentType
)

logger = logging.getLogger(__name__)


@dataclass
class ValidationError:
    """Represents a validation error."""
    level: str  # "error", "warning", "info"
    category: str  # "structure", "content", "metadata", "citations"
    message: str
    location: Optional[str] = None  # e.g., "Section 3", "Content Block 5"


@dataclass
class StructureValidationResult:
    """Result of structure validation."""
    is_valid: bool
    errors: List[ValidationError]
    warnings: List[ValidationError]
    info_messages: List[ValidationError]
    total_issues: int = 0

    def __post_init__(self):
        self.total_issues = len(self.errors) + len(self.warnings)


class StructureValidator:
    """Validate chapter structure and content integrity."""

    def __init__(self):
        """Initialize structure validator."""
        self.min_sections = 1
        self.max_sections = 50
        self.min_content_per_section = 1
        self.max_content_per_section = 20
        self.min_section_title_length = 3
        self.max_section_title_length = 100

    def validate_chapter_structure(
        self,
        chapter: Chapter,
        strict_mode: bool = False
    ) -> StructureValidationResult:
        """Validate complete chapter structure.

        Args:
            chapter: Chapter to validate
            strict_mode: If True, enforce stricter validation rules

        Returns:
            StructureValidationResult with all issues
        """
        logger.debug(f"Validating chapter structure: {chapter.title}")

        errors = []
        warnings = []
        info_messages = []

        # Validate chapter-level structure
        chapter_errors = self._validate_chapter_level(chapter, strict_mode)
        errors.extend([e for e in chapter_errors if e.level == "error"])
        warnings.extend([e for e in chapter_errors if e.level == "warning"])

        # Validate sections
        for i, section in enumerate(chapter.sections):
            section_errors = self._validate_section(section, i, strict_mode)
            errors.extend([e for e in section_errors if e.level == "error"])
            warnings.extend([e for e in section_errors if e.level == "warning"])
            info_messages.extend([e for e in section_errors if e.level == "info"])

        # Validate citations
        citation_errors = self._validate_citations(chapter)
        errors.extend([e for e in citation_errors if e.level == "error"])
        warnings.extend([e for e in citation_errors if e.level == "warning"])

        # Validate metadata consistency
        metadata_errors = self._validate_metadata_consistency(chapter)
        errors.extend([e for e in metadata_errors if e.level == "error"])
        warnings.extend([e for e in metadata_errors if e.level == "warning"])

        is_valid = len(errors) == 0

        result = StructureValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            info_messages=info_messages
        )

        logger.debug(
            f"Validation complete: {len(errors)} errors, "
            f"{len(warnings)} warnings, {len(info_messages)} info"
        )

        return result

    def _validate_chapter_level(
        self,
        chapter: Chapter,
        strict_mode: bool = False
    ) -> List[ValidationError]:
        """Validate chapter-level structure.

        Args:
            chapter: Chapter to validate
            strict_mode: Strict validation flag

        Returns:
            List of validation errors
        """
        errors = []

        # Validate title
        if not chapter.title or len(chapter.title.strip()) == 0:
            errors.append(ValidationError(
                level="error",
                category="structure",
                message="Chapter title is empty",
                location="Chapter"
            ))

        if chapter.title and len(chapter.title) > 200:
            errors.append(ValidationError(
                level="warning",
                category="structure",
                message=f"Chapter title is very long: {len(chapter.title)} characters",
                location="Chapter"
            ))

        # Validate metadata
        if not chapter.metadata:
            errors.append(ValidationError(
                level="error",
                category="metadata",
                message="Chapter metadata is missing",
                location="Chapter"
            ))
        else:
            if not chapter.metadata.topic:
                errors.append(ValidationError(
                    level="error",
                    category="metadata",
                    message="Metadata: topic is empty",
                    location="Chapter"
                ))

            if not chapter.metadata.learning_objectives:
                errors.append(ValidationError(
                    level="error" if strict_mode else "warning",
                    category="metadata",
                    message="Metadata: learning objectives are empty",
                    location="Chapter"
                ))

            if not chapter.metadata.difficulty:
                errors.append(ValidationError(
                    level="error",
                    category="metadata",
                    message="Metadata: difficulty is not set",
                    location="Chapter"
                ))

        # Validate sections count
        num_sections = len(chapter.sections)
        if num_sections < self.min_sections:
            errors.append(ValidationError(
                level="error",
                category="structure",
                message=f"Too few sections: {num_sections} < {self.min_sections}",
                location="Chapter"
            ))

        if num_sections > self.max_sections:
            errors.append(ValidationError(
                level="warning",
                category="structure",
                message=f"Too many sections: {num_sections} > {self.max_sections}",
                location="Chapter"
            ))

        return errors

    def _validate_section(
        self,
        section: Section,
        index: int,
        strict_mode: bool = False
    ) -> List[ValidationError]:
        """Validate a single section.

        Args:
            section: Section to validate
            index: Section index
            strict_mode: Strict validation flag

        Returns:
            List of validation errors
        """
        errors = []
        location = f"Section {index + 1}"

        # Validate title
        if not section.title or len(section.title.strip()) == 0:
            errors.append(ValidationError(
                level="error",
                category="structure",
                message="Section title is empty",
                location=location
            ))
        else:
            if len(section.title) < self.min_section_title_length:
                errors.append(ValidationError(
                    level="warning",
                    category="structure",
                    message=f"Section title is very short: '{section.title}'",
                    location=location
                ))

            if len(section.title) > self.max_section_title_length:
                errors.append(ValidationError(
                    level="warning",
                    category="structure",
                    message=f"Section title is very long: {len(section.title)} characters",
                    location=location
                ))

        # Validate level
        if not (1 <= section.level <= 3):
            errors.append(ValidationError(
                level="warning",
                category="structure",
                message=f"Section level is out of range: {section.level} (should be 1-3)",
                location=location
            ))

        # Validate content blocks
        num_blocks = len(section.content_blocks)
        if num_blocks < self.min_content_per_section:
            errors.append(ValidationError(
                level="warning" if strict_mode else "info",
                category="content",
                message=f"Section has few content blocks: {num_blocks}",
                location=location
            ))

        if num_blocks > self.max_content_per_section:
            errors.append(ValidationError(
                level="warning",
                category="content",
                message=f"Section has many content blocks: {num_blocks} > {self.max_content_per_section}",
                location=location
            ))

        # Validate individual content blocks
        for i, block in enumerate(section.content_blocks):
            block_location = f"{location}, Block {i + 1}"

            if not block.type:
                errors.append(ValidationError(
                    level="error",
                    category="content",
                    message="Content block has no type",
                    location=block_location
                ))

            if not block.content or len(block.content.strip()) == 0:
                errors.append(ValidationError(
                    level="error",
                    category="content",
                    message="Content block is empty",
                    location=block_location
                ))

            # Type-specific validation
            if block.type == ContentType.CODE:
                if not block.language:
                    errors.append(ValidationError(
                        level="warning",
                        category="content",
                        message="Code block has no language specified",
                        location=block_location
                    ))

            if block.type == ContentType.DIAGRAM:
                if not block.metadata or "format" not in block.metadata:
                    errors.append(ValidationError(
                        level="info",
                        category="content",
                        message="Diagram block has no format metadata",
                        location=block_location
                    ))

        # Validate content type diversity in strict mode
        if strict_mode and num_blocks > 0:
            types = set(b.type for b in section.content_blocks)
            if len(types) == 1:
                errors.append(ValidationError(
                    level="warning",
                    category="content",
                    message="Section has only one type of content block",
                    location=location
                ))

        return errors

    def _validate_citations(self, chapter: Chapter) -> List[ValidationError]:
        """Validate citations in chapter.

        Args:
            chapter: Chapter to validate

        Returns:
            List of validation errors
        """
        errors = []

        # Check if chapter has citations
        num_citations = len(chapter.citations)
        total_blocks = sum(len(s.content_blocks) for s in chapter.sections)

        if num_citations == 0 and total_blocks > 0:
            errors.append(ValidationError(
                level="warning",
                category="citations",
                message="Chapter has no citations",
                location="Chapter"
            ))

        # Check citation quality
        for i, citation in enumerate(chapter.citations):
            location = f"Citation {i + 1}"

            if not citation.source_id:
                errors.append(ValidationError(
                    level="error",
                    category="citations",
                    message="Citation has no source_id",
                    location=location
                ))

            if not citation.title:
                errors.append(ValidationError(
                    level="warning",
                    category="citations",
                    message="Citation has no title",
                    location=location
                ))

            if citation.confidence and (not (0 <= citation.confidence <= 1)):
                errors.append(ValidationError(
                    level="error",
                    category="citations",
                    message=f"Citation confidence out of range: {citation.confidence}",
                    location=location
                ))

        return errors

    def _validate_metadata_consistency(self, chapter: Chapter) -> List[ValidationError]:
        """Validate metadata consistency.

        Args:
            chapter: Chapter to validate

        Returns:
            List of validation errors
        """
        errors = []

        if not chapter.metadata:
            return errors

        metadata = chapter.metadata

        # Check consistency between difficulty and prerequisites
        if metadata.difficulty and metadata.prerequisites:
            from backend.src.textbook_agent.core.models import DifficultyLevel

            if metadata.difficulty == DifficultyLevel.BEGINNER and len(metadata.prerequisites) > 2:
                errors.append(ValidationError(
                    level="warning",
                    category="metadata",
                    message="Beginner chapter has many prerequisites",
                    location="Metadata"
                ))

        # Check if learning objectives match content
        num_sections = len(chapter.sections)
        num_objectives = len(metadata.learning_objectives or [])

        if num_objectives == 0:
            errors.append(ValidationError(
                level="warning",
                category="metadata",
                message="No learning objectives defined",
                location="Metadata"
            ))

        if num_objectives > num_sections * 3:
            errors.append(ValidationError(
                level="warning",
                category="metadata",
                message=f"Too many learning objectives ({num_objectives}) for content scope",
                location="Metadata"
            ))

        # Check estimated word count
        if metadata.estimated_word_count and metadata.estimated_word_count > 0:
            actual_word_count = chapter.get_word_count()
            ratio = actual_word_count / max(1, metadata.estimated_word_count)

            if ratio < 0.5 or ratio > 2.0:
                errors.append(ValidationError(
                    level="info",
                    category="metadata",
                    message=f"Estimated word count ({metadata.estimated_word_count}) "
                            f"differs significantly from actual ({actual_word_count})",
                    location="Metadata"
                ))

        return errors

    def get_validation_summary(
        self,
        result: StructureValidationResult
    ) -> Dict[str, Any]:
        """Get summary of validation result.

        Args:
            result: StructureValidationResult

        Returns:
            Dictionary with summary
        """
        return {
            "is_valid": result.is_valid,
            "num_errors": len(result.errors),
            "num_warnings": len(result.warnings),
            "num_info_messages": len(result.info_messages),
            "total_issues": result.total_issues,
            "error_categories": self._group_by_category(result.errors),
            "warning_categories": self._group_by_category(result.warnings)
        }

    def _group_by_category(
        self,
        validation_errors: List[ValidationError]
    ) -> Dict[str, int]:
        """Group validation errors by category.

        Args:
            validation_errors: List of validation errors

        Returns:
            Dictionary mapping category to count
        """
        categories = {}
        for error in validation_errors:
            categories[error.category] = categories.get(error.category, 0) + 1
        return categories
