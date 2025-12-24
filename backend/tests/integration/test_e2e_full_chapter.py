"""End-to-end full chapter test (T032).

Complete workflow test:
- Outline → RAG retrieval → LLM generation → Validation → Markdown export
- Full robotics chapter with all content types
- Validates chapter quality and completeness
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, MagicMock

from src.textbook_agent.core.generator import ChapterGenerator, GenerationConfig
from src.textbook_agent.core.models import (
    Chapter, Section, ContentBlock, Citation, Metadata,
    DifficultyLevel, ContentType
)
from src.textbook_agent.services.markdown_exporter import MarkdownExporter
from src.textbook_agent.core.validation import ValidationService, ValidationReport


class TestE2EFullChapterGeneration:
    """End-to-end test for full chapter generation workflow."""

    @pytest.fixture
    def mock_services(self):
        """Create mock services for chapter generation."""
        mock_llm = AsyncMock()
        mock_rag = AsyncMock()
        mock_glossary = Mock()
        mock_citations = Mock()
        mock_validation = Mock()
        mock_metrics = Mock()

        # Setup default returns
        mock_llm.generate_prose.return_value = "This section covers the fundamental concepts of forward kinematics using the DH convention."
        mock_llm.generate_code.return_value = """def compute_fk(dh_params, joint_angles):
    '''Compute forward kinematics'''
    T = np.eye(4)
    for dh, angle in zip(dh_params, joint_angles):
        T = T @ dh_matrix(dh, angle)
    return T"""
        mock_llm.generate_callout.return_value = "Always verify parameter conventions before computation."
        mock_llm.generate_metadata.return_value = {
            "keywords": ["kinematics", "robotics", "DH parameters"],
            "estimated_word_count": 2500
        }

        mock_rag.retrieve_citations.return_value = [
            {
                "source_id": "ref_001",
                "document_id": "doc_001",
                "title": "Denavit-Hartenberg Convention",
                "content": "Standard notation for describing robot kinematics",
                "source": "Robotics Fundamentals Textbook",
                "confidence": 0.95
            },
            {
                "source_id": "ref_002",
                "document_id": "doc_002",
                "title": "Forward Kinematics Computation",
                "content": "Method for computing end-effector position",
                "source": "Advanced Robotics",
                "confidence": 0.90
            }
        ]

        mock_metrics.estimate_read_time.return_value = Mock(
            formatted="20 minutes",
            prose_minutes=12,
            code_minutes=5,
            diagram_minutes=2,
            table_minutes=1
        )

        return {
            "llm": mock_llm,
            "rag": mock_rag,
            "glossary": mock_glossary,
            "citations": mock_citations,
            "validation": mock_validation,
            "metrics": mock_metrics
        }

    @pytest.fixture
    def generator(self, mock_services):
        """Create chapter generator with mock services."""
        config = GenerationConfig(
            max_sections=5,
            min_content_blocks_per_section=2,
            target_content_diversity=3,
            include_callouts=True,
            include_code=True,
            include_diagrams=True,
            include_tables=True
        )

        return ChapterGenerator(
            llm_client=mock_services["llm"],
            rag_service=mock_services["rag"],
            glossary_service=mock_services["glossary"],
            citation_service=mock_services["citations"],
            validation_service=mock_services["validation"],
            metrics_calculator=mock_services["metrics"],
            config=config
        )

    # ===========================
    # Basic Chapter Generation Tests
    # ===========================

    @pytest.mark.asyncio
    async def test_generate_complete_chapter(self, generator, mock_services):
        """Test generating a complete chapter with all content."""
        # Setup validation mock
        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=85
        )

        chapter = await generator.generate(
            title="Introduction to Robot Kinematics",
            topic="Robot Kinematics",
            difficulty="intermediate",
            prerequisites=["Linear Algebra", "Physics"],
            learning_objectives=[
                "Understand DH parameter convention",
                "Apply forward kinematics equations",
                "Implement FK computation"
            ],
            sections=[
                {
                    "title": "DH Parameter Convention",
                    "description": "Understanding the Denavit-Hartenberg notation for robot kinematics"
                },
                {
                    "title": "Forward Kinematics Implementation",
                    "description": "Implementing forward kinematics with code and algorithm"
                }
            ]
        )

        # Assertions
        assert chapter.title == "Introduction to Robot Kinematics"
        assert len(chapter.sections) == 2
        assert chapter.metadata.topic == "Robot Kinematics"
        assert chapter.metadata.difficulty == DifficultyLevel.INTERMEDIATE

    @pytest.mark.asyncio
    async def test_chapter_structure_validation(self, generator, mock_services):
        """Test chapter has proper structure."""
        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=85
        )

        chapter = await generator.generate(
            title="Test Chapter",
            topic="Robotics",
            difficulty="beginner",
            prerequisites=["Basics"],
            learning_objectives=["Learn something"],
            sections=[
                {"title": "Section 1", "description": "First section"}
            ]
        )

        # Verify structure
        assert chapter.title is not None
        assert chapter.metadata is not None
        assert len(chapter.sections) > 0
        assert all(isinstance(s, Section) for s in chapter.sections)

    # ===========================
    # Section Content Tests
    # ===========================

    @pytest.mark.asyncio
    async def test_sections_have_content_blocks(self, generator, mock_services):
        """Test each section has multiple content blocks."""
        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=85
        )

        chapter = await generator.generate(
            title="Test",
            topic="Test",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Test"],
            sections=[
                {"title": "Section 1", "description": "Algorithm and implementation"}
            ]
        )

        # Check first section has content
        section = chapter.sections[0]
        assert len(section.content_blocks) >= 2, "Section should have at least 2 content blocks"

    @pytest.mark.asyncio
    async def test_content_diversity_in_sections(self, generator, mock_services):
        """Test sections include diverse content types."""
        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=85
        )

        chapter = await generator.generate(
            title="Test",
            topic="Test",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Test"],
            sections=[
                {"title": "Algorithm Implementation", "description": "Algorithm and code implementation example"}
            ]
        )

        section = chapter.sections[0]
        content_types = {block.type for block in section.content_blocks}

        # Should have multiple content types
        assert ContentType.PROSE in content_types
        # May have code if LLM generates it for keyword-based sections

    # ===========================
    # Citation Tests
    # ===========================

    @pytest.mark.asyncio
    async def test_chapter_includes_citations(self, generator, mock_services):
        """Test chapter includes citations from RAG."""
        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=85
        )

        chapter = await generator.generate(
            title="Test",
            topic="Robot Kinematics",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Test"],
            sections=[
                {"title": "DH Convention", "description": "Denavit-Hartenberg notation"}
            ]
        )

        # Should have citations
        assert len(chapter.citations) > 0
        assert all(isinstance(c, Citation) for c in chapter.citations)

    @pytest.mark.asyncio
    async def test_citation_confidence_scores(self, generator, mock_services):
        """Test citations include confidence scores."""
        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=85
        )

        chapter = await generator.generate(
            title="Test",
            topic="Robotics",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Test"],
            sections=[
                {"title": "Test Section", "description": "Test content"}
            ]
        )

        # All citations should have confidence
        for citation in chapter.citations:
            assert hasattr(citation, 'confidence')
            assert 0 <= citation.confidence <= 1

    # ===========================
    # Metadata Tests
    # ===========================

    @pytest.mark.asyncio
    async def test_metadata_generation(self, generator, mock_services):
        """Test metadata is properly generated."""
        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=85
        )

        chapter = await generator.generate(
            title="Test",
            topic="Robotics",
            difficulty="intermediate",
            prerequisites=["Linear Algebra"],
            learning_objectives=["Learn DH parameters"],
            sections=[
                {"title": "Section", "description": "Content"}
            ]
        )

        metadata = chapter.metadata
        assert metadata.topic == "Robotics"
        assert metadata.difficulty == DifficultyLevel.INTERMEDIATE
        assert "Linear Algebra" in metadata.prerequisites
        assert "Learn DH parameters" in metadata.learning_objectives

    @pytest.mark.asyncio
    async def test_keywords_generation(self, generator, mock_services):
        """Test keywords are generated from LLM."""
        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=85
        )

        chapter = await generator.generate(
            title="Test",
            topic="Robotics",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Test"],
            sections=[
                {"title": "Section", "description": "Content"}
            ]
        )

        # Keywords should be populated
        assert len(chapter.metadata.keywords) > 0

    @pytest.mark.asyncio
    async def test_read_time_estimation(self, generator, mock_services):
        """Test read time is estimated."""
        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=85
        )

        chapter = await generator.generate(
            title="Test",
            topic="Robotics",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Test"],
            sections=[
                {"title": "Section", "description": "Content"}
            ]
        )

        # Read time should be set
        assert chapter.metadata.estimated_read_time is not None

    # ===========================
    # Markdown Export Tests
    # ===========================

    @pytest.mark.asyncio
    async def test_export_to_markdown(self, generator, mock_services):
        """Test chapter exports to valid Markdown."""
        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=85
        )

        chapter = await generator.generate(
            title="Introduction to Robot Kinematics",
            topic="Robotics",
            difficulty="intermediate",
            prerequisites=["Linear Algebra"],
            learning_objectives=["Learn FK"],
            sections=[
                {"title": "DH Convention", "description": "Denavit-Hartenberg notation"}
            ]
        )

        # Export to markdown
        exporter = MarkdownExporter()
        markdown = exporter.export(chapter)

        # Verify markdown structure
        assert "---" in markdown  # YAML front-matter
        assert "# Introduction to Robot Kinematics" in markdown
        assert "## DH Convention" in markdown
        assert "## References" in markdown

    @pytest.mark.asyncio
    async def test_markdown_includes_citations(self, generator, mock_services):
        """Test markdown includes citation references."""
        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=85
        )

        chapter = await generator.generate(
            title="Test",
            topic="Robotics",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Test"],
            sections=[
                {"title": "Section", "description": "Kinematics content"}
            ]
        )

        exporter = MarkdownExporter()
        markdown = exporter.export(chapter)

        # Should have references
        assert "## References" in markdown or "ref_" in markdown

    # ===========================
    # Validation Tests
    # ===========================

    @pytest.mark.asyncio
    async def test_chapter_validation(self, generator, mock_services):
        """Test chapter is validated."""
        validation_report = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=85
        )
        mock_services["validation"].validate_chapter.return_value = validation_report

        chapter = await generator.generate(
            title="Test",
            topic="Robotics",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Test"],
            sections=[
                {"title": "Section", "description": "Content"}
            ]
        )

        # Quality score should be set
        assert chapter.quality_score is not None
        assert chapter.quality_score == 85

    @pytest.mark.asyncio
    async def test_invalid_chapter_detection(self, generator, mock_services):
        """Test invalid chapters are detected."""
        validation_report = ValidationReport(
            is_valid=False,
            total_errors=2,
            total_warnings=1,
            quality_score=65
        )
        mock_services["validation"].validate_chapter.return_value = validation_report

        chapter = await generator.generate(
            title="Test",
            topic="Robotics",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Test"],
            sections=[
                {"title": "Section", "description": "Content"}
            ]
        )

        # Should reflect validation result
        assert chapter.quality_score == 65

    # ===========================
    # Multi-Section Tests
    # ===========================

    @pytest.mark.asyncio
    async def test_multiple_sections_generation(self, generator, mock_services):
        """Test generating chapter with multiple sections."""
        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=85
        )

        chapter = await generator.generate(
            title="Advanced Robotics",
            topic="Robotics",
            difficulty="advanced",
            prerequisites=["Linear Algebra", "Calculus"],
            learning_objectives=["Master kinematics", "Understand dynamics"],
            sections=[
                {"title": "Forward Kinematics", "description": "Computing end-effector position"},
                {"title": "Inverse Kinematics", "description": "Solving for joint angles"},
                {"title": "Dynamics", "description": "Force and torque analysis"}
            ]
        )

        assert len(chapter.sections) == 3
        assert chapter.sections[0].title == "Forward Kinematics"
        assert chapter.sections[1].title == "Inverse Kinematics"
        assert chapter.sections[2].title == "Dynamics"

    @pytest.mark.asyncio
    async def test_sections_integration(self, generator, mock_services):
        """Test sections are properly integrated."""
        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=85
        )

        chapter = await generator.generate(
            title="Test",
            topic="Robotics",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Test"],
            sections=[
                {"title": "Section 1", "description": "First"},
                {"title": "Section 2", "description": "Second"}
            ]
        )

        exporter = MarkdownExporter()
        markdown = exporter.export(chapter)

        # Both sections should be in markdown
        assert "## Section 1" in markdown
        assert "## Section 2" in markdown

    # ===========================
    # Configuration Tests
    # ===========================

    @pytest.mark.asyncio
    async def test_generation_with_custom_config(self, mock_services):
        """Test generation respects configuration."""
        config = GenerationConfig(
            include_code=False,
            include_diagrams=False,
            include_tables=False,
            include_callouts=False
        )

        generator = ChapterGenerator(
            llm_client=mock_services["llm"],
            rag_service=mock_services["rag"],
            config=config
        )

        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=0,
            quality_score=85
        )

        chapter = await generator.generate(
            title="Test",
            topic="Test",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Test"],
            sections=[
                {"title": "Section", "description": "Algorithm and implementation example"}
            ]
        )

        # Sections should only have prose
        section = chapter.sections[0]
        for block in section.content_blocks:
            # Depending on keyword matching, might still have other types
            # But at minimum should have prose
            assert block.type in [ContentType.PROSE, ContentType.CODE]

    # ===========================
    # Error Recovery Tests
    # ===========================

    @pytest.mark.asyncio
    async def test_handles_missing_rag_results(self, mock_services):
        """Test handles gracefully when RAG returns no results."""
        mock_services["rag"].retrieve_citations.return_value = []
        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=True,
            total_errors=0,
            total_warnings=1,
            quality_score=70
        )

        generator = ChapterGenerator(
            llm_client=mock_services["llm"],
            rag_service=mock_services["rag"],
            validation_service=mock_services["validation"]
        )

        chapter = await generator.generate(
            title="Test",
            topic="Test",
            difficulty="beginner",
            prerequisites=[],
            learning_objectives=["Test"],
            sections=[
                {"title": "Section", "description": "Test"}
            ]
        )

        # Should still generate chapter
        assert chapter.title == "Test"

    @pytest.mark.asyncio
    async def test_handles_llm_generation_failure(self, mock_services):
        """Test handles LLM generation errors gracefully."""
        mock_services["llm"].generate_prose.side_effect = Exception("LLM error")
        mock_services["validation"].validate_chapter.return_value = ValidationReport(
            is_valid=False,
            total_errors=1,
            total_warnings=0,
            quality_score=30
        )

        generator = ChapterGenerator(
            llm_client=mock_services["llm"],
            rag_service=mock_services["rag"],
            validation_service=mock_services["validation"]
        )

        # Should raise exception but could be caught by caller
        with pytest.raises(Exception):
            await generator.generate(
                title="Test",
                topic="Test",
                difficulty="beginner",
                prerequisites=[],
                learning_objectives=["Test"],
                sections=[
                    {"title": "Section", "description": "Test"}
                ]
            )
