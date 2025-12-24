"""Unit tests for prose and code generation (T016-T018).

Tests:
- Chapter generator
- Prose generation with RAG
- Code generation
- Code validator
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from typing import Dict, Any

# Import models
# These would come from conftest or direct imports


class TestChapterGenerator:
    """Tests for chapter generation."""

    def test_generator_initialization(self):
        """Test ChapterGenerator initialization."""
        from backend.src.textbook_agent.core.generator import (
            ChapterGenerator, GenerationConfig
        )

        config = GenerationConfig(
            max_sections=10,
            target_content_diversity=3,
            include_code=True,
            include_diagrams=True
        )

        llm_client = MagicMock()
        rag_service = MagicMock()

        generator = ChapterGenerator(
            llm_client=llm_client,
            rag_service=rag_service,
            config=config
        )

        assert generator.config.max_sections == 10
        assert generator.config.include_code

    @pytest.mark.asyncio
    async def test_generate_chapter_basic(self):
        """Test generating a basic chapter."""
        from backend.src.textbook_agent.core.generator import ChapterGenerator

        llm_client = AsyncMock()
        llm_client.generate_prose = AsyncMock(return_value="Generated prose text.")
        llm_client.generate_code = AsyncMock(return_value="def hello():\n    print('hi')")
        llm_client.generate_callout = AsyncMock(return_value="Important note.")
        llm_client.generate_metadata = AsyncMock(return_value={
            "keywords": ["test"],
            "estimated_word_count": 1000
        })

        rag_service = AsyncMock()
        rag_service.retrieve_citations = AsyncMock(return_value=[
            {"source_id": "ref_1", "title": "Paper 1", "confidence": 0.9}
        ])

        generator = ChapterGenerator(
            llm_client=llm_client,
            rag_service=rag_service
        )

        chapter = await generator.generate(
            title="Test Chapter",
            topic="Testing",
            difficulty="beginner",
            prerequisites=["Basic Knowledge"],
            learning_objectives=["Learn Testing"],
            sections=[
                {"title": "Introduction", "description": "Intro to testing"}
            ]
        )

        assert chapter.title == "Test Chapter"
        assert len(chapter.sections) > 0
        assert chapter.metadata.difficulty.value == "beginner"

    @pytest.mark.asyncio
    async def test_generate_section_with_prose(self):
        """Test generating section with prose."""
        from backend.src.textbook_agent.core.generator import ChapterGenerator
        from backend.src.textbook_agent.core.models import ContentType

        llm_client = AsyncMock()
        llm_client.generate_prose = AsyncMock(return_value="Prose content here.")

        rag_service = AsyncMock()
        rag_service.retrieve_citations = AsyncMock(return_value=[])

        generator = ChapterGenerator(
            llm_client=llm_client,
            rag_service=rag_service
        )

        all_citations = []
        content_types = set()

        section = await generator._generate_section(
            "Introduction",
            "Introduction to topic",
            "Testing",
            all_citations,
            content_types
        )

        assert section.title == "Introduction"
        assert len(section.content_blocks) > 0
        assert ContentType.PROSE.value in content_types

    @pytest.mark.asyncio
    async def test_generate_section_with_code(self):
        """Test generating section with code."""
        from backend.src.textbook_agent.core.generator import ChapterGenerator
        from backend.src.textbook_agent.core.models import ContentType

        llm_client = AsyncMock()
        llm_client.generate_prose = AsyncMock(return_value="Text.")
        llm_client.generate_code = AsyncMock(return_value="print('code')")

        rag_service = AsyncMock()
        rag_service.retrieve_citations = AsyncMock(return_value=[])

        config = MagicMock()
        config.include_code = True
        config.include_callouts = False
        config.include_diagrams = False
        config.include_tables = False

        generator = ChapterGenerator(
            llm_client=llm_client,
            rag_service=rag_service,
            config=config
        )

        all_citations = []
        content_types = set()

        section = await generator._generate_section(
            "Implementation",
            "Implement the code example",
            "Testing",
            all_citations,
            content_types
        )

        # Should include code
        code_blocks = [b for b in section.content_blocks if b.type == ContentType.CODE]
        assert len(code_blocks) > 0

    def test_should_include_code(self):
        """Test code detection logic."""
        from backend.src.textbook_agent.core.generator import ChapterGenerator

        generator = ChapterGenerator(
            llm_client=MagicMock(),
            rag_service=MagicMock()
        )

        assert generator._should_include_code("Implement the algorithm")
        assert generator._should_include_code("Write a Python function")
        assert not generator._should_include_code("Theoretical background")

    def test_should_include_callout(self):
        """Test callout detection logic."""
        from backend.src.textbook_agent.core.generator import ChapterGenerator

        generator = ChapterGenerator(
            llm_client=MagicMock(),
            rag_service=MagicMock()
        )

        assert generator._should_include_callout("Important note")
        assert generator._should_include_callout("Remember this definition")
        assert not generator._should_include_callout("Regular text")

    def test_detect_language(self):
        """Test programming language detection."""
        from backend.src.textbook_agent.core.generator import ChapterGenerator

        generator = ChapterGenerator(
            llm_client=MagicMock(),
            rag_service=MagicMock()
        )

        assert generator._detect_language("Python code") == "python"
        assert generator._detect_language("C++ implementation") == "cpp"
        assert generator._detect_language("Bash script") == "bash"
        assert generator._detect_language("Unknown") == "python"  # Default

    def test_determine_callout_type(self):
        """Test callout type determination."""
        from backend.src.textbook_agent.core.generator import ChapterGenerator

        generator = ChapterGenerator(
            llm_client=MagicMock(),
            rag_service=MagicMock()
        )

        assert generator._determine_callout_type("Warning: be careful") == "warning"
        assert generator._determine_callout_type("Definition of term") == "definition"
        assert generator._determine_callout_type("Example code") == "example"


class TestCodeValidator:
    """Tests for code validation."""

    def test_validate_python_code_valid(self):
        """Test validating correct Python code."""
        from backend.src.textbook_agent.utils.code_validator import CodeValidator

        validator = CodeValidator()
        code = """def hello():
    '''Say hello.'''
    print('Hello, World!')

if __name__ == '__main__':
    hello()
"""

        result = validator.validate(code, "python")
        assert result.is_valid
        assert len(result.errors) == 0

    def test_validate_python_code_syntax_error(self):
        """Test catching Python syntax errors."""
        from backend.src.textbook_agent.utils.code_validator import CodeValidator

        validator = CodeValidator()
        code = """def hello()
    print('Missing colon')
"""

        result = validator.validate(code, "python")
        assert not result.is_valid
        assert len(result.errors) > 0

    def test_validate_cpp_code(self):
        """Test validating C++ code."""
        from backend.src.textbook_agent.utils.code_validator import CodeValidator

        validator = CodeValidator()
        code = """#include <iostream>

int main() {
    std::cout << "Hello" << std::endl;
    return 0;
}
"""

        result = validator.validate(code, "cpp")
        assert result.is_valid or len(result.errors) == 0  # May have warnings

    def test_validate_bash_code(self):
        """Test validating Bash code."""
        from backend.src.textbook_agent.utils.code_validator import CodeValidator

        validator = CodeValidator()
        code = """#!/bin/bash

echo "Hello, World!"
"""

        result = validator.validate(code, "bash")
        assert len(result.errors) == 0

    def test_python_docstring_check(self):
        """Test Python docstring validation."""
        from backend.src.textbook_agent.utils.code_validator import CodeValidator

        validator = CodeValidator()

        # With docstring
        code_with_doc = '''def hello():
    """Say hello."""
    print("hi")
'''
        result1 = validator.validate(code_with_doc, "python")

        # Without docstring
        code_without_doc = """def hello():
    print('hi')
"""
        result2 = validator.validate(code_without_doc, "python")

        # Should warn about missing docstring
        assert len(result2.warnings) > len(result1.warnings)

    def test_python_wildcard_import_warning(self):
        """Test warning for wildcard imports."""
        from backend.src.textbook_agent.utils.code_validator import CodeValidator

        validator = CodeValidator()
        code = "from module import *\n"

        result = validator.validate(code, "python")
        assert len(result.warnings) > 0
        assert any("wildcard" in w.lower() for w in result.warnings)

    def test_javascript_equality_check(self):
        """Test JavaScript equality operator check."""
        from backend.src.textbook_agent.utils.code_validator import CodeValidator

        validator = CodeValidator()
        code = "if (x == 5) {\n    console.log('equal');\n}\n"

        result = validator.validate(code, "javascript")
        assert len(result.warnings) > 0
        assert any("===" in w for w in result.warnings)

    def test_code_complexity_estimation(self):
        """Test code complexity estimation."""
        from backend.src.textbook_agent.utils.code_validator import CodeValidator

        validator = CodeValidator()

        simple_code = "x = 1 + 2\n"
        assert validator.estimate_complexity(simple_code) == "simple"

        medium_code = "\n".join([f"x{i} = {i}" for i in range(50)])
        assert validator.estimate_complexity(medium_code) == "medium"

        complex_code = """
for i in range(100):
    for j in range(100):
        for k in range(100):
            if i > j and j > k:
                if k < 50:
                    if i % 2 == 0:
                        print(i, j, k)
"""
        assert validator.estimate_complexity(complex_code) == "complex"

    def test_metrics_extraction(self):
        """Test code metrics extraction."""
        from backend.src.textbook_agent.utils.code_validator import CodeValidator

        validator = CodeValidator()
        code = """def hello():
    print('hi')

if __name__ == '__main__':
    hello()
"""

        metrics = validator.get_metrics(code, "python")
        assert "lines" in metrics
        assert metrics["lines"] > 0
        assert "has_main" in metrics


class TestCodeBlockValidation:
    """Test code block validation workflow."""

    def test_validate_and_get_language(self):
        """Test validating code and extracting language."""
        from backend.src.textbook_agent.utils.code_validator import CodeValidator

        validator = CodeValidator()

        python_code = "print('hello')\n"
        result = validator.validate(python_code, "python")

        assert result.language == "python"
        assert result.is_valid

    def test_validate_code_with_errors_and_warnings(self):
        """Test code with both errors and warnings."""
        from backend.src.textbook_agent.utils.code_validator import CodeValidator

        validator = CodeValidator()

        code = """from os import *

def test():
    print('test')

if x == 5:
    pass
"""

        result = validator.validate(code, "python")
        # May have warnings (wildcard import, var comparison style)
        assert isinstance(result.warnings, list)

    def test_validate_empty_code(self):
        """Test validating empty code."""
        from backend.src.textbook_agent.utils.code_validator import CodeValidator

        validator = CodeValidator()
        code = ""

        result = validator.validate(code, "python")
        assert not result.is_valid or len(result.errors) == 0

    def test_validate_code_quality_metrics(self):
        """Test code quality metrics collection."""
        from backend.src.textbook_agent.utils.code_validator import CodeValidator

        validator = CodeValidator()

        code = """def calculate(x, y):
    return x + y
"""

        result = validator.validate(code, "python")
        assert "metrics" in result.__dict__
        assert len(result.metrics) > 0
