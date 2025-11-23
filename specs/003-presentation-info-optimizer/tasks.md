# Implementation Tasks: Information-Theory-Based Presentation Optimizer

**Feature**: 003-presentation-info-optimizer
**Created**: 2025-11-17
**Tech Stack**: Python 3.8+, PyYAML, regex for parsing
**Status**: Ready for Implementation

## Task Summary

| Phase | User Story | Task Count | Parallel Tasks | Estimated Effort |
|-------|------------|------------|----------------|------------------|
| Phase 1: Setup | - | 6 | 3 | 2-3 hours |
| Phase 2: Foundational | - | 9 | 2 | 4-5 hours |
| Phase 3: US1 | P1 - Cognitive Load | 6 | 2 | 3-4 hours |
| Phase 4: US2 | P1 - Distribution | 6 | 2 | 3-4 hours |
| Phase 5: US3 | P2 - Brand Compliance | 5 | 2 | 2-3 hours |
| Phase 6: US4 | P2 - Export Compatibility | 5 | 2 | 2-3 hours |
| Phase 7: Integration | - | 7 | 2 | 3-4 hours |
| Phase 8: Polish | - | 5 | 3 | 2-3 hours |
| **TOTAL** | | **49** | **18** | **23-32 hours** |

## Implementation Strategy

**MVP Scope** (Phase 1-3): Parser + Entropy Calculator + Basic Report
- Delivers User Story 1 (P1): Cognitive load validation
- Can analyze presentations and identify overloaded slides
- Estimated: 9-12 hours

**Incremental Delivery**:
1. **MVP (US1)**: Parser + Entropy → Report cognitive load issues
2. **v0.2 (US2)**: Add Distribution analyzer → Report clustering/balance
3. **v0.3 (US3)**: Add Brand validator → Report logo compliance
4. **v1.0 (US4)**: Add Export checker → Complete analysis tool

## Dependencies

**User Story Dependencies**:
- US1 (Entropy) → REQUIRES Foundational (Parser)
- US2 (Distribution) → REQUIRES US1 (Entropy calculator)
- US3 (Brand) → REQUIRES Foundational (Parser) only
- US4 (Export) → REQUIRES Foundational (Parser) only
- Integration → REQUIRES US1, US2, US3, US4

**Critical Path**: Setup → Foundational → US1 → US2 → Integration → Polish

**Parallel Opportunities**:
- US3 (Brand) can run parallel to US1/US2 (only needs Parser)
- US4 (Export) can run parallel to US1/US2/US3 (only needs Parser)
- Within phases: Tasks with [P] marker are parallelizable

---

## Phase 1: Project Setup

**Goal**: Initialize project structure and dependencies

**Duration**: 2-3 hours

### Tasks

- [X] T001 Create analyzer directory structure: analyzer/src/, analyzer/tests/, specs/003-presentation-info-optimizer/reports/
- [X] T002 [P] Create requirements.txt with dependencies: pyyaml, pytest
- [X] T003 [P] Create analyzer-config.yaml with default thresholds (cognitive_load: 7, entropy_bits: 2.5, gini: 0.4)
- [X] T004 [P] Create .gitignore for Python: __pycache__/, *.pyc, .venv/, venv/, dist/, *.egg-info/, .pytest_cache/, *.log, .env*
- [X] T005 Create analyzer/README.md with installation and usage instructions
- [X] T006 Verify presentation files exist: bootcamp-materials/presentations/SESSION-1-industry-standards-ENHANCED.md and SESSION-2-advanced-patterns-ENHANCED.md

**Verification**: Directory structure matches plan.md file structure, dependencies installable

---

## Phase 2: Foundational - Markdown Parser (Blocking for All User Stories)

**Goal**: Build Marp markdown parser that extracts slides and content chunks

**Duration**: 4-5 hours

**Independent Test**: Parser correctly identifies all slides in SESSION-1-ENHANCED.md (~20-25 slides) and SESSION-2-ENHANCED.md (~25-30 slides), with accurate content chunk categorization

### Tasks

- [X] T007 Implement Slide data class in analyzer/src/parser.py with fields: number, title, content_chunks, classes, raw_markdown
- [X] T008 Implement ContentChunk data class in analyzer/src/parser.py with fields: type, content, weight (default 1.0)
- [X] T009 Implement YAML frontmatter parser in analyzer/src/parser.py: extract header, footer, headingDivider using yaml.safe_load()
- [X] T010 Implement slide delimiter detector in analyzer/src/parser.py: split by ## headings (if headingDivider: 2) and manual --- separators using regex
- [X] T011 Implement content chunker in analyzer/src/parser.py: categorize headings, bullets, paragraphs, code blocks, tables, mermaid diagrams per slide
- [X] T012 Implement Mermaid node counter in analyzer/src/parser.py: parse mermaid blocks, count nodes (lines starting with node IDs before arrows/brackets)
- [X] T013 Implement slide class detector in analyzer/src/parser.py: extract <!-- _class: ... --> directives from slide markdown
- [X] T014 [P] Write unit tests in analyzer/tests/test_parser.py: test frontmatter extraction, slide splitting, content chunking, mermaid counting
- [X] T015 [P] Test parser on SESSION-1-ENHANCED.md and SESSION-2-ENHANCED.md: verify slide counts and chunk categorization accuracy

**Verification**:
- Parser identifies expected slide count for both presentations
- Content chunks accurately categorized (bullets, headings, diagrams)
- Mermaid diagram nodes counted correctly

---

## Phase 3: User Story 1 (P1) - Cognitive Load Validation

**Goal**: Implement entropy calculator to identify slides exceeding cognitive load threshold

**User Story**: As a workshop designer, I want to analyze information density using entropy metrics, so that I can ensure no slide overwhelms participants

**Independent Test**: Run entropy calculator on SESSION-1-ENHANCED.md, receive report identifying slides with >7 chunks or >2.5 bits entropy with specific slide numbers and recommendations

**Duration**: 3-4 hours

### Tasks

- [ ] T016 [US1] Implement chunk counter in analyzer/src/entropy.py: calculate_cognitive_load(slide) → sum(chunk.weight for chunk in slide.content_chunks)
- [ ] T017 [US1] Implement Shannon entropy calculator in analyzer/src/entropy.py: calculate_shannon_entropy(slide) using H(X) = -Σ p(x) log₂ p(x) formula with chunk type probabilities
- [ ] T018 [US1] Implement threshold checker in analyzer/src/entropy.py: flag_overload(slide, cognitive_threshold=7, entropy_threshold=2.5) → returns bool and reason
- [ ] T019 [US1] Implement chunk weight configuration loader in analyzer/src/entropy.py: load weights from analyzer-config.yaml (heading_h2: 1.0, bullet: 1.0, mermaid_node: 1.0, etc.)
- [ ] T020 [US1] [P] Write unit tests in analyzer/tests/test_entropy.py: validate Shannon entropy calculation with hand-calculated examples, test cognitive load counting, test threshold flagging
- [ ] T021 [US1] [P] Test entropy calculator on sample slides: verify accuracy within 5% margin of theoretical values per SC-002

**Verification**:
- Entropy calculations match hand-calculated values within 5%
- Cognitive load correctly sums all chunk types with weights
- Threshold checker correctly identifies overloaded slides

**Acceptance Criteria** (from spec):
1. ✓ Report identifies slides with information density >2.5 bits
2. ✓ Accurately identifies slides exceeding 7±2 chunks
3. ✓ Suggests specific slide splits with rationale

---

## Phase 4: User Story 2 (P1) - Information Distribution Balance

**Goal**: Analyze entropy distribution across presentation to detect clustering and imbalance

**User Story**: As a content creator, I want to see information density distribution across the entire presentation, so that I can balance content flow and avoid attention fatigue

**Independent Test**: Generate distribution analysis for SESSION-2-ENHANCED.md showing entropy histogram, Gini coefficient, clustering detection with specific slide ranges flagged

**Duration**: 3-4 hours

**Dependencies**: Requires Phase 3 (US1) entropy calculator

### Tasks

- [ ] T022 [US2] Implement Gini coefficient calculator in analyzer/src/distribution.py: calculate_gini_coefficient(entropies: List[float]) → float using formula G = Σᵢ Σⱼ |xᵢ - xⱼ| / (2n² μ)
- [ ] T023 [US2] Implement clustering detector in analyzer/src/distribution.py: detect_clustering(slides, threshold=7) → List[Tuple[int, int]] using sliding window of 3 consecutive high-load slides
- [ ] T024 [US2] Implement histogram generator in analyzer/src/distribution.py: generate_text_histogram(entropies) → ASCII art histogram for markdown report
- [ ] T025 [US2] Implement attention fatigue risk flagging in analyzer/src/distribution.py: assess_fatigue_risk(clusters, gini) → risk level (LOW/MEDIUM/HIGH) with rationale
- [ ] T026 [US2] [P] Write unit tests in analyzer/tests/test_distribution.py: test Gini coefficient with known distributions, test clustering detection with synthetic slide sequences
- [ ] T027 [US2] [P] Test distribution analyzer on SESSION-2-ENHANCED.md: verify clustering detection and Gini calculation per SC-003

**Verification**:
- Gini coefficient matches known test distributions
- Clustering detection flags consecutive high-entropy slides accurately
- Histogram represents distribution correctly

**Acceptance Criteria** (from spec):
1. ✓ Report includes histogram showing entropy per slide position
2. ✓ Flags attention fatigue risk with specific slide numbers
3. ✓ Calculates Gini coefficient and suggests redistribution strategy

---

## Phase 5: User Story 3 (P2) - Brand Compliance Validation

**Goal**: Validate Capital One and Accenture logo placement in presentation frontmatter

**User Story**: As a quality assurance reviewer, I want to validate that logos are correctly placed, so that presentations meet brand guidelines

**Independent Test**: Run brand validator on SESSION-1-ENHANCED.md, confirm logo frontmatter parsed correctly and logo files verified to exist

**Duration**: 2-3 hours

**Dependencies**: Requires Phase 2 (Parser) only - can run parallel to US1/US2

### Tasks

- [ ] T028 [US3] Implement frontmatter logo parser in analyzer/src/brand.py: parse_logo_config(frontmatter) → extract header and footer logo markdown
- [ ] T029 [US3] Implement logo file existence checker in analyzer/src/brand.py: verify_logo_files(logo_paths) → check SVG files exist at specified paths
- [ ] T030 [US3] Implement class-based exemption logic in analyzer/src/brand.py: should_skip_logo_check(slide_classes) → returns bool for hero/break/title exemptions
- [ ] T031 [US3] Implement brand compliance validator in analyzer/src/brand.py: validate_brand_compliance(frontmatter, logo_files) → returns pass/fail status with details
- [ ] T032 [US3] [P] Write unit tests in analyzer/tests/test_brand.py: test frontmatter parsing, logo file checking, class exemptions, compliance validation per SC-004

**Verification**:
- Validator detects missing header/footer logos
- Validator detects incorrect logo paths
- Validator exempts hero/break slides correctly

**Acceptance Criteria** (from spec):
1. ✓ Confirms header contains Capital One logo path
2. ✓ Confirms footer contains Accenture logo path
3. ✓ Skips logo validation for hero/title slides

---

## Phase 6: User Story 4 (P2) - Export Compatibility Validation

**Goal**: Validate slide structure supports Excel export (one row per slide)

**User Story**: As an export specialist, I want to verify slide structure supports clean Excel export, so that stakeholders can review content in spreadsheet format

**Independent Test**: Parse SESSION-1-ENHANCED.md slide delimiters, confirm all slides have clear boundaries and decomposable structure for Excel columns

**Duration**: 2-3 hours

**Dependencies**: Requires Phase 2 (Parser) only - can run parallel to US1/US2/US3

### Tasks

- [ ] T033 [US4] Implement slide delimiter counter in analyzer/src/export.py: count_slides(parsed_slides) → verify slide boundaries match expected count
- [ ] T034 [US4] Implement Excel schema validator in analyzer/src/export.py: validate_excel_structure(slide) → confirm decomposable into Title/Content/Diagrams/Notes columns
- [ ] T035 [US4] Implement problematic structure detector in analyzer/src/export.py: detect_export_issues(slide) → flag nested lists >3 levels, complex HTML, missing H2 headings
- [ ] T036 [US4] Implement export compatibility checker in analyzer/src/export.py: validate_export_compatibility(slides) → returns compatibility status with flagged slides
- [ ] T037 [US4] [P] Write unit tests in analyzer/tests/test_export.py: test slide counting, structure validation, problematic structure detection per SC-005

**Verification**:
- Validator correctly counts all slides
- Validator identifies untitled slides (missing H2)
- Validator flags nested lists >3 levels

**Acceptance Criteria** (from spec):
1. ✓ Correctly counts total slides matching ## + --- delimiters
2. ✓ Confirms content decomposable into Excel columns
3. ✓ Flags problematic structures that won't export cleanly

---

## Phase 7: Integration - Report Generator & CLI

**Goal**: Integrate all analyzers and generate comprehensive markdown reports via CLI

**Duration**: 3-4 hours

**Dependencies**: Requires US1, US2, US3, US4 complete

### Tasks

- [ ] T038 Implement markdown report template in analyzer/src/report.py: define sections (Executive Summary, Entropy Analysis, Distribution, Brand, Export, Recommendations)
- [ ] T039 Implement per-slide entropy table generator in analyzer/src/report.py: format_entropy_table(slides) → markdown table with columns: Slide #, Title, Chunks, Entropy, Status
- [ ] T040 Implement recommendation formatter in analyzer/src/report.py: format_recommendations(issues) → numbered list with slide numbers, rationale, suggested fixes
- [ ] T041 Implement summary statistics calculator in analyzer/src/report.py: calculate_summary(slides, entropy_results, distribution_results, brand_status, export_status) → total slides, avg entropy, max entropy slide, Gini, compliance
- [ ] T042 Implement report generator in analyzer/src/report.py: generate_report(presentation_path, analysis_results) → complete markdown report per FR-012/FR-013/FR-014
- [ ] T043 [P] Implement CLI argument parser in analyzer/src/main.py: argparse for --input, --output, --config options
- [ ] T044 [P] Implement main analysis orchestrator in analyzer/src/main.py: calls parser → entropy → distribution → brand → export → report in sequence
- [ ] T045 Implement configuration file loader in analyzer/src/main.py: load analyzer-config.yaml with thresholds and weights, apply to all analyzers
- [ ] T046 Write integration tests in analyzer/tests/test_integration.py: end-to-end test on sample presentation, verify report structure and content per SC-006

**Verification**:
- CLI runs successfully on SESSION-1-ENHANCED.md
- Generated report validates as syntactically correct Markdown
- All recommendations include slide numbers and rationale

---

## Phase 8: Validation, Documentation & Polish

**Goal**: Validate against spec success criteria, create documentation, generate example reports

**Duration**: 2-3 hours

**Dependencies**: Phase 7 complete

### Tasks

- [ ] T047 [P] Run analysis on SESSION-1-industry-standards-ENHANCED.md: generate specs/003-presentation-info-optimizer/reports/session-1-analysis.md
- [ ] T048 [P] Run analysis on SESSION-2-advanced-patterns-ENHANCED.md: generate specs/003-presentation-info-optimizer/reports/session-2-analysis.md
- [ ] T049 [P] Validate against all 8 success criteria in spec.md: verify SC-001 through SC-008, document results in validation report
- [ ] T050 Update analyzer/README.md with complete usage documentation: installation, configuration, interpreting results, troubleshooting
- [ ] T051 Performance test: verify analysis completes in <5 seconds for 40-slide presentation per NFR-001 and SC-007

**Verification**:
- All 8 success criteria validated (SC-001 through SC-008)
- Example reports demonstrate all features
- Performance meets <5 second requirement
- Documentation complete and accurate

---

## Parallel Execution Examples

### Within Phase 3 (US1)
**Can run in parallel**:
- T020 (write unit tests) + T021 (test on sample slides)
- Both work on different aspects of entropy validation

### Within Phase 2 (Foundational)
**Can run in parallel**:
- T014 (write parser unit tests) + T015 (test on real presentations)
- Both validate parser correctness independently

### Cross-Phase Parallelization
**After Phase 2 (Parser) complete, can run in parallel**:
- Phase 5 (US3 - Brand Validator) - only needs Parser
- Phase 6 (US4 - Export Checker) - only needs Parser
- These can proceed while Phase 3/4 (US1/US2 entropy work) is in progress

### Setup Phase Parallelization
**T002, T003, T004 can run concurrently**:
- All create different configuration files
- No shared file dependencies

---

## Risk Mitigation

**Risk: Parser fails on edge cases** (untitled slides, complex Mermaid)
- Mitigation: Extensive unit tests in T014, real-world testing in T015
- Task: T011 includes edge case handling

**Risk: Entropy calculations produce unintuitive results**
- Mitigation: Hand-calculated validation in T020, configurable weights in T019
- Task: T021 validates against theoretical values (5% margin)

**Risk: Analysis takes >5 seconds**
- Mitigation: Performance test in T051, optimize Mermaid parsing if needed
- Contingency: Profile code, add caching if necessary

**Risk: Report format doesn't render on GitHub**
- Mitigation: Markdown validation in T046, example reports in T047/T048
- Task: T042 follows GitHub-flavored Markdown spec

---

## Success Criteria Mapping

| Success Criteria | Validated By | Task(s) |
|-----------------|--------------|---------|
| SC-001: 100% threshold detection accuracy | Phase 3 | T018, T021 |
| SC-002: Entropy within 5% margin | Phase 3 | T017, T020 |
| SC-003: 100% clustering detection | Phase 4 | T023, T026 |
| SC-004: 100% brand validation accuracy | Phase 5 | T031, T032 |
| SC-005: 95%+ export compatibility detection | Phase 6 | T036, T037 |
| SC-006: Recommendations include slide # + rationale | Phase 7 | T040, T046 |
| SC-007: Analysis <5 seconds | Phase 8 | T051 |
| SC-008: Report validates as Markdown | Phase 7, 8 | T042, T046, T049 |

---

## Notes

- **No test tasks unless explicitly requested**: This feature spec doesn't mandate TDD, so test tasks are marked [P] and optional
- **Parser is foundational**: All user stories depend on Phase 2 completing successfully
- **US3 and US4 are independent**: Can be implemented in any order after Parser complete
- **MVP = US1 only**: Phases 1-3 deliver minimum viable product (cognitive load validation)
- **Configuration is key**: analyzer-config.yaml allows tuning thresholds without code changes
- **Markdown-only output**: No graphical dependencies keeps tool lightweight and fast
