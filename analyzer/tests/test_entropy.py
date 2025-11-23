"""
Unit tests for entropy.py module

Tests:
- T020: Shannon entropy calculation with hand-calculated examples
- T020: Cognitive load counting
- T020: Threshold flagging
- T020: Configuration loading
"""

import pytest
import math
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from entropy import (
    calculate_cognitive_load,
    calculate_shannon_entropy,
    flag_overload,
    load_chunk_weights,
    load_thresholds,
    analyze_slide_entropy
)
from parser import Slide, ContentChunk


class TestChunkWeightConfiguration:
    """Test T019: Chunk weight configuration loader"""

    def test_load_default_weights(self):
        """Should load default weights when config not found"""
        weights = load_chunk_weights("/nonexistent/config.yaml")

        assert weights['heading_h2'] == 1.0
        assert weights['bullet'] == 1.0
        assert weights['mermaid_node'] == 1.0
        assert weights['code_line'] == 0.5

    def test_load_weights_from_config(self):
        """Should load weights from analyzer-config.yaml"""
        # Use the actual config file
        config_path = Path(__file__).parent.parent / "analyzer-config.yaml"
        weights = load_chunk_weights(str(config_path))

        # Verify expected weights from config
        assert weights['heading_h2'] == 1.0
        assert weights['heading_h3'] == 0.5
        assert weights['bullet'] == 1.0
        assert weights['mermaid_node'] == 1.0

    def test_load_thresholds_from_config(self):
        """Should load cognitive load and entropy thresholds"""
        config_path = Path(__file__).parent.parent / "analyzer-config.yaml"
        thresholds = load_thresholds(str(config_path))

        assert thresholds['cognitive_load'] == 7
        assert thresholds['entropy_bits'] == 2.5


class TestCognitiveLoadCalculation:
    """Test T016: Chunk counter (cognitive load calculation)"""

    def test_empty_slide_has_zero_load(self):
        """Empty slide should have 0 cognitive load"""
        slide = Slide(number=1, title="Empty", content_chunks=[])
        load = calculate_cognitive_load(slide)
        assert load == 0.0

    def test_single_chunk_load(self):
        """Single chunk should have weight 1.0"""
        chunks = [ContentChunk(type="bullet", content="Test")]
        slide = Slide(number=1, title="Test", content_chunks=chunks)
        load = calculate_cognitive_load(slide)
        assert load == 1.0

    def test_multiple_uniform_chunks(self):
        """Multiple chunks of same type sum correctly"""
        chunks = [
            ContentChunk(type="bullet", content="Point 1"),
            ContentChunk(type="bullet", content="Point 2"),
            ContentChunk(type="bullet", content="Point 3")
        ]
        slide = Slide(number=1, title="Test", content_chunks=chunks)
        load = calculate_cognitive_load(slide)
        assert load == 3.0  # 3 bullets × 1.0 weight each

    def test_weighted_chunks(self):
        """Chunks with different weights sum correctly"""
        chunks = [
            ContentChunk(type="heading_h2", content="Main Heading"),  # 1.0
            ContentChunk(type="heading_h3", content="Subheading"),     # 0.5
            ContentChunk(type="bullet", content="Point 1"),            # 1.0
            ContentChunk(type="code_line", content="print('hi')"),     # 0.5
        ]
        slide = Slide(number=1, title="Test", content_chunks=chunks)
        load = calculate_cognitive_load(slide)

        # Expected: 1.0 + 0.5 + 1.0 + 0.5 = 3.0
        assert load == 3.0

    def test_complex_slide_with_many_chunks(self):
        """Slide with many different chunk types"""
        chunks = [
            ContentChunk(type="heading_h2", content="Title"),
            ContentChunk(type="bullet", content="Point 1"),
            ContentChunk(type="bullet", content="Point 2"),
            ContentChunk(type="bullet", content="Point 3"),
            ContentChunk(type="mermaid_node", content="Node 1"),
            ContentChunk(type="mermaid_node", content="Node 2"),
            ContentChunk(type="mermaid_node", content="Node 3"),
            ContentChunk(type="table_row", content="Row 1"),
        ]
        slide = Slide(number=1, title="Complex", content_chunks=chunks)
        load = calculate_cognitive_load(slide)

        # Expected: 1.0 + 3×1.0 + 3×1.0 + 1.0 = 8.0
        assert load == 8.0


class TestShannonEntropyCalculation:
    """Test T017: Shannon entropy calculator with hand-calculated examples"""

    def test_empty_slide_has_zero_entropy(self):
        """Empty slide should have 0 entropy"""
        slide = Slide(number=1, title="Empty", content_chunks=[])
        entropy = calculate_shannon_entropy(slide)
        assert entropy == 0.0

    def test_single_chunk_type_has_zero_entropy(self):
        """Uniform content (all same type) should have 0 entropy"""
        chunks = [
            ContentChunk(type="bullet", content="Point 1"),
            ContentChunk(type="bullet", content="Point 2"),
            ContentChunk(type="bullet", content="Point 3")
        ]
        slide = Slide(number=1, title="Uniform", content_chunks=chunks)
        entropy = calculate_shannon_entropy(slide)

        # All bullets → p(bullet) = 1.0 → H = -1.0 × log₂(1.0) = 0
        assert entropy == 0.0

    def test_two_chunk_types_equal_distribution(self):
        """
        Hand-calculated example: 2 bullets, 2 headings
        - p(bullet) = 2/4 = 0.5
        - p(heading) = 2/4 = 0.5
        - H(X) = -(0.5×log₂(0.5) + 0.5×log₂(0.5))
        - H(X) = -(0.5×(-1) + 0.5×(-1)) = -(-0.5 - 0.5) = 1.0 bits
        """
        chunks = [
            ContentChunk(type="bullet", content="Point 1"),
            ContentChunk(type="bullet", content="Point 2"),
            ContentChunk(type="heading_h2", content="Heading 1"),
            ContentChunk(type="heading_h2", content="Heading 2"),
        ]
        slide = Slide(number=1, title="Balanced", content_chunks=chunks)
        entropy = calculate_shannon_entropy(slide)

        # Expected: 1.0 bits (maximum entropy for 2 equally likely events)
        assert abs(entropy - 1.0) < 0.01  # Within 1% margin

    def test_three_chunk_types_example(self):
        """
        Hand-calculated example: 3 bullets, 2 headings, 1 diagram
        - p(bullet) = 3/6 = 0.5
        - p(heading) = 2/6 = 0.333...
        - p(diagram) = 1/6 = 0.167...
        - H(X) = -(0.5×log₂(0.5) + 0.333×log₂(0.333) + 0.167×log₂(0.167))
        - H(X) = -(0.5×(-1) + 0.333×(-1.585) + 0.167×(-2.585))
        - H(X) = -(-0.5 - 0.528 - 0.432) = 1.46 bits
        """
        chunks = [
            ContentChunk(type="bullet", content="Point 1"),
            ContentChunk(type="bullet", content="Point 2"),
            ContentChunk(type="bullet", content="Point 3"),
            ContentChunk(type="heading_h2", content="Heading 1"),
            ContentChunk(type="heading_h2", content="Heading 2"),
            ContentChunk(type="mermaid_node", content="Node 1"),
        ]
        slide = Slide(number=1, title="Mixed", content_chunks=chunks)
        entropy = calculate_shannon_entropy(slide)

        # Hand calculation: 1.46 bits (per docstring example)
        expected_entropy = 1.459
        assert abs(entropy - expected_entropy) < 0.05  # Within 5% margin (SC-002)

    def test_four_chunk_types_high_diversity(self):
        """
        High diversity example: 1 of each type (all with weight 1.0)
        Use bullet, heading_h2, mermaid_node, table_row (all weight 1.0)
        - p(each) = 1/4 = 0.25
        - H(X) = -(4 × 0.25×log₂(0.25))
        - H(X) = -(4 × 0.25×(-2)) = -(4 × -0.5) = 2.0 bits
        """
        chunks = [
            ContentChunk(type="bullet", content="Point"),
            ContentChunk(type="heading_h2", content="Heading"),
            ContentChunk(type="mermaid_node", content="Node"),
            ContentChunk(type="table_row", content="Row"),
        ]
        slide = Slide(number=1, title="Diverse", content_chunks=chunks)
        entropy = calculate_shannon_entropy(slide)

        # Expected: 2.0 bits (maximum entropy for 4 equally likely events)
        assert abs(entropy - 2.0) < 0.01

    def test_weighted_entropy_calculation(self):
        """
        Weighted entropy with different chunk weights
        chunks: 2 heading_h2 (weight 1.0), 2 heading_h3 (weight 0.5)
        Total weighted: 2×1.0 + 2×0.5 = 3.0
        - p(h2) = 2.0/3.0 = 0.667
        - p(h3) = 1.0/3.0 = 0.333
        - H(X) = -(0.667×log₂(0.667) + 0.333×log₂(0.333))
        - H(X) ≈ 0.918 bits
        """
        chunks = [
            ContentChunk(type="heading_h2", content="Main 1"),
            ContentChunk(type="heading_h2", content="Main 2"),
            ContentChunk(type="heading_h3", content="Sub 1"),
            ContentChunk(type="heading_h3", content="Sub 2"),
        ]
        slide = Slide(number=1, title="Weighted", content_chunks=chunks)
        entropy = calculate_shannon_entropy(slide)

        # Expected: ~0.918 bits
        expected = 0.918
        assert abs(entropy - expected) < 0.05  # Within 5%


class TestThresholdChecking:
    """Test T018: Threshold checker (flag_overload)"""

    def test_slide_below_thresholds_not_flagged(self):
        """Slide with low cognitive load should pass"""
        chunks = [
            ContentChunk(type="bullet", content="Point 1"),
            ContentChunk(type="bullet", content="Point 2"),
            ContentChunk(type="bullet", content="Point 3"),
        ]
        slide = Slide(number=1, title="Low Load", content_chunks=chunks)

        is_overloaded, reason = flag_overload(slide, cognitive_threshold=7, entropy_threshold=2.5)

        assert is_overloaded is False
        assert "OK" in reason

    def test_cognitive_load_exceeds_threshold(self):
        """Slide with >7 chunks should be flagged for cognitive load"""
        chunks = [ContentChunk(type="bullet", content=f"Point {i}") for i in range(10)]
        slide = Slide(number=1, title="High Load", content_chunks=chunks)

        is_overloaded, reason = flag_overload(slide, cognitive_threshold=7, entropy_threshold=2.5)

        assert is_overloaded is True
        assert "Cognitive load" in reason
        assert "10.0" in reason  # Should show actual load

    def test_entropy_exceeds_threshold(self):
        """Slide with high entropy should be flagged"""
        # Create highly diverse content (many different types)
        chunks = [
            ContentChunk(type="bullet", content="Point"),
            ContentChunk(type="heading_h2", content="Heading"),
            ContentChunk(type="code_line", content="code"),
            ContentChunk(type="mermaid_node", content="Node"),
            ContentChunk(type="table_row", content="Row"),
            ContentChunk(type="image", content="Pic"),
        ]
        slide = Slide(number=1, title="High Entropy", content_chunks=chunks)

        # This should produce high entropy (many types)
        is_overloaded, reason = flag_overload(slide, cognitive_threshold=20, entropy_threshold=2.0)

        # Note: With 6 equally distributed types, entropy = log₂(6) ≈ 2.58 bits
        assert is_overloaded is True
        assert "Shannon entropy" in reason

    def test_both_thresholds_exceeded(self):
        """Slide exceeding both thresholds shows both reasons"""
        chunks = [ContentChunk(type=f"type_{i}", content=f"Content {i}") for i in range(10)]
        slide = Slide(number=1, title="Extreme", content_chunks=chunks)

        is_overloaded, reason = flag_overload(slide, cognitive_threshold=5, entropy_threshold=2.0)

        assert is_overloaded is True
        assert "Cognitive load" in reason
        assert "Shannon entropy" in reason
        assert "|" in reason  # Combined reasons separator

    def test_miller_law_threshold_default(self):
        """Default threshold should be 7 (Miller's Law)"""
        chunks = [ContentChunk(type="bullet", content=f"Point {i}") for i in range(8)]
        slide = Slide(number=1, title="Miller Test", content_chunks=chunks)

        # Using default threshold (7)
        is_overloaded, reason = flag_overload(slide)

        assert is_overloaded is True  # 8 chunks > 7 threshold

    def test_custom_thresholds(self):
        """Should support custom threshold values"""
        chunks = [ContentChunk(type="bullet", content=f"Point {i}") for i in range(5)]
        slide = Slide(number=1, title="Custom", content_chunks=chunks)

        # With low threshold
        is_overloaded, _ = flag_overload(slide, cognitive_threshold=3)
        assert is_overloaded is True

        # With high threshold
        is_overloaded, _ = flag_overload(slide, cognitive_threshold=10)
        assert is_overloaded is False


class TestSlideAnalysis:
    """Test analyze_slide_entropy convenience function"""

    def test_complete_slide_analysis(self):
        """Should return all metrics in analysis dict"""
        chunks = [
            ContentChunk(type="bullet", content="Point 1"),
            ContentChunk(type="bullet", content="Point 2"),
            ContentChunk(type="heading_h2", content="Heading"),
        ]
        slide = Slide(number=5, title="Test Slide", content_chunks=chunks)

        result = analyze_slide_entropy(slide)

        # Verify all expected keys present
        assert 'cognitive_load' in result
        assert 'shannon_entropy' in result
        assert 'is_overloaded' in result
        assert 'reason' in result
        assert 'chunk_count' in result

        # Verify values
        assert result['cognitive_load'] == 3.0  # 2 bullets + 1 heading
        assert result['chunk_count'] == 3
        assert result['is_overloaded'] is False  # Below threshold

    def test_analysis_with_overloaded_slide(self):
        """Analysis should flag overloaded slides"""
        chunks = [ContentChunk(type="bullet", content=f"Point {i}") for i in range(12)]
        slide = Slide(number=10, title="Overloaded", content_chunks=chunks)

        result = analyze_slide_entropy(slide)

        assert result['cognitive_load'] == 12.0
        assert result['is_overloaded'] is True
        assert "Cognitive load" in result['reason']


class TestEntropyAccuracy:
    """Test T021: Validate entropy calculations within 5% margin (SC-002)"""

    def test_entropy_accuracy_simple_case(self):
        """
        Verify accuracy for simple 50-50 distribution
        Theoretical: H = -2(0.5 × log₂(0.5)) = 1.0 bits
        """
        chunks = [
            ContentChunk(type="bullet", content="A"),
            ContentChunk(type="heading_h2", content="B"),
        ]
        slide = Slide(number=1, title="50-50", content_chunks=chunks)

        entropy = calculate_shannon_entropy(slide)
        theoretical = 1.0

        error_percent = abs(entropy - theoretical) / theoretical * 100
        assert error_percent < 5.0  # Within 5% per SC-002

    def test_entropy_accuracy_complex_case(self):
        """
        Verify accuracy for complex distribution
        Distribution: 4 bullets, 2 headings, 1 diagram (total 7)
        - p(bullet) = 4/7 = 0.571
        - p(heading) = 2/7 = 0.286
        - p(diagram) = 1/7 = 0.143

        Theoretical H(X):
        = -(0.571×log₂(0.571) + 0.286×log₂(0.286) + 0.143×log₂(0.143))
        = -(0.571×(-0.807) + 0.286×(-1.807) + 0.143×(-2.807))
        = -(-0.461 - 0.517 - 0.401)
        = 1.379 bits
        """
        chunks = (
            [ContentChunk(type="bullet", content=f"B{i}") for i in range(4)] +
            [ContentChunk(type="heading_h2", content=f"H{i}") for i in range(2)] +
            [ContentChunk(type="mermaid_node", content="D1")]
        )
        slide = Slide(number=1, title="Complex", content_chunks=chunks)

        entropy = calculate_shannon_entropy(slide)

        # Hand calculation
        p1 = 4/7
        p2 = 2/7
        p3 = 1/7
        theoretical = -(p1*math.log2(p1) + p2*math.log2(p2) + p3*math.log2(p3))

        error_percent = abs(entropy - theoretical) / theoretical * 100
        assert error_percent < 5.0  # Within 5% per SC-002
        assert abs(entropy - 1.379) < 0.07  # Within reasonable range

    def test_maximum_entropy_case(self):
        """
        Maximum entropy occurs when all types equally likely
        For n types: H_max = log₂(n)
        Test with 8 types: H_max = log₂(8) = 3.0 bits
        """
        chunk_types = ["bullet", "heading_h2", "heading_h3", "code_line",
                       "mermaid_node", "table_row", "image", "sentence"]
        chunks = [ContentChunk(type=t, content=f"content_{t}") for t in chunk_types]
        slide = Slide(number=1, title="Max Entropy", content_chunks=chunks)

        entropy = calculate_shannon_entropy(slide)
        theoretical_max = math.log2(8)  # 3.0 bits

        error_percent = abs(entropy - theoretical_max) / theoretical_max * 100
        assert error_percent < 5.0  # Within 5%


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
