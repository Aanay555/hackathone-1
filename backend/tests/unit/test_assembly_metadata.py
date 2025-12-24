"""Unit tests for chapter assembly and metadata (T024-T027).

Tests:
- Chapter assembly orchestrator
- Metadata enhancement
- Structure validation
- Integration workflows
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from typing import Dict, Any

from src.textbook_agent.core.models import (
    Chapter, Section, ContentBlock, Citation, Metadata,
    DifficultyLevel, ContentType
)


class TestChapterAssembler:
    """Tests for chapter assembly."""

    def test_assembler_initialization(self):
        """Test ChapterAssembler initialization."""
        from src.textbook_agent.core.chapter_assembler import (
            ChapterAssembler, ChapterAssemblyConfig
        )

        config = ChapterAssemblyConfig(
            validate_before_assembly=True,
            embed_citations=True,
            calculate_metrics=True
        )

        assembler = ChapterAssembler(config=config)

        assert assembler.config.validate_before_assembly
        assert assembler.config.embed_citations

    @pytest.mark.asyncio
    async def test_assemble_chapter_basic(self):
        """Test basic chapter assembly."""
        from src.textbook_agent.core.chapter_assembler import ChapterAssembler

        # Create test chapter
        metadata = Metadata(
            topic="Testing",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=["Learn testing"],
            estimated_read_time="10 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Test Chapter", metadata=metadata)

        section = Section(title="Introduction", level=2)
        block = ContentBlock(
            type=ContentType.PROSE,
            content="Test content here."
        )
        section.content_blocks.append(block)
        chapter.add_section(section)

        assembler = ChapterAssembler()
        assembled_chapter, report = await assembler.assemble_chapter(chapter)

        assert report.is_successful
        assert report.total_sections == 1
        assert report.total_content_blocks == 1

    @pytest.mark.asyncio
    async def test_assemble_chapter_with_citations(self):
        """Test chapter assembly with citations."""
        from src.textbook_agent.core.chapter_assembler import ChapterAssembler

        # Create test chapter
        metadata = Metadata(
            topic="Testing",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=["Learn"],
            estimated_read_time="10 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Test", metadata=metadata)

        section = Section(title="Intro", level=2)
        block = ContentBlock(type=ContentType.PROSE, content="Content")
        section.content_blocks.append(block)
        chapter.add_section(section)

        # Create citations
        citations = [
            Citation(
                source_id="test_1",
                document_id="doc_1",
                title="Test Paper 1",
                content="Test content",
                source="Author 1"
            )
        ]

        assembler = ChapterAssembler()
        assembled_chapter, report = await assembler.assemble_chapter(
            chapter, citations_to_embed=citations
        )

        assert report.is_successful
        assert report.total_citations == 1

    @pytest.mark.asyncio
    async def test_validate_chapter_structure(self):
        """Test chapter structure validation during assembly."""
        from src.textbook_agent.core.chapter_assembler import ChapterAssembler

        # Create chapter with issues
        metadata = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=[],  # Empty!
            estimated_read_time="10 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="", metadata=metadata)  # Empty title!

        assembler = ChapterAssembler()
        assembled_chapter, report = await assembler.assemble_chapter(chapter)

        # Should have errors
        assert len(report.errors) > 0

    def test_get_content_types(self):
        """Test content type extraction."""
        from src.textbook_agent.core.chapter_assembler import ChapterAssembler

        metadata = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=["Learn"],
            estimated_read_time="10 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Test", metadata=metadata)

        # Add section with mixed content types
        section = Section(title="Test", level=2)
        section.content_blocks.append(ContentBlock(type=ContentType.PROSE, content="Text"))
        section.content_blocks.append(ContentBlock(type=ContentType.CODE, content="code", language="python"))
        chapter.add_section(section)

        assembler = ChapterAssembler()
        types = assembler._get_content_types(chapter)

        assert ContentType.PROSE.value in types
        assert ContentType.CODE.value in types
        assert len(types) == 2

    @pytest.mark.asyncio
    async def test_assembly_quality_scoring(self):
        """Test quality scoring during assembly."""
        from src.textbook_agent.core.chapter_assembler import ChapterAssembler

        metadata = Metadata(
            topic="Testing",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=["Learn"],
            estimated_read_time="10 minutes",
            keywords=["test"],
            sources=["Source"]
        )

        chapter = Chapter(title="Test Chapter", metadata=metadata)

        section = Section(title="Introduction", level=2)
        section.content_blocks.append(ContentBlock(type=ContentType.PROSE, content="Content"))
        chapter.add_section(section)

        assembler = ChapterAssembler()
        assembled_chapter, report = await assembler.assemble_chapter(chapter)

        assert report.quality_score > 0
        assert report.quality_score <= 1.0


class TestMetadataEnhancer:
    """Tests for metadata enhancement."""

    def test_enhancer_initialization(self):
        """Test MetadataEnhancer initialization."""
        from src.textbook_agent.core.metadata_enhancer import MetadataEnhancer

        enhancer = MetadataEnhancer()

        assert enhancer.glossary_service is None
        assert enhancer.llm_client is None

    @pytest.mark.asyncio
    async def test_extract_keywords(self):
        """Test keyword extraction."""
        from src.textbook_agent.core.metadata_enhancer import MetadataEnhancer

        metadata = Metadata(
            topic="Machine Learning Algorithms",
            difficulty=DifficultyLevel.INTERMEDIATE,
            prerequisites=[],
            learning_objectives=["Learn algorithms"],
            estimated_read_time="30 minutes",
            keywords=[],
            sources=[]
        )

        content = """
        This chapter covers machine learning algorithms including
        supervised learning, unsupervised learning, and reinforcement learning.
        We will implement neural networks and decision trees.
        """

        enhancer = MetadataEnhancer()
        enhanced = await enhancer.enhance_metadata(
            metadata, content, ["Supervised Learning", "Neural Networks"]
        )

        assert len(enhanced.keywords) > 0
        assert any("algorithm" in kw.lower() or "learning" in kw.lower() for kw in enhanced.keywords)

    @pytest.mark.asyncio
    async def test_generate_tags(self):
        """Test tag generation."""
        from src.textbook_agent.core.metadata_enhancer import MetadataEnhancer

        enhancer = MetadataEnhancer()

        topic = "Algorithm Implementation"
        content = "Here is code for the algorithm. This includes diagrams and examples."
        keywords = ["algorithm", "implementation"]

        tags = enhancer._generate_tags(topic, content, keywords)

        assert len(tags) > 0
        assert "code-heavy" in tags or "practical" in tags

    def test_assess_difficulty(self):
        """Test difficulty assessment."""
        from src.textbook_agent.core.metadata_enhancer import MetadataEnhancer

        enhancer = MetadataEnhancer()

        # Beginner content
        beginner_content = "Introduction to basics and fundamentals"
        difficulty = enhancer._assess_difficulty(
            beginner_content, DifficultyLevel.INTERMEDIATE, ["Getting Started"]
        )
        assert difficulty == DifficultyLevel.BEGINNER

        # Advanced content
        advanced_content = "Advanced optimization techniques for expert practitioners"
        difficulty = enhancer._assess_difficulty(
            advanced_content, DifficultyLevel.BEGINNER, ["Advanced Topics"]
        )
        assert difficulty == DifficultyLevel.ADVANCED

    @pytest.mark.asyncio
    async def test_infer_prerequisites(self):
        """Test prerequisite inference."""
        from src.textbook_agent.core.metadata_enhancer import MetadataEnhancer

        enhancer = MetadataEnhancer()

        topic = "Machine Learning and Neural Networks"
        content = "Uses linear algebra and calculus extensively"

        prerequisites = await enhancer._infer_prerequisites(topic, content, [])

        assert len(prerequisites) > 0
        assert any("linear algebra" in p.lower() or "programming" in p.lower() for p in prerequisites)

    @pytest.mark.asyncio
    async def test_enhance_learning_objectives(self):
        """Test learning objective enhancement."""
        from src.textbook_agent.core.metadata_enhancer import MetadataEnhancer

        enhancer = MetadataEnhancer()

        objectives = ["Understand concepts"]
        sections = ["Introduction", "Implementation", "Advanced Topics"]
        content = "Implementation code and practical examples provided"

        enhanced = await enhancer._enhance_learning_objectives(
            objectives, content, sections
        )

        assert len(enhanced) > len(objectives)
        assert "Implement" in " ".join(enhanced) or "implement" in " ".join(enhanced).lower()

    def test_validate_metadata_completeness(self):
        """Test metadata completeness validation."""
        from src.textbook_agent.core.metadata_enhancer import MetadataEnhancer

        enhancer = MetadataEnhancer()

        # Complete metadata
        complete_meta = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=["Learn"],
            estimated_read_time="10 minutes",
            keywords=["test"],
            sources=[]
        )

        is_complete, issues = enhancer.validate_metadata_completeness(complete_meta)
        assert is_complete

        # Incomplete metadata
        incomplete_meta = Metadata(
            topic="",
            difficulty=None,
            prerequisites=[],
            learning_objectives=[],
            estimated_read_time="10 minutes",
            keywords=[],
            sources=[]
        )

        is_complete, issues = enhancer.validate_metadata_completeness(incomplete_meta)
        assert not is_complete
        assert len(issues) > 0

    def test_get_metadata_stats(self):
        """Test metadata statistics."""
        from src.textbook_agent.core.metadata_enhancer import MetadataEnhancer

        metadata = Metadata(
            topic="Testing",
            difficulty=DifficultyLevel.INTERMEDIATE,
            prerequisites=["Basics"],
            learning_objectives=["Learn", "Implement"],
            estimated_read_time="20 minutes",
            keywords=["test", "quality"],
            sources=["Source 1"]
        )

        enhancer = MetadataEnhancer()
        stats = enhancer.get_metadata_stats(metadata)

        assert stats["topic"] == "Testing"
        assert stats["num_keywords"] == 2
        assert stats["num_prerequisites"] == 1
        assert stats["num_learning_objectives"] == 2


class TestStructureValidator:
    """Tests for structure validation."""

    def test_validator_initialization(self):
        """Test StructureValidator initialization."""
        from src.textbook_agent.core.structure_validator import StructureValidator

        validator = StructureValidator()

        assert validator.min_sections == 1
        assert validator.max_sections == 50

    def test_validate_valid_chapter(self):
        """Test validation of valid chapter."""
        from src.textbook_agent.core.structure_validator import StructureValidator

        metadata = Metadata(
            topic="Testing",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=["Learn"],
            estimated_read_time="10 minutes",
            keywords=["test"],
            sources=[]
        )

        chapter = Chapter(title="Test Chapter", metadata=metadata)

        section = Section(title="Introduction", level=2)
        block = ContentBlock(type=ContentType.PROSE, content="Content here")
        section.content_blocks.append(block)
        chapter.add_section(section)

        validator = StructureValidator()
        result = validator.validate_chapter_structure(chapter)

        assert result.is_valid
        assert len(result.errors) == 0

    def test_validate_invalid_chapter_missing_title(self):
        """Test validation catches missing title."""
        from src.textbook_agent.core.structure_validator import StructureValidator

        metadata = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=["Learn"],
            estimated_read_time="10 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="", metadata=metadata)  # Empty title!
        section = Section(title="Intro", level=2)
        section.content_blocks.append(ContentBlock(type=ContentType.PROSE, content="Text"))
        chapter.add_section(section)

        validator = StructureValidator()
        result = validator.validate_chapter_structure(chapter)

        assert not result.is_valid
        assert len(result.errors) > 0
        assert any("title" in e.message.lower() for e in result.errors)

    def test_validate_chapter_missing_sections(self):
        """Test validation catches missing sections."""
        from src.textbook_agent.core.structure_validator import StructureValidator

        metadata = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=["Learn"],
            estimated_read_time="10 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Test", metadata=metadata)
        # No sections!

        validator = StructureValidator()
        result = validator.validate_chapter_structure(chapter)

        assert not result.is_valid
        assert len(result.errors) > 0

    def test_validate_empty_content_block(self):
        """Test validation catches empty content blocks."""
        from src.textbook_agent.core.structure_validator import StructureValidator

        metadata = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=["Learn"],
            estimated_read_time="10 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Test", metadata=metadata)

        section = Section(title="Section", level=2)
        section.content_blocks.append(ContentBlock(type=ContentType.PROSE, content=""))  # Empty!
        chapter.add_section(section)

        validator = StructureValidator()
        result = validator.validate_chapter_structure(chapter)

        assert not result.is_valid
        assert len(result.errors) > 0

    def test_validate_citation_warnings(self):
        """Test validation warns about missing citations."""
        from src.textbook_agent.core.structure_validator import StructureValidator

        metadata = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.INTERMEDIATE,
            prerequisites=[],
            learning_objectives=["Learn"],
            estimated_read_time="20 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Test", metadata=metadata)

        section = Section(title="Section", level=2)
        section.content_blocks.append(ContentBlock(type=ContentType.PROSE, content="Content"))
        chapter.add_section(section)
        # No citations!

        validator = StructureValidator()
        result = validator.validate_chapter_structure(chapter)

        assert len(result.warnings) > 0
        assert any("citation" in w.message.lower() for w in result.warnings)

    def test_validate_strict_mode(self):
        """Test validation in strict mode."""
        from src.textbook_agent.core.structure_validator import StructureValidator

        metadata = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=[],  # Empty!
            estimated_read_time="10 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Test", metadata=metadata)

        section = Section(title="Section", level=2)
        section.content_blocks.append(ContentBlock(type=ContentType.PROSE, content="Content"))
        chapter.add_section(section)

        validator = StructureValidator()
        result = validator.validate_chapter_structure(chapter, strict_mode=True)

        # Strict mode should catch empty learning objectives as error
        assert len(result.errors) > 0 or len(result.warnings) > 0

    def test_get_validation_summary(self):
        """Test validation summary generation."""
        from src.textbook_agent.core.structure_validator import (
            StructureValidator, ValidationError, StructureValidationResult
        )

        validator = StructureValidator()

        result = StructureValidationResult(
            is_valid=False,
            errors=[
                ValidationError("error", "structure", "Test error"),
                ValidationError("error", "metadata", "Metadata error")
            ],
            warnings=[
                ValidationError("warning", "content", "Content warning")
            ],
            info_messages=[]
        )

        summary = validator.get_validation_summary(result)

        assert summary["is_valid"] is False
        assert summary["num_errors"] == 2
        assert summary["num_warnings"] == 1
        assert "structure" in summary["error_categories"]


class TestIntegrationAssemblyAndMetadata:
    """Integration tests for assembly and metadata."""

    @pytest.mark.asyncio
    async def test_full_assembly_workflow(self):
        """Test complete assembly workflow."""
        from src.textbook_agent.core.chapter_assembler import ChapterAssembler
        from src.textbook_agent.core.metadata_enhancer import MetadataEnhancer
        from src.textbook_agent.core.structure_validator import StructureValidator

        # Create chapter
        metadata = Metadata(
            topic="Python Programming",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=["Learn Python"],
            estimated_read_time="30 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Introduction to Python", metadata=metadata)

        # Add sections
        for section_title in ["Getting Started", "Variables and Types", "Functions"]:
            section = Section(title=section_title, level=2)
            section.content_blocks.append(
                ContentBlock(type=ContentType.PROSE, content=f"Content for {section_title}")
            )
            chapter.add_section(section)

        # Validate
        validator = StructureValidator()
        validation = validator.validate_chapter_structure(chapter)
        assert validation.is_valid

        # Enhance metadata
        enhancer = MetadataEnhancer()
        enhanced_metadata = await enhancer.enhance_metadata(
            metadata, "Python programming content", ["Getting Started", "Variables", "Functions"]
        )
        chapter.metadata = enhanced_metadata

        # Assemble
        assembler = ChapterAssembler()
        assembled, report = await assembler.assemble_chapter(chapter)

        assert report.is_successful
        assert report.total_sections == 3
        assert len(assembled.metadata.keywords) > 0
