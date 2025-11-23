"""
Brand Compliance Validator for Marp Presentations

Validates Capital One and Accenture logo placement in presentation frontmatter
according to brand guidelines (FR-006, FR-007, FR-008).

Requirements:
- Header MUST contain: ![Capital One](assets/logos/capital-one-logo.svg)
- Footer MUST contain: ![Accenture](assets/logos/accenture-logo.svg)
- Slides with classes hero/break/title are exempt from logo validation
"""

import os
import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field


@dataclass
class LogoConfig:
    """Represents logo configuration from frontmatter."""
    header_logo: Optional[str] = None
    footer_logo: Optional[str] = None
    header_logo_path: Optional[str] = None
    footer_logo_path: Optional[str] = None


@dataclass
class BrandValidationResult:
    """Result of brand compliance validation."""
    passed: bool
    issues: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    exempted_slides: List[int] = field(default_factory=list)


# T028: Frontmatter logo parser
def parse_logo_config(frontmatter: Dict) -> LogoConfig:
    """
    Extract logo configuration from Marp frontmatter.

    Parses header and footer fields to extract logo markdown:
    - header: '![Capital One](assets/logos/capital-one-logo.svg)'
    - footer: '![Accenture](assets/logos/accenture-logo.svg)'

    Args:
        frontmatter: Dictionary from YAML frontmatter

    Returns:
        LogoConfig with extracted logo markdown and file paths
    """
    config = LogoConfig()

    # Extract header logo
    header = frontmatter.get('header', '')
    if header:
        # Match markdown image syntax: ![alt](path)
        header_match = re.search(r'!\[([^\]]*)\]\(([^\)]+)\)', header)
        if header_match:
            config.header_logo = header_match.group(1)  # Alt text
            config.header_logo_path = header_match.group(2)  # File path

    # Extract footer logo
    footer = frontmatter.get('footer', '')
    if footer:
        footer_match = re.search(r'!\[([^\]]*)\]\(([^\)]+)\)', footer)
        if footer_match:
            config.footer_logo = footer_match.group(1)  # Alt text
            config.footer_logo_path = footer_match.group(2)  # File path

    return config


# T029: Logo file existence checker
def verify_logo_files(logo_paths: List[str], base_path: str = ".") -> Tuple[bool, List[str]]:
    """
    Verify that logo files exist at specified paths.

    Args:
        logo_paths: List of file paths to check (relative or absolute)
        base_path: Base directory for relative paths (default: current directory)

    Returns:
        Tuple of (all_exist: bool, missing_files: List[str])
    """
    missing_files = []

    for logo_path in logo_paths:
        if not logo_path:
            continue

        # Construct full path
        if os.path.isabs(logo_path):
            full_path = logo_path
        else:
            full_path = os.path.join(base_path, logo_path)

        # Check if file exists
        if not os.path.exists(full_path):
            missing_files.append(logo_path)

    all_exist = len(missing_files) == 0
    return all_exist, missing_files


# T030: Class-based exemption logic
def should_skip_logo_check(slide_classes: List[str]) -> bool:
    """
    Determine if a slide is exempt from logo validation.

    Slides with the following classes are exempt:
    - hero: Hero slides (title pages)
    - break: Break slides
    - title: Title slides

    Args:
        slide_classes: List of CSS classes applied to slide (from <!-- _class: ... -->)

    Returns:
        True if slide should be exempt from logo validation
    """
    exempt_classes = {'hero', 'break', 'title'}
    return any(cls in exempt_classes for cls in slide_classes)


# T031: Brand compliance validator
def validate_brand_compliance(
    frontmatter: Dict,
    logo_files_base_path: str = ".",
    slides: Optional[List] = None
) -> BrandValidationResult:
    """
    Validate brand compliance for presentation logos.

    Checks:
    1. Header contains Capital One logo with correct path
    2. Footer contains Accenture logo with correct path
    3. Logo files exist at specified paths
    4. Applies class-based exemptions for special slides

    Args:
        frontmatter: Dictionary from YAML frontmatter
        logo_files_base_path: Base directory for logo file paths
        slides: Optional list of Slide objects (for exemption tracking)

    Returns:
        BrandValidationResult with pass/fail status and detailed issues
    """
    result = BrandValidationResult(passed=True)

    # Parse logo configuration
    logo_config = parse_logo_config(frontmatter)

    # Required brand elements
    REQUIRED_HEADER_LOGO = "Capital One"
    REQUIRED_HEADER_PATH = "assets/logos/capital-one-logo.svg"
    REQUIRED_FOOTER_LOGO = "Accenture"
    REQUIRED_FOOTER_PATH = "assets/logos/accenture-logo.svg"

    # Check header logo
    if not logo_config.header_logo:
        result.issues.append("Missing header logo in frontmatter")
        result.passed = False
    elif logo_config.header_logo != REQUIRED_HEADER_LOGO:
        result.issues.append(
            f"Header logo must be '{REQUIRED_HEADER_LOGO}', found '{logo_config.header_logo}'"
        )
        result.passed = False

    if not logo_config.header_logo_path:
        result.issues.append("Missing header logo path in frontmatter")
        result.passed = False
    elif logo_config.header_logo_path != REQUIRED_HEADER_PATH:
        result.issues.append(
            f"Header logo path must be '{REQUIRED_HEADER_PATH}', found '{logo_config.header_logo_path}'"
        )
        result.passed = False

    # Check footer logo
    if not logo_config.footer_logo:
        result.issues.append("Missing footer logo in frontmatter")
        result.passed = False
    elif logo_config.footer_logo != REQUIRED_FOOTER_LOGO:
        result.issues.append(
            f"Footer logo must be '{REQUIRED_FOOTER_LOGO}', found '{logo_config.footer_logo}'"
        )
        result.passed = False

    if not logo_config.footer_logo_path:
        result.issues.append("Missing footer logo path in frontmatter")
        result.passed = False
    elif logo_config.footer_logo_path != REQUIRED_FOOTER_PATH:
        result.issues.append(
            f"Footer logo path must be '{REQUIRED_FOOTER_PATH}', found '{logo_config.footer_logo_path}'"
        )
        result.passed = False

    # Verify logo files exist
    logo_paths_to_check = [
        path for path in [logo_config.header_logo_path, logo_config.footer_logo_path]
        if path
    ]

    if logo_paths_to_check:
        files_exist, missing_files = verify_logo_files(logo_paths_to_check, logo_files_base_path)
        if not files_exist:
            for missing_file in missing_files:
                result.issues.append(f"Logo file not found: {missing_file}")
            result.passed = False

    # Track exempted slides
    if slides:
        for slide in slides:
            if should_skip_logo_check(slide.classes):
                result.exempted_slides.append(slide.number)
                result.warnings.append(
                    f"Slide {slide.number} ('{slide.title}') exempt from logo check "
                    f"due to classes: {', '.join(slide.classes)}"
                )

    return result


def generate_brand_report(validation_result: BrandValidationResult) -> str:
    """
    Generate a markdown report for brand validation results.

    Args:
        validation_result: BrandValidationResult object

    Returns:
        Formatted markdown report string
    """
    report_lines = []
    report_lines.append("# Brand Compliance Validation Report")
    report_lines.append("")

    # Overall status
    status_emoji = "✅" if validation_result.passed else "❌"
    status_text = "PASSED" if validation_result.passed else "FAILED"
    report_lines.append(f"**Status**: {status_emoji} {status_text}")
    report_lines.append("")

    # Issues
    if validation_result.issues:
        report_lines.append("## Issues")
        for issue in validation_result.issues:
            report_lines.append(f"- ❌ {issue}")
        report_lines.append("")

    # Warnings
    if validation_result.warnings:
        report_lines.append("## Warnings")
        for warning in validation_result.warnings:
            report_lines.append(f"- ⚠️ {warning}")
        report_lines.append("")

    # Exempted slides
    if validation_result.exempted_slides:
        report_lines.append("## Exempted Slides")
        report_lines.append(
            f"Slides {', '.join(map(str, validation_result.exempted_slides))} "
            f"are exempt from logo validation due to special slide classes."
        )
        report_lines.append("")

    # Recommendations
    if validation_result.issues:
        report_lines.append("## Recommendations")
        report_lines.append("")
        report_lines.append("To fix brand compliance issues:")
        report_lines.append("")
        report_lines.append("1. Ensure frontmatter contains correct logo configuration:")
        report_lines.append("   ```yaml")
        report_lines.append("   header: '![Capital One](assets/logos/capital-one-logo.svg)'")
        report_lines.append("   footer: '![Accenture](assets/logos/accenture-logo.svg)'")
        report_lines.append("   ```")
        report_lines.append("")
        report_lines.append("2. Verify logo files exist at specified paths:")
        report_lines.append("   - `assets/logos/capital-one-logo.svg`")
        report_lines.append("   - `assets/logos/accenture-logo.svg`")
        report_lines.append("")

    return "\n".join(report_lines)
