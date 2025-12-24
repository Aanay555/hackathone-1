"""Unit tests for validation service (T031).

Tests:
- Markdown validation orchestration
- Citation validation
- Glossary validation
- Hallucination detection
- Quality score calculation
- Metadata validation
- Validation report generation
"""

import pytest
from unittest.mock import Mock, MagicMock

from src.textbook_agent.core.validation import (
    ValidationService, ValidationReport
)


class TestValidationReport:
    """Test ValidationReport dataclass."""

    def test_report_initialization(self):
        """Test report is properly initialized."""
        report = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=0.0
        )

        assert report.is_valid is True
        assert report.total_errors == 0
        assert report.total_warnings == 0
        assert report.quality_score == 0.0

    def test_add_markdown_error(self):
        """Test adding markdown error."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)

        error = {"line": 5, "message": "Invalid heading", "suggestion": "Use proper heading"}
        report.add_markdown_error(error)

        assert len(report.markdown_errors) == 1
        assert report.total_errors == 1
        assert report.markdown_errors[0] == error

    def test_add_markdown_warning(self):
        """Test adding markdown warning."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)

        warning = {"line": 10, "message": "Extra whitespace"}
        report.add_markdown_warning(warning)

        assert len(report.markdown_warnings) == 1
        assert report.total_warnings == 1

    def test_add_citation_error(self):
        """Test adding citation error."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)

        report.add_citation_error("Missing citation [ref_001]")

        assert len(report.citation_errors) == 1
        assert report.total_errors == 1

    def test_add_citation_warning(self):
        """Test adding citation warning."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)

        report.add_citation_warning("Unused citation: ref_999")

        assert len(report.citation_warnings) == 1
        assert report.total_warnings == 1

    def test_add_glossary_issue(self):
        """Test adding glossary issue."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)

        issue = {
            "term": "Kinematics",
            "type": "UNDEFINED_TERM",
            "severity": "warning",
            "message": "Term not in glossary"
        }
        report.add_glossary_issue(issue)

        assert len(report.glossary_issues) == 1
        assert report.total_warnings == 1

    def test_add_hallucination_flag(self):
        """Test adding hallucination flag."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)

        flag = {
            "claim": "The robot can lift 500 kg",
            "confidence": 0.8,
            "type": "UNVERIFIED"
        }
        report.add_hallucination_flag(flag)

        assert len(report.hallucination_flags) == 1
        # Hallucination flags don't add to error count
        assert report.total_errors == 0

    def test_add_recommendation(self):
        """Test adding recommendations."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)

        report.add_recommendation("Fix markdown structure")
        report.add_recommendation("Add missing citations")

        assert len(report.recommendations) == 2

    def test_no_duplicate_recommendations(self):
        """Test duplicate recommendations are not added."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)

        report.add_recommendation("Fix markdown structure")
        report.add_recommendation("Fix markdown structure")

        assert len(report.recommendations) == 1

    def test_update_validity(self):
        """Test validity is updated based on errors."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)
        assert report.is_valid is True

        report.total_errors = 1
        report.update_validity()

        assert report.is_valid is False

    def test_report_to_dict(self):
        """Test converting report to dictionary."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)
        report.add_markdown_error({"line": 1, "message": "Error"})
        report.add_recommendation("Fix errors")

        report_dict = report.to_dict()

        assert report_dict["is_valid"] is False
        assert report_dict["total_errors"] == 1
        assert "Fix errors" in report_dict["recommendations"]


class TestValidationService:
    """Test ValidationService orchestration."""

    @pytest.fixture
    def validation_service(self):
        """Create validation service with mocks."""
        mock_markdown_validator = Mock()
        mock_citation_service = Mock()
        mock_glossary_service = Mock()
        mock_hallucination_detector = Mock()

        return ValidationService(
            markdown_validator=mock_markdown_validator,
            citation_service=mock_citation_service,
            glossary_service=mock_glossary_service,
            hallucination_detector=mock_hallucination_detector
        )

    # ===========================
    # Markdown Validation Tests
    # ===========================

    def test_validate_chapter_markdown_only(self, validation_service):
        """Test chapter validation with only markdown validator."""
        # Setup mock
        mock_error = Mock()
        mock_error.line = 5
        mock_error.message = "Invalid heading"
        mock_error.severity = "error"
        mock_error.suggestion = "Use proper format"

        validation_service.markdown_validator.validate.return_value = (False, [mock_error])

        # Validate
        report = validation_service.validate_chapter("# Test\n## Section")

        assert report.total_errors == 1
        assert not report.is_valid

    def test_markdown_validation_warnings(self, validation_service):
        """Test markdown warnings are recorded."""
        mock_warning = Mock()
        mock_warning.line = 10
        mock_warning.message = "Extra whitespace"
        mock_warning.severity = "warning"
        mock_warning.suggestion = "Remove extra spaces"

        validation_service.markdown_validator.validate.return_value = (True, [mock_warning])

        report = validation_service.validate_chapter("# Test")

        assert report.total_warnings == 1
        assert len(report.markdown_warnings) == 1

    def test_markdown_validation_exception(self, validation_service):
        """Test markdown validation exception handling."""
        validation_service.markdown_validator.validate.side_effect = Exception("Validation failed")

        report = validation_service.validate_chapter("# Test")

        assert report.total_errors == 1
        assert len(report.markdown_errors) == 1

    # ===========================
    # Citation Validation Tests
    # ===========================

    def test_validate_citations(self, validation_service):
        """Test citation validation."""
        validation_service.citation_service.validate_citations.return_value = {
            "is_valid": False,
            "missing_citations": ["ref_001"],
            "unused_citations": []
        }

        report = validation_service.validate_chapter(
            "# Test",
            citations={"ref_001": {"title": "Source"}}
        )

        assert report.total_errors == 1
        assert "Missing citation" in report.citation_errors[0]

    def test_validate_unused_citations(self, validation_service):
        """Test unused citation warnings."""
        validation_service.citation_service.validate_citations.return_value = {
            "is_valid": True,
            "missing_citations": [],
            "unused_citations": ["ref_999"]
        }

        report = validation_service.validate_chapter(
            "# Test",
            citations={"ref_999": {"title": "Unused"}}
        )

        assert report.total_warnings == 1
        assert "Unused citation" in report.citation_warnings[0]

    def test_citation_validation_exception(self, validation_service):
        """Test citation validation exception handling."""
        validation_service.citation_service.validate_citations.side_effect = Exception("Citation check failed")

        report = validation_service.validate_chapter(
            "# Test",
            citations={"ref_001": {}}
        )

        assert report.total_errors == 1

    # ===========================
    # Glossary Validation Tests
    # ===========================

    def test_validate_glossary(self, validation_service):
        """Test glossary validation."""
        validation_service.glossary_service.validate_chapter_glossary.return_value = [
            {
                "term": "Kinematics",
                "type": "UNDEFINED_TERM",
                "message": "Not in glossary"
            }
        ]

        report = validation_service.validate_chapter(
            "# Test",
            glossary_content="Kinematics is important"
        )

        assert report.total_warnings == 1
        assert len(report.glossary_issues) == 1

    def test_glossary_definition_mismatch(self, validation_service):
        """Test glossary definition mismatch detection."""
        validation_service.glossary_service.validate_chapter_glossary.return_value = [
            {
                "term": "DH Parameters",
                "type": "DEFINITION_MISMATCH",
                "message": "Definition mismatch detected"
            }
        ]

        report = validation_service.validate_chapter(
            "# Test",
            glossary_content="DH Parameters are..."
        )

        assert report.total_warnings == 1

    def test_glossary_validation_exception(self, validation_service):
        """Test glossary validation exception handling."""
        validation_service.glossary_service.validate_chapter_glossary.side_effect = Exception("Glossary check failed")

        report = validation_service.validate_chapter(
            "# Test",
            glossary_content="Test content"
        )

        # Should not raise, just log
        assert report.is_valid is True

    # ===========================
    # Hallucination Detection Tests
    # ===========================

    def test_hallucination_detection(self, validation_service):
        """Test hallucination flag detection."""
        mock_flag = Mock()
        mock_flag.claim = "Robot can lift 500 kg"
        mock_flag.line = 5
        mock_flag.confidence = 0.85
        mock_flag.flag_type = "UNVERIFIED"
        mock_flag.message = "No citation for claim"
        mock_flag.suggestion = "Add citation"

        validation_service.hallucination_detector.detect_hallucinations.return_value = [mock_flag]
        validation_service.hallucination_detector.calculate_quality_score.return_value = 75.0

        report = validation_service.validate_chapter(
            "# Test",
            chapter_text="Robot can lift 500 kg"
        )

        assert len(report.hallucination_flags) == 1
        assert report.hallucination_flags[0]["confidence"] == 0.85

    def test_hallucination_quality_score(self, validation_service):
        """Test hallucination quality score is used."""
        validation_service.hallucination_detector.detect_hallucinations.return_value = []
        validation_service.hallucination_detector.calculate_quality_score.return_value = 80.0

        report = validation_service.validate_chapter(
            "# Test",
            chapter_text="Well-cited content"
        )

        assert report.quality_score > 0

    def test_hallucination_exception(self, validation_service):
        """Test hallucination detection exception handling."""
        validation_service.hallucination_detector.detect_hallucinations.side_effect = Exception("Detection failed")

        report = validation_service.validate_chapter(
            "# Test",
            chapter_text="Test"
        )

        # Should not raise, quality_score remains unchanged
        assert report.is_valid is True

    # ===========================
    # Quality Score Calculation Tests
    # ===========================

    def test_quality_score_no_errors(self, validation_service):
        """Test quality score with no errors or warnings."""
        report = validation_service.validate_chapter("# Test")

        assert report.quality_score == 100.0

    def test_quality_score_with_errors(self, validation_service):
        """Test quality score decreases with errors."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)
        report.total_errors = 2
        report.total_warnings = 0

        validation_service._calculate_quality_score(report)

        assert report.quality_score < 100.0
        assert report.quality_score == 80.0  # 100 - (2 * 10)

    def test_quality_score_with_warnings(self, validation_service):
        """Test quality score decreases with warnings."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)
        report.total_errors = 0
        report.total_warnings = 5

        validation_service._calculate_quality_score(report)

        assert report.quality_score == 90.0  # 100 - (5 * 2)

    def test_quality_score_combined_errors_warnings(self, validation_service):
        """Test quality score with both errors and warnings."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)
        report.total_errors = 2
        report.total_warnings = 3

        validation_service._calculate_quality_score(report)

        expected_score = 100.0 - (2 * 10) - (3 * 2)
        assert report.quality_score == expected_score

    def test_quality_score_hallucination_weight(self, validation_service):
        """Test hallucination score is weighted in quality calculation."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)
        report.total_errors = 0
        report.total_warnings = 0
        report.quality_score = 75.0  # Hallucination score from detector

        validation_service._calculate_quality_score(report)

        # Score weighted: 75 * 0.3 + 100 * 0.7 = 92.5
        assert 90 < report.quality_score < 95

    def test_quality_score_clamped(self, validation_service):
        """Test quality score is clamped to 0-100."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)
        report.total_errors = 20  # Would be negative
        report.total_warnings = 0

        validation_service._calculate_quality_score(report)

        assert 0 <= report.quality_score <= 100

    # ===========================
    # Recommendations Tests
    # ===========================

    def test_recommendations_markdown_errors(self, validation_service):
        """Test recommendations for markdown errors."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)
        report.markdown_errors = [{"message": "Invalid heading"}]

        validation_service._generate_recommendations(report)

        assert any("markdown" in r.lower() for r in report.recommendations)

    def test_recommendations_citation_errors(self, validation_service):
        """Test recommendations for citation errors."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)
        report.citation_errors = ["Missing citation"]

        validation_service._generate_recommendations(report)

        assert any("citation" in r.lower() for r in report.recommendations)

    def test_recommendations_glossary_issues(self, validation_service):
        """Test recommendations for glossary issues."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)
        report.glossary_issues = [{"type": "UNDEFINED_TERM"}]

        validation_service._generate_recommendations(report)

        assert any("glossary" in r.lower() for r in report.recommendations)

    def test_recommendations_hallucination_flags(self, validation_service):
        """Test recommendations for hallucination flags."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)
        report.hallucination_flags = [
            {"confidence": 0.8, "claim": "Test claim"},
            {"confidence": 0.75, "claim": "Another claim"}
        ]

        validation_service._generate_recommendations(report)

        assert any("citation" in r.lower() for r in report.recommendations)

    def test_recommendations_many_warnings(self, validation_service):
        """Test recommendations when warnings exceed threshold."""
        report = ValidationReport(is_valid=True, total_errors=0, total_warnings=0)
        report.total_warnings = 10

        validation_service._generate_recommendations(report)

        assert any("warning" in r.lower() for r in report.recommendations)

    # ===========================
    # Metadata Validation Tests
    # ===========================

    def test_validate_metadata_valid(self, validation_service):
        """Test valid metadata passes validation."""
        metadata = {
            "topic": "Kinematics",
            "difficulty": "intermediate",
            "prerequisites": ["Linear Algebra"],
            "learning_objectives": ["Understand FK"],
            "estimated_read_time": "20 minutes",
            "keywords": ["kinematics"],
            "sources": ["Textbook"]
        }

        result = validation_service.validate_metadata(metadata)

        assert result["is_valid"] is True
        assert len(result["missing_fields"]) == 0

    def test_validate_metadata_missing_fields(self, validation_service):
        """Test missing fields are detected."""
        metadata = {
            "topic": "Kinematics",
            "difficulty": "intermediate"
        }

        result = validation_service.validate_metadata(metadata)

        assert result["is_valid"] is False
        assert len(result["missing_fields"]) > 0
        assert "prerequisites" in result["missing_fields"]

    def test_validate_metadata_invalid_difficulty(self, validation_service):
        """Test invalid difficulty is detected."""
        metadata = {
            "topic": "Kinematics",
            "difficulty": "expert",  # Invalid
            "prerequisites": [],
            "learning_objectives": [],
            "estimated_read_time": "20 minutes",
            "keywords": [],
            "sources": []
        }

        result = validation_service.validate_metadata(metadata)

        assert result["is_valid"] is False
        assert any("difficulty" in err.lower() for err in result["type_errors"])

    def test_validate_metadata_invalid_list_fields(self, validation_service):
        """Test list fields must be lists."""
        metadata = {
            "topic": "Kinematics",
            "difficulty": "intermediate",
            "prerequisites": "Linear Algebra",  # Should be list
            "learning_objectives": [],
            "estimated_read_time": "20 minutes",
            "keywords": [],
            "sources": []
        }

        result = validation_service.validate_metadata(metadata)

        assert result["is_valid"] is False
        assert any("prerequisites" in err for err in result["type_errors"])

    # ===========================
    # Integration Tests
    # ===========================

    def test_full_validation_workflow(self, validation_service):
        """Test complete validation workflow."""
        # Setup all validators
        mock_error = Mock()
        mock_error.line = 1
        mock_error.message = "Error"
        mock_error.severity = "error"
        mock_error.suggestion = "Fix it"

        validation_service.markdown_validator.validate.return_value = (False, [mock_error])
        validation_service.citation_service.validate_citations.return_value = {
            "is_valid": True,
            "missing_citations": [],
            "unused_citations": []
        }
        validation_service.glossary_service.validate_chapter_glossary.return_value = []
        validation_service.hallucination_detector.detect_hallucinations.return_value = []
        validation_service.hallucination_detector.calculate_quality_score.return_value = 0.0

        # Run full validation
        report = validation_service.validate_chapter(
            "# Test\n## Section",
            citations={"ref_001": {"title": "Test"}},
            chapter_text="Test content",
            glossary_content="Test glossary"
        )

        # Verify results
        assert report.total_errors == 1
        assert report.total_warnings == 0
        assert not report.is_valid
        assert len(report.recommendations) > 0

    def test_validation_without_optional_validators(self):
        """Test validation works without optional validators."""
        # Minimal service
        service = ValidationService()

        report = service.validate_chapter("# Test")

        assert report.is_valid is True
        assert report.total_errors == 0
