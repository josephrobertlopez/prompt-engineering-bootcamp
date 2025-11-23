"""
Distribution Analyzer for Information-Theory-Based Presentation Optimizer

Implements:
- T022: Gini coefficient calculation for entropy distribution inequality
- T023: Clustering detection for consecutive high-load slides
- T024: ASCII histogram generation for entropy distribution visualization
- T025: Attention fatigue risk assessment based on clustering and inequality
"""

from typing import List, Tuple, Dict
import statistics

from parser import Slide
from entropy import calculate_cognitive_load, load_chunk_weights, load_thresholds


# T022: Gini coefficient calculator
def calculate_gini_coefficient(entropies: List[float]) -> float:
    """
    Calculate Gini coefficient for entropy distribution.

    The Gini coefficient measures inequality in the distribution of information
    across slides. Higher values indicate uneven distribution (some slides have
    much higher entropy than others).

    Formula: G = Σᵢ Σⱼ |xᵢ - xⱼ| / (2n² μ)

    Where:
    - xᵢ, xⱼ = entropy values for slides i, j
    - n = number of slides
    - μ = mean entropy

    Interpretation:
    - G = 0.0: Perfect equality (all slides have same entropy)
    - G < 0.3: Low inequality (well-balanced presentation)
    - G = 0.3-0.4: Moderate inequality (some imbalance)
    - G > 0.4: High inequality (significant clustering of complex content)

    Args:
        entropies: List of entropy values (one per slide)

    Returns:
        Gini coefficient (0.0-1.0)
    """
    if not entropies or len(entropies) < 2:
        return 0.0

    n = len(entropies)
    mean_entropy = statistics.mean(entropies)

    # Avoid division by zero
    if mean_entropy == 0:
        return 0.0

    # Calculate sum of absolute differences: Σᵢ Σⱼ |xᵢ - xⱼ|
    total_diff = 0.0
    for i in range(n):
        for j in range(n):
            total_diff += abs(entropies[i] - entropies[j])

    # G = Σᵢ Σⱼ |xᵢ - xⱼ| / (2n² μ)
    gini = total_diff / (2 * n * n * mean_entropy)

    return gini


# T023: Clustering detector
def detect_clustering(
    slides: List[Slide],
    threshold: float = 7.0,
    chunk_weights: Dict[str, float] = None
) -> List[Tuple[int, int]]:
    """
    Detect consecutive slides with high cognitive load (clustering).

    Uses sliding window of 3 consecutive slides. Flags clusters where all 3
    slides exceed the cognitive load threshold (default 7 chunks per Miller's Law).

    Clusters indicate "information hotspots" where learners may experience
    attention fatigue due to sustained high cognitive load.

    Args:
        slides: List of Slide objects
        threshold: Cognitive load threshold (default 7 chunks)
        chunk_weights: Dictionary of chunk type to weight (if None, loads from config)

    Returns:
        List of (start_slide_number, end_slide_number) tuples representing clusters
        Example: [(3, 5), (8, 10)] means slides 3-5 and 8-10 are clustered
    """
    if chunk_weights is None:
        chunk_weights = load_chunk_weights()

    clusters = []

    # Calculate cognitive load for all slides
    loads = [calculate_cognitive_load(slide, chunk_weights) for slide in slides]

    # Sliding window of 3 consecutive slides
    window_size = 3

    i = 0
    while i <= len(loads) - window_size:
        # Check if all 3 slides in window exceed threshold
        window_loads = loads[i:i+window_size]

        if all(load > threshold for load in window_loads):
            # Found a cluster - record start and end slide numbers (1-indexed)
            start_slide = slides[i].number
            end_slide = slides[i + window_size - 1].number
            clusters.append((start_slide, end_slide))

            # Skip ahead to avoid overlapping clusters
            i += window_size
        else:
            i += 1

    return clusters


# T024: ASCII histogram generator
def generate_text_histogram(
    entropies: List[float],
    bin_count: int = 5,
    bar_width: int = 20
) -> str:
    """
    Generate ASCII histogram of entropy distribution for markdown reports.

    Visual representation helps identify distribution patterns at a glance.

    Example output:
    ```
    Entropy Distribution:
    0.0-0.5 bits: ████ (4)
    0.5-1.0 bits: ████████ (8)
    1.0-1.5 bits: ████████████ (12)
    1.5-2.0 bits: ██████ (6)
    2.0-2.5 bits: ██ (2)
    ```

    Args:
        entropies: List of entropy values (one per slide)
        bin_count: Number of histogram bins (default 5)
        bar_width: Maximum width of bars in characters (default 20)

    Returns:
        ASCII histogram as string (formatted for markdown code blocks)
    """
    if not entropies:
        return "No entropy data available"

    # Determine bin ranges
    min_entropy = min(entropies)
    max_entropy = max(entropies)

    # Handle edge case: all entropies are the same
    if min_entropy == max_entropy:
        return f"All slides have entropy: {min_entropy:.2f} bits"

    bin_width = (max_entropy - min_entropy) / bin_count
    bins = [0] * bin_count

    # Count slides in each bin
    for entropy in entropies:
        # Determine which bin this entropy falls into
        bin_index = int((entropy - min_entropy) / bin_width)
        # Handle edge case: max entropy should go in last bin
        if bin_index >= bin_count:
            bin_index = bin_count - 1
        bins[bin_index] += 1

    # Generate histogram text
    max_count = max(bins) if bins else 1
    lines = ["Entropy Distribution:"]

    for i in range(bin_count):
        bin_start = min_entropy + i * bin_width
        bin_end = min_entropy + (i + 1) * bin_width
        count = bins[i]

        # Calculate bar length (proportional to count)
        if max_count > 0:
            bar_length = int((count / max_count) * bar_width)
        else:
            bar_length = 0

        bar = "█" * bar_length
        line = f"{bin_start:.1f}-{bin_end:.1f} bits: {bar} ({count})"
        lines.append(line)

    return "\n".join(lines)


# T025: Attention fatigue risk assessment
def assess_fatigue_risk(
    clusters: List[Tuple[int, int]],
    gini: float
) -> Tuple[str, str]:
    """
    Assess attention fatigue risk based on clustering and distribution inequality.

    Risk levels:
    - LOW: Gini <0.3, no clustering
      → Well-balanced presentation, minimal fatigue risk

    - MEDIUM: Gini 0.3-0.4 OR 1-2 clusters
      → Moderate imbalance or isolated hotspots

    - HIGH: Gini >0.4 OR 3+ clusters
      → Severe inequality or sustained high cognitive load

    Args:
        clusters: List of (start, end) tuples from detect_clustering()
        gini: Gini coefficient from calculate_gini_coefficient()

    Returns:
        Tuple of (risk_level: str, rationale: str)
        - risk_level: "LOW", "MEDIUM", or "HIGH"
        - rationale: Human-readable explanation of the risk assessment
    """
    cluster_count = len(clusters)

    # Determine risk level
    if gini > 0.4 or cluster_count >= 3:
        risk_level = "HIGH"
        reasons = []

        if gini > 0.4:
            reasons.append(f"Gini coefficient {gini:.2f} indicates severe inequality")
        if cluster_count >= 3:
            reasons.append(f"{cluster_count} information clusters detected")

        rationale = (
            f"{' + '.join(reasons)}. "
            f"Learners may experience significant attention fatigue due to "
            f"uneven distribution of complex content."
        )

    elif gini >= 0.3 or cluster_count >= 1:
        risk_level = "MEDIUM"
        reasons = []

        if gini >= 0.3:
            reasons.append(f"Gini coefficient {gini:.2f} shows moderate inequality")
        if cluster_count > 0:
            cluster_info = ", ".join([f"slides {start}-{end}" for start, end in clusters])
            reasons.append(f"{cluster_count} cluster(s) detected ({cluster_info})")

        rationale = (
            f"{' + '.join(reasons)}. "
            f"Some learners may experience attention fatigue in high-load sections."
        )

    else:
        risk_level = "LOW"
        rationale = (
            f"Gini coefficient {gini:.2f} with no clustering detected. "
            f"Information is well-distributed across slides with minimal fatigue risk."
        )

    return risk_level, rationale


def analyze_distribution(
    slides: List[Slide],
    entropies: List[float],
    config_path: str = None
) -> Dict:
    """
    Perform complete distribution analysis on a presentation.

    Convenience function that calculates all distribution metrics.

    Args:
        slides: List of Slide objects
        entropies: List of entropy values (one per slide)
        config_path: Optional path to configuration file

    Returns:
        Dictionary with distribution analysis results:
        {
            'gini_coefficient': float,
            'clusters': List[Tuple[int, int]],
            'histogram': str,
            'fatigue_risk': str,
            'fatigue_rationale': str
        }
    """
    thresholds = load_thresholds(config_path)
    chunk_weights = load_chunk_weights(config_path)

    # Calculate all metrics
    gini = calculate_gini_coefficient(entropies)
    clusters = detect_clustering(slides, thresholds['cognitive_load'], chunk_weights)
    histogram = generate_text_histogram(entropies)
    risk_level, rationale = assess_fatigue_risk(clusters, gini)

    return {
        'gini_coefficient': gini,
        'clusters': clusters,
        'histogram': histogram,
        'fatigue_risk': risk_level,
        'fatigue_rationale': rationale
    }
