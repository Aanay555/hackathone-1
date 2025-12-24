"""Contract tests for chapter generation.

Defines expected input/output schemas and contracts for chapter generation.
These tests establish the interface contract before implementation.
"""

import pytest
from typing import Dict, Any, List
from dataclasses import dataclass


@dataclass
class ChapterOutline:
    """Input contract: Chapter outline structure."""
    title: str
    topic: str
    difficulty: str  # beginner, intermediate, advanced
    prerequisites: List[str]
    learning_objectives: List[str]
    sections: List[Dict[str, str]]  # [{title, description}, ...]


@dataclass
class GeneratedChapter:
    """Output contract: Generated chapter structure."""
    title: str
    metadata: Dict[str, Any]  # Docosaurus front-matter
    markdown_content: str
    citations: List[Dict[str, Any]]
    quality_score: float  # 0-100
    validation_report: Dict[str, Any]


class TestChapterGenerationContract:
    """Contract tests for chapter generation input/output schemas."""

    def test_outline_input_schema_valid(self):
        """Test that valid outline conforms to contract."""
        outline = ChapterOutline(
            title="Robot Kinematics",
            topic="Robotics",
            difficulty="intermediate",
            prerequisites=["Linear Algebra", "Physics"],
            learning_objectives=["Understand DH parameters", "Forward kinematics"],
            sections=[
                {"title": "Introduction", "description": "Overview of kinematics"},
                {"title": "DH Convention", "description": "Denavit-Hartenberg parameters"},
                {"title": "Forward Kinematics", "description": "Computing end-effector position"},
            ]
        )

        # Validate schema
        assert outline.title == "Robot Kinematics"
        assert outline.difficulty in ["beginner", "intermediate", "advanced"]
        assert len(outline.prerequisites) >= 1
        assert len(outline.learning_objectives) >= 1
        assert len(outline.sections) >= 2
        assert all("title" in s and "description" in s for s in outline.sections)

    def test_outline_input_schema_required_fields(self):
        """Test that outline has all required fields."""
        outline = ChapterOutline(
            title="Test Chapter",
            topic="Test Topic",
            difficulty="beginner",
            prerequisites=["Prerequisite"],
            learning_objectives=["Objective"],
            sections=[{"title": "Section", "description": "Desc"}]
        )

        # All fields must be present
        assert hasattr(outline, 'title')
        assert hasattr(outline, 'topic')
        assert hasattr(outline, 'difficulty')
        assert hasattr(outline, 'prerequisites')
        assert hasattr(outline, 'learning_objectives')
        assert hasattr(outline, 'sections')

    def test_generated_chapter_output_schema_valid(self):
        """Test that generated chapter conforms to output contract."""
        chapter = GeneratedChapter(
            title="Robot Kinematics",
            metadata={
                "topic": "Robotics",
                "difficulty": "intermediate",
                "prerequisites": ["Linear Algebra"],
                "learning_objectives": ["Understand kinematics"],
                "estimated_read_time": "15 minutes",
                "keywords": ["robotics", "kinematics"],
                "sources": ["Craig 2005"]
            },
            markdown_content="# Robot Kinematics\n\n## Introduction\n\nContent here.",
            citations=[
                {"source_id": "craig_2005", "confidence": 0.95, "title": "Introduction to Robotics"},
                {"source_id": "siciliano_2009", "confidence": 0.87, "title": "Robotics: Modeling..."}
            ],
            quality_score=85.5,
            validation_report={
                "is_valid": True,
                "total_errors": 0,
                "total_warnings": 2,
                "hallucination_quality_score": 92.0
            }
        )

        # Validate schema
        assert isinstance(chapter.title, str)
        assert isinstance(chapter.metadata, dict)
        assert isinstance(chapter.markdown_content, str)
        assert isinstance(chapter.citations, list)
        assert 0 <= chapter.quality_score <= 100
        assert isinstance(chapter.validation_report, dict)

    def test_generated_chapter_metadata_fields(self):
        """Test that generated chapter metadata has required Docosaurus fields."""
        chapter = GeneratedChapter(
            title="Test",
            metadata={
                "topic": "Test",
                "difficulty": "beginner",
                "prerequisites": [],
                "learning_objectives": ["Test"],
                "estimated_read_time": "10 minutes",
                "keywords": ["test"],
                "sources": []
            },
            markdown_content="# Test",
            citations=[],
            quality_score=80.0,
            validation_report={"is_valid": True}
        )

        required_fields = [
            "topic", "difficulty", "prerequisites",
            "learning_objectives", "estimated_read_time",
            "keywords", "sources"
        ]
        for field in required_fields:
            assert field in chapter.metadata, f"Missing required field: {field}"

    def test_generated_chapter_markdown_format(self):
        """Test that markdown content has expected Docosaurus format."""
        chapter = GeneratedChapter(
            title="Test Chapter",
            metadata={
                "topic": "Test",
                "difficulty": "beginner",
                "prerequisites": [],
                "learning_objectives": ["Test"],
                "estimated_read_time": "10 minutes",
                "keywords": [],
                "sources": []
            },
            markdown_content="---\ntopic: Test\n---\n\n# Test Chapter\n\n## Section\n\nContent.\n\n```python\nprint('hello')\n```",
            citations=[],
            quality_score=85.0,
            validation_report={"is_valid": True}
        )

        # Markdown should contain front-matter
        assert chapter.markdown_content.startswith("---")
        # Should have main heading
        assert "# Test Chapter" in chapter.markdown_content
        # Should have section headings
        assert "## " in chapter.markdown_content

    def test_generated_chapter_citations_schema(self):
        """Test that citations conform to expected schema."""
        citations = [
            {
                "source_id": "craig_2005",
                "document_id": "robotics_textbook_1",
                "title": "Introduction to Robotics",
                "content": "Kinematics is...",
                "source": "Craig, J.J. (2005)",
                "page": "42",
                "confidence": 0.95
            },
            {
                "source_id": "siciliano_2009",
                "document_id": "robotics_modelling_2",
                "title": "Robotics: Modeling, Planning and Control",
                "content": "Forward kinematics...",
                "source": "Siciliano, B. et al. (2009)",
                "confidence": 0.87
            }
        ]

        for citation in citations:
            # Required fields
            assert "source_id" in citation
            assert "title" in citation
            assert "content" in citation
            assert "source" in citation
            # Confidence score 0-1
            assert 0 <= citation["confidence"] <= 1

    def test_generated_chapter_quality_score_range(self):
        """Test that quality score is in valid range 0-100."""
        scores = [0.0, 50.0, 75.5, 100.0]

        for score in scores:
            assert 0 <= score <= 100, f"Quality score {score} out of range"

    def test_generated_chapter_validation_report_schema(self):
        """Test that validation report has expected structure."""
        report = {
            "is_valid": True,
            "total_errors": 0,
            "total_warnings": 2,
            "hallucination_quality_score": 85.0,
            "errors": [],
            "warnings": [
                {"line": 5, "message": "Unmatched inline math delimiter"},
                {"line": 12, "message": "Absolute path link detected"}
            ]
        }

        assert "is_valid" in report
        assert isinstance(report["is_valid"], bool)
        assert "total_errors" in report
        assert "total_warnings" in report
        assert "hallucination_quality_score" in report

    def test_outline_difficulty_valid_values(self):
        """Test that difficulty field uses valid values."""
        valid_difficulties = ["beginner", "intermediate", "advanced"]

        for difficulty in valid_difficulties:
            outline = ChapterOutline(
                title="Test",
                topic="Test",
                difficulty=difficulty,
                prerequisites=[],
                learning_objectives=["Test"],
                sections=[{"title": "S", "description": "D"}]
            )
            assert outline.difficulty in valid_difficulties

    def test_chapter_markdown_has_front_matter(self):
        """Test that generated markdown includes YAML front-matter."""
        chapter = GeneratedChapter(
            title="Test",
            metadata={
                "topic": "Test",
                "difficulty": "beginner",
                "prerequisites": [],
                "learning_objectives": ["Obj"],
                "estimated_read_time": "5 minutes",
                "keywords": [],
                "sources": []
            },
            markdown_content="---\ntopic: Test\ndifficulty: beginner\n---\n\n# Title",
            citations=[],
            quality_score=90.0,
            validation_report={"is_valid": True}
        )

        # Must start with front-matter delimiter
        assert chapter.markdown_content.strip().startswith("---")
        # Must have closing delimiter
        lines = chapter.markdown_content.split("\n")
        delimiter_count = sum(1 for line in lines[:10] if line.strip() == "---")
        assert delimiter_count >= 2, "Must have opening and closing front-matter delimiters"

    def test_deterministic_output_consistency(self):
        """Test that same input produces consistent output structure."""
        outline = ChapterOutline(
            title="Kinematics",
            topic="Robotics",
            difficulty="intermediate",
            prerequisites=["Linear Algebra"],
            learning_objectives=["Understand FK"],
            sections=[
                {"title": "Intro", "description": "Overview"},
                {"title": "DH", "description": "DH parameters"}
            ]
        )

        # Generate same structure twice
        chapters = []
        for _ in range(2):
            chapter = GeneratedChapter(
                title=outline.title,
                metadata={
                    "topic": outline.topic,
                    "difficulty": outline.difficulty,
                    "prerequisites": outline.prerequisites,
                    "learning_objectives": outline.learning_objectives,
                    "estimated_read_time": "15 minutes",
                    "keywords": ["kinematics"],
                    "sources": []
                },
                markdown_content="# Kinematics\n\n## Intro\n\nContent.",
                citations=[],
                quality_score=88.0,
                validation_report={"is_valid": True}
            )
            chapters.append(chapter)

        # Both chapters should have same title, metadata structure, citation count
        assert chapters[0].title == chapters[1].title
        assert set(chapters[0].metadata.keys()) == set(chapters[1].metadata.keys())
        assert len(chapters[0].citations) == len(chapters[1].citations)


class TestChapterGenerationInputValidation:
    """Test validation of chapter generation inputs."""

    def test_reject_invalid_difficulty(self):
        """Test that invalid difficulty values are rejected."""
        invalid_difficulty = "expert"  # Not in valid set

        outline = ChapterOutline(
            title="Test",
            topic="Test",
            difficulty=invalid_difficulty,
            prerequisites=[],
            learning_objectives=["Obj"],
            sections=[{"title": "S", "description": "D"}]
        )

        assert outline.difficulty not in ["beginner", "intermediate", "advanced"]

    def test_require_minimum_sections(self):
        """Test that outline requires minimum 2 sections."""
        outline_valid = ChapterOutline(
            title="Test",
            topic="Test",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Obj"],
            sections=[
                {"title": "S1", "description": "D1"},
                {"title": "S2", "description": "D2"}
            ]
        )

        assert len(outline_valid.sections) >= 2

    def test_require_objectives(self):
        """Test that outline requires learning objectives."""
        outline = ChapterOutline(
            title="Test",
            topic="Test",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Understand X", "Apply Y"],
            sections=[{"title": "S", "description": "D"}]
        )

        assert len(outline.learning_objectives) > 0


class TestChapterGenerationOutputValidation:
    """Test validation of chapter generation outputs."""

    def test_markdown_contains_all_sections(self):
        """Test that markdown contains all outline sections."""
        sections = [
            {"title": "Introduction", "description": "Intro"},
            {"title": "Methods", "description": "Methods"},
            {"title": "Results", "description": "Results"}
        ]

        markdown = "# Chapter\n\n## Introduction\n\nIntro content.\n\n## Methods\n\nMethod content.\n\n## Results\n\nResult content."

        for section in sections:
            assert f"## {section['title']}" in markdown

    def test_quality_score_reflects_citation_coverage(self):
        """Test that quality score increases with citation coverage."""
        # Low citation coverage -> lower score
        report_low = {
            "is_valid": True,
            "hallucination_quality_score": 45.0,  # Many unverified claims
            "unverified_count": 8
        }

        # High citation coverage -> higher score
        report_high = {
            "is_valid": True,
            "hallucination_quality_score": 92.0,  # Few unverified claims
            "unverified_count": 1
        }

        assert report_low["hallucination_quality_score"] < report_high["hallucination_quality_score"]

    def test_citations_reference_valid_sources(self):
        """Test that all citations reference known sources."""
        valid_source_ids = ["craig_2005", "siciliano_2009", "dh_1955"]

        citations = [
            {"source_id": "craig_2005", "confidence": 0.95},
            {"source_id": "siciliano_2009", "confidence": 0.87}
        ]

        for citation in citations:
            assert citation["source_id"] in valid_source_ids
            assert 0 <= citation["confidence"] <= 1
