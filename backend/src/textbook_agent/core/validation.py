"""Validation service orchestrating all validators for chapters.

Provides unified validation interface that runs:
- Markdown validation
- Citation validation
- Glossary validation
- Hallucination detection
"""

import logging
from typing import Dict, List, Any
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ValidationReport:
    """Complete validation report for a chapter."""
    is_valid: bool
    total_errors: int
    total_warnings: int
    markdown_errors: List[Dict[str, Any]] = field(default_factory=list)
    markdown_warnings: List[Dict[str, Any]] = field(default_factory=list)
    citation_errors: List[str] = field(default_factory=list)
    citation_warnings: List[str] = field(default_factory=list)
    glossary_issues: List[Dict[str, Any]] = field(default_factory=list)
    hallucination_flags: List[Dict[str, Any]] = field(default_factory=list)
    quality_score: float = 0.0
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "is_valid": self.is_valid,
            "total_errors": self.total_errors,
            "total_warnings": self.total_warnings,
            "markdown_errors": self.markdown_errors,
            "markdown_warnings": self.markdown_warnings,
            "citation_errors": self.citation_errors,
            "citation_warnings": self.citation_warnings,
            "glossary_issues": self.glossary_issues,
            "hallucination_flags": self.hallucination_flags,
            "quality_score": self.quality_score,
            "recommendations": self.recommendations
        }

    def add_markdown_error(self, error: Dict[str, Any]) -> None:
        """Add markdown validation error."""
        self.markdown_errors.append(error)
        self.total_errors += 1

    def add_markdown_warning(self, warning: Dict[str, Any]) -> None:
        """Add markdown validation warning."""
        self.markdown_warnings.append(warning)
        self.total_warnings += 1

    def add_citation_error(self, error: str) -> None:
        """Add citation validation error."""
        self.citation_errors.append(error)
        self.total_errors += 1

    def add_citation_warning(self, warning: str) -> None:
        """Add citation validation warning."""
        self.citation_warnings.append(warning)
        self.total_warnings += 1

    def add_glossary_issue(self, issue: Dict[str, Any]) -> None:
        """Add glossary issue."""
        self.glossary_issues.append(issue)
        if issue.get("severity") == "error":
            self.total_errors += 1
        elif issue.get("severity") == "warning":
            self.total_warnings += 1

    def add_hallucination_flag(self, flag: Dict[str, Any]) -> None:
        """Add hallucination flag."""
        self.hallucination_flags.append(flag)
        # Note: hallucination flags don't add to error count,
        # they affect quality_score instead

    def add_recommendation(self, recommendation: str) -> None:
        """Add improvement recommendation."""
        if recommendation not in self.recommendations:
            self.recommendations.append(recommendation)

    def update_validity(self) -> None:
        """Update validity based on error count."""
        self.is_valid = self.total_errors == 0


class ValidationService:
    """Orchestrate validation across all validators."""

    def __init__(
        self,
        markdown_validator=None,
        citation_service=None,
        glossary_service=None,
        hallucination_detector=None
    ):
        """Initialize validation service with dependencies.

        Args:
            markdown_validator: MarkdownValidator instance
            citation_service: CitationService instance
            glossary_service: GlossaryService instance
            hallucination_detector: HallucinationDetector instance
        """
        self.markdown_validator = markdown_validator
        self.citation_service = citation_service
        self.glossary_service = glossary_service
        self.hallucination_detector = hallucination_detector

    def validate_chapter(
        self,
        markdown_content: str,
        citations: Dict[str, Any] = None,
        chapter_text: str = None,
        glossary_content: str = None
    ) -> ValidationReport:
        """Validate chapter across all validators.

        Args:
            markdown_content: Full markdown with front-matter
            citations: Dictionary of available citations
            chapter_text: Plain text of chapter for glossary checking
            glossary_content: Chapter content for glossary validation

        Returns:
            Comprehensive validation report
        """
        report = ValidationReport()

        logger.info("Starting comprehensive chapter validation")

        # 1. Markdown validation
        if self.markdown_validator:
            self._validate_markdown(markdown_content, report)

        # 2. Citation validation
        if self.citation_service and citations:
            self._validate_citations(markdown_content, citations, report)

        # 3. Glossary validation
        if self.glossary_service and glossary_content:
            self._validate_glossary(glossary_content, report)

        # 4. Hallucination detection
        if self.hallucination_detector and chapter_text:
            self._check_hallucinations(chapter_text, citations or {}, report)

        # 5. Generate recommendations
        self._generate_recommendations(report)

        # 6. Update validity and quality score
        report.update_validity()
        self._calculate_quality_score(report)

        logger.info(f"Validation complete: {report.total_errors} errors, {report.total_warnings} warnings")

        return report

    def validate_metadata(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Validate chapter metadata completeness.

        Args:
            metadata: Metadata dictionary

        Returns:
            Validation result
        """
        required_fields = [
            "topic",
            "difficulty",
            "prerequisites",
            "learning_objectives",
            "estimated_read_time",
            "keywords",
            "sources"
        ]

        missing_fields = []
        type_errors = []

        for field in required_fields:
            if field not in metadata:
                missing_fields.append(field)
            else:
                # Type checking
                if field in ["prerequisites", "learning_objectives", "keywords", "sources"]:
                    if not isinstance(metadata[field], list):
                        type_errors.append(f"{field} must be a list")
                elif field == "difficulty":
                    valid_difficulties = ["beginner", "intermediate", "advanced"]
                    if metadata[field] not in valid_difficulties:
                        type_errors.append(f"Invalid difficulty: {metadata[field]}")

        return {
            "is_valid": len(missing_fields) == 0 and len(type_errors) == 0,
            "missing_fields": missing_fields,
            "type_errors": type_errors
        }

    # ===========================
    # Private Validation Methods
    # ===========================

    def _validate_markdown(self, content: str, report: ValidationReport) -> None:
        """Run markdown validation."""
        try:
            is_valid, errors = self.markdown_validator.validate(content)

            for error in errors:
                if error.severity == "error":
                    report.add_markdown_error({
                        "line": error.line,
                        "message": error.message,
                        "suggestion": error.suggestion
                    })
                else:
                    report.add_markdown_warning({
                        "line": error.line,
                        "message": error.message,
                        "suggestion": error.suggestion
                    })

        except Exception as e:
            logger.error(f"Markdown validation failed: {e}")
            report.add_markdown_error({
                "line": 0,
                "message": f"Markdown validation error: {str(e)}"
            })

    def _validate_citations(
        self,
        content: str,
        citations: Dict[str, Any],
        report: ValidationReport
    ) -> None:
        """Validate citations in content."""
        try:
            validation_result = self.citation_service.validate_citations(content, citations)

            if not validation_result.get("is_valid"):
                for missing in validation_result.get("missing_citations", []):
                    report.add_citation_error(f"Missing citation: {missing}")

            for unused in validation_result.get("unused_citations", []):
                report.add_citation_warning(f"Unused citation: {unused}")

        except Exception as e:
            logger.error(f"Citation validation failed: {e}")
            report.add_citation_error(f"Citation validation error: {str(e)}")

    def _validate_glossary(self, content: str, report: ValidationReport) -> None:
        """Validate glossary term consistency."""
        try:
            issues = self.glossary_service.validate_chapter_glossary(content)

            for issue in issues:
                if issue.get("type") == "UNDEFINED_TERM":
                    report.add_glossary_issue({
                        "term": issue.get("term"),
                        "type": "UNDEFINED_TERM",
                        "severity": "warning",
                        "message": issue.get("message")
                    })
                elif issue.get("type") == "DEFINITION_MISMATCH":
                    report.add_glossary_issue({
                        "term": issue.get("term"),
                        "type": "DEFINITION_MISMATCH",
                        "severity": "warning",
                        "message": issue.get("message")
                    })

        except Exception as e:
            logger.error(f"Glossary validation failed: {e}")

    def _check_hallucinations(
        self,
        content: str,
        citations: Dict[str, Any],
        report: ValidationReport
    ) -> None:
        """Check for hallucinations in content."""
        try:
            citation_ids = list(citations.keys())
            flags = self.hallucination_detector.detect_hallucinations(content, citation_ids)

            for flag in flags:
                report.add_hallucination_flag({
                    "claim": flag.claim,
                    "line": flag.line,
                    "confidence": flag.confidence,
                    "type": flag.flag_type,
                    "message": flag.message,
                    "suggestion": flag.suggestion
                })

            # Calculate hallucination quality score
            quality_score = self.hallucination_detector.calculate_quality_score(
                content, citation_ids
            )
            report.quality_score = quality_score

        except Exception as e:
            logger.error(f"Hallucination detection failed: {e}")

    def _generate_recommendations(self, report: ValidationReport) -> None:
        """Generate improvement recommendations."""
        if report.markdown_errors:
            report.add_recommendation("Fix markdown structure errors (headings, code blocks)")

        if report.citation_errors:
            report.add_recommendation("Ensure all referenced citations are available")

        if report.glossary_issues:
            report.add_recommendation("Review and resolve glossary term inconsistencies")

        if report.hallucination_flags:
            high_confidence_flags = [
                f for f in report.hallucination_flags if f.get("confidence", 0) > 0.7
            ]
            if high_confidence_flags:
                report.add_recommendation(
                    f"Add citations for {len(high_confidence_flags)} unverified claims"
                )

        if report.total_warnings > 5:
            report.add_recommendation("Review and address warnings to improve quality")

    def _calculate_quality_score(self, report: ValidationReport) -> None:
        """Calculate overall quality score from validation results."""
        # Start at 100
        score = 100.0

        # Error penalties (-10 per error)
        score -= report.total_errors * 10

        # Warning penalties (-2 per warning)
        score -= report.total_warnings * 2

        # Hallucination penalties (applied to quality_score if set)
        if report.quality_score > 0:
            # Weight hallucination score at 30%
            weighted_hallucination = report.quality_score * 0.3
            weighted_other = score * 0.7
            score = weighted_hallucination + weighted_other

        # Clamp to 0-100
        score = max(0, min(100, score))
        report.quality_score = round(score, 2)
