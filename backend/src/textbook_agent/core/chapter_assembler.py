"""Chapter assembly orchestrator for combining all content components.

Coordinates:
- Content generation (prose, code, diagrams, tables, callouts)
- Citation embedding and management
- Metadata enhancement
- Structure validation
- Quality scoring
"""

import logging
import asyncio
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

from backend.src.textbook_agent.core.models import (
    Chapter, Section, ContentBlock, Citation, Metadata,
    DifficultyLevel, ContentType
)

logger = logging.getLogger(__name__)


@dataclass
class ChapterAssemblyConfig:
    """Configuration for chapter assembly."""
    validate_before_assembly: bool = True
    embed_citations: bool = True
    calculate_metrics: bool = True
    apply_quality_scoring: bool = True
    optimize_structure: bool = True
    max_sections: int = 20
    min_content_blocks_per_section: int = 2
    target_content_diversity_score: float = 0.7


@dataclass
class AssemblyReport:
    """Report of chapter assembly process."""
    is_successful: bool
    total_sections: int
    total_content_blocks: int
    total_citations: int
    unique_content_types: int
    quality_score: float
    warnings: List[str] = None
    errors: List[str] = None
    assembly_time_ms: float = 0.0

    def __post_init__(self):
        if self.warnings is None:
            self.warnings = []
        if self.errors is None:
            self.errors = []


class ChapterAssembler:
    """Orchestrate chapter assembly from components."""

    def __init__(
        self,
        citation_service=None,
        metrics_calculator=None,
        validation_service=None,
        config: Optional[ChapterAssemblyConfig] = None
    ):
        """Initialize chapter assembler.

        Args:
            citation_service: Service for citation management
            metrics_calculator: Service for metrics calculation
            validation_service: Service for validation
            config: Assembly configuration
        """
        self.citation_service = citation_service
        self.metrics_calculator = metrics_calculator
        self.validation_service = validation_service
        self.config = config or ChapterAssemblyConfig()

    async def assemble_chapter(
        self,
        chapter: Chapter,
        citations_to_embed: Optional[List[Citation]] = None,
        enhance_metadata: bool = True
    ) -> Tuple[Chapter, AssemblyReport]:
        """Assemble and finalize a chapter.

        Args:
            chapter: Chapter object to assemble
            citations_to_embed: Citations to embed in chapter
            enhance_metadata: Whether to enhance metadata

        Returns:
            Tuple of (assembled Chapter, AssemblyReport)
        """
        logger.info(f"Starting chapter assembly: {chapter.title}")

        start_time = datetime.now()
        report = AssemblyReport(
            is_successful=True,
            total_sections=0,
            total_content_blocks=0,
            total_citations=0,
            unique_content_types=0,
            quality_score=0.0
        )

        try:
            # Step 1: Validate structure
            if self.config.validate_before_assembly:
                logger.debug("Validating chapter structure")
                chapter, validation_errors = await self._validate_structure(chapter)
                report.errors.extend(validation_errors)

            # Step 2: Embed citations
            if self.config.embed_citations and citations_to_embed:
                logger.debug(f"Embedding {len(citations_to_embed)} citations")
                chapter = await self._embed_citations(chapter, citations_to_embed)
                report.total_citations = len(chapter.citations)

            # Step 3: Enhance metadata
            if enhance_metadata and self.config.calculate_metrics:
                logger.debug("Enhancing chapter metadata")
                chapter = await self._enhance_metadata(chapter)

            # Step 4: Calculate quality metrics
            if self.config.calculate_metrics:
                logger.debug("Calculating quality metrics")
                chapter, metrics = await self._calculate_metrics(chapter)

            # Step 5: Apply quality scoring
            if self.config.apply_quality_scoring:
                logger.debug("Applying quality scoring")
                quality_score = await self._score_quality(chapter)
                chapter.quality_score = quality_score
                report.quality_score = quality_score

            # Step 6: Optimize structure
            if self.config.optimize_structure:
                logger.debug("Optimizing chapter structure")
                chapter = await self._optimize_structure(chapter)

            # Populate report
            report.total_sections = len(chapter.sections)
            report.total_content_blocks = sum(
                len(s.content_blocks) for s in chapter.sections
            )
            report.total_citations = len(chapter.citations)
            report.unique_content_types = len(self._get_content_types(chapter))

        except Exception as e:
            logger.error(f"Chapter assembly failed: {e}")
            report.is_successful = False
            report.errors.append(f"Assembly error: {str(e)}")

        finally:
            end_time = datetime.now()
            report.assembly_time_ms = (end_time - start_time).total_seconds() * 1000

        logger.info(f"Chapter assembly complete: {chapter.title}")
        return chapter, report

    async def _validate_structure(
        self,
        chapter: Chapter
    ) -> Tuple[Chapter, List[str]]:
        """Validate chapter structure.

        Args:
            chapter: Chapter to validate

        Returns:
            Tuple of (chapter, errors)
        """
        errors = []

        # Validate title
        if not chapter.title or len(chapter.title.strip()) == 0:
            errors.append("Chapter title is empty")

        # Validate metadata
        if not chapter.metadata:
            errors.append("Chapter metadata is missing")
        else:
            if not chapter.metadata.topic:
                errors.append("Metadata: topic is required")
            if not chapter.metadata.learning_objectives:
                errors.append("Metadata: learning objectives are required")

        # Validate sections
        if not chapter.sections:
            errors.append("Chapter has no sections")
        else:
            if len(chapter.sections) > self.config.max_sections:
                errors.append(
                    f"Too many sections: {len(chapter.sections)} > {self.config.max_sections}"
                )

            for i, section in enumerate(chapter.sections):
                if not section.title:
                    errors.append(f"Section {i}: title is empty")

                if len(section.content_blocks) < self.config.min_content_blocks_per_section:
                    errors.append(
                        f"Section {i} ({section.title}): insufficient content blocks "
                        f"({len(section.content_blocks)} < {self.config.min_content_blocks_per_section})"
                    )

        return chapter, errors

    async def _embed_citations(
        self,
        chapter: Chapter,
        citations: List[Citation]
    ) -> Chapter:
        """Embed citations into chapter.

        Args:
            chapter: Chapter object
            citations: Citations to embed

        Returns:
            Chapter with embedded citations
        """
        if not self.citation_service:
            logger.warning("Citation service not available for embedding")
            chapter.citations.extend(citations)
            return chapter

        try:
            # Get chapter markdown for citation embedding
            chapter_markdown = chapter.to_markdown()

            # Embed citations using citation service
            chapter_markdown_with_citations = self.citation_service.embed_citations(
                chapter_markdown,
                citations,
                {}  # citation_placements
            )

            # Add citations to chapter
            chapter.citations.extend(citations)

            logger.debug(f"Embedded {len(citations)} citations")

        except Exception as e:
            logger.warning(f"Citation embedding failed: {e}")

        return chapter

    async def _enhance_metadata(self, chapter: Chapter) -> Chapter:
        """Enhance chapter metadata.

        Args:
            chapter: Chapter object

        Returns:
            Chapter with enhanced metadata
        """
        # Extract keywords from content
        keywords = self._extract_keywords(chapter)
        if keywords:
            chapter.metadata.keywords.extend(keywords)

        # Add sources from citations
        for citation in chapter.citations:
            if citation.source and citation.source not in chapter.metadata.sources:
                chapter.metadata.sources.append(citation.source)

        # Update word count if available
        word_count = chapter.get_word_count()
        chapter.metadata.estimated_word_count = word_count

        # Calculate read time
        if self.metrics_calculator:
            num_code = sum(
                1 for s in chapter.sections
                for b in s.content_blocks
                if b.type == ContentType.CODE
            )
            num_diagrams = sum(
                1 for s in chapter.sections
                for b in s.content_blocks
                if b.type == ContentType.DIAGRAM
            )
            num_tables = sum(
                1 for s in chapter.sections
                for b in s.content_blocks
                if b.type == ContentType.TABLE
            )

            read_time = self.metrics_calculator.estimate_read_time(
                prose_words=word_count,
                code_lines=num_code * 50,
                num_diagrams=num_diagrams,
                num_tables=num_tables
            )
            chapter.metadata.estimated_read_time = read_time.formatted

        logger.debug(f"Enhanced metadata for: {chapter.title}")
        return chapter

    async def _calculate_metrics(
        self,
        chapter: Chapter
    ) -> Tuple[Chapter, Dict[str, Any]]:
        """Calculate chapter metrics.

        Args:
            chapter: Chapter object

        Returns:
            Tuple of (chapter, metrics)
        """
        metrics = {}

        if self.metrics_calculator:
            # Content diversity
            content_types = self._get_content_types(chapter)
            diversity = self.metrics_calculator.calculate_content_diversity(content_types)
            metrics["content_diversity"] = diversity

            # Citation coverage
            word_count = chapter.get_word_count()
            citation_coverage = self.metrics_calculator.calculate_citation_coverage(
                word_count, len(chapter.citations)
            )
            metrics["citation_coverage"] = citation_coverage

        return chapter, metrics

    async def _score_quality(self, chapter: Chapter) -> float:
        """Score overall chapter quality.

        Args:
            chapter: Chapter object

        Returns:
            Quality score (0.0 - 1.0)
        """
        score = 0.5  # Base score

        # Structure quality (0.2 weight)
        num_sections = len(chapter.sections)
        structure_quality = min(1.0, num_sections / 5)  # Good if 5+ sections
        score += 0.2 * structure_quality

        # Content diversity (0.3 weight)
        content_types = self._get_content_types(chapter)
        diversity_quality = min(1.0, len(content_types) / 5)  # Good if 5+ types
        score += 0.3 * diversity_quality

        # Citation coverage (0.2 weight)
        total_blocks = sum(len(s.content_blocks) for s in chapter.sections)
        citation_quality = min(1.0, len(chapter.citations) / max(1, total_blocks / 2))
        score += 0.2 * citation_quality

        # Metadata completeness (0.2 weight)
        metadata_quality = 1.0
        if not chapter.metadata.learning_objectives:
            metadata_quality -= 0.2
        if not chapter.metadata.prerequisites:
            metadata_quality -= 0.1
        if not chapter.metadata.keywords:
            metadata_quality -= 0.1
        score += 0.2 * max(0, metadata_quality)

        return min(1.0, max(0.0, score))

    async def _optimize_structure(self, chapter: Chapter) -> Chapter:
        """Optimize chapter structure.

        Args:
            chapter: Chapter object

        Returns:
            Optimized chapter
        """
        # Remove empty sections
        chapter.sections = [
            s for s in chapter.sections
            if len(s.content_blocks) > 0
        ]

        # Sort sections by type (intro, main, advanced)
        chapter.sections = self._sort_sections(chapter.sections)

        logger.debug(f"Optimized structure: {len(chapter.sections)} sections")
        return chapter

    def _get_content_types(self, chapter: Chapter) -> List[str]:
        """Get unique content types in chapter.

        Args:
            chapter: Chapter object

        Returns:
            List of unique content types
        """
        types = set()
        for section in chapter.sections:
            for block in section.content_blocks:
                types.add(block.type.value)
        return list(types)

    def _extract_keywords(self, chapter: Chapter) -> List[str]:
        """Extract keywords from chapter content.

        Args:
            chapter: Chapter object

        Returns:
            List of extracted keywords
        """
        keywords = set()

        # Add from title
        title_words = chapter.title.split()
        keywords.update([w.lower() for w in title_words if len(w) > 3])

        # Add from learning objectives
        for obj in chapter.metadata.learning_objectives:
            words = obj.split()
            keywords.update([w.lower() for w in words if len(w) > 3])

        # Add from section titles
        for section in chapter.sections:
            words = section.title.split()
            keywords.update([w.lower() for w in words if len(w) > 3])

        return sorted(list(keywords))[:10]  # Top 10 keywords

    def _sort_sections(self, sections: List[Section]) -> List[Section]:
        """Sort sections by logical order.

        Args:
            sections: List of sections

        Returns:
            Sorted sections
        """
        # Simple heuristic: intro/overview first, advanced last
        intro_keywords = ["introduction", "overview", "background", "basics"]
        advanced_keywords = ["advanced", "expert", "optimization", "best practices"]

        intro_sections = []
        main_sections = []
        advanced_sections = []

        for section in sections:
            title_lower = section.title.lower()

            if any(kw in title_lower for kw in intro_keywords):
                intro_sections.append(section)
            elif any(kw in title_lower for kw in advanced_keywords):
                advanced_sections.append(section)
            else:
                main_sections.append(section)

        return intro_sections + main_sections + advanced_sections

    def get_assembly_metrics(self, report: AssemblyReport) -> Dict[str, Any]:
        """Get assembly metrics from report.

        Args:
            report: AssemblyReport

        Returns:
            Dictionary with metrics
        """
        return {
            "total_sections": report.total_sections,
            "total_content_blocks": report.total_content_blocks,
            "total_citations": report.total_citations,
            "unique_content_types": report.unique_content_types,
            "quality_score": report.quality_score,
            "assembly_time_ms": report.assembly_time_ms,
            "errors_count": len(report.errors),
            "warnings_count": len(report.warnings)
        }
