"""
Comprehensive tests for metadata and glossary validation (T042).

Tests:
- Metadata model creation and validation
- Glossary term extraction and validation
- Metadata enrichment with glossary data
- Integration between metadata and glossary services
- Quality flags and coverage metrics
"""

import pytest
from typing import List, Dict, Any

from src.textbook_agent.core.models import (
    Chapter, Section, ContentBlock, Metadata, Citation,
    DifficultyLevel, ContentType, CalloutType
)
from src.textbook_agent.services.glossary_service import GlossaryService
from src.textbook_agent.core.validation import ValidationService, ValidationReport


# Sample glossary for testing
SAMPLE_GLOSSARY = {
    "entries": [
        {
            "id": "1",
            "term": "Robot Kinematics",
            "definition": "The study of motion of robotic systems without considering forces.",
            "aliases": ["kinematics", "forward kinematics"],
            "related_terms": ["Inverse Kinematics", "DH Convention"],
            "category": "robotics"
        },
        {
            "id": "2",
            "term": "Inverse Kinematics",
            "definition": "The problem of finding joint angles given the end-effector position.",
            "aliases": ["IK", "inverse kinematic"],
            "related_terms": ["Robot Kinematics"],
            "category": "robotics"
        },
        {
            "id": "3",
            "term": "Motion Planning",
            "definition": "Algorithms for computing collision-free paths for robotic systems.",
            "aliases": ["path planning"],
            "related_terms": ["Collision Detection"],
            "category": "robotics"
        },
    ]
}


class TestMetadataModel:
    """Test Metadata model creation and validation."""

    def test_metadata_creation(self):
        """Test creating a metadata object."""
        metadata = Metadata(
            topic="Robotics",
            difficulty=DifficultyLevel.INTERMEDIATE,
            prerequisites=["Linear Algebra", "Calculus"],
            learning_objectives=["Understand kinematics"],
            estimated_read_time="20 minutes",
            keywords=["kinematics", "robotics"],
            sources=["Robotics textbook"]
        )

        assert metadata.topic == "Robotics"
        assert metadata.difficulty == DifficultyLevel.INTERMEDIATE
        assert len(metadata.prerequisites) == 2
        assert metadata.estimated_read_time == "20 minutes"

    def test_metadata_with_glossary_fields(self):
        """Test metadata with glossary-specific fields."""
        metadata = Metadata(
            topic="Robotics",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=["Linear Algebra"],
            learning_objectives=["Learn basics"],
            estimated_read_time="15 minutes",
            keywords=["basics"],
            sources=["Textbook"]
        )

        # Add glossary fields
        metadata.glossary_matches = ["Robot Kinematics", "Motion Planning"]
        metadata.glossary_mismatches = ["Unknown Term"]
        metadata.glossary_coverage = 75.0
        metadata.glossary_references = ["Robot Kinematics", "Motion Planning"]
        metadata.flags = ["[GLOSSARY_MISMATCH] Coverage: 75.0% (1 undefined, 0 definition mismatches)"]

        assert metadata.glossary_coverage == 75.0
        assert len(metadata.glossary_matches) == 2
        assert len(metadata.flags) == 1
        assert "[GLOSSARY_MISMATCH]" in metadata.flags[0]

    def test_metadata_to_dict(self):
        """Test metadata serialization to dict."""
        metadata = Metadata(
            topic="Robotics",
            difficulty=DifficultyLevel.ADVANCED,
            prerequisites=["Linear Algebra", "Calculus", "Physics"],
            learning_objectives=["Advanced understanding", "Implementation"],
            estimated_read_time="30 minutes",
            keywords=["advanced", "robotics"],
            sources=["Advanced Robotics"]
        )

        result = metadata.to_dict()

        assert result["topic"] == "Robotics"
        assert result["difficulty"] == "advanced"
        assert len(result["prerequisites"]) == 3
        assert result["estimated_read_time"] == "30 minutes"

    def test_metadata_to_yaml_frontmatter(self):
        """Test metadata conversion to YAML front-matter."""
        metadata = Metadata(
            topic="Kinematics",
            difficulty=DifficultyLevel.INTERMEDIATE,
            prerequisites=["Algebra"],
            learning_objectives=["Learn kinematics"],
            estimated_read_time="15 minutes",
            keywords=["kinematics"],
            sources=["Textbook"]
        )

        yaml_str = metadata.to_yaml_frontmatter()

        assert "---" in yaml_str
        assert "topic: Kinematics" in yaml_str
        assert "difficulty: intermediate" in yaml_str


class TestGlossaryValidation:
    """Test glossary validation with metadata."""

    def test_glossary_term_extraction(self):
        """Test extracting terms from chapter content."""
        glossary = GlossaryService(SAMPLE_GLOSSARY)

        content = """
        Robot Kinematics and Inverse Kinematics are fundamental.
        Motion Planning is important for safety.
        We also consider Collision Detection.
        """

        terms = glossary._extract_capitalized_terms(content)

        assert "Robot Kinematics" in terms
        assert "Inverse Kinematics" in terms
        assert "Motion Planning" in terms

    def test_glossary_term_lookup(self):
        """Test looking up terms in glossary."""
        glossary = GlossaryService(SAMPLE_GLOSSARY)

        # Found term
        entry = glossary.lookup("Robot Kinematics")
        assert entry is not None
        assert "motion of robotic systems" in entry.get("definition", "").lower()

        # Not found term
        entry = glossary.lookup("Unknown Term")
        assert entry is None

    def test_glossary_comprehensive_validation(self):
        """Test comprehensive glossary validation."""
        glossary = GlossaryService(SAMPLE_GLOSSARY)

        content = """
        Robot Kinematics is fundamental. Inverse Kinematics solves the inverse problem.
        Motion Planning algorithms like RRT help us find paths.
        Some Advanced Technique might be useful.
        """

        report = glossary.validate_chapter_glossary_comprehensive(content)

        assert "matched_terms" in report
        assert "coverage_percentage" in report
        assert "undefined_terms" in report
        assert report["status"] in ["PASS", "WARN"]

        # Should have matched at least 2 terms
        assert len(report["matched_terms"]) >= 2

    def test_glossary_coverage_calculation(self):
        """Test glossary coverage percentage calculation."""
        glossary = GlossaryService(SAMPLE_GLOSSARY)

        # High coverage content
        high_coverage_content = """
        Robot Kinematics and Inverse Kinematics are covered.
        Motion Planning is discussed in detail.
        """

        report = glossary.validate_chapter_glossary_comprehensive(high_coverage_content)
        assert report["coverage_percentage"] >= 50.0

    def test_similar_term_suggestions(self):
        """Test similar term matching for suggestions."""
        glossary = GlossaryService(SAMPLE_GLOSSARY)

        # Find similar terms for "Kinematics"
        similar = glossary._find_similar_terms("Kinematics", max_results=3)
        assert len(similar) > 0
        assert any("Kinematics" in term for term in similar)


class TestMetadataGlossaryIntegration:
    """Test integration between metadata and glossary validation."""

    def test_metadata_enrichment_with_glossary(self):
        """Test enriching metadata with glossary data."""
        glossary = GlossaryService(SAMPLE_GLOSSARY)

        chapter_content = """
        Introduction to Robot Kinematics

        Robot Kinematics is fundamental. We compute the pose using Forward Kinematics.
        Inverse Kinematics solves for joint angles.
        Motion Planning is crucial for safe operation.
        """

        # Create metadata
        metadata = Metadata(
            topic="Robotics",
            difficulty=DifficultyLevel.INTERMEDIATE,
            prerequisites=["Linear Algebra"],
            learning_objectives=["Understand kinematics"],
            estimated_read_time="20 minutes",
            keywords=["kinematics"],
            sources=["Textbook"]
        )

        # Validate glossary
        report = glossary.validate_chapter_glossary_comprehensive(chapter_content)

        # Enrich metadata
        metadata.glossary_matches = report["matched_terms"]
        metadata.glossary_mismatches = report["mismatches"]
        metadata.glossary_coverage = report["coverage_percentage"]
        metadata.glossary_references = report["matched_terms"][:20]

        assert metadata.glossary_coverage > 0
        assert len(metadata.glossary_references) > 0

    def test_quality_flag_generation(self):
        """Test quality flag generation based on glossary coverage."""
        glossary = GlossaryService(SAMPLE_GLOSSARY)

        # Create metadata with low glossary coverage
        metadata = Metadata(
            topic="Robotics",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=["Learn basics"],
            estimated_read_time="10 minutes",
            keywords=["basics"],
            sources=[]
        )

        # Simulate low coverage scenario
        metadata.glossary_coverage = 60.0
        metadata.glossary_mismatches = ["Term1", "Term2"]

        # Add quality flag
        if metadata.glossary_coverage < 95:
            metadata.flags.append(
                f"[GLOSSARY_MISMATCH] Coverage: {metadata.glossary_coverage:.1f}%"
            )

        assert len(metadata.flags) > 0
        assert "[GLOSSARY_MISMATCH]" in metadata.flags[0]

    def test_full_chapter_metadata_validation(self):
        """Test full chapter with metadata and glossary validation."""
        glossary = GlossaryService(SAMPLE_GLOSSARY)
        validation_service = ValidationService()

        # Create a chapter
        chapter = Chapter(
            title="Robot Kinematics Fundamentals",
            sections=[
                Section(
                    title="Introduction to Kinematics",
                    level=2,
                    content_blocks=[
                        ContentBlock(
                            type=ContentType.PROSE,
                            content="Robot Kinematics is the study of motion. Forward Kinematics computes the pose."
                        )
                    ]
                )
            ],
            metadata=Metadata(
                topic="Robotics",
                difficulty=DifficultyLevel.BEGINNER,
                prerequisites=["Algebra"],
                learning_objectives=["Understand kinematics"],
                estimated_read_time="15 minutes",
                keywords=["kinematics"],
                sources=["Textbook"]
            )
        )

        # Extract chapter text
        chapter_text = chapter.title + "\n"
        for section in chapter.sections:
            chapter_text += section.title + "\n"
            for block in section.content_blocks:
                if block.content:
                    chapter_text += block.content + "\n"

        # Validate glossary
        glossary_report = glossary.validate_chapter_glossary_comprehensive(chapter_text)

        # Enrich metadata
        chapter.metadata.glossary_matches = glossary_report["matched_terms"]
        chapter.metadata.glossary_coverage = glossary_report["coverage_percentage"]

        # Validate metadata
        metadata_dict = {
            "topic": chapter.metadata.topic,
            "difficulty": chapter.metadata.difficulty.value,
            "prerequisites": chapter.metadata.prerequisites,
            "learning_objectives": chapter.metadata.learning_objectives,
            "estimated_read_time": chapter.metadata.estimated_read_time,
            "keywords": chapter.metadata.keywords,
            "sources": chapter.metadata.sources
        }

        validation_result = validation_service.validate_metadata(metadata_dict)

        assert validation_result["is_valid"]
        assert len(validation_result["missing_fields"]) == 0
        assert chapter.metadata.glossary_coverage >= 0


class TestEdgeCases:
    """Test edge cases and error conditions."""

    def test_empty_glossary(self):
        """Test handling empty glossary."""
        glossary = GlossaryService({"entries": []})

        content = "Robot Kinematics and Motion Planning"

        report = glossary.validate_chapter_glossary_comprehensive(content)

        assert report["coverage_percentage"] == 0.0
        assert len(report["undefined_terms"]) > 0

    def test_empty_chapter_content(self):
        """Test handling empty chapter content."""
        glossary = GlossaryService(SAMPLE_GLOSSARY)

        content = ""

        report = glossary.validate_chapter_glossary_comprehensive(content)

        assert report["total_unique_terms"] == 0
        assert report["coverage_percentage"] == 100.0  # No terms = 100% coverage

    def test_metadata_with_all_glossary_fields(self):
        """Test metadata with all glossary fields populated."""
        metadata = Metadata(
            topic="Complete Topic",
            difficulty=DifficultyLevel.ADVANCED,
            prerequisites=["Prereq1", "Prereq2"],
            learning_objectives=["Obj1", "Obj2"],
            estimated_read_time="30 minutes",
            keywords=["key1", "key2"],
            sources=["Source1", "Source2"]
        )

        # Populate all glossary fields
        metadata.glossary_references = ["Term1", "Term2", "Term3"]
        metadata.glossary_matches = ["Term1", "Term2"]
        metadata.glossary_mismatches = ["Term3"]
        metadata.glossary_coverage = 66.7
        metadata.flags = ["[GLOSSARY_MISMATCH] Coverage: 66.7%"]

        assert len(metadata.glossary_references) == 3
        assert len(metadata.glossary_matches) == 2
        assert len(metadata.glossary_mismatches) == 1
        assert metadata.glossary_coverage == 66.7

    def test_metadata_validation_with_missing_fields(self):
        """Test metadata validation catches missing required fields."""
        validation_service = ValidationService()

        incomplete_metadata = {
            "topic": "Robotics",
            # Missing difficulty, prerequisites, learning_objectives, etc.
            "estimated_read_time": "15 minutes",
            "keywords": ["robotics"],
            "sources": ["Textbook"]
        }

        result = validation_service.validate_metadata(incomplete_metadata)

        assert not result["is_valid"]
        assert len(result["missing_fields"]) > 0

    def test_high_glossary_coverage_no_flag(self):
        """Test that high glossary coverage doesn't generate warning flag."""
        metadata = Metadata(
            topic="Robotics",
            difficulty=DifficultyLevel.INTERMEDIATE,
            prerequisites=["Algebra"],
            learning_objectives=["Learn"],
            estimated_read_time="15 minutes",
            keywords=["robotics"],
            sources=["Textbook"]
        )

        # High coverage
        metadata.glossary_coverage = 98.0

        # Should not add flag for high coverage
        if metadata.glossary_coverage < 95:
            metadata.flags.append(f"[GLOSSARY_MISMATCH] Coverage: {metadata.glossary_coverage:.1f}%")

        assert len(metadata.flags) == 0

    def test_low_glossary_coverage_flag(self):
        """Test that low glossary coverage generates warning flag."""
        metadata = Metadata(
            topic="Robotics",
            difficulty=DifficultyLevel.INTERMEDIATE,
            prerequisites=["Algebra"],
            learning_objectives=["Learn"],
            estimated_read_time="15 minutes",
            keywords=["robotics"],
            sources=["Textbook"]
        )

        # Low coverage
        metadata.glossary_coverage = 50.0

        # Should add flag for low coverage
        if metadata.glossary_coverage < 95:
            metadata.flags.append(f"[GLOSSARY_MISMATCH] Coverage: {metadata.glossary_coverage:.1f}%")

        assert len(metadata.flags) == 1
        assert "[GLOSSARY_MISMATCH]" in metadata.flags[0]


class TestDataQuality:
    """Test data quality and consistency."""

    def test_glossary_consistency(self):
        """Test glossary data consistency."""
        glossary = GlossaryService(SAMPLE_GLOSSARY)

        # Verify all required fields in glossary entries
        for entry in SAMPLE_GLOSSARY["entries"]:
            assert "id" in entry
            assert "term" in entry
            assert "definition" in entry
            assert "category" in entry or "aliases" in entry

    def test_metadata_field_types(self):
        """Test that metadata fields have correct types."""
        metadata = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=["Prereq"],
            learning_objectives=["Obj"],
            estimated_read_time="10 minutes",
            keywords=["keyword"],
            sources=["Source"]
        )

        assert isinstance(metadata.topic, str)
        assert isinstance(metadata.difficulty, DifficultyLevel)
        assert isinstance(metadata.prerequisites, list)
        assert isinstance(metadata.learning_objectives, list)
        assert isinstance(metadata.keywords, list)
        assert isinstance(metadata.sources, list)
        assert isinstance(metadata.glossary_coverage, float)
        assert isinstance(metadata.glossary_references, list)

    def test_validation_report_structure(self):
        """Test ValidationReport has correct structure."""
        report = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=2
        )

        assert hasattr(report, "is_valid")
        assert hasattr(report, "total_errors")
        assert hasattr(report, "total_warnings")
        assert hasattr(report, "markdown_errors")
        assert hasattr(report, "quality_score")
        assert hasattr(report, "recommendations")

        # Test conversion to dict
        report_dict = report.to_dict()
        assert isinstance(report_dict, dict)
        assert "is_valid" in report_dict


# Fixtures for test data
@pytest.fixture
def glossary_service():
    """Create a glossary service with sample data."""
    return GlossaryService(SAMPLE_GLOSSARY)


@pytest.fixture
def validation_service():
    """Create a validation service."""
    return ValidationService()


@pytest.fixture
def sample_metadata():
    """Create sample metadata."""
    return Metadata(
        topic="Robotics",
        difficulty=DifficultyLevel.INTERMEDIATE,
        prerequisites=["Linear Algebra"],
        learning_objectives=["Understand kinematics"],
        estimated_read_time="20 minutes",
        keywords=["kinematics", "robotics"],
        sources=["Robotics Textbook"]
    )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
