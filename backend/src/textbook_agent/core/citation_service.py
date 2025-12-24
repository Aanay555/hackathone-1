"""Citation service for managing citations in generated content.

Provides functionality to:
- Embed citations in generated content
- Format inline references
- Deduplicate citations
- Validate citation references
"""

import logging
import re
from typing import List, Dict, Set, Tuple, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class CitationStats:
    """Statistics about citations in content."""
    total_citations: int
    unique_citations: int
    citation_density: float  # citations per 1000 words
    average_confidence: float
    min_confidence: float
    max_confidence: float


class CitationService:
    """Service for managing citations in textbook content."""

    def __init__(self):
        """Initialize citation service."""
        self.citation_regex = r'\[([^\]]+)\]\[([^\]]+)\]'  # [text][id]
        self.citation_id_regex = r'\[([^\]]+)\]$'  # [id] at end of line/sentence

    def embed_citations(
        self,
        content: str,
        citations: Dict[str, Dict[str, Any]],
        citation_placements: List[Tuple[str, str]] = None
    ) -> str:
        """Embed citations into content using provided placements.

        Args:
            content: Original content text
            citations: Dictionary of {citation_id: citation_metadata}
            citation_placements: List of (text_snippet, citation_id) to place

        Returns:
            Content with embedded citations
        """
        if not citation_placements:
            return content

        result = content
        for text_snippet, citation_id in citation_placements:
            if citation_id not in citations:
                logger.warning(f"Citation {citation_id} not found in citation dict")
                continue

            # Format as [text][citation_id]
            citation_text = f"[{text_snippet}][{citation_id}]"

            # Try to find and replace the text snippet
            if text_snippet in result:
                result = result.replace(text_snippet, citation_text, 1)
            else:
                logger.debug(f"Text snippet '{text_snippet}' not found in content")

        return result

    def format_inline_references(
        self,
        citations: List[Dict[str, Any]]
    ) -> str:
        """Format citations for inline reference section.

        Args:
            citations: List of citation dictionaries

        Returns:
            Formatted reference section (markdown)
        """
        if not citations:
            return ""

        references = "## References\n\n"

        for citation in citations:
            ref_id = citation.get("source_id", "unknown")
            source = citation.get("source", "Unknown source")
            title = citation.get("title", "Untitled")
            page = citation.get("page")
            url = citation.get("url")

            # Format: [id]: Author. Title. Page X. Link
            ref = f"[{ref_id}]: {source}"

            if title and title != source:
                ref += f". \"{title}\""

            if page:
                ref += f", p. {page}"

            if url:
                ref += f" ([Link]({url}))"

            references += ref + "\n"

        return references

    def deduplicate_citations(
        self,
        citations: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Remove duplicate citations, keeping highest confidence.

        Args:
            citations: List of citations

        Returns:
            Deduplicated list of citations
        """
        seen_sources = {}  # source_id -> highest confidence citation

        for citation in citations:
            source_id = citation.get("source_id")

            if source_id in seen_sources:
                # Keep citation with higher confidence
                existing = seen_sources[source_id]
                existing_conf = existing.get("confidence", 0)
                new_conf = citation.get("confidence", 0)

                if new_conf > existing_conf:
                    seen_sources[source_id] = citation
            else:
                seen_sources[source_id] = citation

        dedup_citations = list(seen_sources.values())
        logger.info(f"Deduplicated {len(citations)} citations to {len(dedup_citations)} unique")

        return dedup_citations

    def extract_citation_ids(self, content: str) -> Set[str]:
        """Extract all citation IDs referenced in content.

        Args:
            content: Markdown content with citations

        Returns:
            Set of citation IDs
        """
        citation_ids = set()

        # Match [text][id] pattern
        matches = re.findall(self.citation_regex, content)
        for text, cite_id in matches:
            citation_ids.add(cite_id)

        # Match [id] pattern at end of sentences
        matches = re.findall(r'\[(\w+)\](?:\s|$|\.|,|;|:)', content)
        for cite_id in matches:
            if cite_id.isalnum() or "_" in cite_id:
                citation_ids.add(cite_id)

        return citation_ids

    def validate_citations(
        self,
        content: str,
        available_citations: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Validate that all citations in content are available.

        Args:
            content: Markdown content
            available_citations: Dictionary of available citations

        Returns:
            Validation report with errors and warnings
        """
        referenced_ids = self.extract_citation_ids(content)
        available_ids = set(available_citations.keys())

        missing_citations = referenced_ids - available_ids
        unused_citations = available_ids - referenced_ids

        report = {
            "is_valid": len(missing_citations) == 0,
            "referenced_ids": referenced_ids,
            "available_ids": available_ids,
            "missing_citations": missing_citations,
            "unused_citations": unused_citations,
            "total_references": len(referenced_ids),
            "errors": [],
            "warnings": []
        }

        if missing_citations:
            report["errors"].append(
                f"Missing citations: {', '.join(missing_citations)}"
            )

        if unused_citations:
            report["warnings"].append(
                f"Unused citations: {', '.join(unused_citations)}"
            )

        return report

    def calculate_citation_stats(
        self,
        content: str,
        citations: List[Dict[str, Any]]
    ) -> CitationStats:
        """Calculate statistics about citations in content.

        Args:
            content: Markdown content
            citations: List of citations

        Returns:
            Citation statistics
        """
        # Extract citation IDs from content
        referenced_ids = self.extract_citation_ids(content)

        # Get unique citations in referenced set
        referenced_citations = [
            c for c in citations if c.get("source_id") in referenced_ids
        ]

        # Calculate statistics
        word_count = len(content.split())
        citation_count = len(referenced_ids)
        citation_density = (citation_count / word_count * 1000) if word_count > 0 else 0

        confidences = [c.get("confidence", 0.5) for c in referenced_citations]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        min_confidence = min(confidences) if confidences else 0
        max_confidence = max(confidences) if confidences else 0

        return CitationStats(
            total_citations=citation_count,
            unique_citations=len(set(referenced_ids)),
            citation_density=round(citation_density, 2),
            average_confidence=round(avg_confidence, 3),
            min_confidence=round(min_confidence, 3),
            max_confidence=round(max_confidence, 3)
        )

    def merge_citations(
        self,
        citations_list: List[List[Dict[str, Any]]]
    ) -> List[Dict[str, Any]]:
        """Merge multiple citation lists, deduplicating and resolving conflicts.

        Args:
            citations_list: List of citation lists to merge

        Returns:
            Merged and deduplicated citation list
        """
        merged = {}

        for citations in citations_list:
            for citation in citations:
                source_id = citation.get("source_id")

                if source_id in merged:
                    # Keep citation with higher confidence
                    if citation.get("confidence", 0) > merged[source_id].get("confidence", 0):
                        merged[source_id] = citation
                else:
                    merged[source_id] = citation

        result = list(merged.values())
        logger.info(f"Merged {sum(len(c) for c in citations_list)} citations to {len(result)} unique")

        return result

    def format_citation_reference(
        self,
        citation: Dict[str, Any],
        format_type: str = "markdown"
    ) -> str:
        """Format a single citation reference.

        Args:
            citation: Citation dictionary
            format_type: Format type (markdown, html, bibtex, apa)

        Returns:
            Formatted citation
        """
        if format_type == "markdown":
            source_id = citation.get("source_id", "")
            return f"[{source_id}]"

        elif format_type == "html":
            title = citation.get("title", "")
            source_id = citation.get("source_id", "")
            return f"<a href=\"#{source_id}\">{title}</a>"

        elif format_type == "bibtex":
            author = citation.get("source", "").split(",")[0]
            title = citation.get("title", "")
            year = citation.get("accessed_date", "").split("-")[0] if citation.get("accessed_date") else "2024"
            return f"@article{{{citation.get('source_id')},\n  author={{{author}}},\n  title={{{title}}},\n  year={{{year}}}\n}}"

        elif format_type == "apa":
            source = citation.get("source", "")
            title = citation.get("title", "")
            year = citation.get("accessed_date", "").split("-")[0] if citation.get("accessed_date") else "2024"
            return f"{source} ({year}). {title}"

        return str(citation)

    def create_citation_key(
        self,
        author: str,
        year: str,
        title_word: str = None
    ) -> str:
        """Create a unique citation key (source_id).

        Args:
            author: Author last name
            year: Publication year
            title_word: Optional first word of title

        Returns:
            Citation key (e.g., "craig_2005")
        """
        author_part = author.lower().replace(" ", "_").split("_")[0]
        key = f"{author_part}_{year}"

        if title_word:
            key += f"_{title_word.lower()[:4]}"

        return key
