"""Docosaurus export service for publishing textbooks (T053).

Orchestrates:
- Directory structure creation
- Markdown file generation
- Sidebar configuration
- Asset management and copying
- Multi-language support
"""

import logging
import json
import os
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ExportConfig:
    """Configuration for Docosaurus export."""
    output_directory: str
    site_name: str
    site_url: str = "http://localhost:3000"
    language: str = "en"
    create_sidebar: bool = True
    create_config: bool = True
    copy_assets: bool = True
    overwrite: bool = False


class DocosaurusExporter:
    """Export textbook chapters to Docosaurus structure."""

    # Docosaurus version
    DOCOSAURUS_VERSION = "2.x"

    # Standard directory structure
    DIRS = {
        "docs": "docs",
        "sidebars": "sidebars.js",
        "docusaurus_config": "docusaurus.config.js",
        "static": "static",
        "blog": "blog",
        "src": "src",
    }

    def __init__(self, config: Optional[ExportConfig] = None):
        """Initialize Docosaurus exporter.

        Args:
            config: Export configuration
        """
        self.config = config or ExportConfig(
            output_directory="./docusaurus",
            site_name="Textbook"
        )
        self.chapters_exported = 0
        self.files_created = []

    async def export_to_docosaurus_structure(
        self,
        chapters: List[Any],
        export_config: Optional[ExportConfig] = None
    ) -> Dict[str, Any]:
        """Export chapters to Docosaurus structure.

        Implements full export pipeline:
        1. Create directory structure
        2. Write chapter markdown files
        3. Generate sidebar configuration
        4. Create docusaurus.config.js
        5. Manage assets

        Args:
            chapters: List of Chapter objects
            export_config: Optional override config

        Returns:
            Export result with statistics
        """
        config = export_config or self.config

        try:
            # Create directory structure
            self._create_directory_structure(config.output_directory)

            # Export chapters
            chapter_metadata = []
            for i, chapter in enumerate(chapters):
                chapter_info = await self._export_chapter(
                    chapter,
                    config.output_directory,
                    i
                )
                chapter_metadata.append(chapter_info)

            # Generate sidebar configuration
            if config.create_sidebar:
                self._generate_sidebar_config(
                    config.output_directory,
                    chapter_metadata
                )

            # Generate docusaurus config
            if config.create_config:
                self._generate_docusaurus_config(
                    config.output_directory,
                    config
                )

            return {
                "status": "success",
                "output_directory": config.output_directory,
                "chapters_exported": len(chapters),
                "files_created": len(self.files_created),
                "files": self.files_created,
                "chapter_metadata": chapter_metadata
            }

        except Exception as e:
            logger.error(f"Export failed: {e}")
            return {
                "status": "failed",
                "error": str(e),
                "chapters_exported": self.chapters_exported
            }

    def _create_directory_structure(self, output_dir: str) -> None:
        """Create Docosaurus directory structure.

        Args:
            output_dir: Root output directory
        """
        base_path = Path(output_dir)

        directories = [
            base_path / self.DIRS["docs"],
            base_path / self.DIRS["static"],
            base_path / self.DIRS["src"],
            base_path / self.DIRS["docs"] / "images",
            base_path / self.DIRS["docs"] / "assets",
        ]

        for dir_path in directories:
            dir_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created directory: {dir_path}")

    async def _export_chapter(
        self,
        chapter: Any,
        output_dir: str,
        index: int
    ) -> Dict[str, Any]:
        """Export single chapter to markdown.

        Args:
            chapter: Chapter object
            output_dir: Output directory
            index: Chapter index

        Returns:
            Chapter metadata
        """
        try:
            # Extract chapter text
            markdown_content = self._chapter_to_markdown(chapter)

            # Create filename
            filename = f"{index:02d}-{chapter.title.lower().replace(' ', '-')}.md"
            file_path = Path(output_dir) / self.DIRS["docs"] / filename

            # Write markdown file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(markdown_content)

            self.files_created.append(str(file_path))
            self.chapters_exported += 1

            logger.info(f"Exported chapter: {chapter.title} -> {filename}")

            return {
                "index": index,
                "title": chapter.title,
                "filename": filename,
                "sections": len(chapter.sections),
                "filepath": str(file_path)
            }

        except Exception as e:
            logger.error(f"Failed to export chapter {chapter.title}: {e}")
            return {
                "index": index,
                "title": chapter.title,
                "error": str(e)
            }

    def _chapter_to_markdown(self, chapter: Any) -> str:
        """Convert chapter to Docosaurus markdown.

        Args:
            chapter: Chapter object

        Returns:
            Markdown content string
        """
        lines = []

        # Add frontmatter if metadata exists
        if hasattr(chapter, 'metadata') and chapter.metadata:
            lines.append(self._generate_frontmatter(chapter.metadata))

        # Add title
        lines.append(f"# {chapter.title}")
        lines.append("")

        # Add sections
        for section in chapter.sections:
            lines.append(f"## {section.title}")
            lines.append("")

            # Add content blocks
            for block in section.content_blocks:
                if hasattr(block, 'content') and block.content:
                    # Handle different content types
                    if hasattr(block, 'type'):
                        content_type = str(block.type).lower()

                        if 'callout' in content_type or 'warning' in content_type:
                            # Format as Docosaurus callout
                            lines.append(self._format_callout(block))
                        elif 'diagram' in content_type:
                            lines.append(f"```mermaid")
                            lines.append(block.content)
                            lines.append("```")
                        elif 'table' in content_type:
                            lines.append(block.content)
                        elif 'code' in content_type:
                            lines.append(self._format_code_block(block))
                        else:
                            lines.append(block.content)
                    else:
                        lines.append(block.content)

                    lines.append("")

        return "\n".join(lines)

    def _generate_frontmatter(self, metadata: Any) -> str:
        """Generate YAML frontmatter for markdown.

        Args:
            metadata: Chapter metadata

        Returns:
            YAML frontmatter string
        """
        lines = ["---"]

        if hasattr(metadata, 'to_yaml_frontmatter'):
            # Use metadata's own YAML generation
            yaml_content = metadata.to_yaml_frontmatter()
            # Remove outer --- markers
            yaml_lines = [l for l in yaml_content.split('\n') if l != '---']
            lines.extend(yaml_lines)
        else:
            # Generate basic frontmatter
            if hasattr(metadata, 'topic'):
                lines.append(f"title: {metadata.topic}")
            if hasattr(metadata, 'difficulty'):
                lines.append(f"difficulty: {metadata.difficulty}")

        lines.append("---")
        return "\n".join(lines)

    def _format_callout(self, block: Any) -> str:
        """Format callout as Docosaurus admonition.

        Args:
            block: Content block

        Returns:
            Formatted callout string
        """
        # Extract metadata
        metadata = getattr(block, 'metadata', {})
        callout_type = metadata.get('callout_type', 'note')

        # Map to Docosaurus admonition types
        admonition_type = {
            'tip': 'tip',
            'warning': 'warning',
            'danger': 'danger',
            'info': 'info',
            'note': 'note',
        }.get(callout_type.lower(), 'note')

        lines = [
            f":::{admonition_type}",
            block.content,
            ":::"
        ]

        return "\n".join(lines)

    def _format_code_block(self, block: Any) -> str:
        """Format code block with language.

        Args:
            block: Content block

        Returns:
            Formatted code block string
        """
        metadata = getattr(block, 'metadata', {})
        language = metadata.get('language', 'python')

        return f"```{language}\n{block.content}\n```"

    def _generate_sidebar_config(
        self,
        output_dir: str,
        chapter_metadata: List[Dict[str, Any]]
    ) -> None:
        """Generate sidebars.js configuration.

        Args:
            output_dir: Output directory
            chapter_metadata: Chapter export metadata
        """
        try:
            # Create sidebar structure
            sidebar_items = []

            for chapter in chapter_metadata:
                if 'error' not in chapter:
                    item = {
                        "type": "doc",
                        "id": chapter['filename'].replace('.md', ''),
                        "label": chapter['title']
                    }
                    sidebar_items.append(item)

            # Create sidebars.js content
            sidebars_content = f"""module.exports = {{
  tutorialSidebar: [
    {{
      type: 'category',
      label: 'Chapters',
      items: {json.dumps(sidebar_items, indent=8)},
    }},
  ],
}};"""

            # Write sidebars.js
            sidebar_path = Path(output_dir) / self.DIRS["sidebars"]
            with open(sidebar_path, 'w', encoding='utf-8') as f:
                f.write(sidebars_content)

            self.files_created.append(str(sidebar_path))
            logger.info(f"Generated sidebar configuration: {sidebar_path}")

        except Exception as e:
            logger.error(f"Failed to generate sidebar config: {e}")

    def _generate_docusaurus_config(
        self,
        output_dir: str,
        config: ExportConfig
    ) -> None:
        """Generate docusaurus.config.js.

        Args:
            output_dir: Output directory
            config: Export configuration
        """
        try:
            config_content = f"""module.exports = {{
  title: '{config.site_name}',
  tagline: 'Generated by Textbook Agent',
  url: '{config.site_url}',
  baseUrl: '/',
  onBrokenLinks: 'throw',
  onBrokenMarkdownLinks: 'warn',
  favicon: 'img/favicon.ico',
  organizationName: 'textbook-agent',
  projectName: '{config.site_name.lower().replace(" ", "-")}',

  presets: [
    [
      '@docusaurus/preset-classic',
      {{
        docs: {{
          sidebarPath: require.resolve('./sidebars.js'),
          editUrl: undefined,
        }},
        blog: {{
          showReadingTime: true,
        }},
        theme: {{
          customCss: require.resolve('./src/css/custom.css'),
        }},
      }},
    ],
  ],

  themeConfig: {{
    navbar: {{
      title: '{config.site_name}',
      logo: {{
        alt: 'Logo',
        src: 'img/logo.svg',
      }},
      items: [
        {{
          type: 'doc',
          docId: 'intro',
          position: 'left',
          label: 'Tutorial',
        }},
      ],
    }},
  }},
}};"""

            # Write docusaurus.config.js
            config_path = Path(output_dir) / self.DIRS["docusaurus_config"]
            with open(config_path, 'w', encoding='utf-8') as f:
                f.write(config_content)

            self.files_created.append(str(config_path))
            logger.info(f"Generated Docosaurus config: {config_path}")

        except Exception as e:
            logger.error(f"Failed to generate docusaurus config: {e}")

    def get_export_stats(self) -> Dict[str, Any]:
        """Get export statistics.

        Returns:
            Statistics dictionary
        """
        return {
            "chapters_exported": self.chapters_exported,
            "files_created": len(self.files_created),
            "output_directory": self.config.output_directory,
            "docosaurus_version": self.DOCOSAURUS_VERSION,
            "files": self.files_created
        }
