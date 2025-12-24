"""Translation service for converting English chapters to Urdu with cultural adaptation.

Implements:
- LLM-based translation with glossary preservation
- Formatting preservation (code blocks, LaTeX, citations, metadata)
- RTL metadata addition
- Batch translation for efficiency
"""

import logging
import re
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class TranslationResult:
    """Result of a translation operation."""
    original_text: str
    translated_text: str
    language_pair: str  # e.g., "en_to_ur"
    glossary_terms_used: List[str]
    preservation_status: Dict[str, bool]  # formatting, code_blocks, equations, citations
    confidence_score: float  # 0-1
    rtl_enabled: bool
    timestamp: str


class TranslationService:
    """Service for translating chapters to Urdu with preservation of special content."""

    def __init__(self, llm_client=None, glossary_service=None):
        """Initialize translation service.

        Args:
            llm_client: LLM client for translation (e.g., Claude)
            glossary_service: Glossary service for term mapping
        """
        self.llm_client = llm_client
        self.glossary_service = glossary_service
        self.batch_size = 5
        self.cache = {}  # Simple translation cache

    async def translate_chapter_to_urdu(
        self,
        chapter: Any,
        preserve_formatting: bool = True,
        use_glossary: bool = True,
        context: Optional[str] = None
    ) -> TranslationResult:
        """Translate chapter to Urdu with preservation of special content.

        Preserves:
        - Code blocks (```language ... ```)
        - LaTeX equations ($ ... $, $$ ... $$)
        - Citations and references ([...])
        - Metadata structure (YAML frontmatter)
        - Section hierarchy and formatting

        Args:
            chapter: Chapter object with title, sections, metadata
            preserve_formatting: Whether to preserve code and LaTeX
            use_glossary: Whether to apply glossary mappings
            context: Domain context for better translation

        Returns:
            TranslationResult with translated content and metadata
        """
        try:
            logger.info(f"Starting Urdu translation for chapter: {chapter.title}")

            # Extract and mark special content
            content_sections = self._extract_content_sections(chapter)
            special_content_map = content_sections['special_content_map']
            marked_content = content_sections['marked_content']

            # Build translation prompt
            prompt = self._build_translation_prompt(
                marked_content,
                chapter.title,
                context,
                use_glossary
            )

            # Translate using LLM
            translated_text = await self._translate_with_llm(
                prompt,
                use_glossary
            )

            # Restore special content
            translated_text = self._restore_special_content(
                translated_text,
                special_content_map,
                preserve_formatting
            )

            # Extract glossary terms used
            glossary_terms = self._extract_glossary_terms(
                translated_text,
                use_glossary
            )

            # Verify preservation
            preservation_status = self._verify_preservation(
                chapter,
                translated_text,
                preserve_formatting
            )

            # Calculate confidence
            confidence_score = self._calculate_confidence(
                chapter,
                translated_text,
                preservation_status,
                glossary_terms
            )

            result = TranslationResult(
                original_text=self._serialize_chapter(chapter),
                translated_text=translated_text,
                language_pair="en_to_ur",
                glossary_terms_used=glossary_terms,
                preservation_status=preservation_status,
                confidence_score=confidence_score,
                rtl_enabled=True,
                timestamp=datetime.now().isoformat()
            )

            logger.info(
                f"Translation complete for {chapter.title}. "
                f"Confidence: {confidence_score:.2f}, "
                f"Terms used: {len(glossary_terms)}"
            )

            return result

        except Exception as e:
            logger.error(f"Translation failed for chapter: {e}")
            raise

    def _extract_content_sections(self, chapter: Any) -> Dict[str, Any]:
        """Extract and mark special content (code, LaTeX, citations).

        Returns:
            Dict with marked_content and special_content_map
        """
        content = self._serialize_chapter(chapter)
        special_content_map = {}
        marked_content = content

        # Extract code blocks
        code_pattern = r'```[\w\-]*\n(.*?)\n```'
        code_matches = list(re.finditer(code_pattern, marked_content, re.DOTALL))
        for i, match in enumerate(code_matches):
            placeholder = f"<<CODE_BLOCK_{i}>>"
            special_content_map[placeholder] = match.group(0)
            marked_content = marked_content.replace(match.group(0), placeholder, 1)

        # Extract LaTeX equations
        latex_pattern = r'\$\$.*?\$\$|\$[^\$]+\$'
        latex_matches = list(re.finditer(latex_pattern, marked_content, re.DOTALL))
        for i, match in enumerate(latex_matches):
            placeholder = f"<<LATEX_EQUATION_{i}>>"
            special_content_map[placeholder] = match.group(0)
            marked_content = marked_content.replace(match.group(0), placeholder, 1)

        # Extract citations (preserve [ref] format)
        citation_pattern = r'\[(?:Citation|Ref).*?\]'
        citation_matches = list(re.finditer(citation_pattern, marked_content))
        for i, match in enumerate(citation_matches):
            placeholder = f"<<CITATION_{i}>>"
            special_content_map[placeholder] = match.group(0)
            marked_content = marked_content.replace(match.group(0), placeholder, 1)

        return {
            'marked_content': marked_content,
            'special_content_map': special_content_map,
            'code_count': len(code_matches),
            'equation_count': len(latex_matches),
            'citation_count': len(citation_matches)
        }

    def _build_translation_prompt(
        self,
        content: str,
        title: str,
        context: Optional[str],
        use_glossary: bool
    ) -> str:
        """Build prompt for LLM translation.

        Args:
            content: Marked content with placeholders
            title: Chapter title
            context: Domain context
            use_glossary: Whether glossary is being used

        Returns:
            Formatted prompt string
        """
        prompt = f"""Translate the following educational content to Urdu.

**Important Constraints**:
1. DO NOT translate placeholders like <<CODE_BLOCK_0>>, <<LATEX_EQUATION_0>>, <<CITATION_0>>
2. DO NOT change the structure or formatting
3. Maintain all section headers and bullet points
4. Keep technical terms accurate and culturally appropriate

**Context**: {context or 'Educational textbook content'}

**Chapter Title**: {title}

**Content to Translate**:
{content}

**Glossary Support**: {'Yes - use consistent terminology' if use_glossary else 'No'}

**Requirements**:
- Translate while preserving all placeholders exactly
- Maintain numbered lists and bullet point structure
- Keep metadata structure intact
- Ensure RTL-compatible formatting
- Preserve technical accuracy

**Output**: Translated Urdu content with all placeholders preserved.
"""
        return prompt

    async def _translate_with_llm(
        self,
        prompt: str,
        use_glossary: bool
    ) -> str:
        """Call LLM for translation.

        Args:
            prompt: Translation prompt
            use_glossary: Whether to use glossary

        Returns:
            Translated text
        """
        if not self.llm_client:
            logger.warning("No LLM client available, returning original")
            return prompt

        try:
            # Call LLM (assuming async interface)
            response = await self.llm_client.generate(
                prompt=prompt,
                max_tokens=4000,
                temperature=0.3  # Lower temperature for accuracy
            )
            return response.text if hasattr(response, 'text') else str(response)
        except Exception as e:
            logger.error(f"LLM translation failed: {e}")
            raise

    def _restore_special_content(
        self,
        translated_text: str,
        special_content_map: Dict[str, str],
        preserve_formatting: bool
    ) -> str:
        """Restore special content placeholders.

        Args:
            translated_text: Text with placeholders
            special_content_map: Map of placeholders to original content
            preserve_formatting: Whether to preserve formatting

        Returns:
            Text with restored content
        """
        result = translated_text

        for placeholder, original_content in special_content_map.items():
            if placeholder in result:
                result = result.replace(placeholder, original_content)
            else:
                logger.warning(f"Placeholder not found in translation: {placeholder}")

        return result

    def _extract_glossary_terms(
        self,
        translated_text: str,
        use_glossary: bool
    ) -> List[str]:
        """Extract glossary terms used in translation.

        Args:
            translated_text: Translated content
            use_glossary: Whether glossary was used

        Returns:
            List of glossary terms used
        """
        if not use_glossary or not self.glossary_service:
            return []

        terms = []
        # Get all defined glossary terms
        glossary = self.glossary_service.get_all_terms()

        for term in glossary:
            if term.get('urdu') in translated_text:
                terms.append(term.get('english', term.get('urdu')))

        return terms

    def _verify_preservation(
        self,
        original_chapter: Any,
        translated_text: str,
        preserve_formatting: bool
    ) -> Dict[str, bool]:
        """Verify that special content was preserved.

        Args:
            original_chapter: Original chapter object
            translated_text: Translated text
            preserve_formatting: Whether formatting should be preserved

        Returns:
            Dict with preservation status for each element type
        """
        original = self._serialize_chapter(original_chapter)

        status = {
            'code_blocks': False,
            'equations': False,
            'citations': False,
            'metadata': False,
            'structure': False
        }

        if preserve_formatting:
            # Check code blocks
            code_pattern = r'```'
            status['code_blocks'] = (
                len(re.findall(code_pattern, original)) ==
                len(re.findall(code_pattern, translated_text))
            )

            # Check equations
            latex_pattern = r'\$'
            status['equations'] = (
                len(re.findall(latex_pattern, original)) ==
                len(re.findall(latex_pattern, translated_text))
            )

            # Check citations
            citation_pattern = r'\['
            status['citations'] = (
                len(re.findall(citation_pattern, original)) ==
                len(re.findall(citation_pattern, translated_text))
            )

        # Check metadata
        status['metadata'] = self._has_metadata_structure(translated_text)

        # Check structure (headings)
        status['structure'] = '#' in translated_text

        return status

    def _calculate_confidence(
        self,
        original_chapter: Any,
        translated_text: str,
        preservation_status: Dict[str, bool],
        glossary_terms: List[str]
    ) -> float:
        """Calculate translation confidence score (0-1).

        Args:
            original_chapter: Original chapter
            translated_text: Translated text
            preservation_status: Preservation verification results
            glossary_terms: List of glossary terms used

        Returns:
            Confidence score 0-1
        """
        score = 0.5  # Base score

        # Add points for preservation
        preserved_count = sum(1 for v in preservation_status.values() if v)
        score += (preserved_count / len(preservation_status)) * 0.3

        # Add points for glossary usage
        if glossary_terms:
            score += 0.1

        # Add points for text length preservation
        original = self._serialize_chapter(original_chapter)
        length_ratio = len(translated_text) / max(len(original), 1)
        if 0.8 <= length_ratio <= 1.5:  # Allow for expansion in translation
            score += 0.1

        return min(1.0, max(0.0, score))

    def _has_metadata_structure(self, text: str) -> bool:
        """Check if text has metadata structure (YAML frontmatter).

        Args:
            text: Text to check

        Returns:
            True if metadata structure present
        """
        return text.startswith('---') and '---' in text[3:20]

    def _serialize_chapter(self, chapter: Any) -> str:
        """Serialize chapter to string for processing.

        Args:
            chapter: Chapter object

        Returns:
            Serialized string
        """
        if isinstance(chapter, str):
            return chapter

        try:
            # Try to serialize based on chapter structure
            parts = []

            if hasattr(chapter, 'metadata'):
                parts.append("---\n")
                if hasattr(chapter.metadata, 'to_yaml_frontmatter'):
                    parts.append(chapter.metadata.to_yaml_frontmatter())
                parts.append("\n---\n")

            if hasattr(chapter, 'title'):
                parts.append(f"# {chapter.title}\n\n")

            if hasattr(chapter, 'sections'):
                for section in chapter.sections:
                    if hasattr(section, 'title'):
                        parts.append(f"## {section.title}\n\n")
                    if hasattr(section, 'content_blocks'):
                        for block in section.content_blocks:
                            if hasattr(block, 'content'):
                                parts.append(f"{block.content}\n\n")

            return "".join(parts)
        except Exception as e:
            logger.error(f"Failed to serialize chapter: {e}")
            return str(chapter)

    async def batch_translate_chapters(
        self,
        chapters: List[Any],
        context: Optional[str] = None
    ) -> List[TranslationResult]:
        """Translate multiple chapters efficiently.

        Args:
            chapters: List of chapters to translate
            context: Domain context for all translations

        Returns:
            List of TranslationResults
        """
        results = []

        for i in range(0, len(chapters), self.batch_size):
            batch = chapters[i:i + self.batch_size]
            batch_results = [
                await self.translate_chapter_to_urdu(chapter, context=context)
                for chapter in batch
            ]
            results.extend(batch_results)

        logger.info(f"Batch translation complete: {len(results)} chapters")
        return results

    def get_translation_stats(
        self,
        result: TranslationResult
    ) -> Dict[str, Any]:
        """Get statistics for a translation.

        Args:
            result: TranslationResult

        Returns:
            Statistics dictionary
        """
        return {
            "confidence_score": result.confidence_score,
            "glossary_terms_used": len(result.glossary_terms_used),
            "preservation_status": result.preservation_status,
            "rtl_enabled": result.rtl_enabled,
            "preservation_rate": sum(1 for v in result.preservation_status.values() if v) / len(result.preservation_status),
            "timestamp": result.timestamp
        }
