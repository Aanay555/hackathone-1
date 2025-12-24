"""Urdu content exporter for publishing to Docosaurus with RTL support.

Implements:
- RTL CSS and typography configuration
- Urdu-specific font and encoding setup
- Docosaurus structure for RTL content
- Proper Unicode handling
"""

import logging
import json
import os
from typing import Dict, List, Any, Optional
from pathlib import Path
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class UrduExportConfig:
    """Configuration for Urdu content export."""
    output_directory: str
    site_name: str
    site_name_urdu: str
    language: str = "ur"
    dir_rtl: bool = True
    font_family: str = "Noto Naskh Arabic, Arial Unicode MS, Segoe UI"
    default_number_format: str = "arabic"  # 'arabic' or 'english'


class UrduExporter:
    """Export translated Urdu chapters to Docosaurus with full RTL support."""

    # RTL-compatible CSS
    RTL_CSS_TEMPLATE = """
/* RTL and Urdu-specific styling */
html[dir="rtl"] {
    direction: rtl;
    text-align: right;
}

html[dir="rtl"] body {
    direction: rtl;
    font-family: {font_family};
}

/* Heading styles for RTL */
html[dir="rtl"] h1,
html[dir="rtl"] h2,
html[dir="rtl"] h3,
html[dir="rtl"] h4,
html[dir="rtl"] h5,
html[dir="rtl"] h6 {{
    text-align: right;
    direction: rtl;
    font-weight: 600;
}}

/* List items for RTL */
html[dir="rtl"] ul,
html[dir="rtl"] ol {{
    margin-right: 1.5rem;
    margin-left: 0;
    padding-right: 1.5rem;
    padding-left: 0;
}}

html[dir="rtl"] li {{
    text-align: right;
    direction: rtl;
}}

/* Code blocks */
html[dir="rtl"] code,
html[dir="rtl"] pre {{
    font-family: 'Courier New', monospace;
    direction: ltr;
    text-align: left;
}}

/* Blockquotes */
html[dir="rtl"] blockquote {{
    border-left: none;
    border-right: 4px solid #ccc;
    padding-right: 1rem;
    padding-left: 0;
    margin-right: 1rem;
    margin-left: 0;
}}

/* Tables */
html[dir="rtl"] table {{
    text-align: right;
    direction: rtl;
}}

html[dir="rtl"] th,
html[dir="rtl"] td {{
    text-align: right;
    direction: rtl;
    padding-right: 0.75rem;
    padding-left: 0;
}}

/* Navigation */
html[dir="rtl"] nav {{
    direction: rtl;
    text-align: right;
}}

html[dir="rtl"] .navbar-item {{
    margin-left: 0;
    margin-right: 1rem;
}}

/* Sidebar */
html[dir="rtl"] .sidebar {{
    right: 0;
    left: auto;
}}

/* Pagination and buttons */
html[dir="rtl"] button,
html[dir="rtl"] .btn {{
    direction: rtl;
}}

/* Line height for Arabic typography */
html[dir="rtl"] p {{
    line-height: 1.8;
}}

/* Proper spacing for Urdu text */
html[dir="rtl"] {{
    word-spacing: 0.1em;
    letter-spacing: 0.02em;
}}
"""

    def __init__(self, config: Optional[UrduExportConfig] = None):
        """Initialize Urdu exporter.

        Args:
            config: Urdu export configuration
        """
        self.config = config or UrduExportConfig(
            output_directory="./docosaurus_ur",
            site_name="Textbook",
            site_name_urdu="درسی کتاب"
        )
        self.chapters_exported = 0
        self.files_created = []

    async def export_urdu_chapters(
        self,
        chapters: List[Any],
        export_config: Optional[UrduExportConfig] = None
    ) -> Dict[str, Any]:
        """Export Urdu chapters to Docosaurus with RTL support.

        Args:
            chapters: List of translated Urdu chapters
            export_config: Optional override config

        Returns:
            Export result with statistics
        """
        config = export_config or self.config

        try:
            logger.info(f"Starting Urdu export to {config.output_directory}")

            # Create directory structure
            self._create_rtl_directory_structure(config.output_directory)

            # Export chapters
            chapter_metadata = []
            for i, chapter in enumerate(chapters):
                chapter_info = await self._export_urdu_chapter(
                    chapter,
                    config.output_directory,
                    i
                )
                chapter_metadata.append(chapter_info)

            # Generate RTL sidebar
            self._generate_rtl_sidebar(
                config.output_directory,
                chapter_metadata
            )

            # Generate RTL docusaurus config
            self._generate_rtl_config(config.output_directory, config)

            # Generate RTL CSS
            self._generate_rtl_css(config.output_directory, config)

            # Generate locale config
            self._generate_locale_config(config.output_directory, config)

            return {
                "status": "success",
                "output_directory": config.output_directory,
                "chapters_exported": len(chapters),
                "files_created": len(self.files_created),
                "files": self.files_created,
                "chapter_metadata": chapter_metadata,
                "rtl_support": True,
                "language": config.language
            }

        except Exception as e:
            logger.error(f"Urdu export failed: {e}")
            return {
                "status": "failed",
                "error": str(e),
                "chapters_exported": self.chapters_exported
            }

    def _create_rtl_directory_structure(self, output_dir: str) -> None:
        """Create Docosaurus directory structure for RTL content.

        Args:
            output_dir: Root output directory
        """
        base_path = Path(output_dir)

        directories = [
            base_path / "docs" / "ur",  # Urdu-specific docs
            base_path / "static" / "fonts",  # Urdu fonts
            base_path / "src" / "css",  # RTL CSS
            base_path / "i18n" / "ur",  # Localization
        ]

        for dir_path in directories:
            dir_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created directory: {dir_path}")

    async def _export_urdu_chapter(
        self,
        chapter: Any,
        output_dir: str,
        index: int
    ) -> Dict[str, Any]:
        """Export single Urdu chapter with RTL metadata.

        Args:
            chapter: Translated Urdu chapter
            output_dir: Output directory
            index: Chapter index

        Returns:
            Chapter metadata
        """
        try:
            # Extract chapter content
            markdown_content = self._chapter_to_urdu_markdown(chapter)

            # Create filename (Urdu slugified)
            filename = f"{index:02d}-{self._slugify_urdu(chapter.title)}.md"
            file_path = Path(output_dir) / "docs" / "ur" / filename

            # Write markdown file with UTF-8 encoding
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(markdown_content)

            self.files_created.append(str(file_path))
            self.chapters_exported += 1

            logger.info(f"Exported Urdu chapter: {chapter.title} → {filename}")

            return {
                "index": index,
                "title": chapter.title,
                "title_urdu": getattr(chapter, 'title_urdu', chapter.title),
                "filename": filename,
                "filepath": str(file_path),
                "direction": "rtl",
                "language": "ur"
            }

        except Exception as e:
            logger.error(f"Failed to export Urdu chapter: {e}")
            return {
                "index": index,
                "title": chapter.title,
                "error": str(e)
            }

    def _chapter_to_urdu_markdown(self, chapter: Any) -> str:
        """Convert chapter to Urdu markdown with RTL metadata.

        Args:
            chapter: Chapter object

        Returns:
            Markdown content with RTL frontmatter
        """
        lines = []

        # Add RTL frontmatter
        lines.append("---")
        lines.append('direction: "rtl"')
        lines.append('lang: "ur"')

        if hasattr(chapter, 'title_urdu'):
            lines.append(f'title: "{chapter.title_urdu}"')
        elif hasattr(chapter, 'title'):
            lines.append(f'title: "{chapter.title}"')

        if hasattr(chapter, 'metadata') and chapter.metadata:
            if hasattr(chapter.metadata, 'difficulty'):
                lines.append(f'difficulty: {chapter.metadata.difficulty}')
            if hasattr(chapter.metadata, 'duration_minutes'):
                lines.append(f'duration_minutes: {chapter.metadata.duration_minutes}')

        lines.append("---")
        lines.append("")

        # Add title
        if hasattr(chapter, 'title'):
            title = getattr(chapter, 'title_urdu', chapter.title)
            lines.append(f"# {title}")
            lines.append("")

        # Add sections
        if hasattr(chapter, 'sections'):
            for section in chapter.sections:
                if hasattr(section, 'title'):
                    section_title = getattr(section, 'title_urdu', section.title)
                    lines.append(f"## {section_title}")
                    lines.append("")

                if hasattr(section, 'content_blocks'):
                    for block in section.content_blocks:
                        if hasattr(block, 'content'):
                            lines.append(block.content)
                            lines.append("")

        return "\n".join(lines)

    def _generate_rtl_sidebar(
        self,
        output_dir: str,
        chapter_metadata: List[Dict[str, Any]]
    ) -> None:
        """Generate RTL-compatible sidebar configuration.

        Args:
            output_dir: Output directory
            chapter_metadata: Chapter metadata list
        """
        try:
            sidebar_items = []

            for chapter in chapter_metadata:
                if 'error' not in chapter:
                    item = {
                        "type": "doc",
                        "id": chapter['filename'].replace('.md', ''),
                        "label": chapter.get('title_urdu', chapter['title'])
                    }
                    sidebar_items.append(item)

            # Create sidebar configuration
            sidebars_content = f"""module.exports = {{
  tutorialSidebar: [
    {{
      type: 'category',
      label: 'فصلیں',
      direction: 'rtl',
      items: {json.dumps(sidebar_items, ensure_ascii=False, indent=8)},
    }},
  ],
}};"""

            sidebar_path = Path(output_dir) / "sidebars_ur.js"
            with open(sidebar_path, 'w', encoding='utf-8') as f:
                f.write(sidebars_content)

            self.files_created.append(str(sidebar_path))
            logger.info(f"Generated RTL sidebar: {sidebar_path}")

        except Exception as e:
            logger.error(f"Failed to generate RTL sidebar: {e}")

    def _generate_rtl_config(
        self,
        output_dir: str,
        config: UrduExportConfig
    ) -> None:
        """Generate Docosaurus configuration for RTL support.

        Args:
            output_dir: Output directory
            config: Export configuration
        """
        try:
            config_content = f"""module.exports = {{
  title: '{config.site_name_urdu}',
  tagline: 'درسی کتاب - Urdu Translation',
  url: 'https://textbook-ur.example.com',
  baseUrl: '/',
  onBrokenLinks: 'throw',
  onBrokenMarkdownLinks: 'warn',
  favicon: 'img/favicon.ico',
  organizationName: 'textbook-agent',
  projectName: '{config.site_name.lower().replace(" ", "-")}-ur',

  i18n: {{
    defaultLocale: 'ur',
    locales: ['ur', 'en'],
  }},

  presets: [
    [
      '@docusaurus/preset-classic',
      {{
        docs: {{
          sidebarPath: require.resolve('./sidebars_ur.js'),
          editUrl: undefined,
          dir: 'docs/ur',
        }},
        blog: {{
          showReadingTime: true,
          dir: 'blog/ur',
        }},
        theme: {{
          customCss: require.resolve('./src/css/custom_rtl.css'),
        }},
      }},
    ],
  ],

  themeConfig: {{
    colorMode: {{
      defaultMode: 'light',
      disableSwitch: false,
    }},
    navbar: {{
      title: '{config.site_name_urdu}',
      direction: 'rtl',
      logo: {{
        alt: 'لوگو',
        src: 'img/logo.svg',
      }},
      items: [
        {{
          type: 'doc',
          docId: 'intro',
          position: 'left',
          label: 'درس',
        }},
      ],
    }},
    footer: {{
      style: 'dark',
      links: [
        {{
          title: 'درسی کتاب',
          items: [
            {{
              label: 'فصلیں',
              to: '/docs/intro',
            }},
          ],
        }},
      ],
      copyright: 'حقوق محفوظ ہیں © 2025',
    }},
  }},
}};"""

            config_path = Path(output_dir) / "docusaurus_ur.config.js"
            with open(config_path, 'w', encoding='utf-8') as f:
                f.write(config_content)

            self.files_created.append(str(config_path))
            logger.info(f"Generated RTL Docosaurus config: {config_path}")

        except Exception as e:
            logger.error(f"Failed to generate RTL config: {e}")

    def _generate_rtl_css(
        self,
        output_dir: str,
        config: UrduExportConfig
    ) -> None:
        """Generate RTL-specific CSS file.

        Args:
            output_dir: Output directory
            config: Export configuration
        """
        try:
            css_content = self.RTL_CSS_TEMPLATE.format(
                font_family=config.font_family
            )

            css_path = Path(output_dir) / "src" / "css" / "custom_rtl.css"
            with open(css_path, 'w', encoding='utf-8') as f:
                f.write(css_content)

            self.files_created.append(str(css_path))
            logger.info(f"Generated RTL CSS: {css_path}")

        except Exception as e:
            logger.error(f"Failed to generate RTL CSS: {e}")

    def _generate_locale_config(
        self,
        output_dir: str,
        config: UrduExportConfig
    ) -> None:
        """Generate i18n locale configuration.

        Args:
            output_dir: Output directory
            config: Export configuration
        """
        try:
            locale_config = {
                "label": "اردو",
                "language": "ur",
                "direction": "rtl",
                "htmlLang": "ur-PK",
                "calendar": "Islamic",
                "numberFormat": config.default_number_format,
                "fonts": [
                    {
                        "family": "Noto Naskh Arabic",
                        "url": "/fonts/NotoNaskhArabic.ttf"
                    }
                ]
            }

            locale_path = Path(output_dir) / "i18n" / "ur" / "config.json"
            with open(locale_path, 'w', encoding='utf-8') as f:
                json.dump(locale_config, f, ensure_ascii=False, indent=2)

            self.files_created.append(str(locale_path))
            logger.info(f"Generated locale config: {locale_path}")

        except Exception as e:
            logger.error(f"Failed to generate locale config: {e}")

    def _slugify_urdu(self, text: str) -> str:
        """Create URL-friendly slug from Urdu text.

        Args:
            text: Urdu text to slugify

        Returns:
            URL-friendly slug
        """
        # Simple slugification: use romanization or hash for Urdu
        # For now, use hash-based approach
        import hashlib
        hash_obj = hashlib.md5(text.encode('utf-8'))
        return hash_obj.hexdigest()[:8]

    def get_export_stats(self) -> Dict[str, Any]:
        """Get export statistics.

        Returns:
            Statistics dictionary
        """
        return {
            "chapters_exported": self.chapters_exported,
            "files_created": len(self.files_created),
            "output_directory": self.config.output_directory,
            "language": self.config.language,
            "rtl_support": True,
            "files": self.files_created
        }
