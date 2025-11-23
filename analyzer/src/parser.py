"""
Marp Markdown Parser for Information-Theory-Based Presentation Optimizer

Parses Marp markdown presentations to extract:
- Frontmatter (YAML configuration)
- Slides (delimited by ## headings or --- separators)
- Content chunks (headings, bullets, paragraphs, code, tables, diagrams)
- Mermaid diagram nodes for cognitive load calculation
"""

import re
import yaml
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass, field


# T007: Slide data class
@dataclass
class Slide:
    """Represents a single slide in a presentation."""
    number: int
    title: str
    content_chunks: List['ContentChunk'] = field(default_factory=list)
    classes: List[str] = field(default_factory=list)
    raw_markdown: str = ""


# T008: ContentChunk data class
@dataclass
class ContentChunk:
    """Represents a single information unit within a slide."""
    type: str  # "heading", "bullet", "paragraph", "code", "table", "mermaid", "image"
    content: str
    weight: float = 1.0  # Configurable weight for cognitive load


class MarpParser:
    """Parser for Marp markdown presentations."""

    def __init__(self, content: str):
        """
        Initialize parser with markdown content.

        Args:
            content: Raw markdown content from .md file
        """
        self.content = content
        self.frontmatter: Dict = {}
        self.slides: List[Slide] = []

    # T009: YAML frontmatter parser
    def parse_frontmatter(self) -> Dict:
        """
        Extract YAML frontmatter from markdown.

        Returns:
            Dictionary with frontmatter configuration (header, footer, headingDivider, etc.)
        """
        frontmatter_match = re.match(r'^---\n(.*?)\n---', self.content, re.DOTALL)
        if frontmatter_match:
            try:
                self.frontmatter = yaml.safe_load(frontmatter_match.group(1))
                return self.frontmatter
            except yaml.YAMLError as e:
                print(f"Warning: Failed to parse frontmatter: {e}")
                return {}
        return {}

    # T010: Slide delimiter detector
    def split_slides(self) -> List[str]:
        """
        Split markdown into individual slides based on delimiters.

        Uses:
        - headingDivider: 2 → ## headings create slides
        - Manual --- separators

        Returns:
            List of raw markdown strings, one per slide
        """
        # Remove frontmatter first
        content_without_frontmatter = re.sub(r'^---\n.*?\n---\n', '', self.content, count=1, flags=re.DOTALL)

        heading_divider = self.frontmatter.get('headingDivider', None)

        if heading_divider == 2:
            # Split by ## headings AND manual --- separators
            # Use lookbehind to keep the delimiter in the split
            slides_raw = re.split(r'(?=\n##\s)|^---$', content_without_frontmatter, flags=re.MULTILINE)
        else:
            # Split only by manual --- separators
            slides_raw = re.split(r'^---$', content_without_frontmatter, flags=re.MULTILINE)

        # Filter out empty slides
        slides_raw = [s.strip() for s in slides_raw if s.strip()]
        return slides_raw

    # T013: Slide class detector
    def extract_slide_classes(self, markdown: str) -> List[str]:
        """
        Extract slide class directives from HTML comments.

        Example: <!-- _class: hero --> → ["hero"]

        Args:
            markdown: Slide markdown content

        Returns:
            List of class names
        """
        class_matches = re.findall(r'<!--\s*_class:\s*([^-]+?)-->', markdown)
        if class_matches:
            # Split by whitespace to handle multiple classes
            classes = class_matches[0].strip().split()
            return classes
        return []

    # T011: Content chunker
    def chunk_content(self, markdown: str) -> List[ContentChunk]:
        """
        Categorize content within a slide into information chunks.

        Chunk types:
        - heading_h2, heading_h3: Headings
        - bullet: List items
        - paragraph: Text paragraphs
        - code: Code blocks
        - table: Tables
        - mermaid: Mermaid diagrams (with node counting)
        - image: Images

        Args:
            markdown: Slide markdown content

        Returns:
            List of ContentChunk objects
        """
        chunks = []

        # Remove HTML comments (not visible content)
        markdown_visible = re.sub(r'<!--.*?-->', '', markdown, flags=re.DOTALL)

        # Extract headings
        for match in re.finditer(r'^(#{2,3})\s+(.+)$', markdown_visible, re.MULTILINE):
            level = len(match.group(1))
            chunk_type = f"heading_h{level}"
            chunks.append(ContentChunk(type=chunk_type, content=match.group(2)))

        # Extract bullets (list items)
        for match in re.finditer(r'^\s*[-*]\s+(.+)$', markdown_visible, re.MULTILINE):
            chunks.append(ContentChunk(type="bullet", content=match.group(1)))

        # Extract code blocks
        for match in re.finditer(r'```[\w]*\n(.*?)```', markdown_visible, re.DOTALL):
            code_content = match.group(1)
            # Check if it's a Mermaid diagram
            if match.group(0).startswith('```mermaid'):
                # Count Mermaid nodes
                node_count = self.count_mermaid_nodes(code_content)
                # Create one chunk per node for cognitive load
                for i in range(node_count):
                    chunks.append(ContentChunk(type="mermaid_node", content=f"Node {i+1}"))
            else:
                # Regular code block - count lines
                lines = [l for l in code_content.split('\n') if l.strip()]
                for line in lines:
                    chunks.append(ContentChunk(type="code_line", content=line))

        # Extract tables
        for match in re.finditer(r'^\|(.+)\|$', markdown_visible, re.MULTILINE):
            # Skip table separator lines (e.g., |---|---|)
            if not re.match(r'^\|[\s\-|]+\|$', match.group(0)):
                chunks.append(ContentChunk(type="table_row", content=match.group(1)))

        # Extract images
        for match in re.finditer(r'!\[([^\]]*)\]\(([^\)]+)\)', markdown_visible):
            chunks.append(ContentChunk(type="image", content=match.group(1) or match.group(2)))

        # Extract paragraphs (sentences not captured by other rules)
        # Remove all matched content first
        remaining = markdown_visible
        remaining = re.sub(r'^#{2,3}\s+.+$', '', remaining, flags=re.MULTILINE)
        remaining = re.sub(r'^\s*[-*]\s+.+$', '', remaining, flags=re.MULTILINE)
        remaining = re.sub(r'```[\w]*\n.*?```', '', remaining, flags=re.DOTALL)
        remaining = re.sub(r'^\|.+\|$', '', remaining, flags=re.MULTILINE)
        remaining = re.sub(r'!\[.*?\]\(.*?\)', '', remaining)

        # Split into sentences
        sentences = re.split(r'[.!?]+\s+', remaining)
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) > 20:  # Ignore very short fragments
                chunks.append(ContentChunk(type="sentence", content=sentence))

        return chunks

    # T012: Mermaid node counter
    def count_mermaid_nodes(self, mermaid_code: str) -> int:
        """
        Count nodes in a Mermaid diagram.

        Nodes are lines like:
        - A[Label] --> B
        - NODE1[Text]
        - START --> END

        Args:
            mermaid_code: Mermaid diagram code

        Returns:
            Number of nodes (distinct node IDs)
        """
        # Extract node IDs (alphanumeric identifiers before brackets, arrows, or edges)
        node_ids = set()

        # Pattern 1: Nodes with brackets: A[Label], NODE1[Text]
        for match in re.finditer(r'\b([A-Z_][A-Z0-9_]*)\[', mermaid_code):
            node_ids.add(match.group(1))

        # Pattern 2: Nodes in arrows: A --> B, START -.-> END
        for match in re.finditer(r'\b([A-Z_][A-Z0-9_]*)\s*(?:-->|-.->|===>)', mermaid_code):
            node_ids.add(match.group(1))
        for match in re.finditer(r'(?:-->|-.->|===>)\s*([A-Z_][A-Z0-9_]*)\b', mermaid_code):
            node_ids.add(match.group(1))

        # Pattern 3: Lowercase nodes (common in flowcharts)
        for match in re.finditer(r'\b([a-z][a-z0-9_]*)\[', mermaid_code):
            node_ids.add(match.group(1))

        return len(node_ids)

    def parse(self) -> Tuple[Dict, List[Slide]]:
        """
        Parse entire presentation.

        Returns:
            Tuple of (frontmatter dict, list of Slide objects)
        """
        # Parse frontmatter
        self.parse_frontmatter()

        # Split into slides
        slides_raw = self.split_slides()

        # Parse each slide
        self.slides = []
        for i, slide_markdown in enumerate(slides_raw, 1):
            # Extract title (first H2 heading)
            title_match = re.search(r'^##\s+(.+)$', slide_markdown, re.MULTILINE)
            title = title_match.group(1) if title_match else f"Slide {i} (Untitled)"

            # Extract classes
            classes = self.extract_slide_classes(slide_markdown)

            # Chunk content
            chunks = self.chunk_content(slide_markdown)

            slide = Slide(
                number=i,
                title=title,
                content_chunks=chunks,
                classes=classes,
                raw_markdown=slide_markdown
            )
            self.slides.append(slide)

        return self.frontmatter, self.slides


def parse_presentation(file_path: str) -> Tuple[Dict, List[Slide]]:
    """
    Parse a Marp presentation file.

    Args:
        file_path: Path to .md file

    Returns:
        Tuple of (frontmatter dict, list of Slide objects)
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    parser = MarpParser(content)
    return parser.parse()
