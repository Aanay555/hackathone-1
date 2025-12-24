"""Unit tests for visual content and callouts (T020-T023).

Tests:
- Diagram generator
- Table generator
- Callout generator
- Visual content validation
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from typing import Dict, Any


class TestDiagramGenerator:
    """Tests for diagram generation."""

    def test_diagram_generator_initialization(self):
        """Test DiagramGenerator initialization."""
        from backend.src.textbook_agent.services.diagram_generator import DiagramGenerator

        llm_client = MagicMock()
        generator = DiagramGenerator(llm_client=llm_client)

        assert generator.llm_client is not None
        assert len(generator.mermaid_config) > 0

    @pytest.mark.asyncio
    async def test_generate_flowchart_from_description(self):
        """Test generating flowchart from description."""
        from backend.src.textbook_agent.services.diagram_generator import (
            DiagramGenerator, DiagramFormat
        )

        generator = DiagramGenerator()
        diagram = await generator.generate_from_description(
            "A step-by-step process with initialization, processing, and validation",
            "Process Flow",
            format=DiagramFormat.MERMAID
        )

        assert diagram is not None
        assert "flowchart" in diagram
        assert len(diagram) > 20

    @pytest.mark.asyncio
    async def test_generate_architecture_diagram(self):
        """Test generating architecture diagram."""
        from backend.src.textbook_agent.services.diagram_generator import (
            DiagramGenerator, DiagramFormat, DiagramType
        )

        generator = DiagramGenerator()
        diagram = await generator.generate_from_description(
            "Multi-layered architecture with client, API, services, and database",
            "Architecture",
            diagram_type=DiagramType.ARCHITECTURE,
            format=DiagramFormat.MERMAID
        )

        assert diagram is not None
        assert "graph" in diagram or "flowchart" in diagram

    @pytest.mark.asyncio
    async def test_generate_sequence_diagram(self):
        """Test generating sequence diagram."""
        from backend.src.textbook_agent.services.diagram_generator import (
            DiagramGenerator, DiagramFormat, DiagramType
        )

        generator = DiagramGenerator()
        diagram = await generator.generate_from_description(
            "Interaction between client, server, and database",
            "API Sequence",
            diagram_type=DiagramType.SEQUENCE,
            format=DiagramFormat.MERMAID
        )

        assert diagram is not None
        assert "sequenceDiagram" in diagram

    @pytest.mark.asyncio
    async def test_generate_state_diagram(self):
        """Test generating state transition diagram."""
        from backend.src.textbook_agent.services.diagram_generator import (
            DiagramGenerator, DiagramFormat, DiagramType
        )

        generator = DiagramGenerator()
        diagram = await generator.generate_from_description(
            "State transitions from idle to processing to complete",
            "State Machine",
            diagram_type=DiagramType.STATE,
            format=DiagramFormat.MERMAID
        )

        assert diagram is not None
        assert "stateDiagram" in diagram

    @pytest.mark.asyncio
    async def test_generate_graph_diagram(self):
        """Test generating graph diagram."""
        from backend.src.textbook_agent.services.diagram_generator import (
            DiagramGenerator, DiagramFormat, DiagramType
        )

        generator = DiagramGenerator()
        diagram = await generator.generate_from_description(
            "Nodes and relationships between different entities",
            "Entity Graph",
            diagram_type=DiagramType.GRAPH,
            format=DiagramFormat.MERMAID
        )

        assert diagram is not None

    @pytest.mark.asyncio
    async def test_generate_from_spec(self):
        """Test generating diagram from spec."""
        from backend.src.textbook_agent.services.diagram_generator import (
            DiagramGenerator, DiagramNode, DiagramEdge, DiagramSpec,
            DiagramType, DiagramFormat
        )

        nodes = [
            DiagramNode("a", "Start"),
            DiagramNode("b", "Process"),
            DiagramNode("c", "End")
        ]
        edges = [
            DiagramEdge("a", "b"),
            DiagramEdge("b", "c")
        ]

        spec = DiagramSpec(
            type=DiagramType.FLOWCHART,
            title="Simple Flow",
            description="A simple flowchart",
            nodes=nodes,
            edges=edges
        )

        generator = DiagramGenerator()
        diagram = await generator.generate_from_spec(spec)

        assert diagram is not None

    def test_detect_diagram_type(self):
        """Test diagram type auto-detection."""
        from backend.src.textbook_agent.services.diagram_generator import (
            DiagramGenerator, DiagramType
        )

        generator = DiagramGenerator()

        assert generator._detect_diagram_type("Show the flow of data") == DiagramType.FLOWCHART
        assert generator._detect_diagram_type("Architecture overview") == DiagramType.ARCHITECTURE
        assert generator._detect_diagram_type("Sequence of interactions") == DiagramType.SEQUENCE
        assert generator._detect_diagram_type("State transitions") == DiagramType.STATE

    def test_validate_diagram_mermaid(self):
        """Test Mermaid diagram validation."""
        from backend.src.textbook_agent.services.diagram_generator import (
            DiagramGenerator, DiagramFormat
        )

        generator = DiagramGenerator()

        # Valid diagram
        valid = "flowchart TD\n    A[Start]\n    B[End]\n    A --> B"
        is_valid, errors = generator.validate_diagram(valid, DiagramFormat.MERMAID)
        assert is_valid
        assert len(errors) == 0

        # Invalid diagram (missing type)
        invalid = "A[Start]\n    B[End]\n    A --> B"
        is_valid, errors = generator.validate_diagram(invalid, DiagramFormat.MERMAID)
        assert not is_valid

    def test_validate_diagram_empty(self):
        """Test validation of empty diagram."""
        from backend.src.textbook_agent.services.diagram_generator import (
            DiagramGenerator, DiagramFormat
        )

        generator = DiagramGenerator()
        is_valid, errors = generator.validate_diagram("", DiagramFormat.MERMAID)

        assert not is_valid
        assert len(errors) > 0

    def test_get_diagram_size_estimate(self):
        """Test diagram size estimation."""
        from backend.src.textbook_agent.services.diagram_generator import DiagramGenerator

        generator = DiagramGenerator()
        diagram = "flowchart TD\n    A[Start]\n    B[Long Process Name]\n    C[End]\n    A --> B\n    B --> C"

        size = generator.get_diagram_size_estimate(diagram)

        assert "width" in size
        assert "height" in size
        assert size["width"] > 0
        assert size["height"] > 0

    @pytest.mark.asyncio
    async def test_generate_ascii_diagram(self):
        """Test generating ASCII art diagram."""
        from backend.src.textbook_agent.services.diagram_generator import (
            DiagramGenerator, DiagramFormat, DiagramType
        )

        generator = DiagramGenerator()
        diagram = await generator.generate_from_description(
            "A simple process flow",
            "ASCII Flow",
            diagram_type=DiagramType.FLOWCHART,
            format=DiagramFormat.ASCII
        )

        assert diagram is not None
        assert len(diagram) > 0


class TestTableGenerator:
    """Tests for table generation."""

    def test_table_generator_initialization(self):
        """Test TableGenerator initialization."""
        from backend.src.textbook_agent.services.table_generator import TableGenerator

        llm_client = MagicMock()
        generator = TableGenerator(llm_client=llm_client)

        assert generator.llm_client is not None

    @pytest.mark.asyncio
    async def test_generate_comparison_table(self):
        """Test generating comparison table."""
        from backend.src.textbook_agent.services.table_generator import (
            TableGenerator, TableFormat, TableType
        )

        generator = TableGenerator()
        table = await generator.generate_from_description(
            "Compare two approaches for performance and cost",
            "Approach Comparison",
            table_type=TableType.COMPARISON,
            format=TableFormat.MARKDOWN
        )

        assert table is not None
        assert "|" in table  # Markdown table

    @pytest.mark.asyncio
    async def test_generate_feature_matrix(self):
        """Test generating feature matrix."""
        from backend.src.textbook_agent.services.table_generator import (
            TableGenerator, TableFormat, TableType
        )

        generator = TableGenerator()
        table = await generator.generate_from_description(
            "Feature support across versions",
            "Feature Matrix",
            table_type=TableType.FEATURE_MATRIX,
            format=TableFormat.MARKDOWN
        )

        assert table is not None

    @pytest.mark.asyncio
    async def test_generate_specification_table(self):
        """Test generating specification table."""
        from backend.src.textbook_agent.services.table_generator import (
            TableGenerator, TableFormat, TableType
        )

        generator = TableGenerator()
        table = await generator.generate_from_description(
            "System specifications and parameters",
            "System Specs",
            table_type=TableType.SPECIFICATION,
            format=TableFormat.MARKDOWN
        )

        assert table is not None

    @pytest.mark.asyncio
    async def test_generate_timeline_table(self):
        """Test generating timeline table."""
        from backend.src.textbook_agent.services.table_generator import (
            TableGenerator, TableFormat, TableType
        )

        generator = TableGenerator()
        table = await generator.generate_from_description(
            "Version history and release dates",
            "Release Timeline",
            table_type=TableType.TIMELINE,
            format=TableFormat.MARKDOWN
        )

        assert table is not None

    @pytest.mark.asyncio
    async def test_generate_performance_table(self):
        """Test generating performance benchmark table."""
        from backend.src.textbook_agent.services.table_generator import (
            TableGenerator, TableFormat, TableType
        )

        generator = TableGenerator()
        table = await generator.generate_from_description(
            "Performance comparison across implementations",
            "Benchmarks",
            table_type=TableType.PERFORMANCE,
            format=TableFormat.MARKDOWN
        )

        assert table is not None

    @pytest.mark.asyncio
    async def test_generate_from_table_spec(self):
        """Test generating table from spec."""
        from backend.src.textbook_agent.services.table_generator import (
            TableGenerator, TableSpec, TableColumn, TableRow, TableType, TableFormat
        )

        columns = [
            TableColumn("Name", width=25),
            TableColumn("Value", width=30)
        ]
        rows = [
            TableRow(["Parameter 1", "Value 1"]),
            TableRow(["Parameter 2", "Value 2"])
        ]

        spec = TableSpec(
            type=TableType.SPECIFICATION,
            title="Parameters",
            description="Test parameters",
            columns=columns,
            rows=rows
        )

        generator = TableGenerator()
        table = await generator.generate_from_spec(spec)

        assert table is not None

    def test_detect_table_type(self):
        """Test table type auto-detection."""
        from backend.src.textbook_agent.services.table_generator import (
            TableGenerator, TableType
        )

        generator = TableGenerator()

        assert generator._detect_table_type("Compare performance") == TableType.COMPARISON
        assert generator._detect_table_type("Feature matrix") == TableType.FEATURE_MATRIX
        assert generator._detect_table_type("Specifications") == TableType.SPECIFICATION

    def test_validate_table_markdown(self):
        """Test Markdown table validation."""
        from backend.src.textbook_agent.services.table_generator import (
            TableGenerator, TableFormat
        )

        generator = TableGenerator()

        # Valid table
        valid = "| A | B |\n|---|---|\n| 1 | 2 |"
        is_valid, errors = generator.validate_table(valid, TableFormat.MARKDOWN)
        assert is_valid

        # Invalid table (missing separator)
        invalid = "| A | B |\n| 1 | 2 |"
        is_valid, errors = generator.validate_table(invalid, TableFormat.MARKDOWN)
        assert not is_valid

    def test_validate_table_html(self):
        """Test HTML table validation."""
        from backend.src.textbook_agent.services.table_generator import (
            TableGenerator, TableFormat
        )

        generator = TableGenerator()

        # Valid HTML table
        valid = "<table><tr><td>cell</td></tr></table>"
        is_valid, errors = generator.validate_table(valid, TableFormat.HTML)
        assert is_valid

    def test_get_table_metrics(self):
        """Test table metrics calculation."""
        from backend.src.textbook_agent.services.table_generator import (
            TableGenerator, TableSpec, TableColumn, TableRow, TableType
        )

        columns = [TableColumn("A"), TableColumn("B")]
        rows = [TableRow(["1", "2"]), TableRow(["3", "4"])]

        spec = TableSpec(
            type=TableType.COMPARISON,
            title="Test",
            description="Test table",
            columns=columns,
            rows=rows
        )

        generator = TableGenerator()
        metrics = generator.get_table_metrics(spec)

        assert metrics["num_columns"] == 2
        assert metrics["num_data_rows"] == 2
        assert metrics["num_total_cells"] == 4

    def test_estimate_table_size(self):
        """Test table size estimation."""
        from backend.src.textbook_agent.services.table_generator import (
            TableGenerator, TableSpec, TableColumn, TableRow, TableType
        )

        columns = [TableColumn("A", width=50), TableColumn("B", width=50)]
        rows = [TableRow(["1", "2"]), TableRow(["3", "4"])]

        spec = TableSpec(
            type=TableType.SPECIFICATION,
            title="Test",
            description="Test table",
            columns=columns,
            rows=rows
        )

        generator = TableGenerator()
        size = generator.estimate_table_size(spec)

        assert "width" in size
        assert "height" in size
        assert size["width"] > 0
        assert size["height"] > 0

    @pytest.mark.asyncio
    async def test_generate_html_table(self):
        """Test generating HTML table."""
        from backend.src.textbook_agent.services.table_generator import (
            TableGenerator, TableFormat, TableType
        )

        generator = TableGenerator()
        table = await generator.generate_from_description(
            "Summary information",
            "Summary",
            table_type=TableType.SUMMARY,
            format=TableFormat.HTML
        )

        assert table is not None
        assert "<table" in table
        assert "</table>" in table


class TestCalloutGenerator:
    """Tests for callout generation."""

    def test_callout_generator_initialization(self):
        """Test CalloutGenerator initialization."""
        from backend.src.textbook_agent.services.callout_generator import CalloutGenerator

        llm_client = MagicMock()
        generator = CalloutGenerator(llm_client=llm_client)

        assert generator.llm_client is not None
        assert len(generator.callout_styles) > 0

    @pytest.mark.asyncio
    async def test_generate_warning_callout(self):
        """Test generating warning callout."""
        from backend.src.textbook_agent.services.callout_generator import (
            CalloutGenerator, CalloutFormat, CalloutType
        )

        generator = CalloutGenerator()
        callout = await generator.generate_from_description(
            "Be careful with this dangerous operation",
            callout_type=CalloutType.WARNING,
            title="Warning",
            format=CalloutFormat.MARKDOWN
        )

        assert callout is not None
        assert "Warning" in callout or "⚠️" in callout

    @pytest.mark.asyncio
    async def test_generate_tip_callout(self):
        """Test generating tip callout."""
        from backend.src.textbook_agent.services.callout_generator import (
            CalloutGenerator, CalloutFormat, CalloutType
        )

        generator = CalloutGenerator()
        callout = await generator.generate_from_description(
            "Use this best practice for optimal results",
            callout_type=CalloutType.TIP,
            title="Tip",
            format=CalloutFormat.MARKDOWN
        )

        assert callout is not None
        assert "Tip" in callout or "💡" in callout

    @pytest.mark.asyncio
    async def test_generate_note_callout(self):
        """Test generating note callout."""
        from backend.src.textbook_agent.services.callout_generator import (
            CalloutGenerator, CalloutFormat, CalloutType
        )

        generator = CalloutGenerator()
        callout = await generator.generate_from_description(
            "Remember this important detail",
            callout_type=CalloutType.NOTE,
            title="Note",
            format=CalloutFormat.MARKDOWN
        )

        assert callout is not None

    @pytest.mark.asyncio
    async def test_generate_definition_callout(self):
        """Test generating definition callout."""
        from backend.src.textbook_agent.services.callout_generator import (
            CalloutGenerator, CalloutFormat, CalloutType
        )

        generator = CalloutGenerator()
        callout = await generator.generate_from_description(
            "The process of converting data into usable information",
            callout_type=CalloutType.DEFINITION,
            title="Definition: Processing",
            format=CalloutFormat.MARKDOWN
        )

        assert callout is not None

    @pytest.mark.asyncio
    async def test_generate_example_callout(self):
        """Test generating example callout."""
        from backend.src.textbook_agent.services.callout_generator import (
            CalloutGenerator, CalloutFormat, CalloutType
        )

        generator = CalloutGenerator()
        callout = await generator.generate_from_description(
            "Here is a practical example of this concept",
            callout_type=CalloutType.EXAMPLE,
            title="Example",
            format=CalloutFormat.MARKDOWN
        )

        assert callout is not None

    @pytest.mark.asyncio
    async def test_generate_exercise_callout(self):
        """Test generating exercise callout."""
        from backend.src.textbook_agent.services.callout_generator import (
            CalloutGenerator, CalloutFormat, CalloutType
        )

        generator = CalloutGenerator()
        callout = await generator.generate_from_description(
            "Try implementing this concept yourself",
            callout_type=CalloutType.EXERCISE,
            title="Exercise",
            format=CalloutFormat.MARKDOWN
        )

        assert callout is not None

    @pytest.mark.asyncio
    async def test_generate_from_spec(self):
        """Test generating callout from spec."""
        from backend.src.textbook_agent.services.callout_generator import (
            CalloutGenerator, CalloutSpec, CalloutType, CalloutFormat
        )

        spec = CalloutSpec(
            type=CalloutType.WARNING,
            title="Critical Warning",
            content="This operation cannot be undone",
            format=CalloutFormat.MARKDOWN
        )

        generator = CalloutGenerator()
        callout = await generator.generate_from_spec(spec)

        assert callout is not None

    def test_detect_callout_type(self):
        """Test callout type auto-detection."""
        from backend.src.textbook_agent.services.callout_generator import (
            CalloutGenerator, CalloutType
        )

        generator = CalloutGenerator()

        assert generator._detect_callout_type("Warning: be careful") == CalloutType.WARNING
        assert generator._detect_callout_type("Tip: use this method") == CalloutType.TIP
        assert generator._detect_callout_type("Definition: something") == CalloutType.DEFINITION
        assert generator._detect_callout_type("Example: for instance") == CalloutType.EXAMPLE

    def test_validate_callout_markdown(self):
        """Test Markdown callout validation."""
        from backend.src.textbook_agent.services.callout_generator import (
            CalloutGenerator, CalloutFormat
        )

        generator = CalloutGenerator()

        valid = "> **Warning**\n> Be careful"
        is_valid, errors = generator.validate_callout(valid, CalloutFormat.MARKDOWN)
        assert is_valid

    def test_validate_callout_docosaurus(self):
        """Test Docosaurus admonition validation."""
        from backend.src.textbook_agent.services.callout_generator import (
            CalloutGenerator, CalloutFormat
        )

        generator = CalloutGenerator()

        valid = ":::warning\nBe careful\n:::"
        is_valid, errors = generator.validate_callout(valid, CalloutFormat.DOCOSAURUS_ADMONITION)
        assert is_valid

    def test_get_callout_emphasis_level(self):
        """Test callout emphasis level."""
        from backend.src.textbook_agent.services.callout_generator import (
            CalloutGenerator, CalloutType
        )

        generator = CalloutGenerator()

        assert generator.get_callout_emphasis_level(CalloutType.WARNING) > 3
        assert generator.get_callout_emphasis_level(CalloutType.TIP) <= 3
        assert generator.get_callout_emphasis_level(CalloutType.IMPORTANT) == 5

    def test_get_callout_metadata(self):
        """Test callout metadata generation."""
        from backend.src.textbook_agent.services.callout_generator import (
            CalloutGenerator, CalloutSpec, CalloutType, CalloutFormat
        )

        spec = CalloutSpec(
            type=CalloutType.WARNING,
            title="Warning",
            content="Be careful",
            format=CalloutFormat.MARKDOWN
        )

        generator = CalloutGenerator()
        metadata = generator.get_callout_metadata(spec)

        assert metadata["type"] == "warning"
        assert "icon" in metadata
        assert "color" in metadata
        assert "emphasis_level" in metadata
