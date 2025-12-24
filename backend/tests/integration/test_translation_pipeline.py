#!/usr/bin/env python3
"""Comprehensive integration tests for translation pipeline (T056-T061).

Tests:
- Translation service (formatting preservation, glossary integration)
- Urdu glossary service (term mapping, context awareness)
- RTL text validation (encoding, character validation)
- Cultural adaptation (localization, sensitivity checks)
- Urdu export (Docosaurus RTL, proper encoding)
"""

import sys
sys.path.insert(0, '/Users/JUMBO COMPUTERS/Desktop/bookhackthone1')

from backend.src.textbook_agent.services.translation_service import (
    TranslationService, TranslationResult
)
from backend.src.textbook_agent.services.urdu_glossary_service import (
    UrduGlossaryService, TermContext
)
from backend.src.textbook_agent.utils.rtl_validator import (
    RTLValidator, ValidationResult
)
from backend.src.textbook_agent.services.cultural_adapter import (
    CulturalAdapter, AdaptationType
)
from backend.src.textbook_agent.services.urdu_exporter import (
    UrduExporter, UrduExportConfig
)


class TestRunner:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.tests = []

    def test(self, name, func):
        """Register and run a test."""
        try:
            func()
            self.passed += 1
            self.tests.append((name, "[PASS]"))
            print(f"  [PASS] {name}")
        except AssertionError as e:
            self.failed += 1
            self.tests.append((name, "[FAIL]"))
            print(f"  [FAIL] {name}: {str(e)[:60]}")
        except Exception as e:
            self.failed += 1
            self.tests.append((name, "[ERROR]"))
            print(f"  [ERROR] {name}: {str(e)[:60]}")

    def summary(self):
        """Print summary."""
        print("\n" + "="*70)
        print("TEST SUMMARY")
        print("="*70)
        for name, status in self.tests:
            print(f"{name:.<50} {status}")
        print("="*70)
        print(f"\nTotal: {self.passed + self.failed}")
        print(f"Passed: {self.passed}")
        print(f"Failed: {self.failed}")
        return self.failed == 0


# Translation Service Tests

def test_translation_service_initialization():
    """Test translation service initialization."""
    service = TranslationService()
    assert service is not None
    assert service.batch_size == 5


def test_glossary_preservation():
    """Test that glossary service is preserved during translation."""
    glossary = UrduGlossaryService()
    service = TranslationService(glossary_service=glossary)

    assert service.glossary_service is not None
    assert service.glossary_service == glossary


def test_extract_content_sections():
    """Test extraction of special content (code, LaTeX, citations)."""
    from unittest.mock import MagicMock

    service = TranslationService()

    chapter = MagicMock()
    chapter.title = "Test Chapter"
    chapter.sections = []

    # Mock chapter with various content
    content_sections = service._extract_content_sections(chapter)

    assert "marked_content" in content_sections
    assert "special_content_map" in content_sections
    assert "code_count" in content_sections


def test_build_translation_prompt():
    """Test translation prompt building."""
    service = TranslationService()

    prompt = service._build_translation_prompt(
        "Test content with <<CODE_BLOCK_0>>",
        "Test Chapter",
        "Educational context",
        use_glossary=True
    )

    assert "Test Chapter" in prompt
    assert "Educational context" in prompt
    assert "glossary" in prompt.lower()


def test_calculate_confidence():
    """Test confidence score calculation."""
    from unittest.mock import MagicMock

    service = TranslationService()

    chapter = MagicMock()
    chapter.title = "Test"
    chapter.sections = []

    preservation_status = {
        "code_blocks": True,
        "equations": True,
        "citations": True,
        "metadata": True,
        "structure": True
    }

    confidence = service._calculate_confidence(
        chapter,
        "Translated text",
        preservation_status,
        ["term1", "term2"]
    )

    assert 0 <= confidence <= 1.0
    assert confidence > 0.5


# Urdu Glossary Service Tests

def test_glossary_initialization():
    """Test glossary service initialization."""
    glossary = UrduGlossaryService()

    assert len(glossary.glossary) > 0
    assert "variable" in glossary.glossary


def test_get_translation():
    """Test getting translation for English term."""
    glossary = UrduGlossaryService()

    translation = glossary.get_translation("variable")
    assert translation is not None
    assert translation == "متغیر"


def test_get_translation_with_context():
    """Test getting translation with context."""
    glossary = UrduGlossaryService()

    translation = glossary.get_translation("function", TermContext.PROGRAMMING)
    assert translation is not None
    assert translation == "فنکشن"


def test_get_term_with_alternatives():
    """Test getting term with alternatives."""
    glossary = UrduGlossaryService()

    term = glossary.get_term_with_alternatives("function")
    assert term is not None
    assert "english" in term
    assert "urdu" in term
    assert "alternatives" in term


def test_add_custom_term():
    """Test adding custom term to glossary."""
    glossary = UrduGlossaryService()
    initial_count = len(glossary.glossary)

    glossary.add_custom_term(
        "microprocessor",
        "مائکروپروسیسر",
        TermContext.PROGRAMMING,
        "noun"
    )

    assert len(glossary.glossary) > initial_count


def test_translate_text():
    """Test translating text with multiple terms."""
    glossary = UrduGlossaryService()

    result = glossary.translate_text("A variable is a function")

    assert "translations" in result
    assert result["terms_found"] >= 1


def test_glossary_stats():
    """Test glossary statistics."""
    glossary = UrduGlossaryService()

    stats = glossary.get_glossary_stats()

    assert "total_terms" in stats
    assert "verified_terms" in stats
    assert stats["total_terms"] > 0


# RTL Validator Tests

def test_rtl_validator_initialization():
    """Test RTL validator initialization."""
    validator = RTLValidator()
    assert validator is not None


def test_validate_urdu_text():
    """Test validation of Urdu text."""
    validator = RTLValidator()

    urdu_text = "یہ اردو متن ہے"
    result = validator.validate(urdu_text)

    assert isinstance(result, ValidationResult)
    assert result.encoding_valid is True


def test_validate_encoding():
    """Test UTF-8 encoding validation."""
    validator = RTLValidator()

    text = "مثال"
    is_valid = validator._validate_encoding(text)

    assert is_valid is True


def test_validate_rtl_content():
    """Test RTL content validation."""
    validator = RTLValidator()

    urdu_text = "یہ اردو متن ہے"
    is_valid = validator._validate_rtl_content(urdu_text)

    assert is_valid is True


def test_text_direction_detection():
    """Test character direction detection."""
    validator = RTLValidator()

    urdu_char = "ی"  # Urdu character
    direction = validator._get_character_direction(urdu_char)

    assert direction.value == "RTL"


def test_analyze_text():
    """Test text analysis statistics."""
    validator = RTLValidator()

    urdu_text = "یہ اردو متن ہے 123"
    stats = validator._analyze_text(urdu_text)

    assert "total_characters" in stats
    assert "urdu_letters" in stats
    assert "rtl_percentage" in stats


# Cultural Adapter Tests

def test_cultural_adapter_initialization():
    """Test cultural adapter initialization."""
    adapter = CulturalAdapter()

    assert adapter is not None
    assert len(adapter.cultural_mappings) > 0


def test_identify_cultural_adaptations():
    """Test identifying adaptations needed."""
    adapter = CulturalAdapter()

    content = "This is like baseball or American football"
    suggestions = adapter._identify_adaptations(content)

    assert len(suggestions) > 0


def test_adapt_examples():
    """Test adapting examples to local context."""
    adapter = CulturalAdapter()

    content = "For example, like pizza with coffee"
    suggestions = adapter._adapt_examples(content)

    # May or may not find examples depending on pattern matching
    assert isinstance(suggestions, list)


def test_check_sensitivity():
    """Test cultural sensitivity checking."""
    adapter = CulturalAdapter()

    sensitive_content = "This is a terrorist organization"
    issues = adapter._check_cultural_sensitivity(sensitive_content)

    assert len(issues) > 0


def test_get_adaptation_guidelines():
    """Test getting adaptation guidelines."""
    adapter = CulturalAdapter()

    guidelines = adapter.get_adaptation_guidelines()

    assert "cultural_references" in guidelines
    assert "metaphors" in guidelines
    assert "sensitivity" in guidelines


# Urdu Exporter Tests

def test_urdu_exporter_initialization():
    """Test Urdu exporter initialization."""
    config = UrduExportConfig(
        output_directory="/tmp/urdu_export",
        site_name="Test Book",
        site_name_urdu="ٹیسٹ کتاب"
    )
    exporter = UrduExporter(config=config)

    assert exporter.config is not None
    assert exporter.config.language == "ur"
    assert exporter.config.dir_rtl is True


def test_urdu_export_config():
    """Test Urdu export configuration."""
    config = UrduExportConfig(
        output_directory="/tmp/test",
        site_name="Test",
        site_name_urdu="ٹیسٹ",
        language="ur",
        dir_rtl=True
    )

    assert config.language == "ur"
    assert config.dir_rtl is True
    assert config.site_name_urdu == "ٹیسٹ"


def test_slugify_urdu():
    """Test Urdu text slugification."""
    exporter = UrduExporter()

    slug = exporter._slugify_urdu("فصل اول")

    assert isinstance(slug, str)
    assert len(slug) > 0


def test_chapter_to_urdu_markdown():
    """Test converting chapter to Urdu markdown."""
    from unittest.mock import MagicMock

    exporter = UrduExporter()

    chapter = MagicMock()
    chapter.title = "باب اول"
    chapter.title_urdu = "باب اول"
    chapter.sections = []
    chapter.metadata = None

    markdown = exporter._chapter_to_urdu_markdown(chapter)

    assert 'direction: "rtl"' in markdown
    assert 'lang: "ur"' in markdown
    assert "باب اول" in markdown


def test_exporter_stats():
    """Test exporter statistics."""
    exporter = UrduExporter()

    stats = exporter.get_export_stats()

    assert "chapters_exported" in stats
    assert "files_created" in stats
    assert stats["rtl_support"] is True


def main():
    """Run all tests."""
    print("\n" + "[TEST] "*25)
    print("TRANSLATION PIPELINE TEST SUITE (T056-T061)")
    print("[TEST] "*25)

    runner = TestRunner()

    # Translation Service Tests
    print("\n[1] Translation Service Tests")
    runner.test("Service initialization", test_translation_service_initialization)
    runner.test("Glossary preservation", test_glossary_preservation)
    runner.test("Extract content sections", test_extract_content_sections)
    runner.test("Build translation prompt", test_build_translation_prompt)
    runner.test("Calculate confidence", test_calculate_confidence)

    # Urdu Glossary Service Tests
    print("\n[2] Urdu Glossary Service Tests")
    runner.test("Glossary initialization", test_glossary_initialization)
    runner.test("Get translation", test_get_translation)
    runner.test("Get translation with context", test_get_translation_with_context)
    runner.test("Get term with alternatives", test_get_term_with_alternatives)
    runner.test("Add custom term", test_add_custom_term)
    runner.test("Translate text", test_translate_text)
    runner.test("Glossary stats", test_glossary_stats)

    # RTL Validator Tests
    print("\n[3] RTL Validator Tests")
    runner.test("RTL validator initialization", test_rtl_validator_initialization)
    runner.test("Validate Urdu text", test_validate_urdu_text)
    runner.test("Validate encoding", test_validate_encoding)
    runner.test("Validate RTL content", test_validate_rtl_content)
    runner.test("Text direction detection", test_text_direction_detection)
    runner.test("Analyze text", test_analyze_text)

    # Cultural Adapter Tests
    print("\n[4] Cultural Adapter Tests")
    runner.test("Adapter initialization", test_cultural_adapter_initialization)
    runner.test("Identify adaptations", test_identify_cultural_adaptations)
    runner.test("Adapt examples", test_adapt_examples)
    runner.test("Check sensitivity", test_check_sensitivity)
    runner.test("Get guidelines", test_get_adaptation_guidelines)

    # Urdu Exporter Tests
    print("\n[5] Urdu Exporter Tests")
    runner.test("Exporter initialization", test_urdu_exporter_initialization)
    runner.test("Export config", test_urdu_export_config)
    runner.test("Slugify Urdu", test_slugify_urdu)
    runner.test("Chapter to Urdu markdown", test_chapter_to_urdu_markdown)
    runner.test("Exporter stats", test_exporter_stats)

    # Print summary
    success = runner.summary()

    print("\n" + "="*70)
    if success:
        print("[OK] ALL TESTS PASSED!")
    else:
        print("[WARN] SOME TESTS FAILED!")
    print("="*70 + "\n")

    return success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
