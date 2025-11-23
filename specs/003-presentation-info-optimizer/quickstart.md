# Quickstart Guide: Presentation Optimizer

**Feature**: Information-Theory-Based Presentation Optimizer
**Purpose**: Analyze presentation slides using information theory to optimize cognitive load

## Prerequisites

- Python 3.8+ installed
- Marp markdown presentations (SESSION-1-ENHANCED.md, SESSION-2-ENHANCED.md)

## Installation

```bash
# Navigate to repository root
cd /home/joey/Documents/GitHub/docs

# Install dependencies
pip install -r analyzer/requirements.txt

# Verify installation
python analyzer/src/main.py --version
```

## Basic Usage

### Analyze a Single Presentation

```bash
python analyzer/src/main.py \
  --input bootcamp-materials/presentations/SESSION-1-industry-standards-ENHANCED.md \
  --output reports/session-1-analysis.md
```

### Analyze Both Sessions

```bash
# SESSION-1
python analyzer/src/main.py \
  --input bootcamp-materials/presentations/SESSION-1-industry-standards-ENHANCED.md \
  --output reports/session-1-analysis.md

# SESSION-2
python analyzer/src/main.py \
  --input bootcamp-materials/presentations/SESSION-2-advanced-patterns-ENHANCED.md \
  --output reports/session-2-analysis.md
```

### Use Custom Configuration

```bash
python analyzer/src/main.py \
  --input <presentation.md> \
  --output <report.md> \
  --config analyzer/analyzer-config.yaml
```

## Configuration

Create `analyzer-config.yaml` to customize thresholds:

```yaml
thresholds:
  cognitive_load: 7      # Max chunks per slide (Miller's Law 7±2)
  entropy_bits: 2.5      # Max Shannon entropy
  gini_coefficient: 0.4  # Max distribution inequality

weights:
  heading_h2: 1.0
  heading_h3: 0.5
  bullet: 1.0
  sentence: 1.0
  mermaid_node: 1.0
  mermaid_edge: 0.5
  table_row: 1.0
  code_line: 0.5
  image: 1.0
  comment: 0.0

brand:
  header_logo: "Capital One"
  footer_logo: "Accenture"
  exemptions: ["hero", "break", "title"]
```

## Interpreting Results

### Report Structure

```markdown
# Presentation Analysis Report

## Executive Summary
- Total slides: 25
- Average entropy: 1.8 bits
- Slides exceeding threshold: 3
- Brand compliance: PASS
- Export compatibility: PASS

## Entropy Analysis
[Per-slide table with chunks, entropy, status]

## Distribution Analysis
- Gini coefficient: 0.32 (balanced)
- Clustering detected: None
- Attention fatigue risk: LOW

## Recommendations
[Specific actions with slide numbers]
```

### Status Indicators

- ✅ **OK**: Slide within cognitive load threshold (<7 chunks, <2.5 bits)
- ⚠️ **HIGH**: Slide exceeds threshold (needs review)
- 🔴 **CRITICAL**: Slide far exceeds threshold (requires split)

### Common Recommendations

1. **Split overloaded slides**:
   - Issue: "Slide 5: 10 chunks detected (exceeds 7)"
   - Action: Divide into 2 slides, group related concepts

2. **Redistribute clustered content**:
   - Issue: "Slides 12-14: 3 consecutive high-entropy slides"
   - Action: Move diagram from Slide 13 to later slide, add simple example between

3. **Fix brand compliance**:
   - Issue: "Missing Capital One logo in header"
   - Action: Add `header: '![Capital One](assets/logos/capital-one-logo.svg)'` to frontmatter

4. **Fix export compatibility**:
   - Issue: "Slide 8: Missing H2 heading (untitled)"
   - Action: Add `## Slide Title` at top of slide

## Workflow

1. **Edit presentation** in markdown
2. **Run analyzer** to generate report
3. **Review recommendations** (entropy, distribution, brand, export)
4. **Make changes** based on specific slide numbers
5. **Re-run analyzer** to verify improvements
6. **Repeat** until all criteria pass

## Troubleshooting

### "No frontmatter detected"
- Ensure presentation starts with `---` YAML block
- Check frontmatter syntax (valid YAML)

### "Analysis takes >5 seconds"
- Reduce Mermaid diagram complexity (100+ nodes)
- Check for extremely long slides (split into multiple)

### "Entropy values seem wrong"
- Verify chunk counting rules in config
- Check Mermaid node parsing (each node = 1 chunk)
- Review Shannon entropy formula application

### "Recommendations don't make sense"
- Adjust thresholds in config (cognitive_load, entropy_bits)
- Review chunk weights (diagram nodes vs bullets)
- Provide feedback for algorithm improvement

## Examples

### Example 1: Split Overloaded Slide

**Before** (10 chunks):
```markdown
## The Problem - Ad-Hoc AI Prompting

- Problem 1: No structure
- Problem 2: No reusability
- Problem 3: No consistency
- Problem 4: No validation
- Problem 5: No documentation

[Complex Mermaid diagram with 5 nodes]
```

**After** (2 slides, 5 chunks each):
```markdown
## The Problem - Ad-Hoc AI Prompting

- Problem 1: No structure
- Problem 2: No reusability
- Problem 3: No consistency

---

## The Solution Approach

- Solution 1: Structured patterns
- Solution 2: Reusable templates

[Complex Mermaid diagram with 5 nodes]
```

### Example 2: Redistribute Clustered Content

**Before** (3 consecutive high-entropy slides):
```
Slide 12: 8 chunks (HIGH)
Slide 13: 9 chunks (HIGH)
Slide 14: 8 chunks (HIGH)
```

**After** (interspersed with simple slides):
```
Slide 12: 8 chunks (HIGH)
Slide 13: 3 chunks (OK) - moved diagram to Slide 16
Slide 14: 8 chunks (HIGH)
```

## Additional Resources

- [Spec Document](spec.md) - Full feature specification
- [Implementation Plan](plan.md) - Technical design details
- [Research Notes](research.md) - Information theory background
- Example Reports:
  - [SESSION-1 Analysis](reports/session-1-analysis.md)
  - [SESSION-2 Analysis](reports/session-2-analysis.md)

## Support

For issues or questions:
1. Check troubleshooting section above
2. Review example reports for reference
3. Consult research.md for theory background
4. Adjust config thresholds if needed
