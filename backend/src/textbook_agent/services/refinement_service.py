"""Content refinement service for iterative chapter improvement (T048).

Orchestrates:
- Feedback parsing from natural language
- Targeted section regeneration
- Content preservation
- Merge and validation
"""

import logging
import asyncio
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class RefinementTarget:
    """Represents a targeted refinement action."""
    section_name: str
    action: str  # "expand", "simplify", "rewrite", etc.
    instructions: str
    preserve_original: bool = True
    priority: int = 5


@dataclass
class RefinementResult:
    """Result of a refinement operation."""
    chapter_title: str
    sections_modified: List[str]
    sections_preserved: List[str]
    preservation_ratio: float
    original_length: int
    refined_length: int
    modification_score: float
    issues: List[str] = field(default_factory=list)
    quality_score: float = 0.0


class RefinementService:
    """Service for iterative content refinement with preservation."""

    def __init__(
        self,
        llm_client,
        metrics_calculator=None,
        validation_service=None
    ):
        """Initialize refinement service.

        Args:
            llm_client: LLM service for generating refined content
            metrics_calculator: Metrics service for preservation tracking
            validation_service: Validation service for quality checks
        """
        self.llm_client = llm_client
        self.metrics_calculator = metrics_calculator
        self.validation_service = validation_service

    async def refine_chapter(
        self,
        chapter,
        feedback_analysis,
        preserve_ratio_threshold: float = 0.3
    ) -> RefinementResult:
        """Refine a chapter based on parsed feedback.

        Implements iterative refinement:
        1. Parse feedback into targeted actions
        2. For each action, regenerate targeted sections
        3. Preserve non-targeted sections
        4. Merge and validate
        5. Calculate preservation metrics

        Args:
            chapter: Chapter object to refine
            feedback_analysis: FeedbackAnalysis with parsed feedback
            preserve_ratio_threshold: Minimum preservation ratio (0-1)

        Returns:
            RefinementResult with metrics and modified content
        """
        refinement_result = RefinementResult(
            chapter_title=chapter.title,
            sections_modified=[],
            sections_preserved=[],
            preservation_ratio=1.0,
            original_length=self._calculate_chapter_length(chapter),
            refined_length=0,
            modification_score=0.0
        )

        # Group feedback by section
        feedback_by_section = self._group_feedback_by_section(feedback_analysis)

        # Process each section
        for section in chapter.sections:
            section_feedback = feedback_by_section.get(section.title, [])

            if section_feedback:
                # Regenerate this section based on feedback
                refined_section = await self._refine_section(
                    section,
                    section_feedback
                )

                if refined_section:
                    section.content_blocks = refined_section
                    refinement_result.sections_modified.append(section.title)
                else:
                    refinement_result.sections_preserved.append(section.title)
                    refinement_result.issues.append(
                        f"Failed to refine section: {section.title}"
                    )
            else:
                # Preserve this section
                refinement_result.sections_preserved.append(section.title)

        # Calculate preservation metrics
        refined_length = self._calculate_chapter_length(chapter)
        refinement_result.refined_length = refined_length

        if self.metrics_calculator:
            original_text = self._extract_chapter_text(chapter)
            refined_text = self._extract_chapter_text(chapter)  # Already modified

            preservation_metrics = self.metrics_calculator.calculate_preservation_ratio(
                original_text,
                refined_text
            )

            refinement_result.preservation_ratio = preservation_metrics.get(
                "preservation_ratio", 1.0
            )
            refinement_result.modification_score = preservation_metrics.get(
                "modification_score", 0.0
            )

        # Validate preservation threshold
        if refinement_result.preservation_ratio < preserve_ratio_threshold:
            refinement_result.issues.append(
                f"Preservation ratio {refinement_result.preservation_ratio:.1%} "
                f"below threshold {preserve_ratio_threshold:.1%}"
            )

        refinement_result.quality_score = self._calculate_quality_score(refinement_result)

        return refinement_result

    async def _refine_section(
        self,
        section,
        feedback_items: List[Any]
    ) -> Optional[List[Any]]:
        """Refine a single section based on feedback.

        Args:
            section: Section object to refine
            feedback_items: List of feedback items for this section

        Returns:
            List of refined ContentBlocks, or None if refinement failed
        """
        try:
            # Extract current content
            current_content = self._extract_section_text(section)

            # Build refinement instructions
            instructions = self._build_refinement_instructions(feedback_items)

            # Call LLM to generate refined content
            refined_content = await self.llm_client.refine_section(
                section_title=section.title,
                current_content=current_content,
                instructions=instructions
            )

            if not refined_content:
                return None

            # Parse refined content into content blocks
            refined_blocks = self._parse_refined_content(refined_content)

            return refined_blocks

        except Exception as e:
            logger.error(f"Error refining section: {e}")
            return None

    def _group_feedback_by_section(self, feedback_analysis) -> Dict[str, List[Any]]:
        """Group feedback items by target section.

        Args:
            feedback_analysis: FeedbackAnalysis with parsed items

        Returns:
            Dict mapping section names to feedback items
        """
        grouped: Dict[str, List[Any]] = {}

        for feedback in feedback_analysis.items:
            section_name = feedback.target_name
            if section_name not in grouped:
                grouped[section_name] = []
            grouped[section_name].append(feedback)

        return grouped

    def _build_refinement_instructions(self, feedback_items: List[Any]) -> str:
        """Build LLM instructions from feedback items.

        Args:
            feedback_items: List of ParsedFeedback items

        Returns:
            Combined instruction string
        """
        instructions_parts = []

        for feedback in feedback_items:
            instruction = (
                f"- {feedback.action.value.upper()}: {feedback.details}"
            )
            instructions_parts.append(instruction)

        # Prioritize high-priority feedback
        prioritized = sorted(
            feedback_items,
            key=lambda x: x.priority,
            reverse=True
        )

        instructions = "Please make the following refinements:\n"
        instructions += "\n".join(f"- {f.details}" for f in prioritized)

        return instructions

    def _extract_chapter_text(self, chapter) -> str:
        """Extract all text from chapter for preservation calculation."""
        text_parts = [chapter.title]

        for section in chapter.sections:
            text_parts.append(section.title)
            for block in section.content_blocks:
                if hasattr(block, 'content') and block.content:
                    text_parts.append(block.content)

        return "\n".join(text_parts)

    def _extract_section_text(self, section) -> str:
        """Extract all text from section."""
        text_parts = [section.title]

        for block in section.content_blocks:
            if hasattr(block, 'content') and block.content:
                text_parts.append(block.content)

        return "\n".join(text_parts)

    def _parse_refined_content(self, refined_content: str) -> List[Any]:
        """Parse LLM-generated refined content into ContentBlocks.

        Args:
            refined_content: String content from LLM

        Returns:
            List of ContentBlock objects
        """
        # Simple parsing: split into paragraphs
        # In production, this would be more sophisticated
        try:
            from src.textbook_agent.core.models import ContentBlock, ContentType

            blocks = []
            paragraphs = refined_content.split('\n\n')

            for para in paragraphs:
                if para.strip():
                    blocks.append(
                        ContentBlock(
                            type=ContentType.PROSE,
                            content=para.strip()
                        )
                    )

            return blocks if blocks else None

        except Exception as e:
            logger.error(f"Error parsing refined content: {e}")
            return None

    def _calculate_chapter_length(self, chapter) -> int:
        """Calculate total word count in chapter."""
        text = self._extract_chapter_text(chapter)
        return len(text.split())

    def _calculate_quality_score(self, result: RefinementResult) -> float:
        """Calculate overall quality score for refinement.

        Args:
            result: RefinementResult with metrics

        Returns:
            Quality score 0-100
        """
        score = 100.0

        # Factor 1: Preservation (weight: 40%)
        preservation_score = result.preservation_ratio * 100
        score *= 0.6  # Apply negative
        score += preservation_score * 0.4

        # Factor 2: Successful modifications (weight: 30%)
        if result.sections_modified:
            modification_success_rate = (
                len(result.sections_modified) /
                (len(result.sections_modified) + len(result.sections_preserved))
            )
            modification_score = modification_success_rate * 100
            score = score * 0.7 + modification_score * 0.3
        else:
            score *= 0.7  # Penalize no modifications

        # Factor 3: Issues (weight: 30%)
        issue_penalty = len(result.issues) * 10
        score = max(0, score - issue_penalty)

        return min(100, max(0, score))

    def compare_versions(
        self,
        original_chapter,
        refined_chapter
    ) -> Dict[str, Any]:
        """Compare original and refined chapters.

        Args:
            original_chapter: Original chapter object
            refined_chapter: Refined chapter object

        Returns:
            Dict with comparison metrics
        """
        original_text = self._extract_chapter_text(original_chapter)
        refined_text = self._extract_chapter_text(refined_chapter)

        if not self.metrics_calculator:
            return {
                "status": "calculator_unavailable",
                "original_length": len(original_text),
                "refined_length": len(refined_text)
            }

        preservation = self.metrics_calculator.calculate_preservation_ratio(
            original_text,
            refined_text
        )

        return {
            **preservation,
            "original_length": len(original_text),
            "refined_length": len(refined_text),
            "length_change_percentage": (
                ((len(refined_text) - len(original_text)) / len(original_text) * 100)
                if len(original_text) > 0 else 0
            )
        }

    async def batch_refine(
        self,
        chapters: List[Any],
        feedback_by_chapter: Dict[str, Any],
        preserve_ratio_threshold: float = 0.3
    ) -> List[RefinementResult]:
        """Refine multiple chapters.

        Args:
            chapters: List of chapter objects
            feedback_by_chapter: Dict mapping chapter titles to feedback
            preserve_ratio_threshold: Minimum preservation ratio

        Returns:
            List of RefinementResult objects
        """
        results = []

        for chapter in chapters:
            feedback = feedback_by_chapter.get(chapter.title)

            if feedback:
                result = await self.refine_chapter(
                    chapter,
                    feedback,
                    preserve_ratio_threshold
                )
                results.append(result)

        return results

    def get_refinement_stats(self, results: List[RefinementResult]) -> Dict[str, Any]:
        """Get statistics across multiple refinement results.

        Args:
            results: List of RefinementResult objects

        Returns:
            Dict with aggregated statistics
        """
        if not results:
            return {}

        total_sections_modified = sum(len(r.sections_modified) for r in results)
        total_sections_preserved = sum(len(r.sections_preserved) for r in results)
        avg_preservation = sum(r.preservation_ratio for r in results) / len(results)
        avg_quality = sum(r.quality_score for r in results) / len(results)
        total_issues = sum(len(r.issues) for r in results)

        return {
            "total_chapters": len(results),
            "total_sections_modified": total_sections_modified,
            "total_sections_preserved": total_sections_preserved,
            "average_preservation_ratio": round(avg_preservation, 3),
            "average_quality_score": round(avg_quality, 1),
            "total_issues": total_issues,
            "success_rate": (
                sum(1 for r in results if r.quality_score >= 70) / len(results)
            ) if results else 0.0
        }
