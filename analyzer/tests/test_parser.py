"""
Unit tests for Marp markdown parser.

Tests:
- Frontmatter extraction
- Slide splitting
- Content chunking
- Mermaid node counting
- Slide class detection
"""

import pytest
from src.parser import MarpParser, Slide, ContentChunk


# Test frontmatter parsing (T009)
def test_frontmatter_parsing():
    """Test YAML frontmatter extraction."""
    content = """---
marp: true
theme: accenture-theme
paginate: true
headingDivider: 2
header: '![Logo](logo.svg)'
---

## Slide 1
Content here
"""
    parser = MarpParser(content)
    frontmatter = parser.parse_frontmatter()

    assert frontmatter['marp'] == True
    assert frontmatter['theme'] == 'accenture-theme'
    assert frontmatter['headingDivider'] == 2
    assert 'Logo' in frontmatter['header']


# Test slide splitting with headingDivider (T010)
def test_slide_splitting_with_heading_divider():
    """Test slide splitting by ## headings."""
    content = """---
headingDivider: 2
---

## Slide 1
Content 1

## Slide 2
Content 2

## Slide 3
Content 3
"""
    parser = MarpParser(content)
    parser.parse_frontmatter()
    slides_raw = parser.split_slides()

    assert len(slides_raw) == 3
    assert '## Slide 1' in slides_raw[0]
    assert '## Slide 2' in slides_raw[1]


# Test slide splitting with manual separators (T010)
def test_slide_splitting_with_manual_separator():
    """Test slide splitting by --- separators."""
    content = """First slide

---

Second slide

---

Third slide
"""
    parser = MarpParser(content)
    parser.parse_frontmatter()
    slides_raw = parser.split_slides()

    assert len(slides_raw) >= 3  # At least 3 slides


# Test class extraction (T013)
def test_slide_class_extraction():
    """Test extraction of slide class directives."""
    parser = MarpParser("")

    # Test single class
    classes = parser.extract_slide_classes("<!-- _class: hero -->")
    assert classes == ["hero"]

    # Test multiple classes
    classes = parser.extract_slide_classes("<!-- _class: hero exercise -->")
    assert "hero" in classes
    assert "exercise" in classes


# Test content chunking (T011)
def test_content_chunking_bullets():
    """Test bullet point chunking."""
    parser = MarpParser("")
    markdown = """## Title
- Bullet 1
- Bullet 2
- Bullet 3
"""
    chunks = parser.chunk_content(markdown)

    bullet_chunks = [c for c in chunks if c.type == "bullet"]
    assert len(bullet_chunks) == 3


def test_content_chunking_headings():
    """Test heading chunking."""
    parser = MarpParser("")
    markdown = """## H2 Heading
### H3 Heading
Content here
"""
    chunks = parser.chunk_content(markdown)

    h2_chunks = [c for c in chunks if c.type == "heading_h2"]
    h3_chunks = [c for c in chunks if c.type == "heading_h3"]

    assert len(h2_chunks) == 1
    assert len(h3_chunks) == 1


# Test Mermaid node counting (T012)
def test_mermaid_node_counting():
    """Test counting nodes in Mermaid diagrams."""
    parser = MarpParser("")

    # Simple flowchart
    mermaid_code = """flowchart LR
    A[Start] --> B[Process]
    B --> C[End]
"""
    count = parser.count_mermaid_nodes(mermaid_code)
    assert count == 3  # A, B, C

    # Uppercase node IDs
    mermaid_code2 = """flowchart TD
    START[Begin] --> PROCESS[Do Work]
    PROCESS --> END[Finish]
"""
    count2 = parser.count_mermaid_nodes(mermaid_code2)
    assert count2 == 3  # START, PROCESS, END


def test_mermaid_in_content_chunking():
    """Test Mermaid diagram creates node chunks."""
    parser = MarpParser("")
    markdown = """## Diagram Slide

```mermaid
flowchart LR
    A[Node1] --> B[Node2]
    B --> C[Node3]
```
"""
    chunks = parser.chunk_content(markdown)

    mermaid_chunks = [c for c in chunks if c.type == "mermaid_node"]
    assert len(mermaid_chunks) == 3  # 3 nodes


# Integration test: full parse
def test_full_parse():
    """Test parsing a complete mini presentation."""
    content = """---
marp: true
headingDivider: 2
---

## Slide 1

- Point 1
- Point 2

## Slide 2

Content here

```mermaid
flowchart LR
    A --> B
```
"""
    parser = MarpParser(content)
    frontmatter, slides = parser.parse()

    assert frontmatter['marp'] == True
    assert len(slides) == 2
    assert slides[0].title == "Slide 1"
    assert slides[1].title == "Slide 2"

    # Check chunks in slide 1
    slide1_bullets = [c for c in slides[0].content_chunks if c.type == "bullet"]
    assert len(slide1_bullets) == 2

    # Check chunks in slide 2 (should have mermaid nodes)
    slide2_mermaid = [c for c in slides[1].content_chunks if c.type == "mermaid_node"]
    assert len(slide2_mermaid) == 2  # A and B nodes


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
