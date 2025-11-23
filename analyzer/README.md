# Information-Theory-Based Presentation Optimizer

Analyzes Marp markdown presentations using information theory principles to optimize cognitive load and validate brand compliance.

## Features

- **Entropy Analysis**: Calculate Shannon entropy per slide to identify cognitive overload
- **Distribution Analysis**: Detect information clustering and balance across presentations
- **Brand Validation**: Verify Capital One and Accenture logo placement
- **Export Compatibility**: Validate slide structure for Excel export

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Verify installation
python src/main.py --version
```

## Usage

### Analyze a Presentation

```bash
python src/main.py \
  --input ../bootcamp-materials/presentations/SESSION-1-industry-standards-ENHANCED.md \
  --output ../specs/003-presentation-info-optimizer/reports/session-1-analysis.md
```

### Use Custom Configuration

```bash
python src/main.py \
  --input <presentation.md> \
  --output <report.md> \
  --config analyzer-config.yaml
```

## Configuration

Edit `analyzer-config.yaml` to customize:

- **Thresholds**: cognitive_load (default: 7), entropy_bits (default: 2.5), gini_coefficient (default: 0.4)
- **Weights**: Per content type (heading, bullet, diagram node, etc.)
- **Brand**: Logo names and exemptions for special slide classes

## Interpreting Results

### Status Indicators

- ✅ **OK**: Slide within cognitive load threshold (<7 chunks, <2.5 bits)
- ⚠️ **HIGH**: Slide exceeds threshold (needs review)
- 🔴 **CRITICAL**: Slide far exceeds threshold (requires split)

### Common Recommendations

1. **Split overloaded slides**: Divide slides with >7 chunks into multiple slides
2. **Redistribute clustered content**: Intersperse high-entropy slides with simpler content
3. **Fix brand compliance**: Add missing logo frontmatter
4. **Fix export compatibility**: Add H2 headings to untitled slides

## Development

```bash
# Run tests
pytest tests/

# Run tests with coverage
pytest --cov=src tests/
```

## Project Structure

```
analyzer/
├── src/
│   ├── parser.py          # Marp markdown parser
│   ├── entropy.py         # Shannon entropy calculator
│   ├── distribution.py    # Distribution analyzer
│   ├── brand.py           # Brand compliance validator
│   ├── export.py          # Export compatibility checker
│   ├── report.py          # Report generator
│   └── main.py            # CLI interface
├── tests/
│   ├── test_parser.py
│   ├── test_entropy.py
│   ├── test_distribution.py
│   ├── test_brand.py
│   ├── test_export.py
│   └── test_integration.py
├── requirements.txt       # Python dependencies
├── analyzer-config.yaml   # Default configuration
└── README.md              # This file
```

## Troubleshooting

### Performance Issues

**Symptom**: Analysis takes >5 seconds
- Check slide count (>100 slides may slow analysis)
- Disable verbose mode (`--verbose` adds overhead)
- Profile with `time python src/main.py ...`

**Symptom**: High memory usage
- Large Mermaid diagrams increase memory
- Consider splitting very large presentations

### Parsing Issues

**Symptom**: Incorrect slide count
- Verify `headingDivider: 2` in frontmatter
- Check for manual `---` separators
- Ensure consistent heading levels (H2)

**Symptom**: Missing content chunks
- Verify markdown syntax (tables, lists, code blocks)
- Check for malformed Mermaid diagrams
- Review parser logs with `--verbose`

### Validation Errors

**Symptom**: Brand compliance fails
- Verify logo paths in frontmatter: `![Capital One](assets/logos/capital-one-logo.svg)`
- Check logo files exist at specified paths
- Ensure frontmatter uses correct YAML syntax

**Symptom**: Export compatibility warnings
- Add H2 headings to untitled slides
- Reduce list nesting to ≤3 levels
- Avoid complex HTML in markdown

### Example Output Interpretation

**High cognitive load (12 chunks)**:
- Slide contains too many distinct concepts
- Recommendation: Split into 2-3 slides (aim for <7 chunks each)

**Clustering detected (slides 40-42)**:
- 3+ consecutive high-complexity slides
- Recommendation: Intersperse with simpler content slides

**High Gini coefficient (0.45)**:
- Information unevenly distributed
- Recommendation: Redistribute complex content across presentation

## Example Reports

- [SESSION-1 Analysis](../specs/003-presentation-info-optimizer/reports/session-1-analysis.md)
- [SESSION-2 Analysis](../specs/003-presentation-info-optimizer/reports/session-2-analysis.md)

## Documentation

- [Feature Specification](../specs/003-presentation-info-optimizer/spec.md)
- [Implementation Plan](../specs/003-presentation-info-optimizer/plan.md)
- [Research Notes](../specs/003-presentation-info-optimizer/research.md)
- [Quickstart Guide](../specs/003-presentation-info-optimizer/quickstart.md)
- [Validation Report](../specs/003-presentation-info-optimizer/reports/PHASE-8-VALIDATION-REPORT.md)

## License

Part of the docs repository - see root LICENSE file.
