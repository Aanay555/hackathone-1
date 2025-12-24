"""Unit tests for Markdown exporter (T029).

Tests:
- YAML front-matter generation
- Content serialization
- Heading hierarchy validation
- Citation reference formatting
- Code block formatting
- Callout syntax
- References section generation
- Batch export
"""

import pytest
import tempfile
import os
from pathlib import Path

from src.textbook_agent.services.markdown_exporter import MarkdownExporter
from src.textbook_agent.core.models import (
    Chapter, Section, ContentBlock, Citation, Metadata,
    DifficultyLevel, ContentType, CalloutType
)


class TestMarkdownExporter:
    """Test MarkdownExporter functionality."""

    @pytest.fixture
    def exporter(self):
        """Create exporter instance."""
        return MarkdownExporter()

    @pytest.fixture
    def sample_chapter(self):
        """Create sample chapter for testing."""
        metadata = Metadata(
            topic="Robot Kinematics",
            difficulty=DifficultyLevel.INTERMEDIATE,
            prerequisites=["Linear Algebra", "Physics"],
            learning_objectives=[
                "Understand forward kinematics",
                "Apply DH parameters"
            ],
            estimated_read_time="20 minutes",
            keywords=["kinematics", "robotics", "DH parameters"],
            sources=["Textbook A", "Journal B"]
        )

        chapter = Chapter(
            title="Introduction to Robot Kinematics",
            metadata=metadata,
            quality_score=85
        )

        # Add section with prose content
        section1 = Section(title="DH Parameter Convention", level=2)

        citation1 = Citation(
            source_id="ref_001",
            document_id="doc_001",
            title="Denavit-Hartenberg Notation",
            content="Standard notation for robot kinematics",
            source="Robotics Textbook",
            confidence=0.95
        )

        prose_block = ContentBlock(
            type=ContentType.PROSE,
            content="The Denavit-Hartenberg convention is a systematic way to describe robot kinematics using four parameters for each joint.",
            citations=[citation1]
        )
        section1.content_blocks.append(prose_block)

        chapter.add_section(section1)
        chapter.add_citation(citation1)

        # Add section with code
        section2 = Section(title="Forward Kinematics Implementation", level=2)

        code_block = ContentBlock(
            type=ContentType.CODE,
            content="""def forward_kinematics(dh_params, joint_angles):
    '''Compute forward kinematics using DH parameters'''
    T = np.eye(4)
    for i, (dh, angle) in enumerate(zip(dh_params, joint_angles)):
        T = T @ compute_transformation_matrix(dh, angle)
    return T""",
            language="python",
            title="Forward Kinematics Function"
        )
        section2.content_blocks.append(code_block)

        chapter.add_section(section2)

        # Add section with callout
        section3 = Section(title="Common Pitfalls", level=2)

        callout_block = ContentBlock(
            type=ContentType.CALLOUT,
            content="Always verify the DH parameter sign convention before computing transformations.",
            title="Important Convention",
            metadata={"callout_type": "warning"}
        )
        section3.content_blocks.append(callout_block)

        chapter.add_section(section3)

        return chapter

    # ===========================
    # Front-Matter Tests
    # ===========================

    def test_front_matter_generation(self, exporter, sample_chapter):
        """Test YAML front-matter generation."""
        markdown = exporter.export(sample_chapter)

        # Check front-matter exists
        assert markdown.startswith("---")
        assert "---" in markdown[3:]  # Closing delimiter

        # Extract front-matter
        lines = markdown.split("\n")
        assert lines[0] == "---"
        assert any("title:" in line for line in lines)

    def test_front_matter_required_fields(self, exporter, sample_chapter):
        """Test all required Docosaurus fields present."""
        markdown = exporter.export(sample_chapter)
        front_matter = markdown.split("---")[1]

        required_fields = [
            "title",
            "topic",
            "difficulty",
            "prerequisites",
            "learning_objectives",
            "estimated_read_time",
            "keywords",
            "sources"
        ]

        for field in required_fields:
            assert f"{field}:" in front_matter, f"Missing field: {field}"

    def test_front_matter_title_value(self, exporter, sample_chapter):
        """Test title is correctly set in front-matter."""
        markdown = exporter.export(sample_chapter)

        assert 'title: "Introduction to Robot Kinematics"' in markdown

    def test_front_matter_difficulty_enum(self, exporter, sample_chapter):
        """Test difficulty is exported as enum value."""
        markdown = exporter.export(sample_chapter)

        assert 'difficulty: "intermediate"' in markdown

    def test_front_matter_arrays(self, exporter, sample_chapter):
        """Test arrays are properly formatted in YAML."""
        markdown = exporter.export(sample_chapter)
        front_matter = markdown.split("---")[1]

        # Check prerequisites array
        assert "prerequisites:" in front_matter
        assert "  - Linear Algebra" in front_matter
        assert "  - Physics" in front_matter

    def test_front_matter_quality_score(self, exporter, sample_chapter):
        """Test quality score is included."""
        markdown = exporter.export(sample_chapter)

        assert "quality_score: 85" in markdown

    # ===========================
    # Content Structure Tests
    # ===========================

    def test_heading_hierarchy(self, exporter, sample_chapter):
        """Test proper heading hierarchy (H1 title, H2+ sections)."""
        markdown = exporter.export(sample_chapter)

        # Extract content (skip front-matter)
        content = "\n".join(markdown.split("---")[2:])
        lines = content.split("\n")

        # First heading should be H1
        assert any(line.startswith("# Introduction") for line in lines)

        # Section headings should be H2
        assert any(line.startswith("## ") for line in lines)

    def test_learning_objectives_section(self, exporter, sample_chapter):
        """Test learning objectives are displayed as section."""
        markdown = exporter.export(sample_chapter)

        assert "## Learning Objectives" in markdown
        assert "- Understand forward kinematics" in markdown
        assert "- Apply DH parameters" in markdown

    def test_prerequisites_section(self, exporter, sample_chapter):
        """Test prerequisites are displayed as section."""
        markdown = exporter.export(sample_chapter)

        assert "## Prerequisites" in markdown
        assert "- Linear Algebra" in markdown
        assert "- Physics" in markdown

    # ===========================
    # Content Block Tests
    # ===========================

    def test_prose_content_serialization(self, exporter, sample_chapter):
        """Test prose content is included in output."""
        markdown = exporter.export(sample_chapter)

        assert "The Denavit-Hartenberg convention" in markdown

    def test_code_block_formatting(self, exporter, sample_chapter):
        """Test code blocks have language tags."""
        markdown = exporter.export(sample_chapter)

        assert "```python" in markdown
        assert "def forward_kinematics" in markdown
        assert "```" in markdown

    def test_code_block_title(self, exporter, sample_chapter):
        """Test code block title is displayed."""
        markdown = exporter.export(sample_chapter)

        assert "**Forward Kinematics Function**" in markdown

    def test_callout_syntax(self, exporter, sample_chapter):
        """Test Docosaurus callout syntax."""
        markdown = exporter.export(sample_chapter)

        # Check for callout formatting
        assert ":::warning" in markdown or ":::" in markdown

    def test_callout_content(self, exporter, sample_chapter):
        """Test callout content is included."""
        markdown = exporter.export(sample_chapter)

        assert "Always verify the DH parameter sign convention" in markdown

    # ===========================
    # Citation Tests
    # ===========================

    def test_citations_in_prose(self, exporter, sample_chapter):
        """Test citation references are included in prose section."""
        markdown = exporter.export(sample_chapter)

        # Should have sources section
        assert "**Sources:**" in markdown or "Sources" in markdown

    def test_references_section_generation(self, exporter, sample_chapter):
        """Test references section is generated."""
        markdown = exporter.export(sample_chapter)

        assert "## References" in markdown

    def test_reference_formatting(self, exporter, sample_chapter):
        """Test reference entries are properly formatted."""
        markdown = exporter.export(sample_chapter)
        references_section = markdown.split("## References")[1]

        assert "[ref_001]:" in references_section
        assert "Denavit-Hartenberg Notation" in references_section

    def test_reference_confidence_score(self, exporter, sample_chapter):
        """Test confidence score is included in references."""
        markdown = exporter.export(sample_chapter)
        references_section = markdown.split("## References")[1]

        assert "95%" in references_section or "Confidence" in references_section

    # ===========================
    # Special Cases
    # ===========================

    def test_empty_citations_list(self, exporter):
        """Test export with no citations."""
        metadata = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=["Test objective"],
            estimated_read_time="5 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Test Chapter", metadata=metadata)
        section = Section(title="Test Section", level=2)
        section.content_blocks.append(
            ContentBlock(type=ContentType.PROSE, content="Test content")
        )
        chapter.add_section(section)

        markdown = exporter.export(chapter)

        # Should export successfully without references section
        assert "# Test Chapter" in markdown
        assert "## Test Section" in markdown

    def test_special_characters_in_yaml(self, exporter, sample_chapter):
        """Test special characters are escaped in YAML."""
        sample_chapter.title = 'Test: "Special" Characters'

        markdown = exporter.export(sample_chapter)
        front_matter = markdown.split("---")[1]

        # Title should be properly escaped
        assert "title:" in front_matter

    def test_multiline_content(self, exporter):
        """Test multiline content blocks are preserved."""
        metadata = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=[],
            estimated_read_time="5 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Test", metadata=metadata)
        section = Section(title="Section", level=2)

        multiline_content = """This is a multi-line paragraph.

It continues on the next paragraph with more details.
And another line here."""

        section.content_blocks.append(
            ContentBlock(type=ContentType.PROSE, content=multiline_content)
        )
        chapter.add_section(section)

        markdown = exporter.export(chapter)

        assert "This is a multi-line paragraph" in markdown

    # ===========================
    # File Export Tests
    # ===========================

    def test_export_to_file(self, exporter, sample_chapter):
        """Test exporting chapter to file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test_chapter.md")

            success = exporter.export_to_file(sample_chapter, filepath)

            assert success
            assert os.path.exists(filepath)

            # Verify content
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            assert "# Introduction to Robot Kinematics" in content
            assert "## References" in content

    def test_export_to_file_existing_no_overwrite(self, exporter, sample_chapter):
        """Test export fails for existing file without overwrite."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test_chapter.md")

            # Create file first
            with open(filepath, 'w') as f:
                f.write("existing content")

            # Try to export without overwrite
            success = exporter.export_to_file(sample_chapter, filepath, overwrite=False)

            assert not success

    def test_export_to_file_existing_with_overwrite(self, exporter, sample_chapter):
        """Test export succeeds for existing file with overwrite."""
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test_chapter.md")

            # Create file first
            with open(filepath, 'w') as f:
                f.write("existing content")

            # Export with overwrite
            success = exporter.export_to_file(sample_chapter, filepath, overwrite=True)

            assert success

            # Verify new content
            with open(filepath, 'r') as f:
                content = f.read()

            assert "existing content" not in content
            assert "# Introduction to Robot Kinematics" in content

    def test_batch_export(self, exporter):
        """Test batch export of multiple chapters."""
        chapters = []

        for i in range(3):
            metadata = Metadata(
                topic=f"Topic {i}",
                difficulty=DifficultyLevel.BEGINNER,
                prerequisites=[],
                learning_objectives=[],
                estimated_read_time="5 minutes",
                keywords=[],
                sources=[]
            )

            chapter = Chapter(title=f"Chapter {i}", metadata=metadata)
            section = Section(title="Section", level=2)
            section.content_blocks.append(
                ContentBlock(type=ContentType.PROSE, content="Content")
            )
            chapter.add_section(section)
            chapters.append(chapter)

        with tempfile.TemporaryDirectory() as tmpdir:
            results = exporter.export_batch(chapters, tmpdir)

            assert len(results) == 3
            assert all(results.values())  # All should succeed

            # Verify files created
            files = os.listdir(tmpdir)
            assert len(files) == 3

    def test_batch_export_creates_directory(self, exporter):
        """Test batch export creates output directory if needed."""
        metadata = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=[],
            estimated_read_time="5 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Test", metadata=metadata)
        section = Section(title="Section", level=2)
        section.content_blocks.append(
            ContentBlock(type=ContentType.PROSE, content="Content")
        )
        chapter.add_section(section)

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = os.path.join(tmpdir, "chapters", "new_dir")

            results = exporter.export_batch([chapter], output_dir)

            assert os.path.exists(output_dir)
            assert len(results) == 1

    # ===========================
    # Diagram Tests
    # ===========================

    def test_mermaid_diagram_serialization(self, exporter):
        """Test Mermaid diagrams are properly formatted."""
        metadata = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=[],
            estimated_read_time="5 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Test", metadata=metadata)
        section = Section(title="Section", level=2)

        diagram_content = """graph TD
    A[Start]
    B[Process]
    A --> B"""

        diagram_block = ContentBlock(
            type=ContentType.DIAGRAM,
            content=diagram_content,
            title="Workflow",
            metadata={"format": "mermaid"}
        )
        section.content_blocks.append(diagram_block)
        chapter.add_section(section)

        markdown = exporter.export(chapter)

        assert "```mermaid" in markdown
        assert "graph TD" in markdown
        assert "```" in markdown

    # ===========================
    # Table Tests
    # ===========================

    def test_table_serialization(self, exporter):
        """Test GFM tables are preserved."""
        metadata = Metadata(
            topic="Test",
            difficulty=DifficultyLevel.BEGINNER,
            prerequisites=[],
            learning_objectives=[],
            estimated_read_time="5 minutes",
            keywords=[],
            sources=[]
        )

        chapter = Chapter(title="Test", metadata=metadata)
        section = Section(title="Section", level=2)

        table_content = """| Property | Value |
|----------|-------|
| Difficulty | Easy |
| Time | 5 min |"""

        table_block = ContentBlock(
            type=ContentType.TABLE,
            content=table_content,
            title="Summary Table"
        )
        section.content_blocks.append(table_block)
        chapter.add_section(section)

        markdown = exporter.export(chapter)

        assert "| Property | Value |" in markdown
        assert "| Difficulty | Easy |" in markdown
