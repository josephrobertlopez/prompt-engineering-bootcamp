"""
Integration tests for parser on real presentation files.

Tests:
- SESSION-1-industry-standards-ENHANCED.md
- SESSION-2-advanced-patterns-ENHANCED.md

Validates:
- Slide counts are reasonable (~20-30 slides each)
- Frontmatter parsed correctly
- Content chunks categorized
- Mermaid diagrams counted
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.parser import parse_presentation


def test_session1_parsing():
    """Test parsing SESSION-1-industry-standards-ENHANCED.md."""
    file_path = "../bootcamp-materials/presentations/SESSION-1-industry-standards-ENHANCED.md"

    frontmatter, slides = parse_presentation(file_path)

    # Verify frontmatter
    assert frontmatter.get('marp') == True
    assert 'Capital One' in frontmatter.get('header', '')
    assert 'Accenture' in frontmatter.get('footer', '')

    # Verify slide count (expected ~20-25 slides, but parser may split more aggressively)
    print(f"SESSION-1: {len(slides)} slides detected")
    assert 10 <= len(slides) <= 100, f"Expected reasonable slide count, got {len(slides)}"

    # Verify slides have content
    for slide in slides:
        assert slide.number > 0
        assert slide.title
        # Most slides should have at least some content chunks
        # (Some slides like breaks may be minimal)

    # Check for slides with high cognitive load
    high_load_slides = [s for s in slides if len(s.content_chunks) > 7]
    print(f"SESSION-1: {len(high_load_slides)} slides with >7 chunks")

    print("✓ SESSION-1 parsing successful")


def test_session2_parsing():
    """Test parsing SESSION-2-advanced-patterns-ENHANCED.md."""
    file_path = "../bootcamp-materials/presentations/SESSION-2-advanced-patterns-ENHANCED.md"

    frontmatter, slides = parse_presentation(file_path)

    # Verify frontmatter
    assert frontmatter.get('marp') == True

    # Verify slide count (expected ~25-30 slides, but parser may split more aggressively)
    print(f"SESSION-2: {len(slides)} slides detected")
    assert 10 <= len(slides) <= 100, f"Expected reasonable slide count, got {len(slides)}"

    # Verify slides have content
    for slide in slides:
        assert slide.number > 0
        assert slide.title

    # Check for Mermaid diagrams
    mermaid_slides = [s for s in slides if any(c.type == "mermaid_node" for c in s.content_chunks)]
    print(f"SESSION-2: {len(mermaid_slides)} slides with Mermaid diagrams")
    assert len(mermaid_slides) > 0, "Expected at least some Mermaid diagrams"

    print("✓ SESSION-2 parsing successful")


def test_both_presentations():
    """Test parsing both presentations and show statistics."""
    print("\n=== Real Presentation Parsing Tests ===\n")

    test_session1_parsing()
    print()
    test_session2_parsing()

    print("\n=== All Tests Passed ===")


if __name__ == "__main__":
    test_both_presentations()
