"""
Export Compatibility Validator for Marp Presentations

Validates that slide structure supports clean Excel export where:
- Each slide maps to one Excel row
- Columns: Slide #, Title (H2), Content (bullets/paragraphs), Diagrams (Mermaid), Notes (comments)

Detects problematic structures that prevent clean tabular export.
"""

import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from parser import Slide, ContentChunk


# T033: Slide delimiter counter result
@dataclass
class SlideCount:
    """Result of slide counting operation."""
    total_slides: int
    h2_dividers: int
    manual_dividers: int
    matches_expected: bool
    details: str


# T034: Excel structure validation result
@dataclass
class ExcelStructure:
    """Result of Excel structure validation for a single slide."""
    slide_number: int
    has_title: bool
    title: str
    content_items: int
    diagram_blocks: int
    note_blocks: int
    is_valid: bool
    issues: List[str]


# T035: Problematic structure detection result
@dataclass
class ExportIssue:
    """Represents a problematic structure that won't export cleanly."""
    slide_number: int
    issue_type: str  # "nested_list", "missing_heading", "complex_html", "table_in_code"
    severity: str  # "error", "warning"
    description: str
    line_reference: Optional[str] = None


# T036: Overall export compatibility result
@dataclass
class ExportCompatibility:
    """Overall export compatibility assessment."""
    total_slides: int
    compatible_slides: int
    problematic_slides: List[int]
    issues: List[ExportIssue]
    compatibility_percentage: float
    status: str  # "PASS", "FAIL", "WARNING"


# T033: Slide delimiter counter
def count_slides(parsed_slides: List[Slide], frontmatter: Dict) -> SlideCount:
    """
    Count slides and verify boundaries match expected count.

    Validates that slide parsing correctly identified all delimiters:
    - H2 headings (if headingDivider: 2)
    - Manual --- separators

    Args:
        parsed_slides: List of Slide objects from parser
        frontmatter: YAML frontmatter configuration

    Returns:
        SlideCount with validation results
    """
    total_slides = len(parsed_slides)

    # Count H2 headings (slides with proper titles, not "Untitled")
    h2_dividers = sum(1 for slide in parsed_slides if not slide.title.startswith("Slide") or "Untitled" not in slide.title)

    # Estimate manual dividers (slides without H2 heading)
    manual_dividers = total_slides - h2_dividers

    # Check if headingDivider is set
    heading_divider = frontmatter.get('headingDivider', None)

    # Expected count validation
    if heading_divider == 2:
        # With headingDivider: 2, we expect most slides to have H2 headings
        matches_expected = h2_dividers >= (total_slides * 0.8)  # 80% should have H2
        details = f"headingDivider: 2 mode - {h2_dividers}/{total_slides} slides with H2 headings"
    else:
        # Without headingDivider, we expect manual --- separators
        matches_expected = True  # No strict requirement
        details = f"Manual delimiter mode - {total_slides} slides detected"

    return SlideCount(
        total_slides=total_slides,
        h2_dividers=h2_dividers,
        manual_dividers=manual_dividers,
        matches_expected=matches_expected,
        details=details
    )


# T034: Excel schema validator
def validate_excel_structure(slide: Slide) -> ExcelStructure:
    """
    Validate that a slide can be decomposed into Excel columns.

    Excel schema:
    - Column 1: Slide # (always present)
    - Column 2: Title (H2 heading)
    - Column 3: Content (bullets, paragraphs)
    - Column 4: Diagrams (Mermaid code, images)
    - Column 5: Notes (HTML comments)

    Args:
        slide: Slide object to validate

    Returns:
        ExcelStructure with validation results
    """
    issues = []

    # Check for title (H2 heading)
    has_title = not slide.title.startswith("Slide") or "Untitled" not in slide.title
    if not has_title:
        issues.append("Missing H2 heading - Excel export will use auto-generated title")

    # Count content items (bullets, paragraphs, sentences)
    content_types = {"bullet", "sentence", "paragraph"}
    content_items = sum(1 for chunk in slide.content_chunks if chunk.type in content_types)

    # Count diagram blocks (mermaid nodes count as part of one diagram)
    diagram_types = {"mermaid_node", "image"}
    # Count distinct diagrams (group mermaid nodes)
    diagram_blocks = 0
    if any(chunk.type == "mermaid_node" for chunk in slide.content_chunks):
        diagram_blocks += 1  # All mermaid nodes = 1 diagram
    diagram_blocks += sum(1 for chunk in slide.content_chunks if chunk.type == "image")

    # Count note blocks (HTML comments)
    note_blocks = slide.raw_markdown.count("<!--")
    # Exclude slide class directives
    note_blocks -= len(re.findall(r'<!--\s*_class:', slide.raw_markdown))

    # Check for alternative heading formats (H1, H3) that indicate intentional design
    has_h1_heading = bool(re.search(r'^#\s+', slide.raw_markdown, re.MULTILINE))
    has_h3_heading = bool(re.search(r'^###\s+', slide.raw_markdown, re.MULTILINE))

    # Check for special slide classes (hero, break, etc.)
    is_special_slide = any(cls in ['hero', 'break', 'exercise', 'title'] for cls in slide.classes)

    # A slide is valid if it has:
    # - H2 title OR alternative heading (H1/H3) OR special class
    # - OR has content/diagrams
    is_valid = (has_title or has_h1_heading or has_h3_heading or is_special_slide
                or content_items > 0 or diagram_blocks > 0)

    if not is_valid:
        issues.append("Empty slide - no title, content, or diagrams")
    # Don't warn about missing H2 if slide has alternative heading or special class
    # (These are intentional design choices, not export problems)

    return ExcelStructure(
        slide_number=slide.number,
        has_title=has_title,
        title=slide.title,
        content_items=content_items,
        diagram_blocks=diagram_blocks,
        note_blocks=note_blocks,
        is_valid=is_valid,
        issues=issues
    )


# T035: Problematic structure detector
def detect_export_issues(slide: Slide) -> List[ExportIssue]:
    """
    Detect problematic Markdown structures that won't export cleanly.

    Problematic patterns:
    1. Nested lists >3 levels deep (Excel cells don't handle deep nesting)
    2. Missing H2 headings (causes row identification issues)
    3. Complex HTML (won't convert to plain Excel cells)
    4. Tables within code blocks (parsing ambiguity)

    Args:
        slide: Slide object to check

    Returns:
        List of ExportIssue objects
    """
    issues = []

    # Issue 1: Check for deeply nested lists (>3 levels)
    lines = slide.raw_markdown.split('\n')
    for i, line in enumerate(lines, 1):
        # Count leading spaces/tabs to determine nesting level
        indent_match = re.match(r'^(\s*)[-*]\s+', line)
        if indent_match:
            indent = len(indent_match.group(1))
            # Typical indentation: 2-4 spaces per level
            # Conservative: 4 spaces per level
            nesting_level = indent // 4 + 1

            if nesting_level > 3:
                issues.append(ExportIssue(
                    slide_number=slide.number,
                    issue_type="nested_list",
                    severity="warning",
                    description=f"List nested {nesting_level} levels deep (>3) may not export cleanly",
                    line_reference=f"Line ~{i}: {line[:50]}..."
                ))

    # Issue 2: Missing H2 heading (but allow H1/H3 or special classes)
    has_h1_heading = bool(re.search(r'^#\s+', slide.raw_markdown, re.MULTILINE))
    has_h3_heading = bool(re.search(r'^###\s+', slide.raw_markdown, re.MULTILINE))
    is_special_slide = any(cls in ['hero', 'break', 'exercise', 'title'] for cls in slide.classes)

    if (slide.title.startswith("Slide") and "Untitled" in slide.title
        and not has_h1_heading and not has_h3_heading and not is_special_slide):
        issues.append(ExportIssue(
            slide_number=slide.number,
            issue_type="missing_heading",
            severity="error",
            description="Slide lacks H2 heading - Excel row will be untitled",
            line_reference="No ## heading found in slide"
        ))

    # Issue 3: Complex HTML (inline styles, nested tags)
    html_patterns = [
        (r'<div[^>]*style=', "Inline styled div elements"),
        (r'<span[^>]*style=', "Inline styled span elements"),
        (r'<table[^>]*>', "HTML tables (use Markdown tables instead)"),
        (r'<script[^>]*>', "JavaScript/script tags"),
    ]

    for pattern, description in html_patterns:
        if re.search(pattern, slide.raw_markdown):
            issues.append(ExportIssue(
                slide_number=slide.number,
                issue_type="complex_html",
                severity="warning",
                description=f"Complex HTML detected: {description}",
                line_reference="Check slide for HTML tags"
            ))

    # Issue 4: Tables within code blocks (ambiguous parsing)
    # Check if there are both code blocks and tables
    has_code_blocks = "```" in slide.raw_markdown
    has_tables = bool(re.search(r'^\|.+\|$', slide.raw_markdown, re.MULTILINE))

    if has_code_blocks and has_tables:
        # Check if table is inside code block
        code_block_pattern = r'```[\w]*\n(.*?)```'
        for match in re.finditer(code_block_pattern, slide.raw_markdown, re.DOTALL):
            code_content = match.group(1)
            if re.search(r'^\|.+\|$', code_content, re.MULTILINE):
                issues.append(ExportIssue(
                    slide_number=slide.number,
                    issue_type="table_in_code",
                    severity="warning",
                    description="Table syntax detected inside code block - may cause parsing ambiguity",
                    line_reference="Check code blocks for table syntax"
                ))

    return issues


# T036: Export compatibility checker
def validate_export_compatibility(slides: List[Slide]) -> ExportCompatibility:
    """
    Validate overall export compatibility for all slides.

    Checks:
    1. Slide structure validity (Excel schema)
    2. Problematic structures across all slides
    3. Overall compatibility percentage

    Args:
        slides: List of Slide objects

    Returns:
        ExportCompatibility with full assessment
    """
    total_slides = len(slides)
    all_issues = []
    problematic_slides = set()

    # Validate each slide
    for slide in slides:
        # Check Excel structure
        excel_structure = validate_excel_structure(slide)
        # Only mark as problematic if INVALID (not just having warnings)
        if not excel_structure.is_valid:
            problematic_slides.add(slide.number)

        # Detect export issues
        slide_issues = detect_export_issues(slide)
        all_issues.extend(slide_issues)

        # Add to problematic slides if issues found
        if slide_issues:
            problematic_slides.add(slide.number)

    # Calculate compatibility
    compatible_slides = total_slides - len(problematic_slides)
    compatibility_percentage = (compatible_slides / total_slides * 100) if total_slides > 0 else 0

    # Determine status
    if compatibility_percentage >= 95:
        status = "PASS"
    elif compatibility_percentage >= 80:
        status = "WARNING"
    else:
        status = "FAIL"

    # Count severity
    error_count = sum(1 for issue in all_issues if issue.severity == "error")
    if error_count > 0 and status == "PASS":
        status = "WARNING"

    return ExportCompatibility(
        total_slides=total_slides,
        compatible_slides=compatible_slides,
        problematic_slides=sorted(list(problematic_slides)),
        issues=all_issues,
        compatibility_percentage=compatibility_percentage,
        status=status
    )


# Helper function for report generation
def generate_export_report(slides: List[Slide], frontmatter: Dict) -> str:
    """
    Generate a comprehensive export compatibility report.

    Args:
        slides: List of Slide objects
        frontmatter: YAML frontmatter configuration

    Returns:
        Markdown-formatted report
    """
    # Count slides
    slide_count = count_slides(slides, frontmatter)

    # Validate compatibility
    compatibility = validate_export_compatibility(slides)

    # Build report
    report = []
    report.append("# Export Compatibility Report\n")

    # Slide count section
    report.append("## Slide Count Validation")
    report.append(f"- **Total Slides**: {slide_count.total_slides}")
    report.append(f"- **H2 Headings**: {slide_count.h2_dividers}")
    report.append(f"- **Manual Dividers**: {slide_count.manual_dividers}")
    report.append(f"- **Validation**: {'✓ PASS' if slide_count.matches_expected else '✗ FAIL'}")
    report.append(f"- **Details**: {slide_count.details}\n")

    # Compatibility summary
    report.append("## Export Compatibility Summary")
    report.append(f"- **Status**: {compatibility.status}")
    report.append(f"- **Compatible Slides**: {compatibility.compatible_slides}/{compatibility.total_slides}")
    report.append(f"- **Compatibility**: {compatibility.compatibility_percentage:.1f}%")
    report.append(f"- **Problematic Slides**: {len(compatibility.problematic_slides)}\n")

    # Issues breakdown
    if compatibility.issues:
        report.append("## Issues Detected")

        # Group by severity
        errors = [i for i in compatibility.issues if i.severity == "error"]
        warnings = [i for i in compatibility.issues if i.severity == "warning"]

        if errors:
            report.append(f"\n### Errors ({len(errors)})")
            for issue in errors:
                report.append(f"- **Slide {issue.slide_number}**: {issue.description}")
                if issue.line_reference:
                    report.append(f"  - {issue.line_reference}")

        if warnings:
            report.append(f"\n### Warnings ({len(warnings)})")
            for issue in warnings:
                report.append(f"- **Slide {issue.slide_number}**: {issue.description}")
                if issue.line_reference:
                    report.append(f"  - {issue.line_reference}")
    else:
        report.append("## No Issues Detected\n")
        report.append("All slides are compatible with Excel export format.")

    # Recommendations
    if compatibility.problematic_slides:
        report.append("\n## Recommendations")
        report.append(f"Review slides: {', '.join(map(str, compatibility.problematic_slides))}")
        report.append("\n**Excel Export Schema:**")
        report.append("- Column 1: Slide #")
        report.append("- Column 2: Title (H2 heading)")
        report.append("- Column 3: Content (bullets + paragraphs)")
        report.append("- Column 4: Diagrams (Mermaid code)")
        report.append("- Column 5: Notes (HTML comments)")

    return "\n".join(report)
