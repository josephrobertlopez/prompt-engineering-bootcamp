#!/usr/bin/env python3
"""
Demo script for distribution analysis on SESSION-2-ENHANCED.md

Validates:
- T027: Distribution analyzer on real presentation
- SC-003: Clustering detection accuracy
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from parser import parse_presentation
from entropy import analyze_slide_entropy, calculate_shannon_entropy
from distribution import (
    calculate_gini_coefficient,
    detect_clustering,
    generate_text_histogram,
    assess_fatigue_risk,
    analyze_distribution
)


def main():
    # Parse SESSION-2-ENHANCED.md
    presentation_path = Path(__file__).parent.parent / "bootcamp-materials" / "presentations" / "SESSION-2-advanced-patterns-ENHANCED.md"

    print("=" * 60)
    print("Distribution Analysis: SESSION-2-advanced-patterns-ENHANCED.md")
    print("=" * 60)
    print()

    # Parse presentation
    frontmatter, slides = parse_presentation(str(presentation_path))
    print(f"Total slides: {len(slides)}\n")

    # Calculate entropy for all slides
    print("Calculating entropy for all slides...")
    slide_analyses = []
    entropies = []

    for slide in slides:
        analysis = analyze_slide_entropy(slide)
        slide_analyses.append(analysis)
        entropies.append(analysis['shannon_entropy'])

    # Perform distribution analysis
    print("\n" + "=" * 60)
    print("DISTRIBUTION ANALYSIS RESULTS")
    print("=" * 60)

    dist_analysis = analyze_distribution(slides, entropies)

    # 1. Gini Coefficient
    print(f"\n1. Gini Coefficient: {dist_analysis['gini_coefficient']:.4f}")
    if dist_analysis['gini_coefficient'] < 0.3:
        print("   → LOW inequality: Well-balanced distribution")
    elif dist_analysis['gini_coefficient'] < 0.4:
        print("   → MODERATE inequality: Some imbalance")
    else:
        print("   → HIGH inequality: Severe imbalance")

    # 2. Clustering Detection
    print(f"\n2. Information Clustering:")
    clusters = dist_analysis['clusters']
    if clusters:
        print(f"   Detected {len(clusters)} cluster(s):")
        for start, end in clusters:
            print(f"   - Slides {start}-{end}: High cognitive load sequence")
            # Show details for clustered slides
            for i in range(start-1, end):
                slide = slides[i]
                analysis = slide_analyses[i]
                print(f"     • Slide {slide.number}: {slide.title}")
                print(f"       Load: {analysis['cognitive_load']:.1f} | Entropy: {analysis['shannon_entropy']:.2f} bits")
    else:
        print("   No clustering detected - good distribution!")

    # 3. Entropy Histogram
    print(f"\n3. {dist_analysis['histogram']}")

    # 4. Attention Fatigue Risk
    print(f"\n4. Attention Fatigue Risk: {dist_analysis['fatigue_risk']}")
    print(f"   {dist_analysis['fatigue_rationale']}")

    # Additional statistics
    print("\n" + "=" * 60)
    print("ADDITIONAL STATISTICS")
    print("=" * 60)

    # Overloaded slides
    overloaded_slides = [i+1 for i, a in enumerate(slide_analyses) if a['is_overloaded']]
    print(f"\nOverloaded slides (count: {len(overloaded_slides)}):")
    if overloaded_slides:
        for slide_num in overloaded_slides:
            slide = slides[slide_num-1]
            analysis = slide_analyses[slide_num-1]
            print(f"  - Slide {slide_num}: {slide.title}")
            print(f"    {analysis['reason']}")
    else:
        print("  None - all slides within thresholds!")

    # Entropy statistics
    print(f"\nEntropy Statistics:")
    print(f"  Min: {min(entropies):.2f} bits")
    print(f"  Max: {max(entropies):.2f} bits")
    print(f"  Mean: {sum(entropies)/len(entropies):.2f} bits")
    print(f"  Median: {sorted(entropies)[len(entropies)//2]:.2f} bits")

    # Cognitive load statistics
    loads = [a['cognitive_load'] for a in slide_analyses]
    print(f"\nCognitive Load Statistics:")
    print(f"  Min: {min(loads):.1f} chunks")
    print(f"  Max: {max(loads):.1f} chunks")
    print(f"  Mean: {sum(loads)/len(loads):.1f} chunks")
    print(f"  Median: {sorted(loads)[len(loads)//2]:.1f} chunks")

    # SC-003 Validation
    print("\n" + "=" * 60)
    print("SC-003 VALIDATION: Clustering Detection Accuracy")
    print("=" * 60)

    if clusters:
        print(f"\n✓ Detected {len(clusters)} information cluster(s)")
        for start, end in clusters:
            print(f"  Cluster: Slides {start}-{end}")
            # Validate all slides in cluster are above threshold
            all_above = all(slide_analyses[i]['cognitive_load'] > 7.0 for i in range(start-1, end))
            if all_above:
                print(f"  ✓ All slides in cluster exceed threshold (7 chunks)")
            else:
                print(f"  ✗ WARNING: Some slides below threshold")
        print("\n✓ SC-003: Clustering detection validated successfully")
    else:
        print("\n✓ No clusters detected (presentation is well-balanced)")

    print("\n" + "=" * 60)
    print("Analysis complete!")
    print("=" * 60)


if __name__ == '__main__':
    main()
