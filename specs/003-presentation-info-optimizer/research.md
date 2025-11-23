# Research Notes: Information-Theory-Based Presentation Optimizer

**Feature**: 003-presentation-info-optimizer
**Created**: 2025-11-17
**Status**: Complete

## Research Questions

### Q1: What is the accepted cognitive load threshold for presentation slides?

**Decision**: Use 7 chunks as default threshold (configurable)

**Rationale**:
- Miller's Law (1956): Human working memory holds 7±2 chunks (range 5-9)
- Presentation research suggests lower optimal range for slides: 5-7 chunks
- Cognitive Load Theory (Sweller): Intrinsic load + extraneous load must not exceed working memory capacity
- Each bullet, heading, diagram node, or image = 1 "chunk" requiring working memory slot

**Alternatives Considered**:
- Fixed 5-chunk threshold: Too restrictive for technical presentations
- Fixed 9-chunk threshold: Too permissive, risks cognitive overload
- Dynamic threshold based on content type: Adds complexity, 7 is good baseline

**References**:
- Miller, G. A. (1956). "The Magical Number Seven, Plus or Minus Two"
- Sweller, J. (1988). "Cognitive Load During Problem Solving"

**Implementation**:
```python
DEFAULT_COGNITIVE_LOAD_THRESHOLD = 7  # chunks per slide
CONFIGURABLE = True  # Allow override via config file
```

---

### Q2: How to calculate Shannon entropy for mixed content (text + diagrams)?

**Decision**: Treat each content type as discrete event, calculate probability distribution, apply Shannon entropy formula

**Rationale**:
- Shannon entropy measures information diversity: H(X) = -Σ p(x_i) log₂ p(x_i)
- Higher entropy = more diverse information types = higher cognitive load
- Mixed content (bullets + diagrams) has higher entropy than uniform content (all bullets)
- Threshold of 2.5 bits indicates high diversity requiring extra cognitive effort

**Formula**:
```
For slide with content chunks:
- p(x_i) = count(chunk_type_i) / total_chunks
- H(X) = -Σ p(x_i) log₂ p(x_i)

Example:
Slide with 3 bullets, 2 headings, 1 diagram:
- p(bullet) = 3/6 = 0.5
- p(heading) = 2/6 = 0.33
- p(diagram) = 1/6 = 0.17
- H(X) = -(0.5*log₂(0.5) + 0.33*log₂(0.33) + 0.17*log₂(0.17))
- H(X) = -(0.5*(-1) + 0.33*(-1.58) + 0.17*(-2.56))
- H(X) = 0.5 + 0.52 + 0.43 = 1.45 bits
```

**Alternatives Considered**:
- Word-level entropy: Too granular, doesn't capture structural cognitive load
- Sentence-level entropy: Misses diagram complexity
- Fixed weights per content type: Less theoretically grounded than Shannon entropy

**Implementation**:
```python
from collections import Counter
import math

def calculate_shannon_entropy(chunks: List[str]) -> float:
    """Calculate Shannon entropy of content chunk types."""
    if not chunks:
        return 0.0

    counts = Counter(chunks)
    total = len(chunks)
    probabilities = [count / total for count in counts.values()]

    entropy = -sum(p * math.log2(p) for p in probabilities if p > 0)
    return entropy
```

**References**:
- Shannon, C. E. (1948). "A Mathematical Theory of Communication"

---

### Q3: What constitutes an "information chunk" for cognitive load?

**Decision**: Each distinct concept requiring working memory: headings, bullets, diagram nodes, table rows, code lines, images

**Rationale**:
- Chunking theory: Related information grouped into single unit
- Presentation slides: Each visual element = potential chunk
- Headings: Orient attention (1 chunk each)
- Bullets: Discrete facts/concepts (1 chunk each)
- Diagram nodes: Individual elements requiring processing (1 chunk each)
- Table rows: Data points requiring comparison (1 chunk per row)
- Code lines: Logical statements (0.5 chunks - code is often chunked by function)
- Images: Visual concepts (1 chunk)

**Chunk Counting Rules**:
| Content Type | Weight | Rationale |
|--------------|--------|-----------|
| H2 heading | 1.0 | Primary orienting element |
| H3 heading | 0.5 | Secondary detail, less cognitive load |
| Bullet point | 1.0 | Discrete concept |
| Paragraph | 1.0 per sentence | Sentences = propositional units |
| Mermaid node | 1.0 | Visual element requiring processing |
| Mermaid edge | 0.5 | Relationship, less load than node |
| Table row | 1.0 | Data point for comparison |
| Code line | 0.5 | Often chunked by function/block |
| Image | 1.0 | Visual concept |
| HTML comment | 0.0 | Not visible to viewer |

**Alternatives Considered**:
- Word count: Doesn't capture structural complexity
- Sentence count only: Misses visual elements (diagrams, tables)
- Equal weighting for all elements: Code lines and headings have different cognitive loads

**Implementation**:
```python
CHUNK_WEIGHTS = {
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

def calculate_cognitive_load(slide: Slide) -> float:
    """Calculate total cognitive load chunks for slide."""
    load = 0.0
    for chunk in slide.content_chunks:
        weight = CHUNK_WEIGHTS.get(chunk.type, 1.0)
        load += chunk.count * weight
    return load
```

---

### Q4: How to calculate Gini coefficient for information distribution?

**Decision**: Use standard Gini coefficient formula applied to entropy distribution across slides

**Rationale**:
- Gini coefficient measures inequality in distribution (0 = perfect equality, 1 = perfect inequality)
- Applied to presentations: measures whether information is balanced or clustered
- High Gini (>0.4) indicates some slides overloaded while others underutilized
- Formula: G = (Σᵢ Σⱼ |xᵢ - xⱼ|) / (2n² μ) where n=slides, μ=mean entropy

**Calculation Example**:
```
5 slides with entropy: [1.0, 1.5, 3.0, 1.2, 1.3]
Mean entropy: μ = 1.6 bits
Absolute differences sum: |1.0-1.5| + |1.0-3.0| + ... = 10.8
Gini = 10.8 / (2 * 5² * 1.6) = 10.8 / 80 = 0.135 (balanced)

5 slides with entropy: [0.5, 0.5, 4.5, 0.5, 0.5]
Mean entropy: μ = 1.3 bits
Absolute differences sum: 26.0
Gini = 26.0 / (2 * 5² * 1.3) = 0.4 (unbalanced)
```

**Thresholds**:
- Gini < 0.3: Well-balanced distribution
- Gini 0.3-0.4: Acceptable imbalance
- Gini > 0.4: Significant imbalance, recommend redistribution

**Implementation**:
```python
def calculate_gini_coefficient(entropies: List[float]) -> float:
    """Calculate Gini coefficient of entropy distribution."""
    n = len(entropies)
    if n == 0:
        return 0.0

    mean = sum(entropies) / n
    if mean == 0:
        return 0.0

    diff_sum = sum(abs(x - y) for x in entropies for y in entropies)
    gini = diff_sum / (2 * n * n * mean)
    return gini
```

**References**:
- Gini, C. (1912). "Variabilità e mutabilità"

---

### Q5: How to detect attention fatigue from information clustering?

**Decision**: Use sliding window of 3 consecutive slides, flag if all exceed cognitive load threshold

**Rationale**:
- Attention research: Sustained high cognitive load causes fatigue after 3-5 minutes
- Presentation timing: ~2 min per slide → 3 slides = 6 minutes of high load
- Clustering risk: No recovery time between complex slides
- Recommendation: Intersperse high-load slides with lower-load slides (examples, visuals, breaks)

**Detection Algorithm**:
```python
def detect_clustering(slides: List[Slide], threshold: float = 7) -> List[Tuple[int, int]]:
    """Detect clusters of 3+ consecutive high-load slides."""
    clusters = []
    window_size = 3

    for i in range(len(slides) - window_size + 1):
        window = slides[i:i + window_size]
        if all(slide.cognitive_load > threshold for slide in window):
            clusters.append((i + 1, i + window_size))  # 1-indexed

    return clusters

# Example:
# Slides 5, 6, 7 all have load > 7 → cluster (5, 7)
# Flag: "Attention fatigue risk: Slides 5-7 consecutive high load"
```

**Alternatives Considered**:
- Fixed number of high-load slides (e.g., max 5 per presentation): Too restrictive
- Percentage threshold (e.g., max 30% high-load): Doesn't account for positioning
- Fatigue scoring model: Overly complex for Phase 1

**References**:
- Kahneman, D. (1973). "Attention and Effort"

---

### Q6: How to parse Marp markdown with frontmatter and slide delimiters?

**Decision**: Use YAML parser for frontmatter, regex for slide delimiters (headingDivider + manual ---)

**Rationale**:
- Marp uses YAML frontmatter between --- markers
- headingDivider: 2 means ## headings create slide breaks
- Manual --- can also create slide breaks
- Slide classes specified via HTML comments: <!-- _class: hero -->

**Parsing Strategy**:
1. Extract frontmatter (lines between first --- and second ---)
2. Parse YAML to get headingDivider, header, footer
3. Split remaining content by:
   - ## headings (if headingDivider: 2)
   - Manual --- separators
4. Parse HTML comments for class directives
5. Chunk content within each slide by type

**Implementation**:
```python
import yaml
import re

def parse_marp_markdown(content: str) -> Tuple[Dict, List[Slide]]:
    """Parse Marp markdown into frontmatter and slides."""

    # Extract frontmatter
    frontmatter_match = re.match(r'^---\n(.*?)\n---', content, re.DOTALL)
    if frontmatter_match:
        frontmatter = yaml.safe_load(frontmatter_match.group(1))
        content = content[frontmatter_match.end():]
    else:
        frontmatter = {}

    # Get headingDivider setting
    heading_divider = frontmatter.get('headingDivider', None)

    # Split by slide delimiters
    if heading_divider == 2:
        # Split by ## headings and manual ---
        slides_raw = re.split(r'\n(?=##\s)|^---$', content, flags=re.MULTILINE)
    else:
        # Split only by manual ---
        slides_raw = re.split(r'^---$', content, flags=re.MULTILINE)

    slides = [parse_slide(s, i) for i, s in enumerate(slides_raw, 1)]
    return frontmatter, slides
```

**Alternatives Considered**:
- Use Marp CLI API: Heavyweight, requires Node.js
- Generic markdown parser: Misses Marp-specific features (frontmatter, classes)
- Manual line-by-line parsing: Error-prone, harder to maintain

**References**:
- Marp documentation: https://marpit.marp.app/

---

## Summary of Decisions

| Question | Decision | Rationale |
|----------|----------|-----------|
| Cognitive load threshold | 7 chunks (configurable) | Miller's Law 7±2, presentation research suggests 5-7 optimal |
| Shannon entropy calculation | Probability distribution of chunk types | Measures information diversity, >2.5 bits = high load |
| Information chunk definition | Headings, bullets, diagram nodes, table rows (weighted) | Each visual element = working memory unit |
| Gini coefficient | Standard formula applied to entropy distribution | Measures inequality, >0.4 = significant imbalance |
| Attention fatigue detection | 3+ consecutive high-load slides | Sustained load causes fatigue after 3-5 minutes |
| Marp parsing strategy | YAML + regex for delimiters | Lightweight, handles Marp-specific features |

## Implementation Recommendations

1. **Start with default thresholds, make configurable**: Cognitive load=7, entropy=2.5, Gini=0.4
2. **Use weighted chunk counting**: Not all content types have equal cognitive load
3. **Combine structural analysis (chunks) with information theory (entropy)**: Complementary metrics
4. **Provide actionable recommendations**: Specific slide numbers, clear rationale, suggested fixes
5. **Keep tool lightweight**: No heavy dependencies (NLP, ML), fast analysis (<5s)

## Next Steps

- Proceed to Phase 1: Implement markdown parser with Marp frontmatter support
- Validate entropy calculations with hand-calculated examples
- Test Gini coefficient with synthetic slide distributions
- Create example config file with documented thresholds
