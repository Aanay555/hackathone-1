"""Chapter generation engine for creating textbook chapters.

Orchestrates:
- Prose generation with RAG context
- Code example generation
- Diagram generation
- Table generation
- Callout generation
- Metadata extraction
- Citation embedding
- Chapter assembly and validation
"""

import logging
import asyncio
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass

from src.textbook_agent.core.models import (
    Chapter, Section, ContentBlock, Citation, Metadata,
    DifficultyLevel, ContentType
)
from src.textbook_agent.services.diagram_generator import DiagramGenerator, DiagramFormat
from src.textbook_agent.services.table_generator import TableGenerator, TableFormat
from src.textbook_agent.services.callout_generator import CalloutGenerator, CalloutFormat

logger = logging.getLogger(__name__)


@dataclass
class GenerationConfig:
    """Configuration for chapter generation."""
    max_sections: int = 10
    min_content_blocks_per_section: int = 2
    target_content_diversity: int = 3  # Minimum content types
    include_callouts: bool = True
    include_code: bool = True
    include_diagrams: bool = True
    include_tables: bool = True


class ChapterGenerator:
    """Generate complete textbook chapters with diverse content.

    Coordinates:
    - LLM service for prose/code/callout generation
    - RAG service for citation retrieval
    - Glossary service for terminology
    - Metrics calculator for quality scoring
    - Validation service for QA
    """

    def __init__(
        self,
        llm_client,
        rag_service,
        glossary_service=None,
        citation_service=None,
        validation_service=None,
        metrics_calculator=None,
        diagram_generator=None,
        table_generator=None,
        callout_generator=None,
        config: Optional[GenerationConfig] = None
    ):
        """Initialize chapter generator with services.

        Args:
            llm_client: LLM service for generation
            rag_service: RAG service for citations
            glossary_service: Glossary lookup service
            citation_service: Citation management
            validation_service: Validation orchestrator
            metrics_calculator: Metrics computation
            diagram_generator: Diagram generation service
            table_generator: Table generation service
            callout_generator: Callout generation service
            config: Generation configuration
        """
        self.llm_client = llm_client
        self.rag_service = rag_service
        self.glossary_service = glossary_service
        self.citation_service = citation_service
        self.validation_service = validation_service
        self.metrics_calculator = metrics_calculator
        self.diagram_generator = diagram_generator or DiagramGenerator(llm_client=llm_client)
        self.table_generator = table_generator or TableGenerator(llm_client=llm_client)
        self.callout_generator = callout_generator or CalloutGenerator(llm_client=llm_client)
        self.config = config or GenerationConfig()

    async def generate(
        self,
        title: str,
        topic: str,
        difficulty: str,
        prerequisites: List[str],
        learning_objectives: List[str],
        sections: List[Dict[str, str]]  # [{title, description}, ...]
    ) -> Chapter:
        """Generate a complete chapter from outline.

        Args:
            title: Chapter title
            topic: Topic name
            difficulty: Difficulty level (beginner, intermediate, advanced)
            prerequisites: List of prerequisites
            learning_objectives: List of learning objectives
            sections: List of section outlines

        Returns:
            Generated Chapter object
        """
        logger.info(f"Generating chapter: {title}")

        # Create metadata
        metadata = Metadata(
            topic=topic,
            difficulty=DifficultyLevel(difficulty),
            prerequisites=prerequisites,
            learning_objectives=learning_objectives,
            estimated_read_time="15 minutes",  # Will be updated
            keywords=[],  # Will be populated
            sources=[]  # Will be populated
        )

        # Create chapter
        chapter = Chapter(title=title, metadata=metadata)

        # Generate sections
        all_citations = []
        content_types_used = set()

        for section_outline in sections:
            section_title = section_outline.get("title", "")
            section_desc = section_outline.get("description", "")

            logger.debug(f"Generating section: {section_title}")

            # Generate section content
            section = await self._generate_section(
                section_title, section_desc, topic, all_citations, content_types_used
            )

            chapter.add_section(section)

        # Embed all citations
        logger.debug("Embedding citations in chapter")
        for citation in all_citations:
            chapter.add_citation(citation)

        # Generate metadata
        logger.debug("Generating chapter metadata")
        await self._generate_metadata(chapter, content_types_used)

        # Validate chapter
        logger.debug("Validating chapter")
        if self.validation_service:
            validation_report = self.validation_service.validate_chapter(
                chapter.to_markdown()
            )
            chapter.quality_score = validation_report.quality_score

        logger.info(f"Chapter generation complete: {title}")
        return chapter

    async def _generate_section(
        self,
        title: str,
        description: str,
        topic: str,
        all_citations: List[Citation],
        content_types_used: set
    ) -> Section:
        """Generate a single section with multiple content types.

        Args:
            title: Section title
            description: Section description
            topic: Chapter topic for context
            all_citations: Accumulated citations
            content_types_used: Track content types used

        Returns:
            Generated Section
        """
        section = Section(title=title, level=2)

        # 1. Generate prose with RAG context
        logger.debug(f"Generating prose for: {title}")
        prose_block, section_citations = await self._generate_prose_section(
            title, description, topic
        )
        section.content_blocks.append(prose_block)
        all_citations.extend(section_citations)
        content_types_used.add(ContentType.PROSE.value)

        # 2. Generate code example if applicable
        if self.config.include_code and self._should_include_code(description):
            logger.debug(f"Generating code for: {title}")
            code_block = await self._generate_code_block(title, description)
            section.content_blocks.append(code_block)
            content_types_used.add(ContentType.CODE.value)

        # 3. Generate callout
        if self.config.include_callouts and self._should_include_callout(description):
            logger.debug(f"Generating callout for: {title}")
            callout_block = await self._generate_callout(title, description)
            section.content_blocks.append(callout_block)
            content_types_used.add(ContentType.CALLOUT.value)

        # 4. Generate diagram
        if self.config.include_diagrams and self._should_include_diagram(description):
            logger.debug(f"Generating diagram for: {title}")
            diagram_block = await self._generate_diagram(title, description, topic)
            section.content_blocks.append(diagram_block)
            content_types_used.add(ContentType.DIAGRAM.value)

        # 5. Generate table for comparison/summary
        if self.config.include_tables and self._should_include_table(description):
            logger.debug(f"Generating table for: {title}")
            table_block = await self._generate_table(title, description)
            section.content_blocks.append(table_block)
            content_types_used.add(ContentType.TABLE.value)

        return section

    async def _generate_prose_section(
        self,
        section_title: str,
        description: str,
        topic: str
    ) -> Tuple[ContentBlock, List[Citation]]:
        """Generate prose content for a section with RAG citations.

        Args:
            section_title: Section title
            description: Section description
            topic: Chapter topic

        Returns:
            Tuple of (ContentBlock, citations_list)
        """
        # Retrieve RAG context
        rag_context = ""
        citations = []

        if self.rag_service:
            try:
                rag_citations = await self.rag_service.retrieve_citations(
                    f"{topic} {description}", top_k=3
                )

                for rag_cit in rag_citations:
                    citation = Citation(
                        source_id=rag_cit.get("source_id", f"ref_{len(citations)}"),
                        document_id=rag_cit.get("document_id", ""),
                        title=rag_cit.get("title", ""),
                        content=rag_cit.get("content", ""),
                        source=rag_cit.get("source", ""),
                        confidence=rag_cit.get("confidence", 0.8)
                    )
                    citations.append(citation)
                    rag_context += f"\n- {rag_cit.get('title')}: {rag_cit.get('content', '')[:200]}"

            except Exception as e:
                logger.warning(f"RAG retrieval failed: {e}")

        # Generate prose with LLM
        prose_text = await self.llm_client.generate_prose(
            section_title, description, rag_context
        )

        content_block = ContentBlock(
            type=ContentType.PROSE,
            content=prose_text,
            citations=citations
        )

        return content_block, citations

    async def _generate_code_block(
        self,
        section_title: str,
        description: str
    ) -> ContentBlock:
        """Generate code example for a section.

        Args:
            section_title: Section title
            description: Section description

        Returns:
            ContentBlock with code
        """
        # Detect programming language
        language = self._detect_language(description)

        code_text = await self.llm_client.generate_code(
            section_title, description, language
        )

        # Validate code syntax
        if not self._validate_code_syntax(code_text, language):
            logger.warning(f"Code syntax validation failed for {section_title}")

        return ContentBlock(
            type=ContentType.CODE,
            content=code_text,
            language=language,
            title=f"{section_title} - Example"
        )

    async def _generate_callout(
        self,
        section_title: str,
        description: str
    ) -> ContentBlock:
        """Generate a callout box (tip, warning, definition, example).

        Args:
            section_title: Section title
            description: Section description

        Returns:
            ContentBlock with callout
        """
        # Generate callout using dedicated service
        callout_text = await self.callout_generator.generate_from_description(
            description=description,
            title=section_title,
            format=CalloutFormat.DOCOSAURUS_ADMONITION
        )

        return ContentBlock(
            type=ContentType.CALLOUT,
            content=callout_text,
            title=f"{section_title} - Callout",
            metadata={"format": "docosaurus_admonition"}
        )

    async def _generate_diagram(
        self,
        section_title: str,
        description: str,
        topic: str
    ) -> ContentBlock:
        """Generate diagram using dedicated diagram generator service.

        Args:
            section_title: Section title
            description: Section description
            topic: Chapter topic

        Returns:
            ContentBlock with diagram
        """
        # Generate diagram using dedicated service
        diagram_content = await self.diagram_generator.generate_from_description(
            description=f"{topic}: {description}",
            title=section_title,
            format=DiagramFormat.MERMAID
        )

        return ContentBlock(
            type=ContentType.DIAGRAM,
            content=diagram_content,
            title=f"{section_title} - Diagram",
            metadata={"format": "mermaid"}
        )

    async def _generate_table(
        self,
        section_title: str,
        description: str
    ) -> ContentBlock:
        """Generate comparison or summary table using dedicated table generator.

        Args:
            section_title: Section title
            description: Section description

        Returns:
            ContentBlock with table
        """
        # Generate table using dedicated service
        table_content = await self.table_generator.generate_from_description(
            description=description,
            title=section_title,
            format=TableFormat.MARKDOWN
        )

        return ContentBlock(
            type=ContentType.TABLE,
            content=table_content,
            title=f"{section_title} - Table",
            metadata={"format": "markdown"}
        )

    async def _generate_metadata(
        self,
        chapter: Chapter,
        content_types_used: set
    ) -> None:
        """Generate and update chapter metadata.

        Args:
            chapter: Chapter to update
            content_types_used: Set of content types used
        """
        # Generate metadata with LLM
        metadata_dict = await self.llm_client.generate_metadata(
            chapter.title,
            "\n".join([s.title for s in chapter.sections]),
            chapter.metadata.difficulty.value
        )

        # Update metadata
        if "keywords" in metadata_dict:
            chapter.metadata.keywords = metadata_dict["keywords"]

        if "estimated_word_count" in metadata_dict:
            chapter.metadata.estimated_word_count = metadata_dict["estimated_word_count"]

        # Update content types
        chapter.metadata.content_types = list(content_types_used)

        # Integrate glossary service for terminology validation
        if self.glossary_service:
            # Extract chapter content as text
            chapter_text = self._extract_chapter_text(chapter)

            # Comprehensive glossary validation with statistics
            validation_report = self.glossary_service.validate_chapter_glossary_comprehensive(chapter_text)

            # Store glossary validation results in metadata
            chapter.metadata.glossary_matches = validation_report.get("matched_terms", [])
            chapter.metadata.glossary_mismatches = validation_report.get("mismatches", [])
            chapter.metadata.glossary_coverage = validation_report.get("coverage_percentage", 0.0)

            # Extract glossary references for metadata (top 20 matched terms)
            if chapter.metadata.glossary_matches:
                chapter.metadata.glossary_references = chapter.metadata.glossary_matches[:20]

            # Flag if coverage is below threshold (with detailed suggestions)
            if chapter.metadata.glossary_coverage < 95:
                undefined_count = validation_report.get("undefined_count", 0)
                mismatch_count = validation_report.get("definition_mismatch_count", 0)
                chapter.metadata.flags.append(
                    f"[GLOSSARY_MISMATCH] Coverage: {chapter.metadata.glossary_coverage:.1f}% "
                    f"({undefined_count} undefined, {mismatch_count} definition mismatches)"
                )

        # Calculate read time
        if self.metrics_calculator:
            word_count = chapter.get_word_count()
            num_code = sum(1 for s in chapter.sections for b in s.content_blocks if b.type == ContentType.CODE)
            num_diagrams = sum(1 for s in chapter.sections for b in s.content_blocks if b.type == ContentType.DIAGRAM)
            num_tables = sum(1 for s in chapter.sections for b in s.content_blocks if b.type == ContentType.TABLE)

            read_time = self.metrics_calculator.estimate_read_time(
                word_count, num_code * 50, num_diagrams, num_tables
            )
            chapter.metadata.estimated_read_time = read_time.formatted

    # ===========================
    # Helper Methods
    # ===========================

    def _extract_chapter_text(self, chapter: Chapter) -> str:
        """Extract all text content from chapter for glossary validation.

        Args:
            chapter: Chapter to extract text from

        Returns:
            Combined text from all sections and content blocks
        """
        text_parts = [chapter.title, chapter.description]

        for section in chapter.sections:
            text_parts.append(section.title)
            text_parts.append(section.description)

            for block in section.content_blocks:
                if block.content:
                    text_parts.append(block.content)

        return "\n".join(filter(None, text_parts))

    def _should_include_code(self, description: str) -> bool:
        """Determine if section should include code."""
        code_keywords = ["implement", "code", "example", "algorithm", "function", "class", "method"]
        return any(kw in description.lower() for kw in code_keywords)

    def _should_include_callout(self, description: str) -> bool:
        """Determine if section should include callout."""
        callout_keywords = ["important", "note", "remember", "definition", "example", "warning"]
        return any(kw in description.lower() for kw in callout_keywords)

    def _should_include_diagram(self, description: str) -> bool:
        """Determine if section should include diagram."""
        diagram_keywords = ["flow", "architecture", "structure", "hierarchy", "relationship", "graph"]
        return any(kw in description.lower() for kw in diagram_keywords)

    def _should_include_table(self, description: str) -> bool:
        """Determine if section should include table."""
        table_keywords = ["comparison", "summary", "list", "properties", "characteristics"]
        return any(kw in description.lower() for kw in table_keywords)

    def _detect_language(self, description: str) -> str:
        """Detect programming language from description."""
        description_lower = description.lower()

        if "python" in description_lower:
            return "python"
        elif "c++" in description_lower or "cpp" in description_lower:
            return "cpp"
        elif "bash" in description_lower or "shell" in description_lower:
            return "bash"
        elif "matlab" in description_lower:
            return "matlab"
        elif "javascript" in description_lower or "js" in description_lower:
            return "javascript"

        return "python"  # Default

    def _validate_code_syntax(self, code: str, language: str) -> bool:
        """Validate code syntax (placeholder).

        Args:
            code: Code string
            language: Programming language

        Returns:
            True if valid, False otherwise
        """
        # Placeholder: would use language-specific validators
        # For now, just check for basic structure
        if not code or len(code.strip()) < 10:
            return False

        return True

    def _determine_callout_type(self, description: str) -> str:
        """Determine callout type from description."""
        description_lower = description.lower()

        if "warning" in description_lower or "important" in description_lower:
            return "warning"
        elif "definition" in description_lower:
            return "definition"
        elif "example" in description_lower:
            return "example"
        elif "tip" in description_lower or "remember" in description_lower:
            return "tip"
        else:
            return "info"
