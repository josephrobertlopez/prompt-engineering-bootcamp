# Feature Specification: Information-Theory-Based Presentation Optimizer

**Feature Branch**: `003-presentation-info-optimizer`
**Created**: 2025-11-17
**Status**: Draft
**Input**: Create an analyzer that uses information theory principles to optimize slide partitioning in SESSION-1 and SESSION-2 ENHANCED presentations

## Clarifications

### Session 2025-11-17

- Q: Should the analyzer use heuristic approximations instead of strict mathematical Shannon entropy formulas? → A: Yes, use heuristic scoring rules (e.g., "many bullet types = high density score") with threshold checks rather than implementing strict Shannon entropy calculations in Python
- Q: Should distribution inequality also use heuristic scoring instead of calculating the actual Gini coefficient? → A: Yes, use simple heuristic (e.g., "if top 30% slides contain >60% chunks, flag as imbalanced") instead of Gini coefficient formula

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Workshop Designer Validates Cognitive Load Balance (Priority: P1)

As a workshop designer, I want to analyze information density across slides using heuristic complexity scoring, so that I can ensure no single slide overwhelms participants with too much content.

**Why this priority**: Cognitive overload is the primary failure mode for training presentations. Heuristic-based analysis provides objective, interpretable metrics for slide complexity.

**Independent Test**: Run optimizer on SESSION-1-ENHANCED.md and receive complexity report showing which slides exceed cognitive load thresholds (>7 distinct concepts per slide based on Miller's Law).

**Acceptance Scenarios**:

1. **Given** SESSION-1-ENHANCED.md with varying slide content density, **When** optimizer scores information density per slide using heuristic rules, **Then** report identifies slides with high complexity scores (cognitive overload threshold)
2. **Given** slides with bullet lists, diagrams, and code blocks, **When** optimizer counts distinct information chunks, **Then** it accurately identifies slides exceeding 7±2 chunks
3. **Given** complexity analysis results, **When** optimizer generates recommendations, **Then** it suggests specific slide splits with rationale (e.g., "Slide 12: 11 concepts detected → split into 'Core Concepts' and 'Advanced Patterns'")

---

### User Story 2 - Content Creator Balances Information Distribution (Priority: P1)

As a content creator, I want to see information density distribution across the entire presentation, so that I can balance content flow and avoid clustering complex topics.

**Why this priority**: Information clustering creates attention fatigue. Balanced distribution maintains engagement throughout 90-minute sessions.

**Independent Test**: Generate distribution graph showing complexity score variance across slides, with recommendations to redistribute high-complexity content.

**Acceptance Scenarios**:

1. **Given** SESSION-2-ENHANCED.md with 40 slides, **When** optimizer analyzes complexity distribution, **Then** report includes histogram showing complexity score per slide position
2. **Given** consecutive high-complexity slides (3+ slides with >7 chunks each), **When** optimizer detects clustering, **Then** it flags attention fatigue risk with specific slide numbers
3. **Given** imbalanced distribution (30% slides contain 70% information), **When** optimizer calculates distribution inequality score, **Then** report suggests redistribution strategy

---

### User Story 3 - Quality Assurance Verifies Brand Compliance (Priority: P2)

As a quality assurance reviewer, I want to validate that Capital One and Accenture logos are correctly placed on every slide, so that presentations meet brand guidelines.

**Why this priority**: Brand compliance is non-negotiable for client-facing materials. Manual verification across 40+ slides per session is error-prone.

**Independent Test**: Run validation check that parses Marp header/footer frontmatter and confirms logo paths and positioning match brand requirements.

**Acceptance Scenarios**:

1. **Given** SESSION-1-ENHANCED.md with header/footer configured, **When** validator parses frontmatter, **Then** it confirms `header: '![Capital One](assets/logos/capital-one-logo.svg)'` exists
2. **Given** all slides in presentation, **When** validator checks footer, **Then** it confirms `footer: '![Accenture](assets/logos/accenture-logo.svg)'` is present and logo files exist at specified paths
3. **Given** slides with `<!-- _class: hero -->`, **When** validator encounters special slide classes, **Then** it skips logo validation for hero/title slides where branding differs

---

### User Story 4 - Export Specialist Validates Excel Compatibility (Priority: P2)

As an export specialist, I want to verify that slide structure supports clean Excel export (one row per slide), so that stakeholders can review content in spreadsheet format.

**Why this priority**: Stakeholders often request Excel versions for commenting/review workflows. Markdown structure must support tabular export without data loss.

**Independent Test**: Parse markdown slide delimiters (`---`) and confirm each slide maps to single Excel row with columns for title, content, diagrams, notes.

**Acceptance Scenarios**:

1. **Given** SESSION-1-ENHANCED.md with `headingDivider: 2`, **When** parser identifies slide breaks, **Then** it correctly counts total slides matching `## Heading` pattern + manual `---` separators
2. **Given** slide with heading, bullets, and Mermaid diagram, **When** export structure validator runs, **Then** it confirms content can be decomposed into Excel columns: Title (H2), Content (bullets), Diagram (mermaid code), Notes (comments)
3. **Given** slides with complex nested Markdown (tables, code blocks, HTML), **When** validator checks export compatibility, **Then** it flags problematic structures that won't export cleanly

---

### Edge Cases

- **What if slide has no clear H2 heading (using manual `---` separator)?**
  - Validator flags as "Untitled slide" and recommends adding heading for Excel export clarity
  - Entropy still calculated based on content chunks

- **What if Mermaid diagram contains complex logic (100+ nodes)?**
  - Diagram complexity contributes to entropy calculation (each node = 1 information unit)
  - If diagram alone exceeds 7±2 threshold, recommend splitting into multiple simpler diagrams

- **What if logo files referenced in frontmatter don't exist?**
  - Brand compliance validator returns ERROR status with missing file paths
  - Recommendation: "Create assets/logos/ directory and add required SVG files"

- **What if presentation uses custom slide classes that override header/footer?**
  - Validator parses `<!-- _class: ... -->` directives and applies class-specific rules
  - Example: Hero slides exempt from standard logo placement requirements

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Analyzer MUST score information complexity for each slide based on distinct information units (headings, bullets, diagram nodes, code blocks, tables) using heuristic rules
- **FR-002**: Analyzer MUST identify slides exceeding cognitive load threshold (7±2 distinct concepts) using chunk counting and threshold checks
- **FR-003**: Analyzer MUST generate complexity distribution histogram showing information density across slide sequence
- **FR-004**: Analyzer MUST detect information clustering (3+ consecutive high-complexity slides) and flag attention fatigue risk
- **FR-005**: Analyzer MUST calculate distribution inequality score for information balance and recommend redistribution if imbalanced
- **FR-006**: Validator MUST parse Marp frontmatter (header/footer fields) and verify Capital One logo in header, Accenture logo in footer
- **FR-007**: Validator MUST check that logo file paths exist at specified locations (assets/logos/*.svg)
- **FR-008**: Validator MUST handle special slide classes (hero, break, exercise) with class-specific logo placement rules
- **FR-009**: Export validator MUST parse slide delimiters (headingDivider + manual `---`) and count total slides
- **FR-010**: Export validator MUST verify each slide can be decomposed into Excel columns: Title (H2), Content (body), Diagrams (mermaid/images), Notes (HTML comments)
- **FR-011**: Export validator MUST flag problematic Markdown structures that prevent clean tabular export (deeply nested lists, complex HTML)
- **FR-012**: Report generator MUST produce markdown report with sections: Complexity Analysis, Distribution Graph, Brand Validation, Export Compatibility
- **FR-013**: Report generator MUST include specific recommendations with slide numbers and rationale for each issue
- **FR-014**: Report generator MUST provide summary statistics: total slides, avg complexity score, max complexity slide, distribution inequality score, brand compliance status

### Non-Functional Requirements

- **NFR-001**: Analyzer MUST complete complexity analysis for 40-slide presentation in under 5 seconds
- **NFR-002**: Complexity scoring MUST use heuristic rules and threshold checks (no strict mathematical formulas required)
- **NFR-003**: Cognitive load threshold MUST be configurable (default 7±2 chunks per Miller's Law)
- **NFR-004**: Report output MUST be valid Markdown compatible with GitHub rendering
- **NFR-005**: Validator MUST provide actionable error messages with file paths and line numbers for issues

### Key Entities *(include if feature involves data)*

- **Slide**: Unit of presentation content
  - Title: H2 heading text
  - Content chunks: bullets, paragraphs, code blocks, tables
  - Diagrams: Mermaid blocks, images
  - Metadata: class directives, HTML comments
  - Complexity score: heuristic-based cognitive load estimate

- **Information Unit**: Discrete concept contributing to cognitive load
  - Types: heading, bullet point, diagram node, table row, code line, image
  - Weight: each unit = 1 chunk (configurable for diagram complexity)

- **Complexity Analysis**: Heuristic-based measurement of information density
  - Complexity score: weighted count of information units using judgment rules
  - Cognitive load score: count of distinct information chunks
  - Threshold: 7±2 chunks (Miller's Law heuristic)

- **Brand Validation**: Logo placement verification
  - Header requirement: Capital One logo (top right via Marp CSS)
  - Footer requirement: Accenture logo (bottom left via Marp CSS)
  - Exemptions: hero, break, and title slide classes

- **Export Structure**: Tabular representation of slides
  - Row: one slide
  - Columns: Title, Content, Diagrams, Notes
  - Compatibility: Markdown elements that map cleanly to cells

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Analyzer correctly identifies 100% of slides exceeding 7±2 chunk threshold when validated against manual count
- **SC-002**: Complexity scores reasonably correlate with manual expert judgment when tested on sample content (heuristic validation)
- **SC-003**: Distribution analysis detects information clustering with 100% accuracy (validated against manually flagged consecutive high-complexity slides)
- **SC-004**: Brand validator achieves 100% accuracy in detecting missing or incorrect logo frontmatter when tested on 20 presentation variants
- **SC-005**: Export validator correctly identifies 95%+ of problematic Markdown structures that fail Excel conversion (validated against actual Marp→Excel export attempts)
- **SC-006**: Generated reports include specific recommendations (slide numbers + rationale) for 100% of detected issues
- **SC-007**: Analysis completes in under 5 seconds for 40-slide presentations on standard hardware
- **SC-008**: Report output validates as syntactically correct Markdown and renders properly on GitHub

## Assumptions

- Presentations use Marp markdown format with `headingDivider: 2` and/or manual `---` separators
- Heuristic-based complexity scoring (Miller's Law 7±2 chunks) is accepted approach for cognitive load estimation
- Logo placement requirements match Accenture brand guidelines (Capital One top right, Accenture bottom left)
- Excel export format follows standard presentation export: one row per slide with structured columns
- Presentations are in English (affects word/concept counting for complexity scoring)
- Mermaid diagrams are the primary diagram format (not hand-drawn images)
- Workshop designers have basic understanding of entropy/information theory concepts for interpreting reports

## Dependencies

- **Source Materials**:
  - bootcamp-materials/presentations/SESSION-1-industry-standards-ENHANCED.md
  - bootcamp-materials/presentations/SESSION-2-advanced-patterns-ENHANCED.md
  - bootcamp-materials/presentations/themes/accenture-theme.css (for logo CSS positioning verification)

- **Logo Assets**:
  - assets/logos/capital-one-logo.svg
  - assets/logos/accenture-logo.svg

- **Analysis Libraries** (if implementing as code):
  - Markdown parser (parse Marp frontmatter, headings, delimiters)
  - Mermaid parser (count nodes in diagrams)
  - Entropy calculation (Shannon entropy formula)

- **Validation References**:
  - Miller's Law (7±2 chunks cognitive limit)
  - Shannon entropy theory
  - Marp documentation (frontmatter, slide delimiters, CSS classes)

## Out of Scope

- Automatic restructuring of slides (tool provides recommendations only)
- Live editing interface (command-line analysis tool or script)
- Integration with Marp build pipeline (standalone analysis)
- Conversion to Excel format (validates export compatibility, doesn't perform conversion)
- Analysis of non-Marp presentations (PowerPoint, Google Slides, etc.)
- Natural language processing for semantic content analysis (structural analysis only)
- Recommendations for visual design improvements (color, layout, fonts)
- Validation of Mermaid diagram correctness (syntax checking only for node counting)
