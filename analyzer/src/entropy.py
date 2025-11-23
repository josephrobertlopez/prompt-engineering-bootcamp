"""
Entropy Calculator for Information-Theory-Based Presentation Optimizer

Implements:
- T016: Cognitive load calculation (chunk counting with configurable weights)
- T017: Shannon entropy calculation for information density
- T018: Threshold checking for cognitive overload detection
- T019: Configuration loading for chunk weights and thresholds
"""

import math
import yaml
from typing import List, Dict, Tuple, Optional
from collections import Counter
from pathlib import Path

from parser import Slide, ContentChunk


# T019: Chunk weight configuration loader
def load_chunk_weights(config_path: Optional[str] = None) -> Dict[str, float]:
    """
    Load chunk weights from configuration file.

    Weights determine how much each content type contributes to cognitive load.
    Examples:
    - heading_h2: 1.0 (full weight)
    - heading_h3: 0.5 (half weight - subheading)
    - mermaid_node: 1.0 (each diagram node counts as one chunk)
    - code_line: 0.5 (code lines less taxing than concepts)

    Args:
        config_path: Path to analyzer-config.yaml (if None, uses default path)

    Returns:
        Dictionary mapping chunk type to weight value
    """
    # Default weights (fallback if config missing)
    default_weights = {
        "heading_h2": 1.0,
        "heading_h3": 0.5,
        "bullet": 1.0,
        "sentence": 1.0,
        "mermaid_node": 1.0,
        "mermaid_edge": 0.5,
        "table_row": 1.0,
        "code_line": 0.5,
        "image": 1.0,
        "comment": 0.0
    }

    # Try to load from config file
    if config_path is None:
        # Default location: analyzer/analyzer-config.yaml
        config_path = Path(__file__).parent.parent / "analyzer-config.yaml"

    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
            weights = config.get('weights', {})
            # Merge with defaults (config overrides defaults)
            return {**default_weights, **weights}
    except (FileNotFoundError, yaml.YAMLError) as e:
        print(f"Warning: Failed to load config from {config_path}: {e}")
        print("Using default weights")
        return default_weights


def load_thresholds(config_path: Optional[str] = None) -> Dict[str, float]:
    """
    Load threshold values from configuration file.

    Returns:
        Dictionary with 'cognitive_load' and 'entropy_bits' thresholds
    """
    default_thresholds = {
        "cognitive_load": 7.0,
        "entropy_bits": 2.5
    }

    if config_path is None:
        config_path = Path(__file__).parent.parent / "analyzer-config.yaml"

    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
            thresholds = config.get('thresholds', {})
            return {**default_thresholds, **thresholds}
    except (FileNotFoundError, yaml.YAMLError) as e:
        print(f"Warning: Failed to load thresholds from {config_path}: {e}")
        return default_thresholds


# T016: Chunk counter (cognitive load calculation)
def calculate_cognitive_load(slide: Slide, chunk_weights: Optional[Dict[str, float]] = None) -> float:
    """
    Calculate cognitive load for a slide using weighted chunk counting.

    Cognitive load = sum(chunk.weight for each chunk)

    This implements Miller's Law (7±2 chunks) adapted for presentations.
    Each content chunk (heading, bullet, diagram node) consumes working memory.

    Args:
        slide: Slide object with content_chunks list
        chunk_weights: Dictionary of chunk type to weight (if None, loads from config)

    Returns:
        Cognitive load score (float, typically 0-20 range)
    """
    if chunk_weights is None:
        chunk_weights = load_chunk_weights()

    total_load = 0.0

    for chunk in slide.content_chunks:
        # Get weight for this chunk type (default 1.0 if not in config)
        weight = chunk_weights.get(chunk.type, 1.0)
        total_load += weight

    return total_load


# T017: Shannon entropy calculator
def calculate_shannon_entropy(slide: Slide, chunk_weights: Optional[Dict[str, float]] = None) -> float:
    """
    Calculate Shannon entropy for a slide based on content chunk type distribution.

    Shannon entropy formula: H(X) = -Σ p(x) log₂ p(x)

    Where:
    - p(x) = probability of chunk type x = count(type_x) / total_chunks
    - Higher entropy = more diverse content types (more complex to process)
    - Lower entropy = more uniform content (easier to process)

    Example:
        Slide with 3 bullets, 2 headings, 1 diagram:
        - p(bullet) = 3/6 = 0.5
        - p(heading) = 2/6 = 0.333
        - p(diagram) = 1/6 = 0.167
        - H(X) = -(0.5*log₂(0.5) + 0.333*log₂(0.333) + 0.167*log₂(0.167))
        - H(X) ≈ 1.46 bits

    Args:
        slide: Slide object with content_chunks list
        chunk_weights: Dictionary of chunk type to weight (used for weighted entropy)

    Returns:
        Shannon entropy in bits (float, typically 0-4 range)
    """
    if not slide.content_chunks:
        return 0.0

    if chunk_weights is None:
        chunk_weights = load_chunk_weights()

    # Count occurrences of each chunk type (weighted by chunk weight)
    type_counts: Dict[str, float] = {}
    total_weighted_chunks = 0.0

    for chunk in slide.content_chunks:
        weight = chunk_weights.get(chunk.type, 1.0)
        type_counts[chunk.type] = type_counts.get(chunk.type, 0.0) + weight
        total_weighted_chunks += weight

    if total_weighted_chunks == 0:
        return 0.0

    # Calculate Shannon entropy
    entropy = 0.0
    for count in type_counts.values():
        if count > 0:
            probability = count / total_weighted_chunks
            # H(X) = -Σ p(x) log₂ p(x)
            entropy -= probability * math.log2(probability)

    return entropy


# T018: Threshold checker
def flag_overload(
    slide: Slide,
    cognitive_threshold: float = 7.0,
    entropy_threshold: float = 2.5,
    chunk_weights: Optional[Dict[str, float]] = None
) -> Tuple[bool, str]:
    """
    Check if a slide exceeds cognitive load or entropy thresholds.

    Uses two metrics:
    1. Cognitive load (chunk count): Miller's Law suggests 7±2 chunks max
    2. Shannon entropy: High entropy (>2.5 bits) indicates diverse/complex content

    A slide is flagged if it exceeds EITHER threshold.

    Args:
        slide: Slide object to check
        cognitive_threshold: Max chunks before overload (default 7 per Miller's Law)
        entropy_threshold: Max entropy in bits (default 2.5)
        chunk_weights: Dictionary of chunk type to weight

    Returns:
        Tuple of (is_overloaded: bool, reason: str)
        - is_overloaded: True if slide exceeds any threshold
        - reason: Human-readable explanation of why slide was flagged
    """
    if chunk_weights is None:
        chunk_weights = load_chunk_weights()

    # Calculate metrics
    cognitive_load = calculate_cognitive_load(slide, chunk_weights)
    shannon_entropy = calculate_shannon_entropy(slide, chunk_weights)

    # Check thresholds
    reasons = []

    if cognitive_load > cognitive_threshold:
        reasons.append(
            f"Cognitive load: {cognitive_load:.1f} chunks (threshold: {cognitive_threshold})"
        )

    if shannon_entropy > entropy_threshold:
        reasons.append(
            f"Shannon entropy: {shannon_entropy:.2f} bits (threshold: {entropy_threshold})"
        )

    if reasons:
        combined_reason = " | ".join(reasons)
        return True, combined_reason
    else:
        return False, f"OK (load: {cognitive_load:.1f}, entropy: {shannon_entropy:.2f} bits)"


def analyze_slide_entropy(slide: Slide, config_path: Optional[str] = None) -> Dict:
    """
    Perform complete entropy analysis on a slide.

    Convenience function that calculates all metrics and checks thresholds.

    Args:
        slide: Slide object to analyze
        config_path: Path to configuration file (optional)

    Returns:
        Dictionary with analysis results:
        {
            'cognitive_load': float,
            'shannon_entropy': float,
            'is_overloaded': bool,
            'reason': str,
            'chunk_count': int
        }
    """
    chunk_weights = load_chunk_weights(config_path)
    thresholds = load_thresholds(config_path)

    cognitive_load = calculate_cognitive_load(slide, chunk_weights)
    shannon_entropy = calculate_shannon_entropy(slide, chunk_weights)
    is_overloaded, reason = flag_overload(
        slide,
        thresholds['cognitive_load'],
        thresholds['entropy_bits'],
        chunk_weights
    )

    return {
        'cognitive_load': cognitive_load,
        'shannon_entropy': shannon_entropy,
        'is_overloaded': is_overloaded,
        'reason': reason,
        'chunk_count': len(slide.content_chunks)
    }


def analyze_presentation_entropy(slides: List[Slide], config_path: Optional[str] = None) -> List[Dict]:
    """
    Analyze entropy for all slides in a presentation.

    Args:
        slides: List of Slide objects
        config_path: Optional path to config file

    Returns:
        List of analysis results (one dict per slide)
    """
    return [analyze_slide_entropy(slide, config_path) for slide in slides]
