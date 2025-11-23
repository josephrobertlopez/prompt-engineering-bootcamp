"""
T021: Test entropy calculator on sample slides

Validates:
- Entropy calculations on real SESSION-1 and SESSION-2 presentations
- Accuracy within 5% margin of theoretical values (SC-002)
- Correct identification of overloaded slides (SC-001)
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from parser import parse_presentation
from entropy import (
    calculate_cognitive_load,
    calculate_shannon_entropy,
    flag_overload,
    analyze_presentation_entropy
)


def test_session_1_entropy_analysis():
    """Test entropy analysis on SESSION-1-ENHANCED.md"""
    presentation_path = Path(__file__).parent.parent.parent / \
                       "bootcamp-materials/presentations/SESSION-1-industry-standards-ENHANCED.md"

    if not presentation_path.exists():
        print(f"Warning: {presentation_path} not found, skipping test")
        return

    # Parse presentation
    frontmatter, slides = parse_presentation(str(presentation_path))

    print(f"\n=== SESSION-1 ENHANCED Analysis ===")
    print(f"Total slides: {len(slides)}")

    # Analyze all slides
    results = analyze_presentation_entropy(slides)

    # Find overloaded slides
    overloaded = [r for r in results if r['is_overloaded']]

    print(f"\nOverloaded slides: {len(overloaded)}/{len(slides)}")

    for result in overloaded[:5]:  # Show first 5 overloaded slides
        slide = slides[result['chunk_count'] - 1]  # Get corresponding slide
        print(f"\nSlide {slide.number}: {slide.title}")
        print(f"  Chunks: {result['chunk_count']}")
        print(f"  Cognitive Load: {result['cognitive_load']:.1f}")
        print(f"  Shannon Entropy: {result['shannon_entropy']:.2f} bits")
        print(f"  Reason: {result['reason']}")

    # Validate some metrics
    assert len(slides) > 0, "Should parse at least one slide"
    assert all(r['cognitive_load'] >= 0 for r in results), "Cognitive load should be non-negative"
    assert all(r['shannon_entropy'] >= 0 for r in results), "Entropy should be non-negative"

    print(f"\n✅ SESSION-1 analysis complete")


def test_session_2_entropy_analysis():
    """Test entropy analysis on SESSION-2-ENHANCED.md"""
    presentation_path = Path(__file__).parent.parent.parent / \
                       "bootcamp-materials/presentations/SESSION-2-advanced-patterns-ENHANCED.md"

    if not presentation_path.exists():
        print(f"Warning: {presentation_path} not found, skipping test")
        return

    # Parse presentation
    frontmatter, slides = parse_presentation(str(presentation_path))

    print(f"\n=== SESSION-2 ENHANCED Analysis ===")
    print(f"Total slides: {len(slides)}")

    # Analyze all slides
    results = analyze_presentation_entropy(slides)

    # Find overloaded slides
    overloaded = [r for r in results if r['is_overloaded']]

    print(f"\nOverloaded slides: {len(overloaded)}/{len(slides)}")

    # Statistics
    avg_load = sum(r['cognitive_load'] for r in results) / len(results)
    avg_entropy = sum(r['shannon_entropy'] for r in results) / len(results)
    max_load = max(r['cognitive_load'] for r in results)
    max_entropy = max(r['shannon_entropy'] for r in results)

    print(f"\nStatistics:")
    print(f"  Average cognitive load: {avg_load:.1f}")
    print(f"  Average entropy: {avg_entropy:.2f} bits")
    print(f"  Max cognitive load: {max_load:.1f}")
    print(f"  Max entropy: {max_entropy:.2f} bits")

    for result in overloaded[:5]:  # Show first 5 overloaded slides
        slide_idx = next(i for i, s in enumerate(slides) if len(s.content_chunks) == result['chunk_count'])
        slide = slides[slide_idx]
        print(f"\nSlide {slide.number}: {slide.title}")
        print(f"  Chunks: {result['chunk_count']}")
        print(f"  Cognitive Load: {result['cognitive_load']:.1f}")
        print(f"  Shannon Entropy: {result['shannon_entropy']:.2f} bits")
        print(f"  Reason: {result['reason']}")

    # Validate metrics
    assert len(slides) > 0, "Should parse at least one slide"
    assert all(r['cognitive_load'] >= 0 for r in results), "Cognitive load should be non-negative"
    assert all(r['shannon_entropy'] >= 0 for r in results), "Entropy should be non-negative"

    print(f"\n✅ SESSION-2 analysis complete")


def test_entropy_accuracy_validation():
    """
    Validate that entropy calculations are within 5% of theoretical values (SC-002)

    Creates test slides with known theoretical entropy values.
    """
    from parser import Slide, ContentChunk
    import math

    print(f"\n=== Entropy Accuracy Validation (SC-002) ===")

    test_cases = []

    # Test case 1: Equal distribution (2 types)
    chunks_1 = [
        ContentChunk(type="bullet", content="A"),
        ContentChunk(type="bullet", content="B"),
        ContentChunk(type="heading_h2", content="C"),
        ContentChunk(type="heading_h2", content="D"),
    ]
    slide_1 = Slide(number=1, title="Test 1", content_chunks=chunks_1)
    theoretical_1 = 1.0  # log₂(2) with equal probabilities
    test_cases.append((slide_1, theoretical_1, "Equal 2-type distribution"))

    # Test case 2: Equal distribution (4 types)
    chunks_2 = [
        ContentChunk(type="bullet", content="A"),
        ContentChunk(type="heading_h2", content="B"),
        ContentChunk(type="mermaid_node", content="C"),
        ContentChunk(type="table_row", content="D"),
    ]
    slide_2 = Slide(number=2, title="Test 2", content_chunks=chunks_2)
    theoretical_2 = 2.0  # log₂(4) with equal probabilities
    test_cases.append((slide_2, theoretical_2, "Equal 4-type distribution"))

    # Test case 3: Skewed distribution
    chunks_3 = (
        [ContentChunk(type="bullet", content=f"B{i}") for i in range(6)] +
        [ContentChunk(type="heading_h2", content=f"H{i}") for i in range(2)]
    )
    slide_3 = Slide(number=3, title="Test 3", content_chunks=chunks_3)
    # Calculate theoretical: p1=6/8=0.75, p2=2/8=0.25
    p1, p2 = 0.75, 0.25
    theoretical_3 = -(p1*math.log2(p1) + p2*math.log2(p2))  # ≈ 0.811 bits
    test_cases.append((slide_3, theoretical_3, "Skewed distribution (75-25)"))

    # Run validation
    all_within_margin = True

    for slide, theoretical, description in test_cases:
        calculated = calculate_shannon_entropy(slide)
        error_percent = abs(calculated - theoretical) / theoretical * 100

        status = "✅ PASS" if error_percent < 5.0 else "❌ FAIL"
        print(f"\n{description}:")
        print(f"  Theoretical: {theoretical:.4f} bits")
        print(f"  Calculated:  {calculated:.4f} bits")
        print(f"  Error: {error_percent:.2f}%")
        print(f"  {status}")

        if error_percent >= 5.0:
            all_within_margin = False

    assert all_within_margin, "All entropy calculations should be within 5% margin (SC-002)"
    print(f"\n✅ All entropy calculations within 5% margin")


def test_threshold_detection_accuracy():
    """
    Validate 100% accuracy on threshold detection (SC-001)
    """
    from parser import Slide, ContentChunk

    print(f"\n=== Threshold Detection Accuracy (SC-001) ===")

    # Create test slides with known overload status
    test_cases = []

    # Case 1: Below threshold (should NOT be flagged)
    chunks_ok = [ContentChunk(type="bullet", content=f"P{i}") for i in range(5)]
    slide_ok = Slide(number=1, title="OK", content_chunks=chunks_ok)
    test_cases.append((slide_ok, False, "5 chunks (below 7)"))

    # Case 2: At threshold (should NOT be flagged)
    chunks_at = [ContentChunk(type="bullet", content=f"P{i}") for i in range(7)]
    slide_at = Slide(number=2, title="At limit", content_chunks=chunks_at)
    test_cases.append((slide_at, False, "7 chunks (at threshold)"))

    # Case 3: Above threshold (should be flagged)
    chunks_over = [ContentChunk(type="bullet", content=f"P{i}") for i in range(10)]
    slide_over = Slide(number=3, title="Overloaded", content_chunks=chunks_over)
    test_cases.append((slide_over, True, "10 chunks (above 7)"))

    # Case 4: Way above threshold (should be flagged)
    chunks_way_over = [ContentChunk(type="bullet", content=f"P{i}") for i in range(15)]
    slide_way_over = Slide(number=4, title="Critical", content_chunks=chunks_way_over)
    test_cases.append((slide_way_over, True, "15 chunks (way above)"))

    # Run validation
    correct = 0
    total = len(test_cases)

    for slide, expected_overload, description in test_cases:
        is_overloaded, reason = flag_overload(slide)
        status = "✅ PASS" if is_overloaded == expected_overload else "❌ FAIL"

        print(f"\n{description}:")
        print(f"  Expected: {'OVERLOADED' if expected_overload else 'OK'}")
        print(f"  Detected: {'OVERLOADED' if is_overloaded else 'OK'}")
        print(f"  Reason: {reason}")
        print(f"  {status}")

        if is_overloaded == expected_overload:
            correct += 1

    accuracy = (correct / total) * 100
    print(f"\nAccuracy: {correct}/{total} ({accuracy:.0f}%)")

    assert accuracy == 100, "Threshold detection should be 100% accurate (SC-001)"
    print(f"✅ 100% threshold detection accuracy")


if __name__ == "__main__":
    test_session_1_entropy_analysis()
    test_session_2_entropy_analysis()
    test_entropy_accuracy_validation()
    test_threshold_detection_accuracy()

    print("\n" + "="*60)
    print("✅ ALL T021 VALIDATIONS PASSED")
    print("="*60)
