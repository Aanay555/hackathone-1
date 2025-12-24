"""RTL (Right-to-Left) text validation for Urdu content.

Validates:
- UTF-8 encoding correctness
- RTL character presence and correctness
- Typography and diacritics
- Mixed LTR/RTL compatibility
- Proper bidirectional text handling
"""

import logging
import re
import unicodedata
from typing import Dict, List, Tuple, Any
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class CharacterDirection(str, Enum):
    """Unicode bidirectional character categories."""
    RTL = "RTL"  # Right-to-Left
    LTR = "LTR"  # Left-to-Right
    NEUTRAL = "NEUTRAL"  # Neutral
    WEAK = "WEAK"  # Weak directionality


@dataclass
class ValidationResult:
    """Result of RTL validation."""
    is_valid: bool
    encoding_valid: bool
    rtl_content_valid: bool
    typography_valid: bool
    bidi_valid: bool
    errors: List[str]
    warnings: List[str]
    stats: Dict[str, Any]


class RTLValidator:
    """Validator for right-to-left text, particularly Urdu."""

    # Urdu character ranges
    URDU_RANGE = (0x0600, 0x06FF)  # Arabic block (includes Urdu)
    URDU_EXTENDED_RANGE = (0x0750, 0x077F)  # Arabic Extended-A

    # RTL characters for Urdu
    URDU_LETTERS = set(
        '\u0627\u0628\u067E\u062A\u062B\u062C\u062D\u062E\u062F'  # ا ب پ ت ث ج ح خ د
        '\u0630\u0631\u0632\u0698\u0633\u0634\u0635\u0636\u0637\u0638'  # ذ ر ز ژ س ش ص ض ط ظ
        '\u0639\u063A\u0641\u0642\u0644\u0645\u0646\u06BA\u0648\u06C1'  # ع غ ف ق ل م ن ں و ہ
        '\u06C2\u06C3\u06C4\u06C5\u06C6\u06C7\u06C8\u06C9\u06CA\u06CB'  # ۂ ۃ ۄ ۅ ۆ ۇ ۈ ۉ ۊ ۋ
        '\u06CC\u064A'  # ی ي
    )

    # Common Urdu diacritics
    URDU_DIACRITICS = set(
        '\u064B\u064C\u064D\u064E\u064F\u0650\u0651\u0652'  # Fathatan to Sukun
        '\u0653\u0654\u0655\u0656\u0657\u0658'  # Additional diacritics
    )

    # Arabic numbers (used in Urdu)
    ARABIC_NUMERALS = set('\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669')

    # Common punctuation in Urdu
    URDU_PUNCTUATION = set('۔؟،؛:')

    # Bidirectional format characters
    BIDI_CONTROLS = set('\u200E\u200F\u202A\u202B\u202C\u202D\u202E')

    def __init__(self):
        """Initialize RTL validator."""
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def validate(self, text: str, strict: bool = False) -> ValidationResult:
        """Validate RTL text (Urdu) for correctness and compatibility.

        Args:
            text: Text to validate
            strict: Strict validation mode

        Returns:
            ValidationResult with detailed analysis
        """
        self.errors = []
        self.warnings = []

        encoding_valid = self._validate_encoding(text)
        rtl_valid = self._validate_rtl_content(text)
        typography_valid = self._validate_typography(text)
        bidi_valid = self._validate_bidi_structure(text)

        stats = self._analyze_text(text)

        is_valid = encoding_valid and rtl_valid and bidi_valid
        if strict:
            is_valid = is_valid and typography_valid

        result = ValidationResult(
            is_valid=is_valid,
            encoding_valid=encoding_valid,
            rtl_content_valid=rtl_valid,
            typography_valid=typography_valid,
            bidi_valid=bidi_valid,
            errors=self.errors,
            warnings=self.warnings,
            stats=stats
        )

        return result

    def _validate_encoding(self, text: str) -> bool:
        """Validate UTF-8 encoding.

        Args:
            text: Text to validate

        Returns:
            True if encoding is valid
        """
        try:
            # Try to encode and decode
            text.encode('utf-8')
            text.encode('utf-16')

            # Check for null bytes
            if '\x00' in text:
                self.errors.append("Text contains null bytes")
                return False

            # Check for invalid surrogates
            if any(0xD800 <= ord(c) <= 0xDFFF for c in text):
                self.errors.append("Text contains invalid Unicode surrogates")
                return False

            return True

        except (UnicodeEncodeError, UnicodeDecodeError) as e:
            self.errors.append(f"Encoding error: {str(e)}")
            return False

    def _validate_rtl_content(self, text: str) -> bool:
        """Validate RTL character presence and correctness.

        Args:
            text: Text to validate

        Returns:
            True if RTL content is valid
        """
        has_rtl_chars = False
        rtl_chars = []
        non_urdu_rtl = []

        for i, char in enumerate(text):
            char_code = ord(char)

            # Check if character is RTL
            if self._is_rtl_char(char):
                has_rtl_chars = True
                rtl_chars.append((i, char))

                # Check if it's valid Urdu character
                if not self._is_valid_urdu_char(char):
                    non_urdu_rtl.append((i, char, char_code))

        # Warnings for non-Urdu RTL characters
        if non_urdu_rtl:
            for i, char, code in non_urdu_rtl:
                self.warnings.append(
                    f"Non-Urdu RTL character at position {i}: "
                    f"U+{code:04X} '{char}'"
                )

        # If no RTL characters, this might not be Urdu text
        if not has_rtl_chars:
            self.warnings.append("No RTL characters detected in text")
            return False

        return True

    def _validate_typography(self, text: str) -> bool:
        """Validate typography and diacritics.

        Args:
            text: Text to validate

        Returns:
            True if typography is valid
        """
        issues = []

        # Check for proper diacritic usage
        for i, char in enumerate(text):
            if char in self.URDU_DIACRITICS:
                # Diacritic should follow a letter
                if i == 0 or text[i-1] not in self.URDU_LETTERS:
                    issues.append(
                        f"Diacritic at position {i} not following a letter"
                    )

        # Check for spacing issues (avoid multiple consecutive spaces)
        if '  ' in text:
            self.warnings.append("Multiple consecutive spaces detected")

        # Check for proper use of numbers
        # Urdu can use Arabic numerals or regular numerals
        has_arabic_numerals = any(c in self.ARABIC_NUMERALS for c in text)
        has_regular_numerals = any(c.isdigit() for c in text)

        if has_arabic_numerals and has_regular_numerals:
            self.warnings.append(
                "Text mixes Arabic numerals and regular numerals"
            )

        return len(issues) == 0

    def _validate_bidi_structure(self, text: str) -> bool:
        """Validate bidirectional text structure.

        Args:
            text: Text to validate

        Returns:
            True if bidi structure is valid
        """
        # Track direction changes
        direction_changes = []
        current_direction = None

        for i, char in enumerate(text):
            if char.isspace():
                continue

            char_direction = self._get_character_direction(char)

            if current_direction is None:
                current_direction = char_direction
            elif char_direction != current_direction and char_direction != CharacterDirection.NEUTRAL:
                if current_direction != CharacterDirection.NEUTRAL:
                    direction_changes.append((i, current_direction, char_direction))
                current_direction = char_direction

        # Some direction changes are acceptable (mixing English words in Urdu)
        # But too many might indicate encoding issues
        if len(direction_changes) > len(text) * 0.3:
            self.warnings.append(
                f"High number of direction changes: {len(direction_changes)}"
            )

        # Check for proper use of bidi control characters
        has_bidi_controls = any(c in self.BIDI_CONTROLS for c in text)
        if has_bidi_controls:
            logger.debug("Text uses bidi control characters")

        return True

    def _is_rtl_char(self, char: str) -> bool:
        """Check if character is RTL.

        Args:
            char: Character to check

        Returns:
            True if character is RTL
        """
        code = ord(char)

        # Arabic block
        if 0x0600 <= code <= 0x06FF:
            return True

        # Arabic Extended-A
        if 0x0750 <= code <= 0x077F:
            return True

        # Arabic Supplement
        if 0x0750 <= code <= 0x077F:
            return True

        return False

    def _is_valid_urdu_char(self, char: str) -> bool:
        """Check if character is valid for Urdu text.

        Args:
            char: Character to check

        Returns:
            True if character is valid Urdu
        """
        # Check if it's Urdu letter
        if char in self.URDU_LETTERS:
            return True

        # Check if it's Urdu diacritic
        if char in self.URDU_DIACRITICS:
            return True

        # Check if it's Arabic numeral
        if char in self.ARABIC_NUMERALS:
            return True

        # Check if it's Urdu punctuation
        if char in self.URDU_PUNCTUATION:
            return True

        # Check if it's regular space or punctuation
        if char.isspace() or char in '.,;:-()[]{}!?"\'"':
            return True

        # Check if it's regular numeral
        if char.isdigit():
            return True

        return False

    def _get_character_direction(self, char: str) -> CharacterDirection:
        """Get bidirectional direction of character.

        Args:
            char: Character to check

        Returns:
            CharacterDirection enum value
        """
        code = ord(char)

        # RTL characters
        if self._is_rtl_char(char):
            return CharacterDirection.RTL

        # LTR characters (Latin)
        if code < 0x0600 or (code > 0x06FF and code < 0x0750):
            if chr(code).isalpha() or chr(code).isdigit():
                return CharacterDirection.LTR

        # Neutral
        return CharacterDirection.NEUTRAL

    def _analyze_text(self, text: str) -> Dict[str, Any]:
        """Analyze text for statistics.

        Args:
            text: Text to analyze

        Returns:
            Dictionary with analysis statistics
        """
        stats = {
            "total_characters": len(text),
            "urdu_letters": 0,
            "arabic_numerals": 0,
            "regular_numerals": 0,
            "diacritics": 0,
            "punctuation": 0,
            "spaces": 0,
            "rtl_percentage": 0.0,
            "ltr_percentage": 0.0,
            "neutral_percentage": 0.0,
            "bidi_controls": 0
        }

        rtl_count = 0
        ltr_count = 0
        neutral_count = 0

        for char in text:
            if char in self.URDU_LETTERS:
                stats["urdu_letters"] += 1
            elif char in self.ARABIC_NUMERALS:
                stats["arabic_numerals"] += 1
            elif char.isdigit():
                stats["regular_numerals"] += 1
            elif char in self.URDU_DIACRITICS:
                stats["diacritics"] += 1
            elif char in self.URDU_PUNCTUATION:
                stats["punctuation"] += 1
            elif char.isspace():
                stats["spaces"] += 1
            elif char in self.BIDI_CONTROLS:
                stats["bidi_controls"] += 1

            direction = self._get_character_direction(char)
            if direction == CharacterDirection.RTL:
                rtl_count += 1
            elif direction == CharacterDirection.LTR:
                ltr_count += 1
            else:
                neutral_count += 1

        total = rtl_count + ltr_count + neutral_count
        if total > 0:
            stats["rtl_percentage"] = (rtl_count / total) * 100
            stats["ltr_percentage"] = (ltr_count / total) * 100
            stats["neutral_percentage"] = (neutral_count / total) * 100

        return stats

    def get_validation_report(self, validation_result: ValidationResult) -> str:
        """Get human-readable validation report.

        Args:
            validation_result: ValidationResult object

        Returns:
            Formatted report string
        """
        lines = [
            "RTL Text Validation Report",
            "=" * 50,
            f"Overall Valid: {'✓ Yes' if validation_result.is_valid else '✗ No'}",
            "",
            "Component Validation:",
            f"  - Encoding: {'✓ Valid' if validation_result.encoding_valid else '✗ Invalid'}",
            f"  - RTL Content: {'✓ Valid' if validation_result.rtl_content_valid else '✗ Invalid'}",
            f"  - Typography: {'✓ Valid' if validation_result.typography_valid else '✗ Invalid'}",
            f"  - Bidirectional: {'✓ Valid' if validation_result.bidi_valid else '✗ Invalid'}",
            ""
        ]

        if validation_result.errors:
            lines.append("Errors:")
            for error in validation_result.errors:
                lines.append(f"  ✗ {error}")
            lines.append("")

        if validation_result.warnings:
            lines.append("Warnings:")
            for warning in validation_result.warnings:
                lines.append(f"  ⚠ {warning}")
            lines.append("")

        lines.append("Statistics:")
        stats = validation_result.stats
        lines.append(f"  - Total Characters: {stats.get('total_characters', 0)}")
        lines.append(f"  - Urdu Letters: {stats.get('urdu_letters', 0)}")
        lines.append(f"  - Diacritics: {stats.get('diacritics', 0)}")
        lines.append(f"  - RTL Content: {stats.get('rtl_percentage', 0):.1f}%")
        lines.append(f"  - LTR Content: {stats.get('ltr_percentage', 0):.1f}%")

        return "\n".join(lines)
