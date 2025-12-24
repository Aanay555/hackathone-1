"""Cultural adaptation service for localizing content to Urdu-speaking audiences.

Implements:
- Example adaptation (local references)
- Metaphor and idiom localization
- Explanation style adjustment
- Cultural sensitivity checks
- Educational context adaptation
"""

import logging
import re
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class AdaptationType(str, Enum):
    """Types of cultural adaptations."""
    EXAMPLE = "example"
    METAPHOR = "metaphor"
    IDIOM = "idiom"
    REFERENCE = "reference"
    EXPLANATION = "explanation"
    MEASUREMENT = "measurement"


@dataclass
class AdaptationSuggestion:
    """Suggestion for cultural adaptation."""
    original: str
    suggested: str
    adaptation_type: AdaptationType
    rationale: str
    confidence: float  # 0-1


class CulturalAdapter:
    """Adapts content for Urdu-speaking audiences."""

    def __init__(self):
        """Initialize cultural adapter."""
        self._initialize_adaptation_mappings()

    def _initialize_adaptation_mappings(self) -> None:
        """Initialize mappings for common adaptations."""
        # Western references to local equivalents
        self.cultural_mappings = {
            # Sports references
            "baseball": "cricket",
            "American football": "rugby/football",
            "NFL": "PSL (Pakistan Super League)",
            "Super Bowl": "Cricket World Cup",

            # Food/cuisine references
            "pizza": "biryani",
            "hamburger": "burger",
            "hot dog": "pakora",
            "coffee shop": "chai dhaaba",
            "breakfast cereal": "parata",

            # Geography/landmarks
            "New York": "Karachi",
            "Los Angeles": "Lahore",
            "Times Square": "Badshahi Mosque",
            "Hollywood": "Lollywood",
            "Silicon Valley": "Tech Valley (Islamabad)",

            # Cultural references
            "Christmas": "Eid",
            "Santa Claus": "gift giver",
            "Thanksgiving": "family gathering",

            # Business/corporate
            "Wall Street": "Stock Exchange of Pakistan",
            "NASDAQ": "KSE-100",
            "Fortune 500": "Top Pakistani companies",

            # Educational
            "college fraternities": "student societies",
            "Harvard": "University of Punjab",
            "Ivy League": "premier Pakistani universities",
        }

        # Metaphor mappings
        self.metaphor_mappings = {
            # Western metaphors to Urdu-friendly alternatives
            "melting pot": "composite fabric",
            "level playing field": "برابری کا میدان",
            "ballpark figure": "تقریبی اندازہ",
            "cut to the chase": "سیدھی بات",
            "break the ice": "ابتدائی رابطہ",
            "rock the boat": "نظام میں خلل",
            "out of the blue": "اچانک",
            "low hanging fruit": "آسان کام",
            "think outside the box": "روایتی سوچ سے ہٹ کر",
            "back to the drawing board": "دوبارہ شروع",
        }

        # Idiom mappings
        self.idiom_mappings = {
            "piece of cake": "بہت آسان",
            "piece of pie": "بہت آسان",
            "raining cats and dogs": "بارش تیزی سے ہو رہی ہے",
            "break a leg": "خوش قسمتی سے",
            "hit the books": "پڑھائی میں توجہ دیں",
            "hit the hay": "سونے جائیں",
            "under the weather": "بیمار",
            "see eye to eye": "متفق ہوں",
            "stand the test of time": "وقت کا امتحان",
        }

        # Measurement conversions (Urdu often uses imperial/local)
        self.measurement_mappings = {
            "kilometer": "کلومیٹر",
            "mile": "میل",
            "kilogram": "کلوگرام",
            "pound": "پاؤنڈ",
            "liter": "لیٹر",
            "gallon": "گیلن",
            "Celsius": "سیلسیس",
            "Fahrenheit": "فارن ہائیٹ",
        }

    async def adapt_chapter_content(
        self,
        chapter_urdu: str,
        chapter_metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Adapt chapter content for Urdu-speaking audiences.

        Args:
            chapter_urdu: Urdu-translated chapter content
            chapter_metadata: Optional metadata about the chapter

        Returns:
            Dict with adapted content and suggestions
        """
        try:
            logger.info("Starting cultural adaptation of chapter")

            suggestions = []

            # 1. Identify potential adaptations
            potential_adaptations = self._identify_adaptations(chapter_urdu)
            suggestions.extend(potential_adaptations)

            # 2. Adapt examples
            adapted_examples = self._adapt_examples(chapter_urdu)
            suggestions.extend(adapted_examples)

            # 3. Adapt explanations
            adapted_explanations = self._adapt_explanations(chapter_urdu)
            suggestions.extend(adapted_explanations)

            # 4. Check for cultural sensitivities
            sensitivity_issues = self._check_cultural_sensitivity(chapter_urdu)
            if sensitivity_issues:
                logger.warning(f"Sensitivity issues found: {len(sensitivity_issues)}")

            # 5. Apply high-confidence suggestions automatically
            adapted_content = chapter_urdu
            applied_count = 0

            for suggestion in suggestions:
                if suggestion.confidence >= 0.9:
                    adapted_content = adapted_content.replace(
                        suggestion.original,
                        suggestion.suggested
                    )
                    applied_count += 1

            result = {
                "status": "adapted",
                "adapted_content": adapted_content,
                "suggestions": [
                    {
                        "original": s.original,
                        "suggested": s.suggested,
                        "type": s.adaptation_type.value,
                        "rationale": s.rationale,
                        "confidence": s.confidence
                    }
                    for s in suggestions if s.confidence < 0.9
                ],
                "applied_count": applied_count,
                "suggested_count": len([s for s in suggestions if s.confidence < 0.9]),
                "sensitivity_issues": sensitivity_issues
            }

            logger.info(
                f"Adaptation complete: {applied_count} auto-applied, "
                f"{len([s for s in suggestions if s.confidence < 0.9])} suggested"
            )

            return result

        except Exception as e:
            logger.error(f"Cultural adaptation failed: {e}")
            raise

    def _identify_adaptations(self, content: str) -> List[AdaptationSuggestion]:
        """Identify potential cultural adaptations.

        Args:
            content: Content to adapt

        Returns:
            List of adaptation suggestions
        """
        suggestions = []

        # Check cultural mappings
        for western, urdu_equivalent in self.cultural_mappings.items():
            # Case-insensitive search
            pattern = re.compile(re.escape(western), re.IGNORECASE)
            matches = pattern.finditer(content)

            for match in matches:
                suggestion = AdaptationSuggestion(
                    original=match.group(0),
                    suggested=urdu_equivalent,
                    adaptation_type=AdaptationType.REFERENCE,
                    rationale=f"Replace Western reference with local equivalent",
                    confidence=0.85
                )
                suggestions.append(suggestion)

        return suggestions

    def _adapt_examples(self, content: str) -> List[AdaptationSuggestion]:
        """Adapt examples to Urdu context.

        Args:
            content: Content containing examples

        Returns:
            List of adaptation suggestions
        """
        suggestions = []

        # Look for example patterns
        example_patterns = [
            r"For example[,:]\s+",
            r"Example[:\s]+",
            r"مثال[:\s]+",
            r"مثال کے طور پر[:\s]+",
        ]

        for pattern in example_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)

            for match in matches:
                # Extract context around example
                start = max(0, match.start() - 100)
                end = min(len(content), match.end() + 200)
                context = content[start:end]

                # Check if this is a Western example
                if any(western in context for western in self.cultural_mappings.keys()):
                    suggestion = AdaptationSuggestion(
                        original=context.strip(),
                        suggested=self._localize_example(context),
                        adaptation_type=AdaptationType.EXAMPLE,
                        rationale="Adapt example to local context",
                        confidence=0.75
                    )
                    suggestions.append(suggestion)

        return suggestions

    def _localize_example(self, example_text: str) -> str:
        """Localize an example to Urdu context.

        Args:
            example_text: Example text to localize

        Returns:
            Localized example
        """
        localized = example_text

        for western, urdu in self.cultural_mappings.items():
            localized = re.sub(
                re.escape(western),
                urdu,
                localized,
                flags=re.IGNORECASE
            )

        return localized

    def _adapt_explanations(self, content: str) -> List[AdaptationSuggestion]:
        """Adapt explanations to Urdu audience style.

        Args:
            content: Content with explanations

        Returns:
            List of adaptation suggestions
        """
        suggestions = []

        # Look for overly technical or culturally specific explanations
        # Identify patterns that need simplification or cultural adaptation

        # Western idiom patterns
        for idiom, translation in self.idiom_mappings.items():
            if idiom.lower() in content.lower():
                suggestion = AdaptationSuggestion(
                    original=idiom,
                    suggested=translation,
                    adaptation_type=AdaptationType.IDIOM,
                    rationale="Replace Western idiom with Urdu equivalent",
                    confidence=0.8
                )
                suggestions.append(suggestion)

        # Metaphor patterns
        for metaphor, urdu_equivalent in self.metaphor_mappings.items():
            if metaphor.lower() in content.lower():
                suggestion = AdaptationSuggestion(
                    original=metaphor,
                    suggested=urdu_equivalent,
                    adaptation_type=AdaptationType.METAPHOR,
                    rationale="Replace Western metaphor with culturally relevant one",
                    confidence=0.75
                )
                suggestions.append(suggestion)

        return suggestions

    def _check_cultural_sensitivity(self, content: str) -> List[str]:
        """Check for cultural sensitivity issues.

        Args:
            content: Content to check

        Returns:
            List of potential sensitivity issues
        """
        issues = []

        # Sensitive topics or potentially offensive content
        sensitive_patterns = [
            r"pork|alcohol|wine|beer",  # Religious sensitivity
            r"non-Muslim|infidel",  # Could be offensive
            r"terrorist|terrorism",  # Sensitive political term
            r"Western.*superior|superior.*Western",  # Cultural superiority
        ]

        for pattern in sensitive_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                issues.append(f"Potential sensitivity: {pattern}")

        return issues

    def get_adaptation_guidelines(self) -> Dict[str, Any]:
        """Get guidelines for cultural adaptation.

        Returns:
            Guidelines dictionary
        """
        return {
            "cultural_references": {
                "description": "Replace Western references with local Pakistani/Urdu equivalents",
                "examples": {
                    "western": list(self.cultural_mappings.keys())[:5],
                    "urdu": list(self.cultural_mappings.values())[:5]
                }
            },
            "metaphors": {
                "description": "Use culturally relevant metaphors",
                "examples": {
                    "avoid": list(self.metaphor_mappings.keys())[:3],
                    "use_instead": list(self.metaphor_mappings.values())[:3]
                }
            },
            "idioms": {
                "description": "Translate or replace Western idioms with Urdu equivalents",
                "count": len(self.idiom_mappings)
            },
            "educational_context": {
                "description": "Use local educational context and examples",
                "tips": [
                    "Reference local universities and schools",
                    "Use examples from Pakistani culture and society",
                    "Adapt measurement units to local preferences",
                    "Use culturally appropriate analogies"
                ]
            },
            "sensitivity": {
                "description": "Avoid culturally sensitive or offensive content",
                "areas": [
                    "Religious references",
                    "Political statements",
                    "Gender roles and stereotypes",
                    "Economic disparities"
                ]
            }
        }

    def generate_adaptation_report(
        self,
        adaptation_result: Dict[str, Any]
    ) -> str:
        """Generate human-readable adaptation report.

        Args:
            adaptation_result: Result from adapt_chapter_content

        Returns:
            Formatted report string
        """
        lines = [
            "Cultural Adaptation Report",
            "=" * 50,
            f"Status: {adaptation_result.get('status', 'unknown')}",
            f"Applied Adaptations: {adaptation_result.get('applied_count', 0)}",
            f"Suggested Adaptations: {adaptation_result.get('suggested_count', 0)}",
            ""
        ]

        if adaptation_result.get('suggestions'):
            lines.append("Suggested Adaptations:")
            for i, suggestion in enumerate(adaptation_result['suggestions'][:10], 1):
                lines.append(f"  {i}. [{suggestion['type']}] ({suggestion['confidence']:.0%})")
                lines.append(f"     Original: {suggestion['original'][:50]}")
                lines.append(f"     Suggested: {suggestion['suggested'][:50]}")
                lines.append(f"     Rationale: {suggestion['rationale']}")
                lines.append("")

        if adaptation_result.get('sensitivity_issues'):
            lines.append("⚠ Sensitivity Issues to Review:")
            for issue in adaptation_result['sensitivity_issues']:
                lines.append(f"  - {issue}")
            lines.append("")

        lines.append("Recommendations:")
        lines.append("  - Review suggested adaptations before applying")
        lines.append("  - Verify cultural accuracy with local experts")
        lines.append("  - Test with target audience if possible")

        return "\n".join(lines)
