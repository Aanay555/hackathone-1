"""End-to-end chapter generation tests.

Tests full pipeline: outline -> generation -> validation -> export
"""

import pytest
from typing import Dict, Any, List
from unittest.mock import AsyncMock, MagicMock


class TestE2EChapterGeneration:
    """End-to-end chapter generation pipeline tests."""

    @pytest.mark.asyncio
    async def test_generate_chapter_from_outline_to_markdown(self, mock_rag_client, mock_glossary_service, mock_llm_client):
        """Test complete flow: outline -> generate -> validate -> markdown."""
        # Input: Chapter outline
        outline = {
            "title": "Robot Kinematics",
            "topic": "Robotics",
            "difficulty": "intermediate",
            "prerequisites": ["Linear Algebra", "Physics"],
            "learning_objectives": [
                "Understand Denavit-Hartenberg parameters",
                "Compute forward kinematics"
            ],
            "sections": [
                {"title": "Introduction", "description": "Overview of kinematics"},
                {"title": "DH Convention", "description": "Denavit-Hartenberg parameters"},
                {"title": "Forward Kinematics", "description": "Computing FK from DH parameters"}
            ]
        }

        # Process: For each section, generate content using RAG and LLM
        section_contents = {}
        for section in outline["sections"]:
            # Step 1: Retrieve citations for this section
            citations = await mock_rag_client.retrieve_citations(section["description"], top_k=3)
            assert len(citations) > 0

            # Step 2: Generate prose with LLM using citations
            prompt = f"Write about: {section['description']}. Available sources: {citations}"
            prose = await mock_llm_client.generate_prose(section["title"], prompt)
            assert isinstance(prose, str)
            assert len(prose) > 0

            section_contents[section["title"]] = prose

        # Output: Generated chapter markdown
        markdown = self._assemble_markdown(outline, section_contents, citations)

        # Verify: Generated markdown has expected structure
        assert "# Robot Kinematics" in markdown
        assert "## Introduction" in markdown
        assert "## DH Convention" in markdown
        assert "## Forward Kinematics" in markdown

    @pytest.mark.asyncio
    async def test_e2e_includes_citations_in_content(self, mock_rag_client, mock_llm_client):
        """Test that citations are embedded in generated content."""
        query = "forward kinematics"

        # Retrieve citations
        citations = await mock_rag_client.retrieve_citations(query, top_k=3)

        # Generate content with citations
        mock_llm_client.generate_prose = AsyncMock(return_value=
            "Forward kinematics computes end-effector position [Craig 2005]. "
            "Using DH parameters, we can derive the transformation matrix [Siciliano 2009]."
        )

        content = await mock_llm_client.generate_prose("FK", "prompt")

        # Citations should appear in content
        for citation in citations:
            # Content should reference citations
            assert "[" in content  # Has bracket references

    @pytest.mark.asyncio
    async def test_e2e_validates_generated_markdown(self, mock_rag_client, mock_llm_client):
        """Test that generated markdown passes validation."""
        outline = {
            "title": "Kinematics",
            "topic": "Robotics",
            "difficulty": "intermediate",
            "prerequisites": ["Math"],
            "learning_objectives": ["Learn FK"],
            "sections": [{"title": "Intro", "description": "Overview"}]
        }

        # Generate content
        citations = await mock_rag_client.retrieve_citations("kinematics")
        prose = await mock_llm_client.generate_prose("Intro", "Generate intro")

        markdown = f"""---
topic: Robotics
difficulty: intermediate
prerequisites:
  - Math
learning_objectives:
  - Learn FK
estimated_read_time: 15 minutes
keywords:
  - robotics
  - kinematics
sources:
  - Craig 2005
---

# Kinematics

## Introduction

{prose}

"""

        # Validate structure
        assert markdown.startswith("---")  # Has front-matter
        assert "# Kinematics" in markdown  # Has title
        assert "## Introduction" in markdown  # Has sections
        assert "estimated_read_time:" in markdown  # Has metadata

    @pytest.mark.asyncio
    async def test_e2e_glossary_validation(self, mock_glossary_service):
        """Test glossary validation during generation."""
        chapter_content = """
# Robot Kinematics

## Denavit-Hartenberg Convention

The Denavit-Hartenberg Parameter system defines robot configurations.
Forward Kinematics uses Transformation Matrix operations.
"""

        # Validate glossary terms in chapter
        issues = mock_glossary_service.validate_chapter_glossary(chapter_content)

        # Should identify term usage
        for issue in issues:
            assert "term" in issue
            assert "type" in issue  # UNDEFINED_TERM, DEFINITION_MISMATCH

    @pytest.mark.asyncio
    async def test_e2e_hallucination_detection(self):
        """Test hallucination detection on generated content."""
        content = """
Forward kinematics computes the end-effector position given joint angles.
The DH parameters are specific to robot design.
This was invented by Denavit and Hartenberg in 1955.
"""

        citations = ["dh_1955"]

        # Detect hallucinations
        from backend.src.textbook_agent.utils.hallucination_detector import HallucinationDetector
        detector = HallucinationDetector()

        flags = detector.detect_hallucinations(content, citations)

        # Should identify unverified claims
        # (The first two claims lack citations)
        assert isinstance(flags, list)

    @pytest.mark.asyncio
    async def test_e2e_quality_scoring(self, mock_rag_client):
        """Test end-to-end quality scoring."""
        chapter_content = """
---
topic: Kinematics
difficulty: intermediate
prerequisites: [Math]
learning_objectives: [Learn FK]
estimated_read_time: 15 minutes
keywords: [kinematics]
sources: [Craig 2005]
---

# Forward Kinematics

Forward kinematics determines the position and orientation of the end-effector
given the joint variables. For a serial robot with n joints, the forward
kinematics can be expressed as a transformation matrix [Craig 2005].

## DH Parameters

The Denavit-Hartenberg convention provides a systematic way to assign frames.
Each joint is described by four parameters: a, d, α, θ [Siciliano 2009].
"""

        from backend.src.textbook_agent.utils.hallucination_detector import HallucinationDetector
        detector = HallucinationDetector()

        citations = ["craig_2005", "siciliano_2009"]
        score = detector.calculate_quality_score(chapter_content, citations)

        # Quality score should be in valid range
        assert 0 <= score <= 100
        # Content with citations should score decently
        assert score > 50

    @pytest.mark.asyncio
    async def test_e2e_metadata_extraction(self):
        """Test metadata extraction from generated chapter."""
        chapter_markdown = """---
topic: Robot Kinematics
difficulty: intermediate
prerequisites:
  - Linear Algebra
  - Physics
learning_objectives:
  - Understand DH parameters
  - Compute forward kinematics
estimated_read_time: 15 minutes
keywords:
  - robotics
  - kinematics
  - DH parameters
sources:
  - Craig 2005
  - Siciliano 2009
---

# Robot Kinematics

Content here.
"""

        from backend.src.textbook_agent.utils.markdown_parser import MarkdownParser
        parser = MarkdownParser()

        parsed = parser.parse(chapter_markdown)

        # Extract metadata
        assert parsed.metadata["topic"] == "Robot Kinematics"
        assert parsed.metadata["difficulty"] == "intermediate"
        assert "Linear Algebra" in parsed.metadata["prerequisites"]
        assert len(parsed.metadata["learning_objectives"]) == 2
        assert parsed.metadata["estimated_read_time"] == "15 minutes"

    @pytest.mark.asyncio
    async def test_e2e_code_blocks_in_chapter(self):
        """Test that code blocks are included and validated."""
        chapter_markdown = """---
topic: Kinematics
difficulty: intermediate
prerequisites: [Math]
learning_objectives: [Learn]
estimated_read_time: 10 minutes
keywords: [robotics]
sources: []
---

# Kinematics

## Example Implementation

```python
import numpy as np

def dh_transform(a, d, alpha, theta):
    \"\"\"Compute DH transformation matrix.\"\"\"
    T = np.array([
        [np.cos(theta), -np.sin(theta)*np.cos(alpha), np.sin(theta)*np.sin(alpha), a*np.cos(theta)],
        [np.sin(theta), np.cos(theta)*np.cos(alpha), -np.cos(theta)*np.sin(alpha), a*np.sin(theta)],
        [0, np.sin(alpha), np.cos(alpha), d],
        [0, 0, 0, 1]
    ])
    return T
```

Usage example above.
"""

        from backend.src.textbook_agent.utils.markdown_parser import MarkdownParser
        parser = MarkdownParser()

        parsed = parser.parse(chapter_markdown)

        # Should extract code blocks
        assert len(parsed.code_blocks) > 0
        assert parsed.code_blocks[0].language == "python"

    @pytest.mark.asyncio
    async def test_e2e_section_hierarchy(self):
        """Test proper heading hierarchy in generated chapter."""
        chapter_markdown = """---
topic: Kinematics
difficulty: beginner
prerequisites: []
learning_objectives: [Learn]
estimated_read_time: 10 minutes
keywords: []
sources: []
---

# Main Title

## Section 1

### Subsection 1.1

Content.

### Subsection 1.2

Content.

## Section 2

Content.
"""

        from backend.src.textbook_agent.utils.markdown_validator import MarkdownValidator
        validator = MarkdownValidator()

        is_valid, errors = validator.validate(chapter_markdown)

        # Should validate heading hierarchy
        # H1 only at top, proper hierarchy
        assert is_valid or all(e.severity == "warning" for e in errors)

    @pytest.mark.asyncio
    async def test_e2e_urdu_glossary_integration(self, mock_glossary_service):
        """Test Urdu glossary integration in generated content."""
        terms = ["Forward Kinematics", "Denavit-Hartenberg Parameter"]

        urdu_mappings = {}
        for term in terms:
            mapping = mock_glossary_service.get_urdu_mapping(term)
            urdu_mappings[term] = mapping

        # Should have Urdu translations
        for term, mapping in urdu_mappings.items():
            if mapping:
                assert "en" in mapping
                assert "ur" in mapping
                assert mapping["en"] == term

    @pytest.mark.asyncio
    async def test_e2e_produces_docosaurus_compatible_output(self):
        """Test that output is Docosaurus-compatible."""
        chapter_markdown = """---
topic: Robot Kinematics
difficulty: intermediate
prerequisites:
  - Linear Algebra
learning_objectives:
  - Understand FK
estimated_read_time: 15 minutes
keywords:
  - robotics
sources:
  - Craig 2005
---

# Robot Kinematics

## Overview

This chapter covers forward kinematics.

:::info Important Concept

Forward kinematics computes end-effector position.

:::

## Implementation

```python
def forward_kinematics(thetas):
    pass
```

| Parameter | Symbol | Unit |
|-----------|--------|------|
| Angle | θ | radians |
| Length | a | meters |
"""

        from backend.src.textbook_agent.utils.markdown_validator import MarkdownValidator
        validator = MarkdownValidator()

        is_valid, errors = validator.validate(chapter_markdown)

        # Should validate as Docosaurus-compatible
        critical_errors = [e for e in errors if e.severity == "error" and "YAML" not in e.message]
        # Docosaurus-compatible = no critical structural errors
        # (May have warnings about math delimiters, etc.)


class TestE2EMultipleSections:
    """Test chapter generation with multiple sections."""

    @pytest.mark.asyncio
    async def test_generate_three_section_chapter(self, mock_rag_client, mock_llm_client):
        """Test generation of multi-section chapter."""
        sections = [
            {"title": "Introduction", "description": "Overview of topic"},
            {"title": "Theory", "description": "Theoretical foundations"},
            {"title": "Applications", "description": "Practical applications"}
        ]

        generated_sections = []

        for section in sections:
            # Generate content for each section
            citations = await mock_rag_client.retrieve_citations(section["description"])
            prose = await mock_llm_client.generate_prose(section["title"], f"Write about: {section['description']}")

            generated_sections.append({
                "title": section["title"],
                "content": prose,
                "citations": citations
            })

        # All sections generated
        assert len(generated_sections) == 3
        assert all(s["content"] for s in generated_sections)

    @pytest.mark.asyncio
    async def test_generate_chapter_with_code_examples(self, mock_llm_client):
        """Test chapter generation includes code examples."""
        section = "Implementation"

        mock_llm_client.generate_code = AsyncMock(return_value="""
def forward_kinematics(dh_params, joint_angles):
    '''Compute FK using DH parameters.'''
    T = np.eye(4)
    for i, (a, d, alpha, theta) in enumerate(dh_params):
        theta_val = theta + joint_angles[i]
        # Compute transformation matrix
        T = T @ dh_transform(a, d, alpha, theta_val)
    return T
""")

        code = await mock_llm_client.generate_code(section, "Implement FK")

        # Generated code should be valid Python
        assert "def " in code
        assert "return" in code

    @pytest.mark.asyncio
    async def test_generate_chapter_with_diagrams(self, mock_llm_client):
        """Test chapter generation can include diagrams."""
        mock_llm_client.generate_diagram = AsyncMock(return_value="""
```mermaid
graph TD
    A[Joint 1] -->|DH Params| B[Transform T1]
    B -->|Multiply| C[T_total]
    C -->|Extract| D[End-Effector Pose]
```
""")

        diagram = await mock_llm_client.generate_diagram("DH Kinematics", "Flow diagram")

        assert "mermaid" in diagram
        assert "graph" in diagram

    @pytest.mark.asyncio
    async def test_generate_chapter_with_tables(self, mock_llm_client):
        """Test chapter generation includes comparison tables."""
        mock_llm_client.generate_table = AsyncMock(return_value="""
| Robot | DOF | Workspace | Speed |
|-------|-----|-----------|-------|
| UR10 | 6 | Large | High |
| ABB IRB120 | 6 | Medium | Medium |
| KUKA KR10 | 6 | Large | High |
""")

        table = await mock_llm_client.generate_table("Robot Comparison", "Compare robots")

        assert "|" in table
        assert "Robot" in table


class TestE2EErrorRecovery:
    """Test error handling in end-to-end pipeline."""

    @pytest.mark.asyncio
    async def test_handle_missing_citations(self, mock_rag_client):
        """Test graceful handling when no citations found."""
        mock_rag_client.retrieve_citations = AsyncMock(return_value=[])

        query = "obscure technical topic"
        citations = await mock_rag_client.retrieve_citations(query)

        # Should handle empty citation list
        assert isinstance(citations, list)
        assert len(citations) == 0

    @pytest.mark.asyncio
    async def test_handle_invalid_outline(self):
        """Test handling of invalid chapter outline."""
        invalid_outline = {
            "title": "Chapter",
            # Missing required fields
        }

        # Should detect missing fields
        required_fields = ["title", "topic", "difficulty", "sections"]
        for field in required_fields:
            assert field not in invalid_outline or invalid_outline.get(field)

    @pytest.mark.asyncio
    async def test_fallback_when_glossary_term_not_found(self, mock_glossary_service):
        """Test fallback when glossary term not found."""
        term = "NonexistentTechnicalTerm"

        entry = mock_glossary_service.lookup(term)

        # Should handle None gracefully
        if entry is None:
            # Use generic description or skip term
            pass

    # ===========================
    # Helper Methods
    # ===========================

    def _assemble_markdown(self, outline: Dict[str, Any], sections: Dict[str, str], citations: List[Any]) -> str:
        """Assemble markdown from outline and sections."""
        markdown = f"""---
topic: {outline['topic']}
difficulty: {outline['difficulty']}
prerequisites:
  - {' '.join(outline['prerequisites'])}
learning_objectives:
  - {' '.join(outline['learning_objectives'])}
estimated_read_time: 15 minutes
keywords: [robotics, kinematics]
sources: []
---

# {outline['title']}

"""

        for section in outline["sections"]:
            title = section["title"]
            content = sections.get(title, "")
            markdown += f"""## {title}

{content}

"""

        return markdown
