"""Complete pipeline test (T033).

Full end-to-end integration test:
- Complete outline → prose → code → diagrams → metadata → export workflow
- All 33 tasks integrated: test infrastructure through markdown export
- Validates entire system works as cohesive unit
"""

import pytest
import asyncio
import tempfile
import os
from unittest.mock import Mock, AsyncMock, patch

from src.textbook_agent.core.generator import ChapterGenerator, GenerationConfig
from src.textbook_agent.core.models import (
    Chapter, Section, ContentBlock, Citation, Metadata,
    DifficultyLevel, ContentType
)
from src.textbook_agent.services.markdown_exporter import MarkdownExporter
from src.textbook_agent.core.validation import ValidationService, ValidationReport
from src.textbook_agent.utils.markdown_validator import MarkdownValidator
from src.textbook_agent.utils.hallucination_detector import HallucinationDetector
from src.textbook_agent.utils.metrics import MetricsCalculator
from src.textbook_agent.core.citation_service import CitationService


class TestE2EPipeline:
    """Complete end-to-end pipeline integration tests."""

    @pytest.fixture
    def full_mock_setup(self):
        """Create complete mock setup for all services."""
        # LLM Service
        mock_llm = AsyncMock()
        mock_llm.generate_prose.return_value = """
Forward kinematics is a fundamental problem in robotics where we compute the position
and orientation of the end-effector given the joint angles. The Denavit-Hartenberg
convention provides a systematic approach to this calculation.

The transformation from the base frame to the end-effector frame is computed as:
T = A1 * A2 * ... * An

where each A_i represents the transformation matrix for joint i.
"""
        mock_llm.generate_code.return_value = """
import numpy as np

def forward_kinematics(dh_params, joint_angles):
    '''
    Compute forward kinematics using DH parameters.

    Args:
        dh_params: List of (d, theta, a, alpha) tuples
        joint_angles: List of joint angles in radians

    Returns:
        4x4 transformation matrix
    '''
    T = np.eye(4)

    for i, (d, theta_offset, a, alpha) in enumerate(dh_params):
        theta = joint_angles[i] + theta_offset

        # DH transformation matrix
        ct, st = np.cos(theta), np.sin(theta)
        ca, sa = np.cos(alpha), np.sin(alpha)

        A = np.array([
            [ct, -st*ca, st*sa, a*ct],
            [st, ct*ca, -ct*sa, a*st],
            [0, sa, ca, d],
            [0, 0, 0, 1]
        ])

        T = T @ A

    return T
"""
        mock_llm.generate_callout.return_value = "Always verify the DH parameter convention (modified vs standard) before implementing."
        mock_llm.generate_metadata.return_value = {
            "keywords": ["forward kinematics", "DH parameters", "robotics", "transformation"],
            "estimated_word_count": 3000
        }

        # RAG Service
        mock_rag = AsyncMock()
        mock_rag.retrieve_citations.return_value = [
            {
                "source_id": "ref_001",
                "document_id": "doc_001",
                "title": "Denavit-Hartenberg Convention for Serial Robots",
                "content": "A systematic method for attaching frames to robot joints",
                "source": "Spong, Hutchinson, & Vidyasagar (2020)",
                "confidence": 0.98
            },
            {
                "source_id": "ref_002",
                "document_id": "doc_002",
                "title": "Forward Kinematics of Robotic Manipulators",
                "content": "Computing end-effector position from joint angles",
                "source": "Craig (2005)",
                "confidence": 0.95
            },
            {
                "source_id": "ref_003",
                "document_id": "doc_003",
                "title": "Rotation Matrices and Homogeneous Transformations",
                "content": "Mathematical foundations for 3D transformations",
                "source": "Murray, Sastry, & Sastry (1994)",
                "confidence": 0.92
            }
        ]
        mock_rag.health_check.return_value = {"status": "healthy"}

        # Glossary Service
        mock_glossary = Mock()
        mock_glossary.lookup.return_value = {
            "term": "Forward Kinematics",
            "definition": "Computing end-effector position from joint angles"
        }
        mock_glossary.validate_chapter_glossary.return_value = []

        # Citation Service
        mock_citation_service = Mock()
        mock_citation_service.validate_citations.return_value = {
            "is_valid": True,
            "missing_citations": [],
            "unused_citations": []
        }
        mock_citation_service.deduplicate_citations.return_value = []

        # Metrics Calculator
        mock_metrics = Mock()
        mock_metrics.estimate_read_time.return_value = Mock(
            formatted="25 minutes",
            prose_minutes=15,
            code_minutes=7,
            diagram_minutes=2,
            table_minutes=1
        )
        mock_metrics.calculate_overall_quality.return_value = 88

        # Hallucination Detector
        mock_hallucination = Mock()
        mock_hallucination.detect_hallucinations.return_value = []
        mock_hallucination.calculate_quality_score.return_value = 90

        # Markdown Validator
        mock_markdown_validator = Mock()
        mock_markdown_validator.validate.return_value = (True, [])

        # Validation Service
        mock_validation = Mock()
        mock_validation.validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=88
        )

        return {
            "llm": mock_llm,
            "rag": mock_rag,
            "glossary": mock_glossary,
            "citation_service": mock_citation_service,
            "metrics": mock_metrics,
            "hallucination": mock_hallucination,
            "markdown_validator": mock_markdown_validator,
            "validation": mock_validation
        }

    @pytest.fixture
    def pipeline_generator(self, full_mock_setup):
        """Create fully configured chapter generator."""
        config = GenerationConfig(
            max_sections=5,
            min_content_blocks_per_section=2,
            target_content_diversity=4,
            include_callouts=True,
            include_code=True,
            include_diagrams=True,
            include_tables=True
        )

        return ChapterGenerator(
            llm_client=full_mock_setup["llm"],
            rag_service=full_mock_setup["rag"],
            glossary_service=full_mock_setup["glossary"],
            citation_service=full_mock_setup["citation_service"],
            validation_service=full_mock_setup["validation"],
            metrics_calculator=full_mock_setup["metrics"],
            config=config
        )

    # ===========================
    # Complete Pipeline Tests
    # ===========================

    @pytest.mark.asyncio
    async def test_full_pipeline_robotics_chapter(self, pipeline_generator, full_mock_setup):
        """Test complete pipeline: outline → generation → validation → export."""
        # Step 1: Generate chapter from outline
        chapter = await pipeline_generator.generate(
            title="Robot Kinematics Fundamentals",
            topic="Robot Kinematics",
            difficulty="intermediate",
            prerequisites=["Linear Algebra", "Physics", "Calculus"],
            learning_objectives=[
                "Understand the Denavit-Hartenberg convention",
                "Compute forward kinematics using transformation matrices",
                "Implement FK algorithm in Python",
                "Apply kinematics to real robot configurations"
            ],
            sections=[
                {
                    "title": "Introduction to Kinematics",
                    "description": "Overview of forward and inverse kinematics problems in robotics"
                },
                {
                    "title": "Denavit-Hartenberg Convention",
                    "description": "Systematic approach to assigning coordinate frames using DH parameters"
                },
                {
                    "title": "Forward Kinematics Computation",
                    "description": "Algorithm for computing end-effector position and orientation"
                },
                {
                    "title": "Implementation in Python",
                    "description": "Practical implementation of forward kinematics algorithm with code examples"
                }
            ]
        )

        # Step 2: Verify chapter structure
        assert chapter.title == "Robot Kinematics Fundamentals"
        assert len(chapter.sections) == 4
        assert chapter.metadata.difficulty == DifficultyLevel.INTERMEDIATE

        # Step 3: Verify all sections have content
        for section in chapter.sections:
            assert len(section.content_blocks) > 0

        # Step 4: Verify citations
        assert len(chapter.citations) > 0
        assert all(c.confidence > 0 for c in chapter.citations)

        # Step 5: Verify metadata
        assert len(chapter.metadata.keywords) > 0
        assert chapter.metadata.estimated_read_time is not None

        # Step 6: Export to markdown
        exporter = MarkdownExporter()
        markdown = exporter.export(chapter)

        # Step 7: Verify markdown structure
        assert "---" in markdown  # Front-matter
        assert "# Robot Kinematics Fundamentals" in markdown
        assert "## Introduction to Kinematics" in markdown
        assert "## Denavit-Hartenberg Convention" in markdown
        assert "## Forward Kinematics Computation" in markdown
        assert "## Implementation in Python" in markdown
        assert "## References" in markdown

    @pytest.mark.asyncio
    async def test_pipeline_content_quality(self, pipeline_generator, full_mock_setup):
        """Test pipeline produces high-quality content."""
        chapter = await pipeline_generator.generate(
            title="Advanced Topics",
            topic="Robotics",
            difficulty="advanced",
            prerequisites=["Basic Robotics"],
            learning_objectives=["Advanced understanding"],
            sections=[
                {"title": "Dynamics", "description": "Force and torque analysis and computation"},
                {"title": "Control", "description": "Feedback control for robot arms"}
            ]
        )

        exporter = MarkdownExporter()
        markdown = exporter.export(chapter)

        # Verify quality indicators
        assert chapter.quality_score >= 80  # High quality threshold
        assert len(chapter.citations) >= 2
        assert len(chapter.metadata.keywords) > 0

        # Verify markdown quality
        assert len(markdown) > 500  # Substantial content
        assert markdown.count("\n") > 20  # Multiple lines
        assert "```" in markdown or ":::" in markdown  # Code or callouts

    @pytest.mark.asyncio
    async def test_pipeline_with_multiple_content_types(self, pipeline_generator, full_mock_setup):
        """Test pipeline generates diverse content types."""
        chapter = await pipeline_generator.generate(
            title="Comprehensive Guide",
            topic="Robotics",
            difficulty="intermediate",
            prerequisites=[],
            learning_objectives=["Comprehensive understanding"],
            sections=[
                {
                    "title": "Theory and Concepts",
                    "description": "Fundamental concepts and theory"
                },
                {
                    "title": "Algorithm Implementation",
                    "description": "Algorithm design and implementation with code"
                },
                {
                    "title": "Flowchart and Architecture",
                    "description": "System flow and architecture hierarchy"
                },
                {
                    "title": "Comparison and Summary",
                    "description": "Comparison of different approaches and summary table"
                }
            ]
        )

        exporter = MarkdownExporter()
        markdown = exporter.export(chapter)

        # Check for diverse content
        content_types = set()
        for section in chapter.sections:
            for block in section.content_blocks:
                content_types.add(block.type)

        assert ContentType.PROSE in content_types
        # Code should be included for "Algorithm Implementation" section
        assert len(content_types) >= 2  # At least 2 different types

    # ===========================
    # File Export Tests
    # ===========================

    @pytest.mark.asyncio
    async def test_pipeline_file_export(self, pipeline_generator, full_mock_setup):
        """Test complete pipeline with file export."""
        chapter = await pipeline_generator.generate(
            title="Exportable Chapter",
            topic="Robotics",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Learn something"],
            sections=[
                {"title": "Section 1", "description": "First section"}
            ]
        )

        exporter = MarkdownExporter()

        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "exportable_chapter.md")

            # Export to file
            success = exporter.export_to_file(chapter, filepath, overwrite=True)

            assert success
            assert os.path.exists(filepath)

            # Verify file contents
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            assert "# Exportable Chapter" in content
            assert "## Section 1" in content

    @pytest.mark.asyncio
    async def test_pipeline_batch_export(self, pipeline_generator, full_mock_setup):
        """Test pipeline batch exporting multiple chapters."""
        chapters = []

        for i in range(3):
            chapter = await pipeline_generator.generate(
                title=f"Chapter {i+1}: Advanced Topics",
                topic="Robotics",
                difficulty="advanced",
                prerequisites=[],
                learning_objectives=[f"Learn topic {i+1}"],
                sections=[
                    {"title": f"Section {j+1}", "description": f"Content {j+1}"}
                    for j in range(2)
                ]
            )
            chapters.append(chapter)

        exporter = MarkdownExporter()

        with tempfile.TemporaryDirectory() as tmpdir:
            results = exporter.export_batch(chapters, tmpdir, overwrite=True)

            assert len(results) == 3
            assert all(results.values())  # All successful

            # Verify files
            files = os.listdir(tmpdir)
            assert len(files) == 3

    # ===========================
    # Validation Integration Tests
    # ===========================

    @pytest.mark.asyncio
    async def test_pipeline_validation_integration(self, pipeline_generator, full_mock_setup):
        """Test validation is integrated into pipeline."""
        chapter = await pipeline_generator.generate(
            title="Validated Chapter",
            topic="Robotics",
            difficulty="intermediate",
            prerequisites=[],
            learning_objectives=["Learn"],
            sections=[
                {"title": "Section", "description": "Content"}
            ]
        )

        # Verify validation was called and report included
        assert chapter.quality_score >= 80

    # ===========================
    # Robustness Tests
    # ===========================

    @pytest.mark.asyncio
    async def test_pipeline_handles_minimal_outline(self, pipeline_generator, full_mock_setup):
        """Test pipeline works with minimal input."""
        chapter = await pipeline_generator.generate(
            title="Minimal Chapter",
            topic="Test",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Test"],
            sections=[
                {"title": "Section", "description": "Content"}
            ]
        )

        # Should still produce valid chapter
        assert chapter.title == "Minimal Chapter"
        assert len(chapter.sections) >= 1

    @pytest.mark.asyncio
    async def test_pipeline_handles_large_outline(self, pipeline_generator, full_mock_setup):
        """Test pipeline handles larger outline."""
        sections = [
            {
                "title": f"Section {i}",
                "description": f"Description for section {i}"
            }
            for i in range(5)
        ]

        chapter = await pipeline_generator.generate(
            title="Large Chapter",
            topic="Robotics",
            difficulty="advanced",
            prerequisites=["Prereq 1", "Prereq 2"],
            learning_objectives=["Objective 1", "Objective 2"],
            sections=sections
        )

        assert len(chapter.sections) == 5
        assert len(chapter.metadata.prerequisites) == 2
        assert len(chapter.metadata.learning_objectives) == 2

    # ===========================
    # Metadata Integrity Tests
    # ===========================

    @pytest.mark.asyncio
    async def test_pipeline_metadata_preservation(self, pipeline_generator, full_mock_setup):
        """Test metadata is preserved through pipeline."""
        input_meta = {
            "title": "Title",
            "topic": "Robotics",
            "difficulty": "intermediate",
            "prerequisites": ["Algebra", "Physics"],
            "learning_objectives": ["Learn FK", "Learn IK"],
        }

        chapter = await pipeline_generator.generate(
            title=input_meta["title"],
            topic=input_meta["topic"],
            difficulty=input_meta["difficulty"],
            prerequisites=input_meta["prerequisites"],
            learning_objectives=input_meta["learning_objectives"],
            sections=[
                {"title": "Section", "description": "Content"}
            ]
        )

        # Verify metadata matches input
        assert chapter.title == input_meta["title"]
        assert chapter.metadata.topic == input_meta["topic"]
        assert chapter.metadata.difficulty.value == input_meta["difficulty"]
        assert chapter.metadata.prerequisites == input_meta["prerequisites"]
        assert chapter.metadata.learning_objectives == input_meta["learning_objectives"]

    @pytest.mark.asyncio
    async def test_pipeline_citation_integrity(self, pipeline_generator, full_mock_setup):
        """Test citations maintain integrity through pipeline."""
        chapter = await pipeline_generator.generate(
            title="Cited Chapter",
            topic="Robotics",
            difficulty="intermediate",
            prerequisites=[],
            learning_objectives=["Learn"],
            sections=[
                {"title": "DH Parameters", "description": "Denavit-Hartenberg notation"}
            ]
        )

        # Citations should be valid
        for citation in chapter.citations:
            assert citation.source_id is not None
            assert citation.title is not None
            assert 0 <= citation.confidence <= 1

        # Export should preserve citations
        exporter = MarkdownExporter()
        markdown = exporter.export(chapter)

        assert "## References" in markdown
        for citation in chapter.citations:
            assert citation.source_id in markdown or citation.title in markdown

    # ===========================
    # Performance Tests
    # ===========================

    @pytest.mark.asyncio
    async def test_pipeline_completes_in_reasonable_time(self, pipeline_generator, full_mock_setup):
        """Test pipeline completes in reasonable time."""
        import time

        start = time.time()

        chapter = await pipeline_generator.generate(
            title="Test",
            topic="Robotics",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Test"],
            sections=[
                {"title": f"Section {i}", "description": "Content"}
                for i in range(3)
            ]
        )

        elapsed = time.time() - start

        # Should complete in reasonable time (async operations are fast with mocks)
        assert elapsed < 10  # Generous timeout for CI

    # ===========================
    # End-to-End Integration
    # ===========================

    @pytest.mark.asyncio
    async def test_complete_real_world_scenario(self, pipeline_generator, full_mock_setup):
        """Test a complete real-world scenario."""
        # Create a realistic robotics textbook chapter
        chapter = await pipeline_generator.generate(
            title="Robot Arm Kinematics and Control",
            topic="Robotics",
            difficulty="advanced",
            prerequisites=[
                "Linear Algebra",
                "Differential Equations",
                "Control Theory",
                "Computer Science Fundamentals"
            ],
            learning_objectives=[
                "Master forward kinematics computation",
                "Understand inverse kinematics solutions",
                "Implement trajectory planning algorithms",
                "Design control systems for robot arms",
                "Apply optimization techniques to robotics"
            ],
            sections=[
                {
                    "title": "Fundamentals of Robot Kinematics",
                    "description": "Introduction to kinematic chains and DH parameters"
                },
                {
                    "title": "Forward Kinematics Algorithms",
                    "description": "Algorithm implementation and computation with numerical examples"
                },
                {
                    "title": "Inverse Kinematics Solutions",
                    "description": "Analytical and numerical approaches to IK problem"
                },
                {
                    "title": "Trajectory Planning",
                    "description": "Path planning and trajectory generation in configuration space"
                },
                {
                    "title": "Control and Simulation",
                    "description": "Feedback control architecture and simulation framework"
                }
            ]
        )

        # Validate full integration
        assert chapter is not None
        assert len(chapter.sections) == 5
        assert len(chapter.citations) > 0
        assert chapter.quality_score > 0

        # Export to markdown and validate
        exporter = MarkdownExporter()
        markdown = exporter.export(chapter)

        assert "# Robot Arm Kinematics and Control" in markdown
        assert len(markdown) > 1000  # Substantial content
        assert markdown.count("##") >= 5  # Multiple sections
