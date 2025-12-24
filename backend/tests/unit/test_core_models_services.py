"""Unit tests for core models and services (T010-T014).

Tests:
- Core data models (Chapter, Section, Citation, Metadata)
- LLM client wrapper
- Citation service
- Metrics calculator
- Validation service
"""

import pytest
import json
import asyncio
from typing import Dict, Any

# Import test fixtures
# These would normally come from conftest.py


class TestCoreModels:
    """Tests for core data models."""

    def test_citation_model_creation(self):
        """Test Citation model creation and methods."""
        from backend.src.textbook_agent.core.models import Citation

        citation = Citation(
            source_id="craig_2005",
            document_id="doc_001",
            title="Introduction to Robotics",
            content="Robotics is the study...",
            source="Craig, J.J. (2005)",
            page="42",
            confidence=0.95
        )

        assert citation.source_id == "craig_2005"
        assert citation.confidence == 0.95
        assert "[Introduction to Robotics][craig_2005]" == citation.to_markdown_reference()

    def test_content_block_prose_to_markdown(self):
        """Test prose content block markdown conversion."""
        from backend.src.textbook_agent.core.models import ContentBlock, ContentType

        block = ContentBlock(
            type=ContentType.PROSE,
            content="Forward kinematics computes the end-effector position."
        )

        markdown = block.to_markdown()
        assert "Forward kinematics" in markdown

    def test_content_block_code_to_markdown(self):
        """Test code content block markdown conversion."""
        from backend.src.textbook_agent.core.models import ContentBlock, ContentType

        code = "def forward_kinematics(thetas):\n    pass"
        block = ContentBlock(
            type=ContentType.CODE,
            content=code,
            language="python"
        )

        markdown = block.to_markdown()
        assert "```python" in markdown
        assert code in markdown
        assert "```" in markdown

    def test_section_to_markdown(self):
        """Test Section markdown generation."""
        from backend.src.textbook_agent.core.models import (
            Section, ContentBlock, ContentType
        )

        section = Section(
            title="Introduction",
            level=2,
            learning_objectives=["Understand kinematics"]
        )

        block = ContentBlock(
            type=ContentType.PROSE,
            content="Introduction content here."
        )
        section.content_blocks.append(block)

        markdown = section.to_markdown()
        assert "## Introduction" in markdown
        assert "Learning Objectives:" in markdown
        assert "Introduction content" in markdown

    def test_metadata_to_yaml_frontmatter(self):
        """Test metadata YAML front-matter generation."""
        from backend.src.textbook_agent.core.models import Metadata, DifficultyLevel

        metadata = Metadata(
            topic="Robot Kinematics",
            difficulty=DifficultyLevel.INTERMEDIATE,
            prerequisites=["Linear Algebra"],
            learning_objectives=["Learn FK"],
            estimated_read_time="15 minutes",
            keywords=["robotics", "kinematics"],
            sources=["Craig 2005"]
        )

        yaml_fm = metadata.to_yaml_frontmatter()
        assert yaml_fm.startswith("---")
        assert "Robot Kinematics" in yaml_fm
        assert "intermediate" in yaml_fm

    def test_chapter_add_sections(self):
        """Test adding sections to chapter."""
        from backend.src.textbook_agent.core.models import (
            Chapter, Section, Metadata, DifficultyLevel
        )

        metadata = Metadata(
            topic="Kinematics",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=["Learn"],
            estimated_read_time="10 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Test Chapter", metadata=metadata)
        section = Section(title="Intro", level=2)

        chapter.add_section(section)
        assert len(chapter.sections) == 1

    def test_chapter_citations(self):
        """Test adding citations to chapter."""
        from backend.src.textbook_agent.core.models import (
            Chapter, Citation, Metadata, DifficultyLevel
        )

        metadata = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=["Test"],
            estimated_read_time="5 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Test", metadata=metadata)
        citation = Citation(
            source_id="test_001",
            document_id="doc_001",
            title="Test Paper",
            content="test",
            source="Test Author"
        )

        chapter.add_citation(citation)
        assert len(chapter.citations) == 1

    def test_chapter_to_dict_serialization(self):
        """Test chapter serialization to dict."""
        from backend.src.textbook_agent.core.models import (
            Chapter, Metadata, DifficultyLevel
        )

        metadata = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=["Test"],
            estimated_read_time="5 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Test Chapter", metadata=metadata)
        chapter_dict = chapter.to_dict()

        assert chapter_dict["title"] == "Test Chapter"
        assert chapter_dict["metadata"]["topic"] == "Test"


class TestLLMClient:
    """Tests for LLM client wrapper."""

    @pytest.mark.asyncio
    async def test_llm_client_initialization(self):
        """Test LLM client initialization."""
        from backend.src.textbook_agent.utils.llm_client import LLMClient, GenerationConfig

        config = GenerationConfig(
            temperature=0.0,
            max_tokens=1000,
            seed=42
        )
        client = LLMClient(config=config)

        assert client.config.temperature == 0.0
        assert client.config.max_tokens == 1000
        assert client.max_retries == 3

    def test_set_temperature(self):
        """Test setting temperature."""
        from backend.src.textbook_agent.utils.llm_client import LLMClient

        client = LLMClient()
        client.set_temperature(0.5)
        assert client.config.temperature == 0.5

    def test_set_temperature_validation(self):
        """Test temperature validation."""
        from backend.src.textbook_agent.utils.llm_client import LLMClient

        client = LLMClient()
        with pytest.raises(ValueError):
            client.set_temperature(1.5)


class TestCitationService:
    """Tests for citation service."""

    def test_extract_citation_ids(self):
        """Test extracting citation IDs from content."""
        from backend.src.textbook_agent.core.citation_service import CitationService

        service = CitationService()
        content = "This is a statement [Craig 2005]. Another [Siciliano 2009]."

        citation_ids = service.extract_citation_ids(content)
        assert "Craig 2005" in citation_ids or len(citation_ids) > 0

    def test_validate_citations(self):
        """Test citation validation."""
        from backend.src.textbook_agent.core.citation_service import CitationService

        service = CitationService()
        content = "[Missing citation][unknown]"
        available = {"known": {"title": "Known source"}}

        report = service.validate_citations(content, available)
        assert not report["is_valid"]
        assert len(report["missing_citations"]) > 0

    def test_deduplicate_citations(self):
        """Test citation deduplication."""
        from backend.src.textbook_agent.core.citation_service import CitationService

        service = CitationService()
        citations = [
            {"source_id": "craig_2005", "confidence": 0.9},
            {"source_id": "craig_2005", "confidence": 0.95},  # Higher confidence
            {"source_id": "siciliano_2009", "confidence": 0.85}
        ]

        dedup = service.deduplicate_citations(citations)
        assert len(dedup) == 2
        # Should keep higher confidence craig_2005
        craig = [c for c in dedup if c["source_id"] == "craig_2005"][0]
        assert craig["confidence"] == 0.95

    def test_calculate_citation_stats(self):
        """Test calculating citation statistics."""
        from backend.src.textbook_agent.core.citation_service import CitationService

        service = CitationService()
        content = "Word " * 100  # 100 words
        citations = [
            {"source_id": "cite_1", "confidence": 0.9},
            {"source_id": "cite_2", "confidence": 0.8}
        ]

        # Mock extract_citation_ids
        service.extract_citation_ids = lambda x: {"cite_1", "cite_2"}

        stats = service.calculate_citation_stats(content, citations)
        assert stats.total_citations == 2
        assert stats.average_confidence > 0


class TestMetricsCalculator:
    """Tests for metrics calculator."""

    def test_estimate_read_time_prose_only(self):
        """Test read time estimation for prose."""
        from backend.src.textbook_agent.utils.metrics import MetricsCalculator

        calc = MetricsCalculator()
        estimate = calc.estimate_read_time(prose_words=2000)

        assert estimate.minutes > 0
        assert "minutes" in estimate.formatted or "hour" in estimate.formatted

    def test_estimate_read_time_with_code_and_diagrams(self):
        """Test read time with mixed content."""
        from backend.src.textbook_agent.utils.metrics import MetricsCalculator

        calc = MetricsCalculator()
        estimate = calc.estimate_read_time(
            prose_words=1000,
            code_lines=50,
            num_diagrams=2,
            num_tables=1
        )

        assert estimate.minutes >= 5
        assert "breakdown" in estimate.__dict__

    def test_calculate_content_diversity(self):
        """Test content diversity calculation."""
        from backend.src.textbook_agent.utils.metrics import MetricsCalculator

        calc = MetricsCalculator()
        content_types = ["prose", "code", "diagram", "table"]

        diversity = calc.calculate_content_diversity(content_types)
        assert diversity["unique_types"] == 4
        assert diversity["diversity_score"] >= 80

    def test_content_diversity_single_type(self):
        """Test diversity for single content type."""
        from backend.src.textbook_agent.utils.metrics import MetricsCalculator

        calc = MetricsCalculator()
        content_types = ["prose"] * 5

        diversity = calc.calculate_content_diversity(content_types)
        assert diversity["unique_types"] == 1
        assert diversity["diversity_score"] < 50

    def test_calculate_code_complexity(self):
        """Test code complexity calculation."""
        from backend.src.textbook_agent.utils.metrics import MetricsCalculator

        calc = MetricsCalculator()
        snippets = [
            "def hello():\n    print('hi')",  # Simple
            "def complex():\n" + "\n".join([f"    line_{i}" for i in range(30)])  # Medium
        ]

        complexity = calc.calculate_code_complexity(snippets)
        assert complexity["num_snippets"] == 2
        assert complexity["total_lines"] > 0


class TestValidationService:
    """Tests for validation service."""

    def test_validate_metadata_completeness(self):
        """Test metadata validation."""
        from backend.src.textbook_agent.core.validation import ValidationService

        service = ValidationService()

        # Valid metadata
        valid_meta = {
            "topic": "Test",
            "difficulty": "intermediate",
            "prerequisites": ["Math"],
            "learning_objectives": ["Learn"],
            "estimated_read_time": "10 minutes",
            "keywords": ["test"],
            "sources": ["Source"]
        }

        result = service.validate_metadata(valid_meta)
        assert result["is_valid"]

    def test_validate_metadata_missing_fields(self):
        """Test metadata validation with missing fields."""
        from backend.src.textbook_agent.core.validation import ValidationService

        service = ValidationService()

        invalid_meta = {
            "topic": "Test"
            # Missing other required fields
        }

        result = service.validate_metadata(invalid_meta)
        assert not result["is_valid"]
        assert len(result["missing_fields"]) > 0

    def test_validate_metadata_type_errors(self):
        """Test metadata validation with type errors."""
        from backend.src.textbook_agent.core.validation import ValidationService

        service = ValidationService()

        invalid_meta = {
            "topic": "Test",
            "difficulty": "invalid_level",  # Invalid difficulty
            "prerequisites": ["Math"],
            "learning_objectives": ["Learn"],
            "estimated_read_time": "10 minutes",
            "keywords": "not_a_list",  # Should be list
            "sources": ["Source"]
        }

        result = service.validate_metadata(invalid_meta)
        assert not result["is_valid"]
        assert len(result["type_errors"]) > 0

    def test_validation_report_creation(self):
        """Test creating validation report."""
        from backend.src.textbook_agent.core.validation import ValidationReport

        report = ValidationReport()
        assert report.is_valid
        assert report.total_errors == 0

        report.add_markdown_error({"line": 1, "message": "Error"})
        assert report.total_errors == 1
        assert not report.is_valid

    def test_validation_report_recommendations(self):
        """Test validation report recommendations."""
        from backend.src.textbook_agent.core.validation import ValidationReport

        report = ValidationReport()
        report.add_recommendation("Fix markdown errors")
        report.add_recommendation("Fix markdown errors")  # Duplicate

        assert len(report.recommendations) == 1


class TestIntegration:
    """Integration tests for Phase 3 components."""

    def test_chapter_full_workflow(self):
        """Test creating and serializing a full chapter."""
        from backend.src.textbook_agent.core.models import (
            Chapter, Section, ContentBlock, Citation, Metadata,
            DifficultyLevel, ContentType
        )

        # Create metadata
        metadata = Metadata(
            topic="Robotics",
            difficulty=DifficultyLevel.INTERMEDIATE,
            prerequisites=["Linear Algebra"],
            learning_objectives=["Understand FK"],
            estimated_read_time="15 minutes",
            keywords=["robotics", "kinematics"],
            sources=["Craig 2005"]
        )

        # Create chapter
        chapter = Chapter(
            title="Forward Kinematics",
            metadata=metadata
        )

        # Add section
        section = Section(title="Introduction", level=2)
        block = ContentBlock(
            type=ContentType.PROSE,
            content="Forward kinematics..."
        )
        section.content_blocks.append(block)
        chapter.add_section(section)

        # Add citation
        citation = Citation(
            source_id="craig_2005",
            document_id="doc_001",
            title="Introduction to Robotics",
            content="...",
            source="Craig (2005)"
        )
        chapter.add_citation(citation)

        # Serialize
        markdown = chapter.to_markdown()
        chapter_dict = chapter.to_dict()
        chapter_json = chapter.to_json()

        assert "Forward Kinematics" in markdown
        assert chapter_dict["title"] == "Forward Kinematics"
        assert isinstance(chapter_json, str)
        assert len(chapter_json) > 0
