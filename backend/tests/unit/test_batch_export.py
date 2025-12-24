#!/usr/bin/env python3
"""Comprehensive tests for batch operations and export services (T052-T055).

Tests:
- Batch service (generation, progress, error handling)
- Docosaurus exporter (structure, config, markdown)
- Enhanced hallucination detector (multi-factor scoring, flagging)
"""

import sys
sys.path.insert(0, '/Users/JUMBO COMPUTERS/Desktop/bookhackthone1')

from backend.src.textbook_agent.services.batch_service import (
    BatchService, BatchOperation, BatchItem, ItemStatus, BatchStatus
)
from backend.src.textbook_agent.services.docosaurus_exporter import (
    DocosaurusExporter, ExportConfig
)
from backend.src.textbook_agent.utils.hallucination_detector import (
    HallucinationDetector, HallucinationFlag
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


# Batch Service Tests

def test_batch_service_initialization():
    """Test batch service initialization."""
    from unittest.mock import MagicMock
    generator = MagicMock()
    service = BatchService(generator_service=generator, max_concurrent=5)

    assert service.generator_service is not None
    assert service.max_concurrent == 5
    assert len(service.operations) == 0


def test_create_batch():
    """Test creating a batch operation."""
    from unittest.mock import MagicMock
    import asyncio

    generator = MagicMock()
    service = BatchService(generator_service=generator)

    items_data = [
        {"title": "Chapter 1", "topic": "Introduction"},
        {"title": "Chapter 2", "topic": "Basics"},
    ]

    async def run_create_batch():
        return await service.create_batch("batch1", "Test Batch", items_data)

    batch = asyncio.run(run_create_batch())

    assert batch.id == "batch1"
    assert batch.name == "Test Batch"
    assert len(batch.items) == 2
    assert batch.status == BatchStatus.PENDING


def test_batch_item_status():
    """Test batch item status properties."""
    item = BatchItem(
        id="item1",
        title="Test Item",
        input_data={"test": "data"}
    )

    assert item.status == ItemStatus.PENDING
    assert not item.is_complete
    assert not item.is_successful

    item.status = ItemStatus.COMPLETED
    assert item.is_complete
    assert item.is_successful


def test_batch_progress_calculation():
    """Test batch progress percentage calculation."""
    batch = BatchOperation(id="b1", name="Test")

    for i in range(5):
        item = BatchItem(
            id=f"item{i}",
            title=f"Item {i}",
            input_data={}
        )
        batch.items.append(item)

    # No items complete
    assert batch.progress_percentage == 0.0

    # Complete 2 items
    batch.items[0].status = ItemStatus.COMPLETED
    batch.items[1].status = ItemStatus.COMPLETED
    assert batch.progress_percentage == 40.0

    # Complete all
    for item in batch.items[2:]:
        item.status = ItemStatus.COMPLETED
    assert batch.progress_percentage == 100.0


def test_batch_success_rate():
    """Test batch success rate calculation."""
    batch = BatchOperation(id="b1", name="Test")

    for i in range(5):
        item = BatchItem(
            id=f"item{i}",
            title=f"Item {i}",
            input_data={}
        )
        batch.items.append(item)

    # 3 succeeded, 2 failed
    batch.items[0].status = ItemStatus.COMPLETED
    batch.items[1].status = ItemStatus.COMPLETED
    batch.items[2].status = ItemStatus.COMPLETED
    batch.items[3].status = ItemStatus.FAILED
    batch.items[4].status = ItemStatus.FAILED

    assert batch.success_rate == 0.6


def test_batch_completion_summary():
    """Test batch completion summary."""
    batch = BatchOperation(id="b1", name="Test")

    for i in range(4):
        item = BatchItem(
            id=f"item{i}",
            title=f"Item {i}",
            input_data={}
        )
        batch.items.append(item)

    batch.items[0].status = ItemStatus.COMPLETED
    batch.items[1].status = ItemStatus.FAILED
    batch.items[2].status = ItemStatus.SKIPPED
    batch.items[3].status = ItemStatus.PENDING

    summary = batch.completion_summary
    assert summary["total"] == 4
    assert summary["completed"] == 1
    assert summary["failed"] == 1
    assert summary["skipped"] == 1
    assert summary["pending"] == 1


# Docosaurus Exporter Tests

def test_docosaurus_exporter_initialization():
    """Test Docosaurus exporter initialization."""
    config = ExportConfig(
        output_directory="/tmp/docosaurus",
        site_name="My Textbook"
    )
    exporter = DocosaurusExporter(config=config)

    assert exporter.config.site_name == "My Textbook"
    assert exporter.chapters_exported == 0


def test_export_config_creation():
    """Test export configuration creation."""
    config = ExportConfig(
        output_directory="./output",
        site_name="Test Book",
        site_url="https://example.com",
        language="en"
    )

    assert config.output_directory == "./output"
    assert config.site_name == "Test Book"
    assert config.site_url == "https://example.com"
    assert config.create_sidebar is True
    assert config.create_config is True


def test_exporter_dirs_structure():
    """Test exporter directory structure constants."""
    exporter = DocosaurusExporter()

    assert "docs" in exporter.DIRS
    assert "sidebars" in exporter.DIRS
    assert "docusaurus_config" in exporter.DIRS
    assert "static" in exporter.DIRS


def test_chapter_to_markdown():
    """Test converting chapter to markdown."""
    from unittest.mock import MagicMock

    exporter = DocosaurusExporter()

    # Create mock chapter
    chapter = MagicMock()
    chapter.title = "Test Chapter"
    chapter.sections = []

    # Should create markdown with title
    markdown = exporter._chapter_to_markdown(chapter)
    assert "# Test Chapter" in markdown


def test_format_callout():
    """Test formatting callout block."""
    from unittest.mock import MagicMock
    exporter = DocosaurusExporter()

    block = MagicMock()
    block.content = "This is a tip"
    block.metadata = {"callout_type": "tip"}

    formatted = exporter._format_callout(block)
    assert ":::tip" in formatted
    assert "This is a tip" in formatted


# Hallucination Detector Enhancement Tests

def test_hallucination_detector_initialization():
    """Test hallucination detector initialization."""
    detector = HallucinationDetector()
    assert detector is not None


def test_calculate_multi_factor_confidence():
    """Test multi-factor confidence calculation."""
    detector = HallucinationDetector()

    result = detector.calculate_multi_factor_confidence(
        claim="Machine learning is definitely a technology",
        context="In computer science",
        citation_presence=True
    )

    assert "overall_confidence" in result
    assert "factor_scores" in result
    assert "weights" in result
    assert 0 <= result["overall_confidence"] <= 1


def test_score_linguistic_markers():
    """Test linguistic marker scoring."""
    detector = HallucinationDetector()

    # High certainty claim
    certain_score = detector._score_linguistic_markers(
        "This is definitely true",
        ""
    )

    # Low certainty claim
    uncertain_score = detector._score_linguistic_markers(
        "This might seem possible",
        ""
    )

    assert certain_score > uncertain_score


def test_score_claim_complexity():
    """Test claim complexity scoring."""
    detector = HallucinationDetector()

    # Simple claim
    simple = detector._score_claim_complexity("The sky is blue")

    # Complex claim
    complex_claim = detector._score_claim_complexity(
        "Machine learning algorithms, particularly neural networks and "
        "deep learning systems, have demonstrated remarkable capabilities"
    )

    assert complex_claim > simple


def test_advanced_flagging_strategy():
    """Test advanced flagging strategy."""
    detector = HallucinationDetector()

    flags = [
        HallucinationFlag(
            claim="Claim 1",
            line=1,
            confidence=0.9,
            flag_type="HALLUCINATION_RISK",
            message="High risk"
        ),
        HallucinationFlag(
            claim="Claim 2",
            line=2,
            confidence=0.6,
            flag_type="UNVERIFIED",
            message="Unverified"
        ),
        HallucinationFlag(
            claim="Claim 3",
            line=3,
            confidence=0.2,
            flag_type="UNVERIFIED",
            message="Low risk"
        ),
    ]

    strategy = detector.advanced_flagging_strategy(flags)

    assert strategy["total_flags"] == 3
    assert "by_priority" in strategy
    assert strategy["summary"]["critical"] >= 0


def test_confidence_report():
    """Test comprehensive confidence report."""
    detector = HallucinationDetector()

    content = "Python is a programming language. It was created in 1991."
    report = detector.get_confidence_report(
        content=content,
        citations=["Wikipedia"]
    )

    assert "overall_confidence" in report
    assert "flags" in report
    assert "recommendations" in report
    assert isinstance(report["overall_confidence"], (int, float))


def test_rag_suggestions_without_service():
    """Test RAG suggestions without RAG service."""
    detector = HallucinationDetector()

    flags = [
        HallucinationFlag(
            claim="Test claim",
            line=1,
            confidence=0.8,
            flag_type="UNVERIFIED",
            message="Test"
        )
    ]

    suggestions = detector.generate_rag_suggestions(flags, rag_service=None)

    # Should return empty dict when no RAG service
    assert isinstance(suggestions, dict)


def test_hallucination_flag_creation():
    """Test hallucination flag creation."""
    flag = HallucinationFlag(
        claim="Test claim",
        line=1,
        confidence=0.75,
        flag_type="UNVERIFIED",
        message="Needs citation",
        suggestion="Add citation from authority"
    )

    assert flag.claim == "Test claim"
    assert flag.confidence == 0.75
    assert flag.flag_type == "UNVERIFIED"


def main():
    """Run all tests."""
    print("\n" + "[TEST] "*25)
    print("BATCH & EXPORT OPERATIONS TEST SUITE (T052-T055)")
    print("[TEST] "*25)

    runner = TestRunner()

    # Batch Service Tests
    print("\n[1] Batch Service Tests")
    runner.test("Service initialization", test_batch_service_initialization)
    runner.test("Create batch", test_create_batch)
    runner.test("Batch item status", test_batch_item_status)
    runner.test("Progress calculation", test_batch_progress_calculation)
    runner.test("Success rate", test_batch_success_rate)
    runner.test("Completion summary", test_batch_completion_summary)

    # Docosaurus Exporter Tests
    print("\n[2] Docosaurus Exporter Tests")
    runner.test("Exporter initialization", test_docosaurus_exporter_initialization)
    runner.test("Export config creation", test_export_config_creation)
    runner.test("Directory structure", test_exporter_dirs_structure)
    runner.test("Chapter to markdown", test_chapter_to_markdown)
    runner.test("Format callout", test_format_callout)

    # Hallucination Detector Enhancement Tests
    print("\n[3] Hallucination Detector Enhancement Tests")
    runner.test("Detector initialization", test_hallucination_detector_initialization)
    runner.test("Multi-factor confidence", test_calculate_multi_factor_confidence)
    runner.test("Linguistic markers", test_score_linguistic_markers)
    runner.test("Claim complexity", test_score_claim_complexity)
    runner.test("Advanced flagging", test_advanced_flagging_strategy)
    runner.test("Confidence report", test_confidence_report)
    runner.test("RAG suggestions", test_rag_suggestions_without_service)
    runner.test("Hallucination flag", test_hallucination_flag_creation)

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
