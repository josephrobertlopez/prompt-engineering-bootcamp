#!/usr/bin/env python3
"""
Demo script for export compatibility validation.

Usage:
    python demo_export.py <presentation.md>

Example:
    python demo_export.py ../bootcamp-materials/presentations/SESSION-1-industry-standards-ENHANCED.md
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from parser import parse_presentation
from export import generate_export_report


def main():
    if len(sys.argv) < 2:
        print("Usage: python demo_export.py <presentation.md>")
        sys.exit(1)

    presentation_path = sys.argv[1]

    if not Path(presentation_path).exists():
        print(f"Error: File not found: {presentation_path}")
        sys.exit(1)

    print(f"Analyzing: {presentation_path}")
    print("="*80)

    # Parse presentation
    frontmatter, slides = parse_presentation(presentation_path)

    # Generate export compatibility report
    report = generate_export_report(slides, frontmatter)

    # Print report
    print(report)


if __name__ == "__main__":
    main()
