"""Callout generator for creating emphasis and information blocks.

Supports:
- Warnings and cautions
- Tips and tricks
- Definitions and terminology
- Examples and use cases
- Notes and important information
- Exercises and practice problems
"""

import logging
from typing import Dict, List, Optional, Tuple
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class CalloutType(str, Enum):
    """Types of callout boxes."""
    WARNING = "warning"
    TIP = "tip"
    NOTE = "note"
    DEFINITION = "definition"
    EXAMPLE = "example"
    EXERCISE = "exercise"
    IMPORTANT = "important"
    INFO = "info"
    SUCCESS = "success"
    DANGER = "danger"


class CalloutFormat(str, Enum):
    """Output format for callouts."""
    MARKDOWN = "markdown"
    HTML = "html"
    DOCOSAURUS_ADMONITION = "docosaurus_admonition"
    CUSTOM_BLOCK = "custom_block"


@dataclass
class CalloutSpec:
    """Specification for callout generation."""
    type: CalloutType
    title: str
    content: str
    format: CalloutFormat = CalloutFormat.MARKDOWN
    icon: Optional[str] = None
    color: Optional[str] = None
    collapsible: bool = False
    importance_level: int = 1  # 1-5, higher = more important


class CalloutGenerator:
    """Generate callout boxes and emphasis blocks."""

    def __init__(self, llm_client=None):
        """Initialize callout generator.

        Args:
            llm_client: Optional LLM client for generating callout content
        """
        self.llm_client = llm_client

        # Callout styling configuration
        self.callout_styles = {
            CalloutType.WARNING: {
                "icon": "⚠️",
                "color": "#ff9800",
                "bg_color": "#fff3e0"
            },
            CalloutType.TIP: {
                "icon": "💡",
                "color": "#4caf50",
                "bg_color": "#f1f8e9"
            },
            CalloutType.NOTE: {
                "icon": "📝",
                "color": "#2196f3",
                "bg_color": "#e3f2fd"
            },
            CalloutType.DEFINITION: {
                "icon": "📚",
                "color": "#9c27b0",
                "bg_color": "#f3e5f5"
            },
            CalloutType.EXAMPLE: {
                "icon": "🔍",
                "color": "#00bcd4",
                "bg_color": "#e0f2f1"
            },
            CalloutType.EXERCISE: {
                "icon": "✏️",
                "color": "#ff5722",
                "bg_color": "#fbe9e7"
            },
            CalloutType.IMPORTANT: {
                "icon": "❗",
                "color": "#f44336",
                "bg_color": "#ffebee"
            },
            CalloutType.INFO: {
                "icon": "ℹ️",
                "color": "#2196f3",
                "bg_color": "#e3f2fd"
            },
            CalloutType.SUCCESS: {
                "icon": "✅",
                "color": "#4caf50",
                "bg_color": "#f1f8e9"
            },
            CalloutType.DANGER: {
                "icon": "🚨",
                "color": "#f44336",
                "bg_color": "#ffebee"
            }
        }

    async def generate_from_description(
        self,
        description: str,
        callout_type: Optional[CalloutType] = None,
        title: Optional[str] = None,
        format: CalloutFormat = CalloutFormat.MARKDOWN
    ) -> str:
        """Generate callout from text description.

        Args:
            description: Description or content of the callout
            callout_type: Type of callout (auto-detect if None)
            title: Optional title for the callout
            format: Output format

        Returns:
            Generated callout as string
        """
        logger.debug(f"Generating {format.value} callout: {title or 'untitled'}")

        # Auto-detect callout type if not specified
        if callout_type is None:
            callout_type = self._detect_callout_type(description)

        # Generate title if not provided
        if not title:
            title = self._generate_callout_title(callout_type, description)

        spec = CalloutSpec(
            type=callout_type,
            title=title,
            content=description,
            format=format,
            icon=self.callout_styles[callout_type]["icon"],
            color=self.callout_styles[callout_type]["color"]
        )

        return await self.generate_from_spec(spec)

    async def generate_from_spec(self, spec: CalloutSpec) -> str:
        """Generate callout from structured specification.

        Args:
            spec: CalloutSpec with type, title, and content

        Returns:
            Generated callout as string
        """
        logger.debug(f"Generating {spec.type.value} callout from spec: {spec.title}")

        if spec.format == CalloutFormat.MARKDOWN:
            return self._spec_to_markdown(spec)
        elif spec.format == CalloutFormat.HTML:
            return self._spec_to_html(spec)
        elif spec.format == CalloutFormat.DOCOSAURUS_ADMONITION:
            return self._spec_to_docosaurus_admonition(spec)
        else:
            return self._spec_to_markdown(spec)

    def _detect_callout_type(self, description: str) -> CalloutType:
        """Auto-detect callout type from description.

        Args:
            description: Description text

        Returns:
            Detected CalloutType
        """
        description_lower = description.lower()

        if any(kw in description_lower for kw in ["warning", "caution", "be careful", "beware"]):
            return CalloutType.WARNING
        elif any(kw in description_lower for kw in ["tip", "trick", "hint", "best practice"]):
            return CalloutType.TIP
        elif any(kw in description_lower for kw in ["note", "notice", "remember", "keep in mind"]):
            return CalloutType.NOTE
        elif any(kw in description_lower for kw in ["definition", "define", "means", "is defined"]):
            return CalloutType.DEFINITION
        elif any(kw in description_lower for kw in ["example", "for instance", "such as", "e.g"]):
            return CalloutType.EXAMPLE
        elif any(kw in description_lower for kw in ["exercise", "problem", "practice", "try"]):
            return CalloutType.EXERCISE
        elif any(kw in description_lower for kw in ["important", "critical", "essential", "must"]):
            return CalloutType.IMPORTANT
        else:
            return CalloutType.INFO

    def _generate_callout_title(self, callout_type: CalloutType, description: str) -> str:
        """Generate appropriate title based on callout type.

        Args:
            callout_type: Type of callout
            description: Description text

        Returns:
            Generated title
        """
        titles = {
            CalloutType.WARNING: "Warning",
            CalloutType.TIP: "Tip",
            CalloutType.NOTE: "Note",
            CalloutType.DEFINITION: "Definition",
            CalloutType.EXAMPLE: "Example",
            CalloutType.EXERCISE: "Exercise",
            CalloutType.IMPORTANT: "Important",
            CalloutType.INFO: "Information",
            CalloutType.SUCCESS: "Success",
            CalloutType.DANGER: "Danger"
        }

        return titles.get(callout_type, "Note")

    def _spec_to_markdown(self, spec: CalloutSpec) -> str:
        """Convert CalloutSpec to Markdown format.

        Args:
            spec: CalloutSpec

        Returns:
            Markdown callout
        """
        # Simple markdown blockquote format
        icon = spec.icon or self.callout_styles[spec.type]["icon"]
        formatted_content = "\n".join([f"> {line}" for line in spec.content.split("\n")])

        return f"""{icon} **{spec.title}**

{formatted_content}"""

    def _spec_to_html(self, spec: CalloutSpec) -> str:
        """Convert CalloutSpec to HTML format.

        Args:
            spec: CalloutSpec

        Returns:
            HTML callout
        """
        style_info = self.callout_styles[spec.type]
        icon = spec.icon or style_info["icon"]
        color = spec.color or style_info["color"]
        bg_color = style_info["bg_color"]

        return f"""<div style="
    border-left: 4px solid {color};
    background-color: {bg_color};
    padding: 15px;
    margin: 20px 0;
    border-radius: 4px;
">
    <div style="font-weight: bold; color: {color}; margin-bottom: 10px;">
        {icon} {spec.title}
    </div>
    <div>
        {spec.content.replace(chr(10), '<br>')}
    </div>
</div>"""

    def _spec_to_docosaurus_admonition(self, spec: CalloutSpec) -> str:
        """Convert CalloutSpec to Docosaurus admonition format.

        Args:
            spec: CalloutSpec

        Returns:
            Docosaurus admonition
        """
        # Map CalloutType to Docosaurus admonition types
        admonition_type_map = {
            CalloutType.WARNING: "warning",
            CalloutType.TIP: "tip",
            CalloutType.NOTE: "note",
            CalloutType.DEFINITION: "info",
            CalloutType.EXAMPLE: "info",
            CalloutType.EXERCISE: "caution",
            CalloutType.IMPORTANT: "danger",
            CalloutType.INFO: "info",
            CalloutType.SUCCESS: "success",
            CalloutType.DANGER: "danger"
        }

        admonition_type = admonition_type_map.get(spec.type, "note")
        icon = spec.icon or self.callout_styles[spec.type]["icon"]

        return f"""::::{admonition_type} {icon} {spec.title}

{spec.content}

::::"""

    def generate_warning_callout(
        self,
        content: str,
        title: str = "Warning",
        format: CalloutFormat = CalloutFormat.MARKDOWN
    ) -> str:
        """Generate a warning callout.

        Args:
            content: Warning content
            title: Warning title
            format: Output format

        Returns:
            Warning callout
        """
        spec = CalloutSpec(
            type=CalloutType.WARNING,
            title=title,
            content=content,
            format=format,
            icon=self.callout_styles[CalloutType.WARNING]["icon"]
        )
        import asyncio
        return asyncio.run(self.generate_from_spec(spec))

    def generate_tip_callout(
        self,
        content: str,
        title: str = "Tip",
        format: CalloutFormat = CalloutFormat.MARKDOWN
    ) -> str:
        """Generate a tip callout.

        Args:
            content: Tip content
            title: Tip title
            format: Output format

        Returns:
            Tip callout
        """
        spec = CalloutSpec(
            type=CalloutType.TIP,
            title=title,
            content=content,
            format=format,
            icon=self.callout_styles[CalloutType.TIP]["icon"]
        )
        import asyncio
        return asyncio.run(self.generate_from_spec(spec))

    def generate_note_callout(
        self,
        content: str,
        title: str = "Note",
        format: CalloutFormat = CalloutFormat.MARKDOWN
    ) -> str:
        """Generate a note callout.

        Args:
            content: Note content
            title: Note title
            format: Output format

        Returns:
            Note callout
        """
        spec = CalloutSpec(
            type=CalloutType.NOTE,
            title=title,
            content=content,
            format=format,
            icon=self.callout_styles[CalloutType.NOTE]["icon"]
        )
        import asyncio
        return asyncio.run(self.generate_from_spec(spec))

    def generate_definition_callout(
        self,
        term: str,
        definition: str,
        format: CalloutFormat = CalloutFormat.MARKDOWN
    ) -> str:
        """Generate a definition callout.

        Args:
            term: Term to define
            definition: Definition text
            format: Output format

        Returns:
            Definition callout
        """
        spec = CalloutSpec(
            type=CalloutType.DEFINITION,
            title=term,
            content=definition,
            format=format,
            icon=self.callout_styles[CalloutType.DEFINITION]["icon"]
        )
        import asyncio
        return asyncio.run(self.generate_from_spec(spec))

    def generate_example_callout(
        self,
        example_text: str,
        title: str = "Example",
        format: CalloutFormat = CalloutFormat.MARKDOWN
    ) -> str:
        """Generate an example callout.

        Args:
            example_text: Example content
            title: Example title
            format: Output format

        Returns:
            Example callout
        """
        spec = CalloutSpec(
            type=CalloutType.EXAMPLE,
            title=title,
            content=example_text,
            format=format,
            icon=self.callout_styles[CalloutType.EXAMPLE]["icon"]
        )
        import asyncio
        return asyncio.run(self.generate_from_spec(spec))

    def validate_callout(self, callout: str, format: CalloutFormat) -> Tuple[bool, List[str]]:
        """Validate callout structure.

        Args:
            callout: Callout content
            format: Callout format

        Returns:
            Tuple of (is_valid, errors)
        """
        errors = []

        if not callout or len(callout.strip()) == 0:
            errors.append("Callout is empty")
            return False, errors

        if format == CalloutFormat.DOCOSAURUS_ADMONITION:
            if "::::" not in callout:
                errors.append("Missing admonition markers (::::)")

        elif format == CalloutFormat.HTML:
            if "<div" not in callout or "</div>" not in callout:
                errors.append("Invalid HTML callout structure")

        return len(errors) == 0, errors

    def get_callout_emphasis_level(self, callout_type: CalloutType) -> int:
        """Get emphasis level for callout type.

        Args:
            callout_type: Type of callout

        Returns:
            Emphasis level (1-5, higher = more emphasized)
        """
        emphasis_map = {
            CalloutType.WARNING: 4,
            CalloutType.TIP: 2,
            CalloutType.NOTE: 2,
            CalloutType.DEFINITION: 3,
            CalloutType.EXAMPLE: 2,
            CalloutType.EXERCISE: 4,
            CalloutType.IMPORTANT: 5,
            CalloutType.INFO: 2,
            CalloutType.SUCCESS: 3,
            CalloutType.DANGER: 5
        }

        return emphasis_map.get(callout_type, 2)

    def get_callout_metadata(self, spec: CalloutSpec) -> Dict[str, any]:
        """Get metadata for a callout.

        Args:
            spec: CalloutSpec

        Returns:
            Dictionary with callout metadata
        """
        style_info = self.callout_styles[spec.type]

        return {
            "type": spec.type.value,
            "title": spec.title,
            "format": spec.format.value,
            "icon": spec.icon or style_info["icon"],
            "color": spec.color or style_info["color"],
            "bg_color": style_info["bg_color"],
            "emphasis_level": self.get_callout_emphasis_level(spec.type),
            "content_length": len(spec.content),
            "is_collapsible": spec.collapsible
        }
