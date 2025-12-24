"""Urdu glossary service for maintaining consistent technical term translations.

Provides:
- English to Urdu term mapping
- Context-aware translations
- Technical accuracy validation
- Domain-specific glossaries
- Term suggestions and alternatives
"""

import logging
import json
from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class TermContext(str, Enum):
    """Context categories for term usage."""
    PROGRAMMING = "programming"
    MATHEMATICS = "mathematics"
    SCIENCE = "science"
    GENERAL = "general"
    BUSINESS = "business"
    EDUCATION = "education"


@dataclass
class GlossaryTerm:
    """Represents a glossary term with translations and metadata."""
    english: str
    urdu: str
    context: TermContext
    part_of_speech: str  # noun, verb, adjective, etc.
    alternatives: List[str] = None
    example_english: str = ""
    example_urdu: str = ""
    technical_accuracy: float = 1.0  # 0-1, how technically accurate
    usage_count: int = 0
    verified: bool = False
    notes: str = ""

    def __post_init__(self):
        if self.alternatives is None:
            self.alternatives = []


class UrduGlossaryService:
    """Service for managing Urdu technical terminology."""

    def __init__(self):
        """Initialize glossary service with core terms."""
        self.glossary: Dict[str, GlossaryTerm] = {}
        self._initialize_core_glossary()

    def _initialize_core_glossary(self) -> None:
        """Initialize with core technical and educational terms."""
        core_terms = [
            # Programming terms
            GlossaryTerm(
                english="variable",
                urdu="متغیر",
                context=TermContext.PROGRAMMING,
                part_of_speech="noun",
                technical_accuracy=1.0,
                verified=True
            ),
            GlossaryTerm(
                english="function",
                urdu="فنکشن",
                context=TermContext.PROGRAMMING,
                part_of_speech="noun",
                alternatives=["فنکشنل"],
                technical_accuracy=0.9,
                verified=True
            ),
            GlossaryTerm(
                english="loop",
                urdu="لوپ",
                context=TermContext.PROGRAMMING,
                part_of_speech="noun",
                technical_accuracy=1.0,
                verified=True
            ),
            GlossaryTerm(
                english="algorithm",
                urdu="الگورتھم",
                context=TermContext.PROGRAMMING,
                part_of_speech="noun",
                technical_accuracy=1.0,
                verified=True
            ),
            GlossaryTerm(
                english="data structure",
                urdu="ڈیٹا کی ساخت",
                context=TermContext.PROGRAMMING,
                part_of_speech="noun",
                technical_accuracy=0.95,
                verified=True
            ),
            GlossaryTerm(
                english="class",
                urdu="کلاس",
                context=TermContext.PROGRAMMING,
                part_of_speech="noun",
                technical_accuracy=0.9,
                verified=True
            ),
            GlossaryTerm(
                english="object",
                urdu="آبجیکٹ",
                context=TermContext.PROGRAMMING,
                part_of_speech="noun",
                technical_accuracy=0.9,
                verified=True
            ),
            GlossaryTerm(
                english="inheritance",
                urdu="وراثت",
                context=TermContext.PROGRAMMING,
                part_of_speech="noun",
                technical_accuracy=0.85,
                verified=True
            ),
            # Mathematics terms
            GlossaryTerm(
                english="equation",
                urdu="مساوات",
                context=TermContext.MATHEMATICS,
                part_of_speech="noun",
                technical_accuracy=1.0,
                verified=True
            ),
            GlossaryTerm(
                english="function",
                urdu="فنکشن",
                context=TermContext.MATHEMATICS,
                part_of_speech="noun",
                technical_accuracy=0.9,
                verified=True
            ),
            GlossaryTerm(
                english="matrix",
                urdu="میٹرکس",
                context=TermContext.MATHEMATICS,
                part_of_speech="noun",
                technical_accuracy=1.0,
                verified=True
            ),
            GlossaryTerm(
                english="vector",
                urdu="ویکٹر",
                context=TermContext.MATHEMATICS,
                part_of_speech="noun",
                technical_accuracy=1.0,
                verified=True
            ),
            # Science terms
            GlossaryTerm(
                english="atom",
                urdu="ایٹم",
                context=TermContext.SCIENCE,
                part_of_speech="noun",
                technical_accuracy=1.0,
                verified=True
            ),
            GlossaryTerm(
                english="molecule",
                urdu="مالیکیول",
                context=TermContext.SCIENCE,
                part_of_speech="noun",
                technical_accuracy=1.0,
                verified=True
            ),
            GlossaryTerm(
                english="experiment",
                urdu="تجربہ",
                context=TermContext.SCIENCE,
                part_of_speech="noun",
                technical_accuracy=1.0,
                verified=True
            ),
            # General education terms
            GlossaryTerm(
                english="chapter",
                urdu="باب",
                context=TermContext.EDUCATION,
                part_of_speech="noun",
                technical_accuracy=1.0,
                verified=True
            ),
            GlossaryTerm(
                english="section",
                urdu="حصہ",
                context=TermContext.EDUCATION,
                part_of_speech="noun",
                technical_accuracy=1.0,
                verified=True
            ),
            GlossaryTerm(
                english="exercise",
                urdu="مشق",
                context=TermContext.EDUCATION,
                part_of_speech="noun",
                technical_accuracy=1.0,
                verified=True
            ),
            GlossaryTerm(
                english="definition",
                urdu="تعریف",
                context=TermContext.EDUCATION,
                part_of_speech="noun",
                technical_accuracy=1.0,
                verified=True
            ),
        ]

        for term in core_terms:
            self.add_term(term)

    def add_term(self, term: GlossaryTerm) -> None:
        """Add a term to the glossary.

        Args:
            term: GlossaryTerm to add
        """
        key = term.english.lower()
        if key in self.glossary:
            logger.warning(f"Term '{term.english}' already exists, updating")
        self.glossary[key] = term
        logger.debug(f"Added term: {term.english} → {term.urdu}")

    def get_translation(
        self,
        english_term: str,
        context: Optional[TermContext] = None
    ) -> Optional[str]:
        """Get Urdu translation for English term.

        Args:
            english_term: English term to translate
            context: Optional context for disambiguation

        Returns:
            Urdu translation or None if not found
        """
        key = english_term.lower()

        if key not in self.glossary:
            logger.debug(f"Term not found: {english_term}")
            return None

        term = self.glossary[key]

        # Filter by context if provided
        if context and term.context != context:
            # Try to find context-specific variant
            for t in self.glossary.values():
                if t.english.lower() == key and t.context == context:
                    return t.urdu

        return term.urdu

    def get_term_with_alternatives(
        self,
        english_term: str,
        context: Optional[TermContext] = None
    ) -> Optional[Dict[str, Any]]:
        """Get term with alternatives and metadata.

        Args:
            english_term: English term to look up
            context: Optional context for disambiguation

        Returns:
            Dict with term info and alternatives, or None
        """
        key = english_term.lower()

        if key not in self.glossary:
            return None

        term = self.glossary[key]

        if context and term.context != context:
            for t in self.glossary.values():
                if t.english.lower() == key and t.context == context:
                    term = t
                    break

        return {
            "english": term.english,
            "urdu": term.urdu,
            "context": term.context.value,
            "alternatives": term.alternatives,
            "example_english": term.example_english,
            "example_urdu": term.example_urdu,
            "technical_accuracy": term.technical_accuracy,
            "verified": term.verified
        }

    def translate_text(
        self,
        text: str,
        context: Optional[TermContext] = None,
        replace_inline: bool = False
    ) -> Dict[str, Any]:
        """Translate technical terms in text.

        Args:
            text: Text containing terms to translate
            context: Optional context for disambiguation
            replace_inline: Whether to replace terms inline in text

        Returns:
            Dict with translations and modified text if replace_inline=True
        """
        translations = {}
        words = text.split()

        for word in words:
            # Remove punctuation for lookup
            clean_word = word.rstrip('.,;:!?')
            translation = self.get_translation(clean_word, context)

            if translation:
                translations[clean_word] = translation

        result = {
            "translations": translations,
            "terms_found": len(translations),
            "original_text": text
        }

        if replace_inline:
            modified_text = text
            for english, urdu in translations.items():
                modified_text = modified_text.replace(english, f"{urdu} ({english})")
            result["modified_text"] = modified_text

        return result

    def get_all_terms(
        self,
        context: Optional[TermContext] = None,
        verified_only: bool = False
    ) -> List[Dict[str, Any]]:
        """Get all terms, optionally filtered.

        Args:
            context: Optional context filter
            verified_only: Only return verified terms

        Returns:
            List of term dictionaries
        """
        terms = []

        for term in self.glossary.values():
            if context and term.context != context:
                continue
            if verified_only and not term.verified:
                continue

            terms.append({
                "english": term.english,
                "urdu": term.urdu,
                "context": term.context.value,
                "part_of_speech": term.part_of_speech,
                "alternatives": term.alternatives,
                "technical_accuracy": term.technical_accuracy,
                "verified": term.verified,
                "usage_count": term.usage_count
            })

        return sorted(terms, key=lambda x: x.get('usage_count', 0), reverse=True)

    def add_custom_term(
        self,
        english: str,
        urdu: str,
        context: TermContext,
        part_of_speech: str,
        example_english: str = "",
        example_urdu: str = "",
        technical_accuracy: float = 0.8
    ) -> bool:
        """Add a custom term to the glossary.

        Args:
            english: English term
            urdu: Urdu translation
            context: Term context
            part_of_speech: Part of speech
            example_english: Example in English
            example_urdu: Example in Urdu
            technical_accuracy: Accuracy score 0-1

        Returns:
            True if added successfully
        """
        term = GlossaryTerm(
            english=english,
            urdu=urdu,
            context=context,
            part_of_speech=part_of_speech,
            example_english=example_english,
            example_urdu=example_urdu,
            technical_accuracy=technical_accuracy,
            verified=False
        )

        self.add_term(term)
        logger.info(f"Added custom term: {english} → {urdu}")
        return True

    def verify_term(self, english_term: str) -> bool:
        """Mark a term as verified by expert.

        Args:
            english_term: English term to verify

        Returns:
            True if verified successfully
        """
        key = english_term.lower()

        if key not in self.glossary:
            logger.warning(f"Term not found for verification: {english_term}")
            return False

        self.glossary[key].verified = True
        logger.info(f"Verified term: {english_term}")
        return True

    def suggest_alternatives(
        self,
        english_term: str,
        alternatives: List[str]
    ) -> bool:
        """Add alternative Urdu translations for a term.

        Args:
            english_term: English term
            alternatives: List of alternative Urdu translations

        Returns:
            True if added successfully
        """
        key = english_term.lower()

        if key not in self.glossary:
            logger.warning(f"Term not found for alternatives: {english_term}")
            return False

        self.glossary[key].alternatives = alternatives
        logger.info(f"Added {len(alternatives)} alternatives for: {english_term}")
        return True

    def record_usage(self, english_term: str) -> None:
        """Record that a term was used in translation.

        Args:
            english_term: Term that was used
        """
        key = english_term.lower()

        if key in self.glossary:
            self.glossary[key].usage_count += 1

    def get_glossary_stats(self) -> Dict[str, Any]:
        """Get statistics about the glossary.

        Returns:
            Statistics dictionary
        """
        total_terms = len(self.glossary)
        verified_terms = sum(1 for t in self.glossary.values() if t.verified)

        context_counts = {}
        for term in self.glossary.values():
            ctx = term.context.value
            context_counts[ctx] = context_counts.get(ctx, 0) + 1

        most_used = sorted(
            self.glossary.values(),
            key=lambda x: x.usage_count,
            reverse=True
        )[:10]

        return {
            "total_terms": total_terms,
            "verified_terms": verified_terms,
            "verification_rate": verified_terms / max(total_terms, 1),
            "context_distribution": context_counts,
            "most_used_terms": [
                {
                    "english": t.english,
                    "urdu": t.urdu,
                    "usage_count": t.usage_count
                }
                for t in most_used
            ],
            "average_technical_accuracy": sum(
                t.technical_accuracy for t in self.glossary.values()
            ) / max(total_terms, 1)
        }

    def export_glossary(self, format: str = "json") -> str:
        """Export glossary in specified format.

        Args:
            format: Export format (json, csv, etc.)

        Returns:
            Exported glossary string
        """
        terms_data = self.get_all_terms()

        if format == "json":
            return json.dumps(terms_data, ensure_ascii=False, indent=2)
        elif format == "csv":
            lines = ["English,Urdu,Context,PartOfSpeech,Verified,TechnicalAccuracy"]
            for term in terms_data:
                lines.append(
                    f"{term['english']},{term['urdu']},"
                    f"{term['context']},{term['part_of_speech']},"
                    f"{term['verified']},{term['technical_accuracy']}"
                )
            return "\n".join(lines)
        else:
            logger.warning(f"Unsupported export format: {format}")
            return json.dumps(terms_data, ensure_ascii=False)
