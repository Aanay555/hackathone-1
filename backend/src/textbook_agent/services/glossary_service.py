"""Glossary service for term lookup, validation, and Urdu translation mapping."""

import json
import logging
import re
from typing import List, Dict, Optional, Any

logger = logging.getLogger(__name__)


class GlossaryService:
    """
    Glossary service for managing technical terminology.

    Supports:
    - Term lookup (exact and alias matching)
    - Glossary consistency checking
    - Urdu translation mapping
    - Related term suggestions
    """

    def __init__(self, glossary_data: Optional[Dict[str, Any]] = None):
        """
        Initialize glossary service.

        Args:
            glossary_data: Dictionary with glossary_metadata and entries
        """
        self.glossary_data = glossary_data or {"entries": []}
        self._build_lookup_index()

    def _build_lookup_index(self):
        """Build fast lookup index for terms and aliases."""
        self.term_index = {}  # term -> entry
        self.alias_index = {}  # alias -> entry

        for entry in self.glossary_data.get("entries", []):
            term = entry.get("term", "").lower()
            self.term_index[term] = entry

            # Index aliases
            for alias in entry.get("aliases", []):
                self.alias_index[alias.lower()] = entry

    def lookup(self, term: str) -> Optional[Dict[str, Any]]:
        """
        Lookup term in glossary.

        Args:
            term: Term to lookup

        Returns:
            Glossary entry if found, None otherwise
        """
        term_lower = term.lower()

        # Try exact match first
        if term_lower in self.term_index:
            return self.term_index[term_lower]

        # Try alias match
        if term_lower in self.alias_index:
            return self.alias_index[term_lower]

        # Try partial match (for compound terms)
        for key, entry in self.term_index.items():
            if term_lower in key or key in term_lower:
                return entry

        return None

    def validate_chapter_glossary(
        self,
        chapter_content: str
    ) -> List[Dict[str, Any]]:
        """
        Validate glossary consistency in chapter.

        Extracts capitalized terms and checks if they're in glossary.

        Args:
            chapter_content: Chapter markdown content

        Returns:
            List of issues found (empty if valid)
        """
        issues = []

        # Extract capitalized terms (potential glossary matches)
        terms_in_chapter = self._extract_capitalized_terms(chapter_content)

        for term in terms_in_chapter:
            entry = self.lookup(term)

            if entry is None:
                issues.append({
                    "term": term,
                    "type": "UNDEFINED_TERM",
                    "severity": "warning",
                    "message": f"Term '{term}' not found in glossary. Consider adding or using glossary term."
                })
            else:
                # Verify definition makes sense in context
                definition = entry.get("definition", "")
                if self._definition_matches_context(term, definition, chapter_content):
                    # Match good
                    pass
                else:
                    issues.append({
                        "term": term,
                        "type": "DEFINITION_MISMATCH",
                        "severity": "warning",
                        "message": f"Chapter usage of '{term}' may not match glossary definition",
                        "glossary_definition": definition
                    })

        logger.info(f"Glossary validation found {len(issues)} issues")
        return issues

    def validate_chapter_glossary_comprehensive(
        self,
        chapter_content: str
    ) -> Dict[str, Any]:
        """
        Comprehensive glossary validation with detailed statistics.

        Args:
            chapter_content: Chapter markdown content

        Returns:
            Dictionary with validation report including:
            - matched_terms: List of terms found in glossary
            - mismatches: List of problematic terms
            - coverage_percentage: % of terms matched
            - total_unique_terms: Count of extracted terms
            - matched_count: Count of matched terms
            - mismatch_count: Count of mismatches
            - undefined_terms: Terms not in glossary
            - definition_mismatches: Terms with definition issues
            - suggestions: Suggestions for missing terms
        """
        # Extract all terms from chapter
        all_terms = self._extract_capitalized_terms(chapter_content)
        matched_terms = []
        undefined_terms = []
        definition_mismatches = []

        for term in all_terms:
            entry = self.lookup(term)

            if entry is None:
                undefined_terms.append(term)
            else:
                # Check definition context
                definition = entry.get("definition", "")
                if self._definition_matches_context(term, definition, chapter_content):
                    matched_terms.append(term)
                else:
                    definition_mismatches.append({
                        "term": term,
                        "glossary_definition": definition,
                        "suggestion": f"Review usage of '{term}' - may not match glossary definition"
                    })

        # Calculate statistics
        total_terms = len(all_terms)
        matched_count = len(matched_terms)
        mismatch_count = len(undefined_terms) + len(definition_mismatches)

        coverage_percentage = (matched_count / total_terms * 100) if total_terms > 0 else 100.0

        # Generate suggestions for undefined terms
        suggestions = []
        for term in undefined_terms:
            # Try to find similar terms in glossary
            similar = self._find_similar_terms(term)
            suggestions.append({
                "term": term,
                "suggestion": f"Term not found. Did you mean: {', '.join(similar[:3])}?" if similar else f"Consider adding '{term}' to glossary",
                "similar_terms": similar[:3]
            })

        report = {
            "matched_terms": matched_terms,
            "mismatches": undefined_terms + [m["term"] for m in definition_mismatches],
            "coverage_percentage": round(coverage_percentage, 2),
            "total_unique_terms": total_terms,
            "matched_count": matched_count,
            "mismatch_count": mismatch_count,
            "undefined_terms": undefined_terms,
            "undefined_count": len(undefined_terms),
            "definition_mismatches": definition_mismatches,
            "definition_mismatch_count": len(definition_mismatches),
            "suggestions": suggestions,
            "status": "PASS" if coverage_percentage >= 95 else "WARN",
            "message": f"Glossary coverage: {coverage_percentage:.1f}% ({matched_count}/{total_terms} terms matched)"
        }

        logger.info(f"Comprehensive glossary validation: {report['message']}")
        return report

    def get_urdu_mapping(self, term: str) -> Optional[Dict[str, str]]:
        """
        Get Urdu translation mapping for term.

        Args:
            term: English term to translate

        Returns:
            Dictionary with 'en', 'ur', 'confidence' keys
        """
        entry = self.lookup(term)

        if entry is None:
            return None

        # For now, return placeholder Urdu translation
        # In production, integrate with translation service
        urdu_term = self._translate_term_to_urdu(entry.get("term", ""))

        return {
            "en": entry.get("term", ""),
            "ur": urdu_term,
            "confidence": 0.85,
            "definition_ur": "تعریف (Urdu translation pending)"
        }

    def get_related_terms(self, term: str) -> List[str]:
        """
        Get related terms for a given term.

        Args:
            term: Term to find relations for

        Returns:
            List of related term names
        """
        entry = self.lookup(term)

        if entry is None:
            return []

        return entry.get("related_terms", [])

    def get_all_terms(self) -> List[str]:
        """Get all terms in glossary."""
        return [entry.get("term", "") for entry in self.glossary_data.get("entries", [])]

    def get_entry_by_id(self, entry_id: str) -> Optional[Dict[str, Any]]:
        """Get glossary entry by ID."""
        for entry in self.glossary_data.get("entries", []):
            if entry.get("id") == entry_id:
                return entry
        return None

    # ===========================
    # Private Methods
    # ===========================

    def _find_similar_terms(self, term: str, max_results: int = 3) -> List[str]:
        """
        Find similar terms in glossary using simple string similarity.

        Args:
            term: Term to find similar matches for
            max_results: Maximum number of similar terms to return

        Returns:
            List of similar glossary terms
        """
        term_lower = term.lower()
        similar = []

        # Simple similarity: shared words or prefix matching
        for glossary_term in self.get_all_terms():
            glossary_lower = glossary_term.lower()

            # Check if terms share significant substrings
            term_words = set(term_lower.split())
            glossary_words = set(glossary_lower.split())
            shared_words = term_words & glossary_words

            # Check prefix match
            prefix_match = (
                glossary_lower.startswith(term_lower) or
                term_lower.startswith(glossary_lower) or
                len(shared_words) > 0
            )

            if prefix_match:
                similar.append(glossary_term)

        return similar[:max_results]

    def _extract_capitalized_terms(self, text: str) -> List[str]:
        """
        Extract capitalized terms from text.

        Args:
            text: Text to extract from

        Returns:
            List of capitalized phrases
        """
        # Find sequences of capitalized words (potential glossary terms)
        pattern = r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b'
        matches = re.findall(pattern, text)

        # Deduplicate and filter
        terms = []
        seen = set()

        for match in matches:
            if match not in seen and len(match) > 2:
                seen.add(match)
                terms.append(match)

        return terms

    def _definition_matches_context(
        self,
        term: str,
        definition: str,
        chapter_content: str
    ) -> bool:
        """
        Check if glossary definition matches chapter context.

        Args:
            term: Term being checked
            definition: Glossary definition
            chapter_content: Chapter text

        Returns:
            True if definition seems consistent with chapter
        """
        # Simple heuristic: check if key words from definition appear in chapter context
        # around the term usage
        def_words = set(definition.lower().split()[:3])  # First 3 words of definition
        chapter_lower = chapter_content.lower()

        # Find context around term (100 characters)
        term_pos = chapter_lower.find(term.lower())
        if term_pos == -1:
            return True  # Term not in chapter, assume OK

        start = max(0, term_pos - 100)
        end = min(len(chapter_content), term_pos + 100)
        context = chapter_content[start:end].lower()

        # Check if definition words appear in context
        matches = sum(1 for word in def_words if word in context)
        return matches >= 1

    def _translate_term_to_urdu(self, term: str) -> str:
        """
        Translate English term to Urdu (placeholder).

        Args:
            term: English term

        Returns:
            Urdu translation (placeholder format)
        """
        # Placeholder - in production, use Urdu translation API
        return f"{term} (اردو)"

    def to_dict(self) -> Dict[str, Any]:
        """Export glossary as dictionary."""
        return self.glossary_data

    def to_json(self) -> str:
        """Export glossary as JSON string."""
        return json.dumps(self.glossary_data, indent=2, ensure_ascii=False)
