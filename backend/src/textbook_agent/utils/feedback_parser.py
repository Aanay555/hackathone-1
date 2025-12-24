"""Natural language feedback parser for chapter refinement (T049).

Parses user feedback to identify targeted improvements:
- Expand sections (add more detail)
- Add new content (examples, diagrams, tables)
- Simplify explanations
- Change tone/style
- Fix specific issues
"""

import re
import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class FeedbackType(str, Enum):
    """Types of feedback actions."""
    EXPAND = "expand"           # Add more detail
    ADD = "add"                 # Add new content
    SIMPLIFY = "simplify"       # Make easier to understand
    CHANGE_TONE = "change_tone" # Adjust writing style
    FIX = "fix"                 # Correct an issue
    REMOVE = "remove"           # Delete content
    CLARIFY = "clarify"         # Make clearer
    RESTRUCTURE = "restructure" # Reorganize
    REWRITE = "rewrite"         # Complete rewrite
    ENHANCE = "enhance"         # General improvement


class ContentType(str, Enum):
    """Types of content to target."""
    SECTION = "section"         # Entire section
    PARAGRAPH = "paragraph"     # Single paragraph
    SENTENCE = "sentence"       # Single sentence
    DEFINITION = "definition"   # Term definition
    EXAMPLE = "example"         # Example content
    CODE = "code"               # Code block
    DIAGRAM = "diagram"         # Visual diagram
    TABLE = "table"             # Data table
    CALLOUT = "callout"         # Tip/warning/note
    REFERENCE = "reference"     # Citation/reference


@dataclass
class ParsedFeedback:
    """Represents a single parsed feedback item."""
    action: FeedbackType
    target_type: ContentType
    target_name: str           # Section/content name or pattern
    details: str               # Specific instructions
    reasoning: Optional[str] = None
    priority: int = 5          # 1-10, higher = more important
    scope: Optional[str] = None  # chapter, section, phrase

    def __str__(self) -> str:
        return f"{self.action.value} {self.target_type.value}: {self.target_name} - {self.details}"


@dataclass
class FeedbackAnalysis:
    """Analysis of all parsed feedback."""
    items: List[ParsedFeedback]
    raw_feedback: str
    confidence_score: float  # 0-1, how well we understood
    ambiguities: List[str]   # Unclear parts

    def __len__(self) -> int:
        return len(self.items)

    def by_action(self, action: FeedbackType) -> List[ParsedFeedback]:
        """Get all feedback of a specific action type."""
        return [f for f in self.items if f.action == action]

    def by_target_type(self, target_type: ContentType) -> List[ParsedFeedback]:
        """Get all feedback targeting a specific content type."""
        return [f for f in self.items if f.target_type == target_type]


class FeedbackParser:
    """Parse natural language feedback for chapter refinement."""

    # Regex patterns for feedback extraction
    PATTERNS = {
        "expand": r"(?:expand|add more detail|elaborate on|provide more information about)\s+(?:on\s+)?(?:the\s+)?(.+?)(?:\s+(?:because|since|to|for)|$)",
        "add": r"(?:add|include|incorporate)\s+(?:a\s+)?(?:(?:new|more)\s+)?(.+?)\s+(?:about|on|to|in|discussing)\s+(?:the\s+)?(.+?)(?:\s+(?:because|since)|$)",
        "simplify": r"(?:simplify|make simpler|clarify|make clearer)\s+(?:the\s+)?(.+?)(?:\s+(?:because|since|it's too|it seems)|$)",
        "fix": r"(?:fix|correct|address|resolve)\s+(?:the\s+)?(?:issue\s+)?(?:with\s+)?(.+?)(?:\s+(?:because|since|which|where)|$)",
        "remove": r"(?:remove|delete|cut|eliminate)\s+(?:the\s+)?(.+?)(?:\s+(?:because|since|as|it|which)|$)",
        "clarify": r"(?:clarify|explain better|make clearer)\s+(?:what|how|why|the)?\s*(?:you mean by\s+)?(.+?)(?:\s+(?:in the context of|regarding|because|since)|$)",
        "change_tone": r"(?:change tone|adjust tone|make it more|change the tone to|tone should be)\s+(?:more\s+)?(.+?)(?:\s+(?:instead of|rather than|in|for)|$)",
        "rewrite": r"(?:rewrite|rephrase|restate)\s+(?:the\s+)?(.+?)(?:\s+(?:as|because|to|so that|since)|$)",
        "enhance": r"(?:enhance|improve|strengthen|boost)\s+(?:the\s+)?(.+?)(?:\s+(?:by adding|with|to make|so that)|$)",
    }

    # Common target patterns
    TARGET_PATTERNS = {
        "section": r"(?:section|chapter|part|segment)\s+(?:on\s+)?[\"']?([^\"']+?)[\"']?(?:\s|$)",
        "paragraph": r"(?:paragraph|para|the paragraph)\s+(?:about|discussing|covering)\s+(?:the\s+)?([^,]+?)(?:,|$)",
        "example": r"(?:example|case study|use case)\s+(?:of|about|for|showing)\s+(?:the\s+)?([^,]+?)(?:,|$)",
        "code": r"(?:code|code example|code block|snippet)\s+(?:showing|for|about|demonstrating)\s+([^,]+?)(?:,|$)",
    }

    def __init__(self):
        """Initialize feedback parser."""
        self.compiled_patterns = {
            k: re.compile(v, re.IGNORECASE)
            for k, v in self.PATTERNS.items()
        }
        self.compiled_targets = {
            k: re.compile(v, re.IGNORECASE)
            for k, v in self.TARGET_PATTERNS.items()
        }

    def parse(self, feedback: str) -> FeedbackAnalysis:
        """Parse natural language feedback.

        Args:
            feedback: User's feedback text

        Returns:
            FeedbackAnalysis with parsed items
        """
        items: List[ParsedFeedback] = []
        ambiguities: List[str] = []
        confidence_score = 1.0

        # Split feedback into sentences
        sentences = self._split_sentences(feedback)

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            # Try to match against patterns
            parsed_item = self._parse_sentence(sentence)

            if parsed_item:
                items.append(parsed_item)
            else:
                # Couldn't parse this sentence
                ambiguities.append(sentence)
                confidence_score *= 0.9  # Reduce confidence

        # Adjust confidence based on ambiguities
        if ambiguities:
            confidence_score = max(0.1, 1.0 - (len(ambiguities) / max(len(sentences), 1) * 0.5))

        return FeedbackAnalysis(
            items=items,
            raw_feedback=feedback,
            confidence_score=confidence_score,
            ambiguities=ambiguities
        )

    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        # Simple sentence splitting on . ! ?
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]

    def _parse_sentence(self, sentence: str) -> Optional[ParsedFeedback]:
        """Parse a single sentence into feedback.

        Args:
            sentence: Single sentence of feedback

        Returns:
            ParsedFeedback if parseable, None otherwise
        """
        # Try each action pattern
        for action_name, pattern in self.compiled_patterns.items():
            match = pattern.search(sentence)
            if match:
                # Extract target information
                target_type, target_name = self._extract_target(sentence, match)

                # Extract additional details
                details = self._extract_details(sentence, action_name, match)

                return ParsedFeedback(
                    action=FeedbackType(action_name),
                    target_type=target_type,
                    target_name=target_name,
                    details=details,
                    priority=self._calculate_priority(sentence),
                    scope=self._extract_scope(sentence)
                )

        return None

    def _extract_target(self, sentence: str, action_match) -> Tuple[ContentType, str]:
        """Extract target content type and name.

        Args:
            sentence: The feedback sentence
            action_match: Regex match object for the action

        Returns:
            Tuple of (ContentType, target_name)
        """
        # Default to section if not specified
        target_type = ContentType.SECTION
        target_name = "entire chapter"

        # Try to match specific target patterns
        for target_key, target_pattern in self.compiled_targets.items():
            match = target_pattern.search(sentence)
            if match:
                target_name = match.group(1).strip()
                if target_key == "section":
                    target_type = ContentType.SECTION
                elif target_key == "paragraph":
                    target_type = ContentType.PARAGRAPH
                elif target_key == "example":
                    target_type = ContentType.EXAMPLE
                elif target_key == "code":
                    target_type = ContentType.CODE
                break

        # Check for content type keywords
        if "diagram" in sentence.lower():
            target_type = ContentType.DIAGRAM
        elif "table" in sentence.lower():
            target_type = ContentType.TABLE
        elif "tip" in sentence.lower() or "warning" in sentence.lower():
            target_type = ContentType.CALLOUT
        elif "code" in sentence.lower():
            target_type = ContentType.CODE
        elif "example" in sentence.lower():
            target_type = ContentType.EXAMPLE
        elif "definition" in sentence.lower() or "define" in sentence.lower():
            target_type = ContentType.DEFINITION

        return target_type, target_name

    def _extract_details(self, sentence: str, action: str, match) -> str:
        """Extract detailed instructions from feedback.

        Args:
            sentence: The feedback sentence
            action: Action type
            match: Regex match object

        Returns:
            Detailed instruction string
        """
        # Get the captured group which has the main detail
        if match.groups():
            detail = match.group(1)
        else:
            detail = ""

        # Look for additional context (because, since, to, for)
        reason_pattern = r"(?:because|since|to|for|as|so that)\s+(.+?)(?:[.!?]|$)"
        reason_match = re.search(reason_pattern, sentence, re.IGNORECASE)

        if reason_match:
            detail = f"{detail} - {reason_match.group(1)}"

        return detail.strip()

    def _calculate_priority(self, sentence: str) -> int:
        """Calculate priority of feedback (1-10).

        Args:
            sentence: The feedback sentence

        Returns:
            Priority score 1-10
        """
        priority = 5  # Default middle priority

        # Increase priority for urgent language
        urgent_words = ["critical", "important", "must", "urgent", "immediately", "asap"]
        for word in urgent_words:
            if word in sentence.lower():
                priority = min(10, priority + 2)

        # Decrease priority for optional language
        optional_words = ["maybe", "might", "could", "consider", "optional"]
        for word in optional_words:
            if word in sentence.lower():
                priority = max(1, priority - 2)

        return priority

    def _extract_scope(self, sentence: str) -> Optional[str]:
        """Extract scope of feedback.

        Args:
            sentence: The feedback sentence

        Returns:
            Scope: "chapter", "section", or None
        """
        if "chapter" in sentence.lower():
            return "chapter"
        elif "section" in sentence.lower():
            return "section"
        elif "entire" in sentence.lower():
            return "chapter"
        elif "all" in sentence.lower():
            return "chapter"

        return None

    def batch_parse(self, feedback_list: List[str]) -> Dict[str, FeedbackAnalysis]:
        """Parse multiple feedback items.

        Args:
            feedback_list: List of feedback strings

        Returns:
            Dict mapping feedback to analysis
        """
        return {
            feedback: self.parse(feedback)
            for feedback in feedback_list
        }

    def merge_analyses(self, analyses: List[FeedbackAnalysis]) -> FeedbackAnalysis:
        """Merge multiple feedback analyses.

        Args:
            analyses: List of FeedbackAnalysis objects

        Returns:
            Combined FeedbackAnalysis
        """
        merged_items = []
        merged_ambiguities = []

        for analysis in analyses:
            merged_items.extend(analysis.items)
            merged_ambiguities.extend(analysis.ambiguities)

        # Average confidence
        avg_confidence = (
            sum(a.confidence_score for a in analyses) / len(analyses)
            if analyses else 0.0
        )

        return FeedbackAnalysis(
            items=merged_items,
            raw_feedback="\n".join(a.raw_feedback for a in analyses),
            confidence_score=avg_confidence,
            ambiguities=merged_ambiguities
        )

    def prioritize_feedback(self, analysis: FeedbackAnalysis) -> List[ParsedFeedback]:
        """Return feedback sorted by priority.

        Args:
            analysis: FeedbackAnalysis with parsed items

        Returns:
            Sorted list of ParsedFeedback (highest priority first)
        """
        return sorted(analysis.items, key=lambda x: x.priority, reverse=True)

    def group_by_section(self, analysis: FeedbackAnalysis) -> Dict[str, List[ParsedFeedback]]:
        """Group feedback by target section.

        Args:
            analysis: FeedbackAnalysis with parsed items

        Returns:
            Dict mapping section names to feedback items
        """
        grouped: Dict[str, List[ParsedFeedback]] = {}

        for item in analysis.items:
            section = item.target_name
            if section not in grouped:
                grouped[section] = []
            grouped[section].append(item)

        return grouped


# Convenience functions
def parse_feedback(feedback: str) -> FeedbackAnalysis:
    """Parse feedback using default parser."""
    parser = FeedbackParser()
    return parser.parse(feedback)


def parse_feedback_batch(feedback_list: List[str]) -> Dict[str, FeedbackAnalysis]:
    """Parse multiple feedback items."""
    parser = FeedbackParser()
    return parser.batch_parse(feedback_list)
