# Implementation Plan: Information-Theory-Based Presentation Optimizer

**Feature**: 003-presentation-info-optimizer
**Created**: 2025-11-17
**Status**: Planning

## 1. Objective

**Goal**: Create an analyzer tool that uses information theory principles to optimize slide partitioning in SESSION-1 and SESSION-2 ENHANCED presentations, validate brand compliance, and verify Excel export compatibility.

**Success Criteria**:
- [ ] Analyzer correctly identifies 100% of slides exceeding 7±2 chunk threshold
- [ ] Entropy calculations match theoretical Shannon entropy within 5% margin
- [ ] Brand validator achieves 100% accuracy in detecting logo issues
- [ ] Export validator identifies 95%+ problematic Markdown structures
- [ ] Analysis completes in under 5 seconds for 40-slide presentations
- [ ] Generated reports include specific recommendations with slide numbers

**Out of Scope**:
- Automatic restructuring of slides (recommendations only)
- Live editing interface
- Integration with Marp build pipeline
- Actual Excel conversion (validation only)
- Non-Marp presentation formats
- Semantic content analysis via NLP

## 2. Approach

**High-Level Strategy**:

Build a command-line analysis tool that parses Marp markdown presentations, calculates information-theoretic metrics (Shannon entropy, cognitive load chunks), validates brand compliance (logo placement), and checks Excel export compatibility. Output a comprehensive markdown report with actionable recommendations.

**Key Technical Decisions**:

- **Decision 1**: Python-based implementation
  - Rationale: Rich ecosystem for text parsing (markdown-it-py, mistune), mathematical calculations (numpy, scipy), fast development
  - Alternatives: Node.js (rejected - requires npm setup), Shell script (rejected - complex calculations difficult)

- **Decision 2**: Chunk-based entropy calculation with configurable weights
  - Rationale: Combines structural analysis (count bullets, headings) with information theory (Shannon entropy)
  - Formula: Count distinct information units (headings=1, bullets=1, diagram nodes=1) + calculate Shannon entropy based on type distribution
  - Alternatives: Pure Shannon entropy (rejected - doesn't capture cognitive load), Pure chunk counting (rejected - doesn't capture information distribution)

- **Decision 3**: Markdown report with embedded recommendations
  - Rationale: Matches existing spec/plan format, GitHub-compatible, easy to version control
  - Structure: Executive summary → Entropy analysis (per-slide table + histogram) → Distribution analysis (Gini coefficient, clustering detection) → Brand validation → Export compatibility → Recommendations
  - Alternatives: JSON output (rejected - not human-readable), HTML dashboard (rejected - out of scope)

- **Decision 4**: Marp-specific frontmatter and delimiter parsing
  - Rationale: Presentations use Marp format with headingDivider:2 and manual --- separators
  - Parse strategy: YAML frontmatter extraction → slide delimiter detection (## headings + ---) → content chunking per slide
  - Alternatives: Generic markdown parser (rejected - misses Marp-specific features), Marp CLI integration (rejected - heavyweight)

**Alternatives Considered**:

- **Real-time analysis during editing**: Rejected - requires editor integration, out of scope
- **Automated slide restructuring**: Rejected - spec explicitly states recommendations only
- **Visual entropy heatmap**: Rejected - requires graphical output, markdown-only requirement
- **LLM-based semantic analysis**: Rejected - structural analysis only, no NLP dependencies

## 3. Implementation Phases

### Phase 0: Research & Setup

**Goal**: Research information theory thresholds, Marp parsing strategies, and set up project structure

**Tasks**:
1. Research cognitive load thresholds (validate Miller's Law 7±2 chunks)
2. Research Shannon entropy calculation for text content
3. Research Gini coefficient calculation for distribution analysis
4. Review Marp markdown specification (frontmatter, delimiters, classes)
5. Review existing presentation files (SESSION-1-ENHANCED.md, SESSION-2-ENHANCED.md)
6. Set up project structure: analyzer/ directory with src/, tests/, examples/

**Input**: Spec requirements, existing presentation files
**Output**: research.md documenting findings, project directory structure
**Dependencies**: None
**Estimated Effort**: 2-3 hours

**Research Questions**:
- Q1: What's the accepted cognitive load threshold for presentation slides?
  - Answer: Miller's Law suggests 7±2 chunks (range 5-9), but presentation research suggests lower (5-7 optimal for slides)
  - Recommendation: Use 7 as default threshold, make configurable

- Q2: How to calculate Shannon entropy for mixed content (text + diagrams)?
  - Answer: Treat each content type as discrete event, calculate probability distribution, apply H(X) = -Σ p(x) log₂ p(x)
  - Example: If slide has 3 bullets, 2 headings, 1 diagram → p(bullet)=3/6, p(heading)=2/6, p(diagram)=1/6

- Q3: What constitutes an "information chunk" for cognitive load?
  - Answer: Distinct concepts requiring working memory: headings, bullet points, diagram nodes, table rows, code lines, images
  - Mermaid diagrams: Each node = 1 chunk (may need weighting for complex diagrams)

**Verification**:
- [ ] Cognitive load threshold justified with research citations
- [ ] Shannon entropy formula validated with examples
- [ ] Information chunk definition clearly documented

---

### Phase 1: Markdown Parser & Slide Extractor

**Goal**: Build parser to extract slides from Marp markdown with frontmatter and content chunks

**Tasks**:
1. Implement YAML frontmatter parser (extract header, footer, headingDivider)
2. Implement slide delimiter detector (headingDivider:2 → ## headings, manual ---)
3. Implement content chunker (per slide: headings, bullets, paragraphs, code blocks, tables, Mermaid diagrams)
4. Implement slide class detector (<!-- _class: hero --> for brand validation exemptions)
5. Write unit tests for parser with sample markdown

**Input**: SESSION-1-ENHANCED.md, SESSION-2-ENHANCED.md
**Output**: Python module (parser.py) with Slide, ContentChunk classes
**Dependencies**: Phase 0 complete
**Estimated Effort**: 4-5 hours

**Data Model** (from spec Key Entities):
```python
class Slide:
    number: int
    title: str  # H2 heading
    content_chunks: List[ContentChunk]
    classes: List[str]  # e.g., ["hero", "break"]
    raw_markdown: str

class ContentChunk:
    type: str  # "heading", "bullet", "paragraph", "code", "table", "mermaid"
    content: str
    weight: int = 1  # for weighting complex chunks
```

**Verification**:
- [ ] Parser correctly identifies all slides in SESSION-1-ENHANCED.md (expected ~20-25 slides)
- [ ] Parser correctly identifies all slides in SESSION-2-ENHANCED.md (expected ~25-30 slides)
- [ ] Content chunks accurately categorized by type
- [ ] Mermaid diagram nodes counted correctly

---

### Phase 2: Entropy Calculator

**Goal**: Implement Shannon entropy and cognitive load calculations per slide

**Tasks**:
1. Implement chunk counter (count content_chunks per slide)
2. Implement Shannon entropy calculator (probability distribution of chunk types)
3. Implement Mermaid node counter (parse mermaid blocks, count nodes)
4. Implement threshold checker (flag slides exceeding 7 chunks or 2.5 bits entropy)
5. Write unit tests with known entropy values

**Input**: Parsed slides from Phase 1
**Output**: Python module (entropy.py) with calculate_entropy(), calculate_cognitive_load()
**Dependencies**: Phase 1 complete
**Estimated Effort**: 3-4 hours

**Formulas**:
- Cognitive load: `count(content_chunks) + count(mermaid_nodes)`
- Shannon entropy: `H(X) = -Σ p(x_i) log₂ p(x_i)` where `p(x_i) = count(type_i) / total_chunks`
- Threshold: Cognitive load >7 OR entropy >2.5 bits

**Example Calculation**:
```
Slide 5: "The Problem - Ad-Hoc AI Prompting"
- 1 heading (H2)
- 4 bullets
- 1 Mermaid diagram with 5 nodes
Total chunks: 1 + 4 + 5 = 10
Cognitive load: 10 chunks (exceeds threshold of 7) ⚠️

Type distribution:
- heading: 1/10 = 0.1
- bullet: 4/10 = 0.4
- diagram_node: 5/10 = 0.5
Shannon entropy: -(0.1*log₂(0.1) + 0.4*log₂(0.4) + 0.5*log₂(0.5)) = 1.36 bits
```

**Verification**:
- [ ] Entropy calculations match hand-calculated values within 5%
- [ ] Cognitive load correctly sums all chunk types
- [ ] Mermaid node counting handles complex diagrams (100+ nodes)

---

### Phase 3: Distribution Analyzer

**Goal**: Analyze information distribution across entire presentation (clustering, balance)

**Tasks**:
1. Implement Gini coefficient calculator for entropy distribution
2. Implement clustering detector (3+ consecutive high-entropy slides)
3. Implement histogram generator (entropy per slide position)
4. Implement attention fatigue risk flagging
5. Write tests with synthetic slide sequences

**Input**: Entropy results from Phase 2
**Output**: Python module (distribution.py) with analyze_distribution()
**Dependencies**: Phase 2 complete
**Estimated Effort**: 3-4 hours

**Algorithms**:
- Gini coefficient: Measure inequality in entropy distribution (0=perfect balance, 1=all entropy in one slide)
- Clustering: Sliding window of 3 slides, flag if all exceed threshold
- Histogram: Matplotlib-free text-based histogram for markdown report

**Risk Indicators**:
- Gini >0.4: Unbalanced distribution, recommend redistribution
- 3+ consecutive high-entropy slides: Attention fatigue risk
- 30% slides contain 70% information: Pareto problem, recommend evening out

**Verification**:
- [ ] Gini coefficient matches known test distributions
- [ ] Clustering detection flags consecutive high-entropy slides
- [ ] Histogram accurately represents distribution

---

### Phase 4: Brand Validator

**Goal**: Validate Capital One and Accenture logo placement in frontmatter

**Tasks**:
1. Implement frontmatter logo parser (extract header and footer values)
2. Implement logo file existence checker (verify SVG files at paths)
3. Implement class-based exemption logic (skip hero/break/title slides)
4. Write validation rules per spec FR-006/FR-007/FR-008
5. Write tests with valid and invalid frontmatter

**Input**: Parsed frontmatter from Phase 1
**Output**: Python module (brand.py) with validate_brand_compliance()
**Dependencies**: Phase 1 complete
**Estimated Effort**: 2-3 hours

**Validation Rules**:
1. Frontmatter MUST contain: `header: '![Capital One](assets/logos/capital-one-logo.svg)'`
2. Frontmatter MUST contain: `footer: '![Accenture](assets/logos/accenture-logo.svg)'`
3. Files MUST exist: `assets/logos/capital-one-logo.svg`, `assets/logos/accenture-logo.svg`
4. Exemptions: Slides with `<!-- _class: hero -->` or `<!-- _class: break -->` use different branding

**Verification**:
- [ ] Validator detects missing header logo
- [ ] Validator detects missing footer logo
- [ ] Validator detects incorrect logo paths
- [ ] Validator exempts hero/break slides correctly

---

### Phase 5: Export Compatibility Checker

**Goal**: Validate slide structure supports Excel export (one row per slide)

**Tasks**:
1. Implement slide delimiter counter (verify all slides have clear boundaries)
2. Implement content structure validator (ensure Title, Content, Diagrams, Notes decomposable)
3. Implement problematic structure detector (nested lists >3 levels, complex HTML)
4. Write Excel export schema definition
5. Write tests with valid and problematic slides

**Input**: Parsed slides from Phase 1
**Output**: Python module (export.py) with validate_export_compatibility()
**Dependencies**: Phase 1 complete
**Estimated Effort**: 2-3 hours

**Excel Schema** (target structure):
| Column | Content | Source |
|--------|---------|--------|
| Slide # | Slide number | Parsed index |
| Title | H2 heading | Slide title |
| Content | Bullets + paragraphs | Slide content chunks |
| Diagrams | Mermaid code or image paths | Mermaid blocks |
| Notes | HTML comments | `<!-- notes -->` |

**Problematic Structures**:
- Nested lists >3 levels (Excel cell rendering issues)
- Tables within code blocks (escaping problems)
- Complex HTML (doesn't convert cleanly)
- Missing H2 headings (untitled slides)

**Verification**:
- [ ] Validator correctly counts all slides
- [ ] Validator identifies untitled slides
- [ ] Validator flags nested lists >3 levels
- [ ] Validator confirms decomposable structure

---

### Phase 6: Report Generator

**Goal**: Generate comprehensive markdown report with all analysis results

**Tasks**:
1. Implement markdown report template (sections from spec FR-012)
2. Implement per-slide entropy table generator
3. Implement text-based histogram renderer (ASCII art)
4. Implement recommendation formatter (slide numbers + rationale)
5. Implement summary statistics calculator
6. Write tests verifying report structure

**Input**: Results from Phases 2, 3, 4, 5
**Output**: Python module (report.py) with generate_report()
**Dependencies**: Phases 2-5 complete
**Estimated Effort**: 3-4 hours

**Report Structure** (per spec FR-012/FR-013):
```markdown
# Presentation Analysis Report: [filename]

## Executive Summary
- Total slides: X
- Average entropy: Y bits
- Slides exceeding threshold: Z
- Brand compliance: PASS/FAIL
- Export compatibility: PASS/FAIL

## Entropy Analysis

### Per-Slide Results
| Slide # | Title | Chunks | Entropy | Status |
|---------|-------|--------|---------|--------|
| 1 | ... | 5 | 1.2 bits | ✅ OK |
| 5 | ... | 10 | 2.1 bits | ⚠️ HIGH |

### Distribution Histogram
[ASCII histogram of entropy across slides]

## Distribution Analysis
- Gini coefficient: 0.35 (balanced)
- Clustering detected: Slides 12-14 (3 consecutive high-entropy)
- Attention fatigue risk: HIGH

## Brand Compliance
✅ PASS
- Capital One logo: Found in header
- Accenture logo: Found in footer
- Logo files: Verified

## Export Compatibility
⚠️ WARNINGS
- Slide 8: Missing H2 heading (untitled)
- Slide 15: Nested list >3 levels

## Recommendations
1. **Slide 5**: Split into 2 slides (10 chunks detected)
   - Rationale: Exceeds cognitive load threshold (7 chunks)
   - Suggested split: "Problem Overview" + "Solution Framework"

2. **Slides 12-14**: Redistribute content
   - Rationale: 3 consecutive high-entropy slides cause attention fatigue
   - Suggested: Move diagram from Slide 13 to Slide 16

[... more recommendations ...]
```

**Verification**:
- [ ] Report validates as syntactically correct Markdown
- [ ] Report renders properly on GitHub
- [ ] All recommendations include slide numbers and rationale
- [ ] Summary statistics accurate

---

### Phase 7: CLI Interface & Integration

**Goal**: Create command-line interface for running analysis on presentations

**Tasks**:
1. Implement CLI argument parser (input file, output file, config options)
2. Implement main analysis orchestrator (calls all modules)
3. Implement configuration file support (thresholds, weights)
4. Write usage documentation
5. Write integration tests (end-to-end analysis)

**Input**: Command-line arguments, config file (optional)
**Output**: Executable script (analyze-presentation.py), README.md
**Dependencies**: All prior phases complete
**Estimated Effort**: 2-3 hours

**CLI Usage**:
```bash
python analyze-presentation.py \
  --input bootcamp-materials/presentations/SESSION-1-industry-standards-ENHANCED.md \
  --output reports/session-1-analysis.md \
  --config analyzer-config.yaml
```

**Config File** (optional):
```yaml
thresholds:
  cognitive_load: 7
  entropy_bits: 2.5
  gini_coefficient: 0.4

weights:
  heading: 1
  bullet: 1
  diagram_node: 1
  code_line: 0.5

brand:
  header_logo: "Capital One"
  footer_logo: "Accenture"
  exemptions: ["hero", "break", "title"]
```

**Verification**:
- [ ] CLI runs successfully on SESSION-1-ENHANCED.md
- [ ] CLI runs successfully on SESSION-2-ENHANCED.md
- [ ] Generated reports match expected structure
- [ ] Analysis completes in <5 seconds per spec NFR-001

---

### Phase 8: Validation & Documentation

**Goal**: Validate against spec success criteria and create user documentation

**Tasks**:
1. Run analysis on both SESSION-1 and SESSION-2 ENHANCED presentations
2. Validate against all 8 success criteria (SC-001 through SC-008)
3. Create quickstart guide for workshop designers
4. Create example reports directory
5. Update project README with installation and usage

**Input**: Completed analyzer from Phases 1-7
**Output**: Validated analysis reports, quickstart.md, updated README.md
**Dependencies**: Phase 7 complete
**Estimated Effort**: 2-3 hours

**Validation Checklist** (per spec Success Criteria):
- [ ] SC-001: 100% accuracy on threshold detection (manual verification)
- [ ] SC-002: Entropy calculations within 5% of theoretical values
- [ ] SC-003: 100% clustering detection accuracy
- [ ] SC-004: 100% brand validation accuracy
- [ ] SC-005: 95%+ export compatibility detection
- [ ] SC-006: All recommendations have slide numbers + rationale
- [ ] SC-007: Analysis completes in <5 seconds
- [ ] SC-008: Reports validate as Markdown and render on GitHub

**Documentation**:
- quickstart.md: How to run analysis, interpret results, act on recommendations
- Example reports: reports/session-1-example.md, reports/session-2-example.md
- README.md: Installation, configuration, usage, troubleshooting

**Verification**:
- [ ] All 8 success criteria validated
- [ ] Documentation reviewed for clarity
- [ ] Example reports demonstrate all features

## 4. Testing Strategy

**Unit Testing**:
- Parser: Test slide extraction with sample markdown (edge cases: no frontmatter, manual delimiters, complex Mermaid)
- Entropy: Test calculations with known values (validate against hand calculations)
- Distribution: Test Gini coefficient with synthetic distributions (uniform, skewed, clustered)
- Brand: Test validation with valid/invalid frontmatter
- Export: Test compatibility checking with problematic structures

**Integration Testing**:
- End-to-end: Run full analysis on SESSION-1 and SESSION-2, verify report structure
- Performance: Measure analysis time on 40-slide presentation (must be <5s)
- Accuracy: Compare automated recommendations to manual analysis by workshop designer

**Edge Case Testing**:
- Empty slides (no content chunks)
- Slides with only diagrams (no text)
- Very long slides (100+ chunks)
- Slides with complex HTML (embedded iframes, scripts)
- Missing frontmatter (should ERROR with clear message)
- Missing logo files (should FAIL brand validation)

## 5. Rollout/Deployment

**Deployment Steps**:
1. Create analyzer/ directory in repository root
2. Copy analyzer code (Python modules) to analyzer/src/
3. Copy tests to analyzer/tests/
4. Add requirements.txt (dependencies: pyyaml, markdown-it-py)
5. Run analysis on both ENHANCED presentations
6. Generate example reports in specs/003-presentation-info-optimizer/reports/
7. Update repository README with analyzer usage
8. Commit and push to feature branch

**Usage Workflow**:
1. Workshop designer edits presentation markdown
2. Run analyzer: `python analyzer/analyze-presentation.py --input <file> --output <report>`
3. Review generated report (entropy, distribution, brand, export)
4. Act on recommendations (split slides, redistribute content)
5. Re-run analyzer to verify improvements
6. Repeat until all criteria pass

**Rollback Plan**:
- Analyzer is standalone tool (no modifications to existing presentations)
- If analysis produces incorrect results, fix bugs and re-run
- No risk to existing presentation files

**Monitoring**:
- Collect feedback from workshop designers on recommendation quality
- Track false positives (slides flagged unnecessarily) and false negatives (issues missed)
- Iterate on thresholds and algorithms based on real-world usage

## 6. Open Questions

- [ ] Should Mermaid diagram nodes be weighted differently than text chunks? (e.g., 0.5 weight for diagram node vs 1.0 for bullet)
  - Recommendation: Start with equal weight (1.0), make configurable, adjust based on feedback

- [ ] Should analyzer detect semantic redundancy (repeated concepts across slides)?
  - Recommendation: Out of scope for Phase 1 (requires NLP), add as future enhancement

- [ ] Should analyzer integrate with Marp build pipeline (auto-run on export)?
  - Recommendation: Out of scope per spec (standalone tool), could add as optional integration later

- [ ] Should reports include visual entropy graphs (PNG charts)?
  - Recommendation: Out of scope (markdown-only requirement), use ASCII histogram for now

## 7. Timeline

| Phase | Duration | Dependencies |
|-------|----------|--------------|
| Phase 0: Research & Setup | 2-3 hours | None |
| Phase 1: Parser | 4-5 hours | Phase 0 |
| Phase 2: Entropy Calculator | 3-4 hours | Phase 1 |
| Phase 3: Distribution Analyzer | 3-4 hours | Phase 2 |
| Phase 4: Brand Validator | 2-3 hours | Phase 1 |
| Phase 5: Export Checker | 2-3 hours | Phase 1 |
| Phase 6: Report Generator | 3-4 hours | Phases 2-5 |
| Phase 7: CLI Interface | 2-3 hours | All prior |
| Phase 8: Validation & Docs | 2-3 hours | Phase 7 |
| **Total** | **23-32 hours** (~3-4 work days) | |

## 8. File Structure

```
docs/
├── analyzer/
│   ├── src/
│   │   ├── parser.py          # Marp markdown parser
│   │   ├── entropy.py         # Shannon entropy calculator
│   │   ├── distribution.py    # Distribution analyzer
│   │   ├── brand.py           # Brand compliance validator
│   │   ├── export.py          # Export compatibility checker
│   │   ├── report.py          # Report generator
│   │   └── main.py            # CLI interface
│   ├── tests/
│   │   ├── test_parser.py
│   │   ├── test_entropy.py
│   │   ├── test_distribution.py
│   │   ├── test_brand.py
│   │   ├── test_export.py
│   │   └── test_integration.py
│   ├── requirements.txt       # Python dependencies
│   ├── analyzer-config.yaml   # Default configuration
│   └── README.md              # Analyzer documentation
├── specs/003-presentation-info-optimizer/
│   ├── spec.md                (existing)
│   ├── plan.md                (this file)
│   ├── reports/               (NEW - example outputs)
│   │   ├── session-1-analysis.md
│   │   └── session-2-analysis.md
│   └── research.md            (to be created in Phase 0)
└── bootcamp-materials/presentations/
    ├── SESSION-1-industry-standards-ENHANCED.md  (analyze target)
    └── SESSION-2-advanced-patterns-ENHANCED.md   (analyze target)
```

## 9. Risk Mitigation

**Risk 1**: Entropy calculations produce unintuitive results
- Mitigation: Extensive unit testing with hand-calculated values, validate against workshop designer intuition
- Contingency: Add configurable weights for different chunk types, allow override of thresholds

**Risk 2**: Analysis takes >5 seconds on 40-slide presentations
- Mitigation: Profile code, optimize Mermaid node counting (most expensive operation)
- Contingency: Add progress indicator, consider caching parsed results

**Risk 3**: Recommendations don't align with workshop designer judgment
- Mitigation: Pilot test analyzer on existing presentations, collect feedback, iterate on algorithms
- Contingency: Add disclaimer that recommendations are suggestions, not requirements

**Risk 4**: Marp markdown edge cases cause parser failures
- Mitigation: Comprehensive edge case testing, robust error handling with clear messages
- Contingency: Add validation mode that checks parser coverage before running full analysis
