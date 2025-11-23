#!/usr/bin/env python3
"""
Quick distribution analysis comparison for SESSION-1-ENHANCED.md
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from parser import parse_presentation
from entropy import analyze_slide_entropy
from distribution import analyze_distribution


def main():
    presentation_path = Path(__file__).parent.parent / "bootcamp-materials" / "presentations" / "SESSION-1-industry-standards-ENHANCED.md"

    print("Distribution Analysis: SESSION-1-industry-standards-ENHANCED.md")
    print("=" * 60)

    frontmatter, slides = parse_presentation(str(presentation_path))
    print(f"Total slides: {len(slides)}\n")

    # Calculate entropies
    slide_analyses = [analyze_slide_entropy(slide) for slide in slides]
    entropies = [a['shannon_entropy'] for a in slide_analyses]

    # Distribution analysis
    dist_analysis = analyze_distribution(slides, entropies)

    print(f"Gini Coefficient: {dist_analysis['gini_coefficient']:.4f}")
    print(f"Clusters detected: {len(dist_analysis['clusters'])}")
    if dist_analysis['clusters']:
        for start, end in dist_analysis['clusters']:
            print(f"  - Slides {start}-{end}")

    print(f"\n{dist_analysis['histogram']}")
    print(f"\nFatigue Risk: {dist_analysis['fatigue_risk']}")
    print(f"{dist_analysis['fatigue_rationale']}")

    # Quick stats
    overloaded = sum(1 for a in slide_analyses if a['is_overloaded'])
    print(f"\nOverloaded slides: {overloaded}/{len(slides)}")


if __name__ == '__main__':
    main()
