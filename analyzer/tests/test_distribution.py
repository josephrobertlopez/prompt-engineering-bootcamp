"""
Unit tests for distribution analysis module.

Tests:
- T022: Gini coefficient with known distributions
- T023: Clustering detection with synthetic slide sequences
- T024: Histogram generation
- T025: Fatigue risk assessment
"""

import pytest
from pathlib import Path
import sys

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from parser import Slide, ContentChunk
from distribution import (
    calculate_gini_coefficient,
    detect_clustering,
    generate_text_histogram,
    assess_fatigue_risk,
    analyze_distribution
)


# ========== T022: Gini Coefficient Tests ==========

def test_gini_perfect_equality():
    """Gini = 0.0 when all slides have same entropy."""
    entropies = [2.0, 2.0, 2.0, 2.0]
    gini = calculate_gini_coefficient(entropies)
    assert gini == 0.0, "Perfect equality should yield Gini = 0.0"


def test_gini_low_inequality():
    """Gini < 0.3 for well-balanced distributions."""
    entropies = [1.8, 2.0, 2.1, 1.9, 2.2]
    gini = calculate_gini_coefficient(entropies)
    assert 0.0 < gini < 0.3, f"Well-balanced should yield Gini < 0.3, got {gini:.2f}"


def test_gini_moderate_inequality():
    """Gini 0.2-0.35 for moderate imbalance."""
    entropies = [1.0, 1.5, 2.0, 3.0, 3.5]
    gini = calculate_gini_coefficient(entropies)
    assert 0.2 <= gini <= 0.35, f"Moderate imbalance should yield Gini 0.2-0.35, got {gini:.2f}"


def test_gini_high_inequality():
    """Gini > 0.35 for severe inequality."""
    entropies = [0.5, 0.5, 1.0, 4.0, 5.0, 6.0]
    gini = calculate_gini_coefficient(entropies)
    assert gini > 0.35, f"Severe inequality should yield Gini > 0.35, got {gini:.2f}"


def test_gini_empty_list():
    """Gini = 0.0 for empty list."""
    gini = calculate_gini_coefficient([])
    assert gini == 0.0


def test_gini_single_value():
    """Gini = 0.0 for single value."""
    gini = calculate_gini_coefficient([2.5])
    assert gini == 0.0


def test_gini_zero_mean():
    """Gini = 0.0 when mean is zero (edge case)."""
    entropies = [0.0, 0.0, 0.0]
    gini = calculate_gini_coefficient(entropies)
    assert gini == 0.0


def test_gini_known_distribution():
    """Test Gini with known distribution values."""
    # Distribution: [1, 2, 3, 4, 5]
    # Mean μ = 3.0
    # Total diff = |1-1| + |1-2| + ... + |5-5| = 40
    # Gini = 40 / (2 * 5² * 3) = 40 / 150 = 0.2667
    entropies = [1.0, 2.0, 3.0, 4.0, 5.0]
    gini = calculate_gini_coefficient(entropies)
    expected = 0.2667
    assert abs(gini - expected) < 0.01, f"Expected Gini ~{expected}, got {gini:.4f}"


# ========== T023: Clustering Detection Tests ==========

def create_slide(slide_num: int, chunk_count: int) -> Slide:
    """Helper: Create a slide with specified number of chunks."""
    chunks = [ContentChunk(type="bullet", content=f"Item {i}") for i in range(chunk_count)]
    return Slide(number=slide_num, title=f"Slide {slide_num}", content_chunks=chunks)


def test_clustering_no_clusters():
    """No clustering when all slides below threshold."""
    slides = [
        create_slide(1, 4),  # 4 chunks - below threshold
        create_slide(2, 5),  # 5 chunks
        create_slide(3, 6),  # 6 chunks
        create_slide(4, 5),
    ]
    clusters = detect_clustering(slides, threshold=7.0)
    assert clusters == [], "No clusters should be detected"


def test_clustering_single_cluster():
    """Detect single cluster of 3 consecutive high-load slides."""
    slides = [
        create_slide(1, 5),   # Below threshold
        create_slide(2, 8),   # Above threshold (7)
        create_slide(3, 9),   # Above threshold
        create_slide(4, 10),  # Above threshold - cluster: 2-4
        create_slide(5, 6),   # Below threshold
    ]
    clusters = detect_clustering(slides, threshold=7.0)
    assert clusters == [(2, 4)], f"Expected cluster (2, 4), got {clusters}"


def test_clustering_multiple_clusters():
    """Detect multiple non-overlapping clusters."""
    slides = [
        create_slide(1, 8),   # Above threshold
        create_slide(2, 9),   # Above threshold
        create_slide(3, 10),  # Above threshold - cluster: 1-3
        create_slide(4, 5),   # Below threshold
        create_slide(5, 5),   # Below threshold
        create_slide(6, 8),   # Above threshold
        create_slide(7, 9),   # Above threshold
        create_slide(8, 10),  # Above threshold - cluster: 6-8
    ]
    clusters = detect_clustering(slides, threshold=7.0)
    assert clusters == [(1, 3), (6, 8)], f"Expected clusters [(1, 3), (6, 8)], got {clusters}"


def test_clustering_adjacent_clusters():
    """Handle adjacent clusters correctly."""
    slides = [
        create_slide(1, 8),   # cluster 1-3
        create_slide(2, 9),
        create_slide(3, 10),
        create_slide(4, 8),   # cluster 4-6
        create_slide(5, 9),
        create_slide(6, 10),
    ]
    clusters = detect_clustering(slides, threshold=7.0)
    # Should detect first cluster (1-3), then skip to slide 4 and detect (4-6)
    assert len(clusters) == 2, f"Expected 2 clusters, got {len(clusters)}"
    assert (1, 3) in clusters
    assert (4, 6) in clusters


def test_clustering_edge_case_exactly_threshold():
    """Slides exactly at threshold should not trigger clustering."""
    slides = [
        create_slide(1, 7),  # Exactly at threshold - not above
        create_slide(2, 7),
        create_slide(3, 7),
    ]
    clusters = detect_clustering(slides, threshold=7.0)
    assert clusters == [], "Slides at threshold should not cluster"


def test_clustering_short_presentation():
    """Handle presentations with fewer than 3 slides."""
    slides = [
        create_slide(1, 10),
        create_slide(2, 10),
    ]
    clusters = detect_clustering(slides, threshold=7.0)
    assert clusters == [], "Cannot cluster with < 3 slides"


def test_clustering_accuracy_validation():
    """
    SC-003: Distribution analysis detects information clustering with 100% accuracy.

    Manually flagged sequence:
    - Slides 3-5: All above threshold (8, 9, 10 chunks)
    - Slides 7-9: All above threshold (11, 12, 13 chunks)
    - Slide 6: Below threshold (separator)
    """
    slides = [
        create_slide(1, 4),   # Below
        create_slide(2, 5),   # Below
        create_slide(3, 8),   # Above - cluster start
        create_slide(4, 9),   # Above
        create_slide(5, 10),  # Above - cluster end (3-5)
        create_slide(6, 6),   # Below - separator
        create_slide(7, 11),  # Above - cluster start
        create_slide(8, 12),  # Above
        create_slide(9, 13),  # Above - cluster end (7-9)
        create_slide(10, 5),  # Below
    ]

    clusters = detect_clustering(slides, threshold=7.0)

    # Validate 100% accuracy
    assert len(clusters) == 2, f"Expected 2 clusters, detected {len(clusters)}"
    assert (3, 5) in clusters, f"Cluster (3, 5) not detected. Got: {clusters}"
    assert (7, 9) in clusters, f"Cluster (7, 9) not detected. Got: {clusters}"

    print("✓ SC-003: Clustering detection achieved 100% accuracy")


# ========== T024: Histogram Tests ==========

def test_histogram_basic():
    """Generate basic histogram for entropy distribution."""
    entropies = [0.5, 0.8, 1.2, 1.5, 1.8, 2.1, 2.3, 2.5]
    histogram = generate_text_histogram(entropies, bin_count=4)

    # Check structure
    assert "Entropy Distribution:" in histogram
    assert "bits:" in histogram
    assert "█" in histogram or "(" in histogram  # Has bars or counts


def test_histogram_empty():
    """Handle empty entropy list."""
    histogram = generate_text_histogram([])
    assert "No entropy data" in histogram


def test_histogram_single_value():
    """Handle all slides with same entropy."""
    entropies = [2.0, 2.0, 2.0]
    histogram = generate_text_histogram(entropies)
    assert "All slides have entropy: 2.00 bits" in histogram


def test_histogram_bin_counts():
    """Verify bin counts are correct."""
    # 5 bins, 10 values: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
    entropies = list(range(10))
    histogram = generate_text_histogram(entropies, bin_count=5)

    # Each bin should have 2 values
    lines = histogram.split("\n")
    for line in lines[1:]:  # Skip header
        if "(" in line:
            count = int(line.split("(")[1].split(")")[0])
            assert count == 2, f"Expected 2 values per bin, got {count} in line: {line}"


# ========== T025: Fatigue Risk Assessment Tests ==========

def test_fatigue_low_risk():
    """LOW risk: Gini <0.3, no clustering."""
    clusters = []
    gini = 0.2
    risk, rationale = assess_fatigue_risk(clusters, gini)

    assert risk == "LOW", f"Expected LOW risk, got {risk}"
    assert "well-distributed" in rationale.lower()
    assert "0.20" in rationale  # Gini coefficient mentioned


def test_fatigue_medium_risk_gini():
    """MEDIUM risk: Gini 0.3-0.4."""
    clusters = []
    gini = 0.35
    risk, rationale = assess_fatigue_risk(clusters, gini)

    assert risk == "MEDIUM", f"Expected MEDIUM risk, got {risk}"
    assert "moderate inequality" in rationale.lower()


def test_fatigue_medium_risk_clusters():
    """MEDIUM risk: 1-2 clusters."""
    clusters = [(3, 5), (8, 10)]
    gini = 0.25  # Low Gini but has clusters
    risk, rationale = assess_fatigue_risk(clusters, gini)

    assert risk == "MEDIUM", f"Expected MEDIUM risk, got {risk}"
    assert "2 cluster" in rationale


def test_fatigue_high_risk_gini():
    """HIGH risk: Gini >0.4."""
    clusters = []
    gini = 0.45
    risk, rationale = assess_fatigue_risk(clusters, gini)

    assert risk == "HIGH", f"Expected HIGH risk, got {risk}"
    assert "severe inequality" in rationale.lower()


def test_fatigue_high_risk_clusters():
    """HIGH risk: 3+ clusters."""
    clusters = [(2, 4), (6, 8), (10, 12)]
    gini = 0.25  # Low Gini but many clusters
    risk, rationale = assess_fatigue_risk(clusters, gini)

    assert risk == "HIGH", f"Expected HIGH risk, got {risk}"
    assert "3 information clusters" in rationale


def test_fatigue_high_risk_both():
    """HIGH risk: Both high Gini and many clusters."""
    clusters = [(2, 4), (6, 8), (10, 12)]
    gini = 0.50
    risk, rationale = assess_fatigue_risk(clusters, gini)

    assert risk == "HIGH", f"Expected HIGH risk, got {risk}"
    assert "severe inequality" in rationale.lower()
    assert "3 information clusters" in rationale


# ========== Integration Test: analyze_distribution() ==========

def test_analyze_distribution_complete():
    """Test complete distribution analysis pipeline."""
    slides = [
        create_slide(1, 5),
        create_slide(2, 8),
        create_slide(3, 9),
        create_slide(4, 10),
        create_slide(5, 6),
    ]

    entropies = [1.5, 2.0, 2.2, 2.5, 1.8]

    result = analyze_distribution(slides, entropies)

    # Verify all expected keys present
    assert 'gini_coefficient' in result
    assert 'clusters' in result
    assert 'histogram' in result
    assert 'fatigue_risk' in result
    assert 'fatigue_rationale' in result

    # Verify types
    assert isinstance(result['gini_coefficient'], float)
    assert isinstance(result['clusters'], list)
    assert isinstance(result['histogram'], str)
    assert result['fatigue_risk'] in ['LOW', 'MEDIUM', 'HIGH']
    assert isinstance(result['fatigue_rationale'], str)

    # Verify clustering detected (slides 2-4)
    assert len(result['clusters']) > 0
    assert (2, 4) in result['clusters']


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
