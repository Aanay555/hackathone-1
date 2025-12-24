"""Metrics utility for calculating content statistics and quality measures.

Calculates:
- Read time estimation
- Content diversity scoring
- Word count analysis
- Code block complexity
"""

import logging
from typing import Dict, List, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ReadTimeEstimate:
    """Estimated reading time for content."""
    minutes: int
    formatted: str  # e.g., "15 minutes"
    breakdown: Dict[str, int]  # type -> minutes


class MetricsCalculator:
    """Calculate metrics for textbook chapters."""

    # Reading speeds (words per minute)
    PROSE_WPM = 200
    CODE_WPM = 100  # Slower for code
    DIAGRAM_TIME = 2  # minutes per diagram
    TABLE_TIME = 1  # minutes per table

    def __init__(self):
        """Initialize metrics calculator."""
        pass

    def estimate_read_time(
        self,
        prose_words: int = 0,
        code_lines: int = 0,
        num_diagrams: int = 0,
        num_tables: int = 0
    ) -> ReadTimeEstimate:
        """Estimate reading time for content.

        Args:
            prose_words: Number of words in prose sections
            code_lines: Number of code lines
            num_diagrams: Number of diagrams
            num_tables: Number of tables

        Returns:
            ReadTimeEstimate with breakdown
        """
        # Calculate time per content type
        prose_time = max(1, prose_words // self.PROSE_WPM)
        code_words = max(0, code_lines // 10)  # ~10 lines per 100 words estimate
        code_time = max(0, code_words // self.CODE_WPM)
        diagram_time = num_diagrams * self.DIAGRAM_TIME
        table_time = num_tables * self.TABLE_TIME

        # Total time (minimum 5 minutes)
        total_minutes = max(5, prose_time + code_time + diagram_time + table_time)

        # Format string
        if total_minutes < 60:
            formatted = f"{total_minutes} minutes"
        else:
            hours = total_minutes // 60
            mins = total_minutes % 60
            formatted = f"{hours}h {mins}m" if mins > 0 else f"{hours}h"

        breakdown = {
            "prose": prose_time,
            "code": code_time,
            "diagrams": diagram_time,
            "tables": table_time
        }

        return ReadTimeEstimate(
            minutes=total_minutes,
            formatted=formatted,
            breakdown=breakdown
        )

    def calculate_content_diversity(self, content_types: List[str]) -> Dict[str, Any]:
        """Calculate content diversity score.

        Args:
            content_types: List of content types (prose, code, diagram, etc.)

        Returns:
            Diversity metrics
        """
        unique_types = set(content_types)
        type_counts = {}

        for ctype in content_types:
            type_counts[ctype] = type_counts.get(ctype, 0) + 1

        # Diversity score: based on number of unique types and distribution
        # Perfect: 4+ types, evenly distributed
        # Good: 3 types
        # Fair: 2 types
        # Poor: 1 type

        num_unique = len(unique_types)

        if num_unique >= 4:
            diversity_score = 90
        elif num_unique == 3:
            diversity_score = 70
        elif num_unique == 2:
            diversity_score = 50
        else:
            diversity_score = 30

        # Adjust based on distribution evenness
        total = len(content_types)
        if total > 0:
            expected_per_type = total / num_unique
            variance = sum((count - expected_per_type) ** 2 for count in type_counts.values())
            evenness = 1.0 - (variance / (total ** 2))  # 0-1
            diversity_score = int(diversity_score * (0.7 + evenness * 0.3))

        recommendation = self._get_diversity_recommendation(num_unique, type_counts)

        return {
            "unique_types": num_unique,
            "type_distribution": type_counts,
            "diversity_score": diversity_score,
            "rating": self._rate_diversity(diversity_score),
            "recommendation": recommendation
        }

    def calculate_content_coverage(
        self,
        sections: int,
        subsections: int = 0,
        total_content_blocks: int = 0
    ) -> Dict[str, Any]:
        """Calculate content coverage metrics.

        Args:
            sections: Number of main sections
            subsections: Number of subsections
            total_content_blocks: Total content blocks

        Returns:
            Coverage metrics
        """
        total_sections = sections + subsections

        # Content density: blocks per section
        if total_sections > 0:
            density = total_content_blocks / total_sections
        else:
            density = 0

        coverage = {
            "main_sections": sections,
            "total_sections": total_sections,
            "total_content_blocks": total_content_blocks,
            "blocks_per_section": round(density, 2),
            "is_comprehensive": total_sections >= 3 and total_content_blocks >= 5
        }

        return coverage

    def calculate_code_complexity(self, code_snippets: List[str]) -> Dict[str, Any]:
        """Calculate complexity metrics for code examples.

        Args:
            code_snippets: List of code strings

        Returns:
            Code complexity metrics
        """
        total_lines = sum(len(code.split("\n")) for code in code_snippets)
        total_words = sum(len(code.split()) for code in code_snippets)
        avg_snippet_length = total_lines / len(code_snippets) if code_snippets else 0

        # Estimate complexity
        # Simple: <20 lines
        # Medium: 20-50 lines
        # Complex: >50 lines
        if total_lines < 20:
            complexity = "simple"
        elif total_lines < 50:
            complexity = "medium"
        else:
            complexity = "complex"

        return {
            "total_lines": total_lines,
            "total_words": total_words,
            "num_snippets": len(code_snippets),
            "average_snippet_length": round(avg_snippet_length, 1),
            "complexity_level": complexity
        }

    def calculate_citation_coverage(
        self,
        total_words: int,
        num_citations: int
    ) -> Dict[str, Any]:
        """Calculate citation coverage in content.

        Args:
            total_words: Total word count
            num_citations: Number of citations

        Returns:
            Citation coverage metrics
        """
        # Citation density: citations per 1000 words
        if total_words > 0:
            density = (num_citations / total_words) * 1000
        else:
            density = 0

        # Rate citation coverage
        if density >= 10:
            rating = "excellent"
        elif density >= 5:
            rating = "good"
        elif density >= 2:
            rating = "fair"
        else:
            rating = "poor"

        return {
            "num_citations": num_citations,
            "total_words": total_words,
            "citations_per_1000_words": round(density, 2),
            "rating": rating
        }

    def calculate_overall_quality(
        self,
        diversity_score: int,
        citation_coverage: str,  # excellent, good, fair, poor
        validation_errors: int,
        validation_warnings: int
    ) -> Dict[str, Any]:
        """Calculate overall chapter quality score.

        Args:
            diversity_score: Content diversity (0-100)
            citation_coverage: Citation coverage rating
            validation_errors: Number of validation errors
            validation_warnings: Number of validation warnings

        Returns:
            Overall quality metrics
        """
        # Start with diversity score (max 100)
        score = diversity_score

        # Citation coverage adjustment (-20 to +20)
        coverage_adjustment = {
            "excellent": 20,
            "good": 10,
            "fair": 0,
            "poor": -20
        }
        score += coverage_adjustment.get(citation_coverage, 0)

        # Validation penalties (-5 per error, -2 per warning)
        score -= validation_errors * 5
        score -= validation_warnings * 2

        # Clamp to 0-100
        score = max(0, min(100, score))

        rating = self._rate_quality(score)

        return {
            "overall_score": score,
            "rating": rating,
            "breakdown": {
                "diversity": diversity_score,
                "citations": coverage_adjustment.get(citation_coverage, 0),
                "validation_penalty": -(validation_errors * 5 + validation_warnings * 2)
            }
        }

    # ===========================
    # Helper Methods
    # ===========================

    def _get_diversity_recommendation(self, num_types: int, type_counts: Dict[str, int]) -> str:
        """Get recommendation for improving content diversity."""
        if num_types >= 4:
            return "Excellent content diversity! Chapter includes prose, code, diagrams, and other elements."
        elif num_types == 3:
            missing = self._identify_missing_types(type_counts)
            return f"Good diversity. Consider adding: {missing}"
        elif num_types == 2:
            missing = self._identify_missing_types(type_counts)
            return f"Fair diversity. Add more variety: {missing}"
        else:
            return "Poor diversity. Add code examples, diagrams, or callouts to improve engagement."

    def _identify_missing_types(self, type_counts: Dict[str, int]) -> str:
        """Identify content types not present."""
        all_types = {"prose", "code", "diagram", "table", "callout"}
        present = set(type_counts.keys())
        missing = all_types - present
        return ", ".join(missing) if missing else "nothing"

    def _rate_diversity(self, score: int) -> str:
        """Rate diversity score."""
        if score >= 80:
            return "excellent"
        elif score >= 60:
            return "good"
        elif score >= 40:
            return "fair"
        else:
            return "poor"

    def _rate_quality(self, score: int) -> str:
        """Rate overall quality score."""
        if score >= 85:
            return "excellent"
        elif score >= 70:
            return "good"
        elif score >= 50:
            return "fair"
        else:
            return "poor"

    def calculate_preservation_ratio(
        self,
        original_content: str,
        refined_content: str
    ) -> Dict[str, Any]:
        """Calculate preservation ratio during refinement (T050).

        Measures what portion of original content is retained in refined version.

        Args:
            original_content: Original chapter/section text
            refined_content: Refined chapter/section text

        Returns:
            Dict with preservation metrics:
            - preservation_ratio: 0-1 (1.0 = perfect preservation)
            - words_preserved: Number of original words kept
            - words_removed: Number of original words removed
            - words_added: Number of new words added
            - character_similarity: Levenshtein-based similarity
            - content_retention_percentage: Percentage of original kept
            - modification_score: How much was changed (0-100)
        """
        if not original_content or not refined_content:
            return {
                "preservation_ratio": 0.0,
                "words_preserved": 0,
                "words_removed": 0,
                "words_added": 0,
                "character_similarity": 0.0,
                "content_retention_percentage": 0.0,
                "modification_score": 100,
                "status": "empty_content"
            }

        # Calculate word-level metrics
        original_words = set(original_content.lower().split())
        refined_words = set(refined_content.lower().split())

        preserved_words = original_words & refined_words
        removed_words = original_words - refined_words
        added_words = refined_words - original_words

        words_preserved_count = len(preserved_words)
        words_removed_count = len(removed_words)
        words_added_count = len(added_words)

        # Calculate preservation ratio
        total_original_words = len(original_words)
        preservation_ratio = (
            words_preserved_count / total_original_words
            if total_original_words > 0 else 0.0
        )

        # Calculate character-level similarity (simple approach)
        original_chars = len(original_content)
        refined_chars = len(refined_content)
        char_diff = abs(original_chars - refined_chars)
        character_similarity = 1.0 - (char_diff / max(original_chars, refined_chars))

        # Calculate content retention percentage
        content_retention_percentage = preservation_ratio * 100

        # Calculate modification score (0-100, higher = more changed)
        modification_score = min(
            100,
            ((words_removed_count + words_added_count) / (total_original_words + 1)) * 100
        )

        return {
            "preservation_ratio": round(preservation_ratio, 3),
            "words_preserved": words_preserved_count,
            "words_removed": words_removed_count,
            "words_added": words_added_count,
            "character_similarity": round(character_similarity, 3),
            "content_retention_percentage": round(content_retention_percentage, 1),
            "modification_score": round(modification_score, 1),
            "status": self._rate_preservation(preservation_ratio)
        }

    def _rate_preservation(self, ratio: float) -> str:
        """Rate content preservation quality.

        Args:
            ratio: Preservation ratio (0-1)

        Returns:
            Rating string
        """
        if ratio >= 0.9:
            return "excellent"  # > 90% preserved
        elif ratio >= 0.7:
            return "good"       # > 70% preserved
        elif ratio >= 0.5:
            return "moderate"   # > 50% preserved
        elif ratio >= 0.3:
            return "significant_changes"  # > 30% preserved
        else:
            return "major_rewrite"       # < 30% preserved

    def compare_multiple_versions(
        self,
        versions: Dict[str, str]
    ) -> Dict[str, Dict[str, Any]]:
        """Compare preservation across multiple versions.

        Args:
            versions: Dict mapping version names to content

        Returns:
            Dict of comparison metrics for each version
        """
        results = {}

        if not versions:
            return results

        # Get the first version as baseline
        baseline_name = list(versions.keys())[0]
        baseline_content = versions[baseline_name]

        for version_name, content in versions.items():
            if version_name == baseline_name:
                results[version_name] = {
                    "is_baseline": True,
                    "preservation_ratio": 1.0,
                    "modification_score": 0,
                    "status": "baseline"
                }
            else:
                metrics = self.calculate_preservation_ratio(baseline_content, content)
                results[version_name] = metrics

        return results
