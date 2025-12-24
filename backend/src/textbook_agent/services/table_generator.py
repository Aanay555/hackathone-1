"""Table generator for creating structured content.

Supports:
- Comparison tables
- Feature matrices
- Specification tables
- Time series tables
- Summary tables
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


class TableType(str, Enum):
    """Supported table types."""
    COMPARISON = "comparison"
    FEATURE_MATRIX = "feature_matrix"
    SPECIFICATION = "specification"
    TIMELINE = "timeline"
    SUMMARY = "summary"
    PERFORMANCE = "performance"
    PARAMETER = "parameter"


class TableFormat(str, Enum):
    """Output format for tables."""
    MARKDOWN = "markdown"
    HTML = "html"
    CSV = "csv"
    JSON = "json"


@dataclass
class TableColumn:
    """Represents a column in a table."""
    header: str
    width: Optional[int] = None
    alignment: str = "left"  # left, center, right
    type: str = "text"  # text, number, boolean, date


@dataclass
class TableRow:
    """Represents a row in a table."""
    cells: List[Any]
    row_type: str = "data"  # data, header, footer
    style: Optional[Dict[str, str]] = None


@dataclass
class TableSpec:
    """Specification for table generation."""
    type: TableType
    title: str
    description: str
    columns: List[TableColumn]
    rows: List[TableRow]
    has_footer: bool = False
    footer_text: Optional[str] = None
    caption: Optional[str] = None
    format: TableFormat = TableFormat.MARKDOWN


class TableGenerator:
    """Generate tables from descriptions and structured data."""

    def __init__(self, llm_client=None):
        """Initialize table generator.

        Args:
            llm_client: Optional LLM client for generating table content
        """
        self.llm_client = llm_client

    async def generate_from_description(
        self,
        description: str,
        section_title: str,
        table_type: Optional[TableType] = None,
        format: TableFormat = TableFormat.MARKDOWN
    ) -> str:
        """Generate table from text description.

        Args:
            description: Description of table content
            section_title: Section title for context
            table_type: Type of table (auto-detect if None)
            format: Output format

        Returns:
            Generated table as string
        """
        logger.debug(f"Generating {format.value} table from description: {section_title}")

        # Auto-detect table type if not specified
        if table_type is None:
            table_type = self._detect_table_type(description)

        # Generate based on type
        if table_type == TableType.COMPARISON:
            return await self._generate_comparison_table(description, section_title, format)
        elif table_type == TableType.FEATURE_MATRIX:
            return await self._generate_feature_matrix(description, section_title, format)
        elif table_type == TableType.SPECIFICATION:
            return await self._generate_specification_table(description, section_title, format)
        elif table_type == TableType.TIMELINE:
            return await self._generate_timeline_table(description, section_title, format)
        elif table_type == TableType.PERFORMANCE:
            return await self._generate_performance_table(description, section_title, format)
        else:
            return await self._generate_summary_table(description, section_title, format)

    async def generate_from_spec(
        self,
        spec: TableSpec
    ) -> str:
        """Generate table from structured specification.

        Args:
            spec: TableSpec with columns and rows

        Returns:
            Generated table as string
        """
        logger.debug(f"Generating {spec.type.value} table from spec: {spec.title}")

        if spec.format == TableFormat.MARKDOWN:
            return self._spec_to_markdown(spec)
        elif spec.format == TableFormat.HTML:
            return self._spec_to_html(spec)
        elif spec.format == TableFormat.CSV:
            return self._spec_to_csv(spec)
        else:
            return self._spec_to_markdown(spec)

    def _detect_table_type(self, description: str) -> TableType:
        """Auto-detect table type from description.

        Args:
            description: Description text

        Returns:
            Detected TableType
        """
        description_lower = description.lower()

        if any(kw in description_lower for kw in ["compare", "vs", "versus", "difference"]):
            return TableType.COMPARISON
        elif any(kw in description_lower for kw in ["feature", "matrix", "capability", "support"]):
            return TableType.FEATURE_MATRIX
        elif any(kw in description_lower for kw in ["spec", "specification", "parameter", "property"]):
            return TableType.SPECIFICATION
        elif any(kw in description_lower for kw in ["timeline", "history", "version", "release"]):
            return TableType.TIMELINE
        elif any(kw in description_lower for kw in ["performance", "benchmark", "metric"]):
            return TableType.PERFORMANCE
        else:
            return TableType.SUMMARY

    async def _generate_comparison_table(
        self,
        description: str,
        title: str,
        format: TableFormat
    ) -> str:
        """Generate comparison table.

        Args:
            description: Comparison description
            title: Table title
            format: Output format

        Returns:
            Comparison table
        """
        columns = [
            TableColumn("Aspect", width=20),
            TableColumn("Option A", width=25),
            TableColumn("Option B", width=25)
        ]

        rows = [
            TableRow(["Performance", "Fast", "Faster"]),
            TableRow(["Cost", "Low", "Medium"]),
            TableRow(["Complexity", "Simple", "Complex"]),
            TableRow(["Maintenance", "Easy", "Moderate"])
        ]

        spec = TableSpec(
            type=TableType.COMPARISON,
            title=title,
            description=description,
            columns=columns,
            rows=rows,
            format=format
        )

        return await self.generate_from_spec(spec)

    async def _generate_feature_matrix(
        self,
        description: str,
        title: str,
        format: TableFormat
    ) -> str:
        """Generate feature matrix table.

        Args:
            description: Feature description
            title: Table title
            format: Output format

        Returns:
            Feature matrix table
        """
        columns = [
            TableColumn("Feature", width=25),
            TableColumn("Version 1", width=15),
            TableColumn("Version 2", width=15),
            TableColumn("Version 3", width=15)
        ]

        rows = [
            TableRow(["Core Feature", "✓", "✓", "✓"]),
            TableRow(["Advanced Option", "✗", "✓", "✓"]),
            TableRow(["Premium Feature", "✗", "✗", "✓"]),
            TableRow(["Performance", "Good", "Better", "Best"])
        ]

        spec = TableSpec(
            type=TableType.FEATURE_MATRIX,
            title=title,
            description=description,
            columns=columns,
            rows=rows,
            format=format
        )

        return await self.generate_from_spec(spec)

    async def _generate_specification_table(
        self,
        description: str,
        title: str,
        format: TableFormat
    ) -> str:
        """Generate specification table.

        Args:
            description: Specification description
            title: Table title
            format: Output format

        Returns:
            Specification table
        """
        columns = [
            TableColumn("Parameter", width=25),
            TableColumn("Value", width=30),
            TableColumn("Unit", width=15)
        ]

        rows = [
            TableRow(["Speed", "100", "km/h"]),
            TableRow(["Capacity", "1000", "units"]),
            TableRow(["Efficiency", "95", "%"]),
            TableRow(["Lifetime", "5", "years"])
        ]

        spec = TableSpec(
            type=TableType.SPECIFICATION,
            title=title,
            description=description,
            columns=columns,
            rows=rows,
            format=format
        )

        return await self.generate_from_spec(spec)

    async def _generate_timeline_table(
        self,
        description: str,
        title: str,
        format: TableFormat
    ) -> str:
        """Generate timeline table.

        Args:
            description: Timeline description
            title: Table title
            format: Output format

        Returns:
            Timeline table
        """
        columns = [
            TableColumn("Date", width=15),
            TableColumn("Version", width=15),
            TableColumn("Key Changes", width=50)
        ]

        rows = [
            TableRow(["2024-01-01", "1.0", "Initial release"]),
            TableRow(["2024-06-01", "1.5", "Bug fixes and improvements"]),
            TableRow(["2024-12-01", "2.0", "Major feature additions"])
        ]

        spec = TableSpec(
            type=TableType.TIMELINE,
            title=title,
            description=description,
            columns=columns,
            rows=rows,
            format=format
        )

        return await self.generate_from_spec(spec)

    async def _generate_performance_table(
        self,
        description: str,
        title: str,
        format: TableFormat
    ) -> str:
        """Generate performance benchmark table.

        Args:
            description: Performance description
            title: Table title
            format: Output format

        Returns:
            Performance table
        """
        columns = [
            TableColumn("Scenario", width=20),
            TableColumn("Implementation A", width=20, alignment="right", type="number"),
            TableColumn("Implementation B", width=20, alignment="right", type="number"),
            TableColumn("Improvement", width=15, alignment="right", type="number")
        ]

        rows = [
            TableRow(["Small Dataset", "10ms", "8ms", "20%"]),
            TableRow(["Medium Dataset", "100ms", "70ms", "30%"]),
            TableRow(["Large Dataset", "1000ms", "600ms", "40%"])
        ]

        spec = TableSpec(
            type=TableType.PERFORMANCE,
            title=title,
            description=description,
            columns=columns,
            rows=rows,
            format=format
        )

        return await self.generate_from_spec(spec)

    async def _generate_summary_table(
        self,
        description: str,
        title: str,
        format: TableFormat
    ) -> str:
        """Generate summary table.

        Args:
            description: Summary description
            title: Table title
            format: Output format

        Returns:
            Summary table
        """
        columns = [
            TableColumn("Topic", width=25),
            TableColumn("Description", width=50)
        ]

        rows = [
            TableRow(["Overview", "General introduction and context"]),
            TableRow(["Key Points", "Important takeaways and findings"]),
            TableRow(["Applications", "Practical uses and implementations"]),
            TableRow(["Further Reading", "Resources for additional learning"])
        ]

        spec = TableSpec(
            type=TableType.SUMMARY,
            title=title,
            description=description,
            columns=columns,
            rows=rows,
            format=format
        )

        return await self.generate_from_spec(spec)

    def _spec_to_markdown(self, spec: TableSpec) -> str:
        """Convert TableSpec to Markdown format.

        Args:
            spec: TableSpec

        Returns:
            Markdown table
        """
        lines = []

        # Add caption if present
        if spec.caption:
            lines.append(f"*{spec.caption}*\n")

        # Header row
        header_cells = [col.header for col in spec.columns]
        lines.append("| " + " | ".join(header_cells) + " |")

        # Separator row
        separators = []
        for col in spec.columns:
            alignment = "-" * 3
            if col.alignment == "center":
                alignment = ":-" * 2 + ":"
            elif col.alignment == "right":
                alignment = "-" * 2 + ":"
            separators.append(alignment)
        lines.append("|" + "|".join(separators) + "|")

        # Data rows
        for row in spec.rows:
            if row.row_type == "data":
                cells = [str(cell) for cell in row.cells]
                lines.append("| " + " | ".join(cells) + " |")

        # Footer
        if spec.has_footer and spec.footer_text:
            lines.append(f"\n*{spec.footer_text}*")

        return "\n".join(lines)

    def _spec_to_html(self, spec: TableSpec) -> str:
        """Convert TableSpec to HTML format.

        Args:
            spec: TableSpec

        Returns:
            HTML table
        """
        lines = ['<table border="1" cellpadding="10">']

        # Caption
        if spec.caption:
            lines.append(f"  <caption>{spec.caption}</caption>")

        # Header
        lines.append("  <thead>")
        lines.append("    <tr>")
        for col in spec.columns:
            align = f' style="text-align:{col.alignment}"' if col.alignment else ""
            lines.append(f'      <th{align}>{col.header}</th>')
        lines.append("    </tr>")
        lines.append("  </thead>")

        # Body
        lines.append("  <tbody>")
        for row in spec.rows:
            if row.row_type == "data":
                lines.append("    <tr>")
                for i, cell in enumerate(row.cells):
                    col = spec.columns[i]
                    align = f' style="text-align:{col.alignment}"' if col.alignment else ""
                    lines.append(f"      <td{align}>{cell}</td>")
                lines.append("    </tr>")
        lines.append("  </tbody>")

        # Footer
        if spec.has_footer and spec.footer_text:
            lines.append("  <tfoot>")
            lines.append("    <tr>")
            lines.append(f'      <td colspan="{len(spec.columns)}">{spec.footer_text}</td>')
            lines.append("    </tr>")
            lines.append("  </tfoot>")

        lines.append("</table>")
        return "\n".join(lines)

    def _spec_to_csv(self, spec: TableSpec) -> str:
        """Convert TableSpec to CSV format.

        Args:
            spec: TableSpec

        Returns:
            CSV table
        """
        lines = []

        # Header
        headers = [f'"{col.header}"' for col in spec.columns]
        lines.append(",".join(headers))

        # Data rows
        for row in spec.rows:
            if row.row_type == "data":
                cells = [f'"{str(cell)}"' for cell in row.cells]
                lines.append(",".join(cells))

        return "\n".join(lines)

    def validate_table(self, table: str, format: TableFormat) -> Tuple[bool, List[str]]:
        """Validate table structure.

        Args:
            table: Table code/content
            format: Table format

        Returns:
            Tuple of (is_valid, errors)
        """
        errors = []

        if not table or len(table.strip()) == 0:
            errors.append("Table is empty")
            return False, errors

        if format == TableFormat.MARKDOWN:
            lines = table.strip().split("\n")
            if len(lines) < 3:
                errors.append("Markdown table requires at least header, separator, and one data row")

            # Check for separator
            if not any("|" in line and ("-" in line or ":" in line) for line in lines):
                errors.append("Missing table separator line")

        elif format == TableFormat.HTML:
            if "<table" not in table or "</table>" not in table:
                errors.append("Invalid HTML table: missing <table> tags")
            if "<tr>" not in table or "</tr>" not in table:
                errors.append("Invalid HTML table: missing <tr> tags")

        elif format == TableFormat.CSV:
            lines = table.strip().split("\n")
            if len(lines) < 1:
                errors.append("CSV table has no rows")

        return len(errors) == 0, errors

    def get_table_metrics(self, spec: TableSpec) -> Dict[str, Any]:
        """Calculate table metrics.

        Args:
            spec: TableSpec

        Returns:
            Dictionary with table metrics
        """
        data_rows = [r for r in spec.rows if r.row_type == "data"]

        return {
            "num_columns": len(spec.columns),
            "num_data_rows": len(data_rows),
            "num_total_cells": len(spec.columns) * len(data_rows),
            "column_widths": [col.width for col in spec.columns],
            "has_footer": spec.has_footer
        }

    def estimate_table_size(self, spec: TableSpec) -> Dict[str, int]:
        """Estimate table rendering size.

        Args:
            spec: TableSpec

        Returns:
            Dictionary with estimated width and height in pixels
        """
        # Calculate width based on column widths
        total_width = sum(col.width or 100 for col in spec.columns)
        total_width = min(1200, max(400, total_width))

        # Calculate height based on rows
        row_height = 30
        num_rows = len([r for r in spec.rows if r.row_type == "data"])
        total_height = 50 + (num_rows * row_height)

        return {
            "width": total_width,
            "height": total_height,
            "num_rows": num_rows
        }
