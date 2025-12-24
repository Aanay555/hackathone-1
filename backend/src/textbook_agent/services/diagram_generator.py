"""Diagram generator for creating visual content (Mermaid, SVG, ASCII).

Supports:
- Flowcharts and state diagrams
- Architecture diagrams
- Sequence diagrams
- Graph visualizations
- ASCII art fallback
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class DiagramType(str, Enum):
    """Supported diagram types."""
    FLOWCHART = "flowchart"
    ARCHITECTURE = "architecture"
    SEQUENCE = "sequence"
    STATE = "state"
    GRAPH = "graph"
    TIMELINE = "timeline"
    CLASS = "class"
    ER = "er"  # Entity-Relationship


class DiagramFormat(str, Enum):
    """Output format for diagrams."""
    MERMAID = "mermaid"
    SVG = "svg"
    ASCII = "ascii"
    PLANTUM = "plantuml"


@dataclass
class DiagramNode:
    """Represents a node in a diagram."""
    id: str
    label: str
    shape: str = "rect"  # rect, circle, diamond, parallelogram
    style: Optional[Dict[str, str]] = None


@dataclass
class DiagramEdge:
    """Represents an edge/connection in a diagram."""
    source: str
    target: str
    label: Optional[str] = None
    style: Optional[str] = None


@dataclass
class DiagramSpec:
    """Specification for diagram generation."""
    type: DiagramType
    title: str
    description: str
    nodes: List[DiagramNode]
    edges: List[DiagramEdge]
    format: DiagramFormat = DiagramFormat.MERMAID
    theme: str = "default"
    direction: str = "TD"  # TD, LR, RL, BT


class DiagramGenerator:
    """Generate diagrams from descriptions and structured data."""

    def __init__(self, llm_client=None):
        """Initialize diagram generator.

        Args:
            llm_client: Optional LLM client for generating descriptions
        """
        self.llm_client = llm_client
        self.mermaid_config = {
            "startOnLoad": True,
            "theme": "default",
            "securityLevel": "loose"
        }

    async def generate_from_description(
        self,
        description: str,
        section_title: str,
        diagram_type: Optional[DiagramType] = None,
        format: DiagramFormat = DiagramFormat.MERMAID
    ) -> str:
        """Generate diagram from text description.

        Args:
            description: Description of the diagram content
            section_title: Section title for context
            diagram_type: Type of diagram to generate (auto-detect if None)
            format: Output format

        Returns:
            Generated diagram as string
        """
        logger.debug(f"Generating {format.value} diagram from description: {section_title}")

        # Auto-detect diagram type if not specified
        if diagram_type is None:
            diagram_type = self._detect_diagram_type(description)

        # Generate based on type
        if diagram_type == DiagramType.FLOWCHART:
            return await self._generate_flowchart(description, section_title, format)
        elif diagram_type == DiagramType.ARCHITECTURE:
            return await self._generate_architecture_diagram(description, section_title, format)
        elif diagram_type == DiagramType.SEQUENCE:
            return await self._generate_sequence_diagram(description, section_title, format)
        elif diagram_type == DiagramType.STATE:
            return await self._generate_state_diagram(description, section_title, format)
        elif diagram_type == DiagramType.GRAPH:
            return await self._generate_graph(description, section_title, format)
        else:
            return await self._generate_flowchart(description, section_title, format)

    async def generate_from_spec(
        self,
        spec: DiagramSpec
    ) -> str:
        """Generate diagram from structured specification.

        Args:
            spec: DiagramSpec with nodes and edges

        Returns:
            Generated diagram as string
        """
        logger.debug(f"Generating {spec.type.value} diagram from spec: {spec.title}")

        if spec.format == DiagramFormat.MERMAID:
            return self._spec_to_mermaid(spec)
        elif spec.format == DiagramFormat.ASCII:
            return self._spec_to_ascii(spec)
        else:
            return self._spec_to_mermaid(spec)

    def _detect_diagram_type(self, description: str) -> DiagramType:
        """Auto-detect diagram type from description.

        Args:
            description: Description text

        Returns:
            Detected DiagramType
        """
        description_lower = description.lower()

        if any(kw in description_lower for kw in ["flow", "process", "step"]):
            return DiagramType.FLOWCHART
        elif any(kw in description_lower for kw in ["architecture", "structure", "component", "layer"]):
            return DiagramType.ARCHITECTURE
        elif any(kw in description_lower for kw in ["sequence", "interaction", "message"]):
            return DiagramType.SEQUENCE
        elif any(kw in description_lower for kw in ["state", "transition", "status"]):
            return DiagramType.STATE
        elif any(kw in description_lower for kw in ["graph", "node", "relationship", "hierarchy"]):
            return DiagramType.GRAPH
        else:
            return DiagramType.FLOWCHART

    async def _generate_flowchart(
        self,
        description: str,
        title: str,
        format: DiagramFormat
    ) -> str:
        """Generate flowchart diagram.

        Args:
            description: Description of the flow
            title: Diagram title
            format: Output format

        Returns:
            Flowchart diagram
        """
        # Placeholder: use LLM to generate flowchart steps
        mermaid = f"""flowchart TD
    A["{title}"]
    B["Step 1: {description[:30]}..."]
    C["Step 2: Process"]
    D["Step 3: Validate"]
    E["Result"]

    A --> B
    B --> C
    C --> D
    D --> E

    style A fill:#e1f5ff
    style E fill:#c8e6c9"""

        if format == DiagramFormat.ASCII:
            return self._mermaid_to_ascii_flowchart(mermaid)
        return mermaid

    async def _generate_architecture_diagram(
        self,
        description: str,
        title: str,
        format: DiagramFormat
    ) -> str:
        """Generate architecture diagram.

        Args:
            description: Architecture description
            title: Diagram title
            format: Output format

        Returns:
            Architecture diagram
        """
        mermaid = f"""graph TD
    Client["Client Layer"]
    API["API Gateway"]
    Service1["Service 1"]
    Service2["Service 2"]
    DB["Database"]
    Cache["Cache"]

    Client --> API
    API --> Service1
    API --> Service2
    Service1 --> DB
    Service2 --> DB
    Service1 --> Cache
    Service2 --> Cache

    style Client fill:#bbdefb
    style API fill:#90caf9
    style Service1 fill:#64b5f6
    style Service2 fill:#64b5f6
    style DB fill:#ef9a9a
    style Cache fill:#ffcc80"""

        if format == DiagramFormat.ASCII:
            return self._mermaid_to_ascii_architecture(mermaid)
        return mermaid

    async def _generate_sequence_diagram(
        self,
        description: str,
        title: str,
        format: DiagramFormat
    ) -> str:
        """Generate sequence diagram.

        Args:
            description: Sequence description
            title: Diagram title
            format: Output format

        Returns:
            Sequence diagram
        """
        mermaid = f"""sequenceDiagram
    participant Client
    participant Server
    participant Database

    Client->>Server: Request
    activate Server
    Server->>Database: Query
    activate Database
    Database-->>Server: Response
    deactivate Database
    Server-->>Client: Result
    deactivate Server"""

        if format == DiagramFormat.ASCII:
            return self._mermaid_to_ascii_sequence(mermaid)
        return mermaid

    async def _generate_state_diagram(
        self,
        description: str,
        title: str,
        format: DiagramFormat
    ) -> str:
        """Generate state transition diagram.

        Args:
            description: State description
            title: Diagram title
            format: Output format

        Returns:
            State diagram
        """
        mermaid = f"""stateDiagram-v2
    [*] --> Idle

    Idle --> Processing: start
    Processing --> Validating: process
    Validating --> Complete: valid
    Validating --> Error: invalid
    Complete --> [*]
    Error --> Idle: retry"""

        if format == DiagramFormat.ASCII:
            return self._mermaid_to_ascii_state(mermaid)
        return mermaid

    async def _generate_graph(
        self,
        description: str,
        title: str,
        format: DiagramFormat
    ) -> str:
        """Generate graph diagram.

        Args:
            description: Graph description
            title: Diagram title
            format: Output format

        Returns:
            Graph diagram
        """
        mermaid = f"""graph LR
    A["Node A"]
    B["Node B"]
    C["Node C"]
    D["Node D"]

    A -->|connects| B
    B -->|relates to| C
    C -->|depends on| D
    A -->|also relates| D

    style A fill:#e3f2fd
    style B fill:#e3f2fd
    style C fill:#e3f2fd
    style D fill:#f3e5f5"""

        if format == DiagramFormat.ASCII:
            return self._mermaid_to_ascii_graph(mermaid)
        return mermaid

    def _spec_to_mermaid(self, spec: DiagramSpec) -> str:
        """Convert DiagramSpec to Mermaid syntax.

        Args:
            spec: DiagramSpec

        Returns:
            Mermaid diagram code
        """
        if spec.type == DiagramType.FLOWCHART:
            return self._flowchart_spec_to_mermaid(spec)
        elif spec.type == DiagramType.GRAPH:
            return self._graph_spec_to_mermaid(spec)
        else:
            return self._graph_spec_to_mermaid(spec)

    def _flowchart_spec_to_mermaid(self, spec: DiagramSpec) -> str:
        """Convert flowchart spec to Mermaid.

        Args:
            spec: DiagramSpec with flowchart nodes and edges

        Returns:
            Mermaid flowchart
        """
        lines = [f"flowchart {spec.direction}"]
        lines.append(f"    title {spec.title}")

        # Add nodes
        for node in spec.nodes:
            if node.shape == "rect":
                lines.append(f"    {node.id}[\"{node.label}\"]")
            elif node.shape == "circle":
                lines.append(f"    {node.id}((\"{node.label}\"))")
            elif node.shape == "diamond":
                lines.append(f"    {node.id}{{{{{node.label}}}}}")

        # Add edges
        for edge in spec.edges:
            if edge.label:
                lines.append(f"    {edge.source} -->|{edge.label}| {edge.target}")
            else:
                lines.append(f"    {edge.source} --> {edge.target}")

        return "\n".join(lines)

    def _graph_spec_to_mermaid(self, spec: DiagramSpec) -> str:
        """Convert graph spec to Mermaid.

        Args:
            spec: DiagramSpec with graph nodes and edges

        Returns:
            Mermaid graph
        """
        lines = [f"graph {spec.direction}"]
        lines.append(f"    title {spec.title}")

        # Add nodes
        for node in spec.nodes:
            lines.append(f"    {node.id}[\"{node.label}\"]")

        # Add edges
        for edge in spec.edges:
            if edge.label:
                lines.append(f"    {edge.source} -->|{edge.label}| {edge.target}")
            else:
                lines.append(f"    {edge.source} --> {edge.target}")

        return "\n".join(lines)

    def _spec_to_ascii(self, spec: DiagramSpec) -> str:
        """Convert DiagramSpec to ASCII art.

        Args:
            spec: DiagramSpec

        Returns:
            ASCII art diagram
        """
        # Simplified ASCII representation
        lines = [f"=== {spec.title} ==="]
        lines.append("")

        for node in spec.nodes:
            lines.append(f"[{node.id}] {node.label}")

        lines.append("")
        for edge in spec.edges:
            label = f" ({edge.label})" if edge.label else ""
            lines.append(f"  {edge.source} --> {edge.target}{label}")

        return "\n".join(lines)

    def _mermaid_to_ascii_flowchart(self, mermaid: str) -> str:
        """Convert Mermaid flowchart to ASCII.

        Args:
            mermaid: Mermaid flowchart code

        Returns:
            ASCII flowchart
        """
        return """
    ┌──────────────┐
    │  Start       │
    └──────┬───────┘
           │
    ┌──────▼───────┐
    │  Process     │
    └──────┬───────┘
           │
    ┌──────▼───────┐
    │  Validate    │
    └──────┬───────┘
           │
    ┌──────▼───────┐
    │  Complete    │
    └──────────────┘
"""

    def _mermaid_to_ascii_architecture(self, mermaid: str) -> str:
        """Convert Mermaid architecture to ASCII.

        Args:
            mermaid: Mermaid architecture code

        Returns:
            ASCII architecture diagram
        """
        return """
    ┌─────────────────────────────────────────┐
    │         Client Layer                    │
    └────────────────┬────────────────────────┘
                     │
    ┌────────────────▼────────────────────────┐
    │         API Gateway                     │
    └────────────────┬────────────────────────┘
                     │
         ┌───────────┴──────────┐
         │                      │
    ┌────▼──────┐         ┌────▼──────┐
    │Service 1  │         │Service 2  │
    └────┬──────┘         └────┬──────┘
         │                     │
         └────────┬────────────┘
                  │
         ┌────────▼──────────┐
         │   Database       │
         └──────────────────┘
"""

    def _mermaid_to_ascii_sequence(self, mermaid: str) -> str:
        """Convert Mermaid sequence to ASCII.

        Args:
            mermaid: Mermaid sequence code

        Returns:
            ASCII sequence diagram
        """
        return """
    Client          Server      Database
       │                │            │
       │───Request──────>│            │
       │                 │───Query───>│
       │                 │            │
       │                 │<──Result───│
       │<──Response──────│            │
       │                 │            │
"""

    def _mermaid_to_ascii_state(self, mermaid: str) -> str:
        """Convert Mermaid state to ASCII.

        Args:
            mermaid: Mermaid state code

        Returns:
            ASCII state diagram
        """
        return """
    [Start]
       │
       ▼
    ┌──────────┐
    │  Idle    │
    └────┬─────┘
         │
         ▼
    ┌──────────────┐
    │ Processing   │
    └────┬─────────┘
         │
         ▼
    ┌──────────────┐
    │ Validating   │
    └────┬─────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
  Valid     Error
    │         │
    ▼         ▼
 Complete   [Retry]
"""

    def _mermaid_to_ascii_graph(self, mermaid: str) -> str:
        """Convert Mermaid graph to ASCII.

        Args:
            mermaid: Mermaid graph code

        Returns:
            ASCII graph
        """
        return """
    ┌──────┐      ┌──────┐
    │ Node │──────│ Node │
    │  A   │      │  B   │
    └──────┘      └──────┘
       │              │
       │              │
       ▼              ▼
    ┌──────┐      ┌──────┐
    │ Node │──────│ Node │
    │  C   │      │  D   │
    └──────┘      └──────┘
"""

    def validate_diagram(self, diagram: str, format: DiagramFormat) -> Tuple[bool, List[str]]:
        """Validate diagram syntax.

        Args:
            diagram: Diagram code
            format: Diagram format

        Returns:
            Tuple of (is_valid, errors)
        """
        errors = []

        if not diagram or len(diagram.strip()) == 0:
            errors.append("Diagram is empty")
            return False, errors

        if format == DiagramFormat.MERMAID:
            # Basic Mermaid validation
            if not any(kw in diagram for kw in ["graph", "flowchart", "sequence", "stateDiagram", "erDiagram"]):
                errors.append("Invalid Mermaid diagram: missing diagram type declaration")

            # Check for balanced brackets
            if diagram.count("[") != diagram.count("]"):
                errors.append("Unbalanced brackets in diagram")

        return len(errors) == 0, errors

    def get_diagram_size_estimate(self, diagram: str) -> Dict[str, int]:
        """Estimate diagram rendering size.

        Args:
            diagram: Diagram code

        Returns:
            Dictionary with estimated width and height in pixels
        """
        lines = diagram.strip().split("\n")
        max_line_length = max(len(line) for line in lines) if lines else 0

        # Rough estimates
        estimated_width = max(400, min(1200, max_line_length * 15))
        estimated_height = max(300, min(800, len(lines) * 40))

        return {
            "width": estimated_width,
            "height": estimated_height,
            "lines": len(lines)
        }
