"""
Unit tests for brand compliance validation module.

Tests cover:
- T028: Frontmatter logo parsing
- T029: Logo file existence checking
- T030: Class-based exemption logic
- T031: Brand compliance validation
- SC-004: 100% accuracy in detecting missing/incorrect logo frontmatter
"""

import pytest
import os
import tempfile
from pathlib import Path

from analyzer.src.brand import (
    parse_logo_config,
    verify_logo_files,
    should_skip_logo_check,
    validate_brand_compliance,
    generate_brand_report,
    LogoConfig,
    BrandValidationResult,
)

# Mock Slide class for testing (matches parser.Slide structure)
class MockSlide:
    def __init__(self, number, title, classes=None):
        self.number = number
        self.title = title
        self.classes = classes or []


# T028 Tests: Frontmatter logo parser
class TestParseLogoConfig:
    """Test suite for parse_logo_config function."""

    def test_parse_valid_frontmatter_with_both_logos(self):
        """Test parsing frontmatter with both header and footer logos."""
        frontmatter = {
            'header': '![Capital One](assets/logos/capital-one-logo.svg)',
            'footer': '![Accenture](assets/logos/accenture-logo.svg)'
        }

        config = parse_logo_config(frontmatter)

        assert config.header_logo == "Capital One"
        assert config.header_logo_path == "assets/logos/capital-one-logo.svg"
        assert config.footer_logo == "Accenture"
        assert config.footer_logo_path == "assets/logos/accenture-logo.svg"

    def test_parse_frontmatter_with_empty_alt_text(self):
        """Test parsing logos with empty alt text."""
        frontmatter = {
            'header': '![](assets/logos/capital-one-logo.svg)',
            'footer': '![](assets/logos/accenture-logo.svg)'
        }

        config = parse_logo_config(frontmatter)

        assert config.header_logo == ""
        assert config.header_logo_path == "assets/logos/capital-one-logo.svg"
        assert config.footer_logo == ""
        assert config.footer_logo_path == "assets/logos/accenture-logo.svg"

    def test_parse_frontmatter_missing_header(self):
        """Test parsing frontmatter without header logo."""
        frontmatter = {
            'footer': '![Accenture](assets/logos/accenture-logo.svg)'
        }

        config = parse_logo_config(frontmatter)

        assert config.header_logo is None
        assert config.header_logo_path is None
        assert config.footer_logo == "Accenture"
        assert config.footer_logo_path == "assets/logos/accenture-logo.svg"

    def test_parse_frontmatter_missing_footer(self):
        """Test parsing frontmatter without footer logo."""
        frontmatter = {
            'header': '![Capital One](assets/logos/capital-one-logo.svg)'
        }

        config = parse_logo_config(frontmatter)

        assert config.header_logo == "Capital One"
        assert config.header_logo_path == "assets/logos/capital-one-logo.svg"
        assert config.footer_logo is None
        assert config.footer_logo_path is None

    def test_parse_empty_frontmatter(self):
        """Test parsing empty frontmatter."""
        config = parse_logo_config({})

        assert config.header_logo is None
        assert config.header_logo_path is None
        assert config.footer_logo is None
        assert config.footer_logo_path is None

    def test_parse_frontmatter_with_wrong_format(self):
        """Test parsing frontmatter with non-markdown logo format."""
        frontmatter = {
            'header': 'Capital One Logo',
            'footer': 'assets/logos/accenture-logo.svg'
        }

        config = parse_logo_config(frontmatter)

        # Should not extract logos from plain text
        assert config.header_logo is None
        assert config.header_logo_path is None
        assert config.footer_logo is None
        assert config.footer_logo_path is None

    def test_parse_frontmatter_with_complex_alt_text(self):
        """Test parsing logos with special characters in alt text."""
        frontmatter = {
            'header': '![Capital One Bank & Trust](assets/logos/capital-one-logo.svg)',
            'footer': '![Accenture (2024)](assets/logos/accenture-logo.svg)'
        }

        config = parse_logo_config(frontmatter)

        assert config.header_logo == "Capital One Bank & Trust"
        assert config.footer_logo == "Accenture (2024)"


# T029 Tests: Logo file existence checker
class TestVerifyLogoFiles:
    """Test suite for verify_logo_files function."""

    def test_verify_existing_files(self):
        """Test verification when all logo files exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test logo files
            logo1_path = os.path.join(tmpdir, "logo1.svg")
            logo2_path = os.path.join(tmpdir, "logo2.svg")
            Path(logo1_path).touch()
            Path(logo2_path).touch()

            # Verify using relative paths
            all_exist, missing = verify_logo_files(["logo1.svg", "logo2.svg"], tmpdir)

            assert all_exist is True
            assert missing == []

    def test_verify_missing_files(self):
        """Test verification when logo files are missing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Only create one file
            logo1_path = os.path.join(tmpdir, "logo1.svg")
            Path(logo1_path).touch()

            # Try to verify two files
            all_exist, missing = verify_logo_files(["logo1.svg", "logo2.svg"], tmpdir)

            assert all_exist is False
            assert missing == ["logo2.svg"]

    def test_verify_all_missing_files(self):
        """Test verification when all logo files are missing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            all_exist, missing = verify_logo_files(["logo1.svg", "logo2.svg"], tmpdir)

            assert all_exist is False
            assert set(missing) == {"logo1.svg", "logo2.svg"}

    def test_verify_empty_list(self):
        """Test verification with empty logo list."""
        all_exist, missing = verify_logo_files([], ".")

        assert all_exist is True
        assert missing == []

    def test_verify_with_nested_paths(self):
        """Test verification with nested directory paths."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create nested directory structure
            nested_dir = os.path.join(tmpdir, "assets", "logos")
            os.makedirs(nested_dir)
            logo_path = os.path.join(nested_dir, "logo.svg")
            Path(logo_path).touch()

            # Verify using relative nested path
            all_exist, missing = verify_logo_files(["assets/logos/logo.svg"], tmpdir)

            assert all_exist is True
            assert missing == []

    def test_verify_absolute_paths(self):
        """Test verification with absolute file paths."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logo_path = os.path.join(tmpdir, "logo.svg")
            Path(logo_path).touch()

            # Verify using absolute path
            all_exist, missing = verify_logo_files([logo_path], tmpdir)

            assert all_exist is True
            assert missing == []

    def test_verify_with_none_in_list(self):
        """Test verification when list contains None values."""
        with tempfile.TemporaryDirectory() as tmpdir:
            logo_path = os.path.join(tmpdir, "logo.svg")
            Path(logo_path).touch()

            # Verify with None in list (should be skipped)
            all_exist, missing = verify_logo_files([None, "logo.svg", None], tmpdir)

            assert all_exist is True
            assert missing == []


# T030 Tests: Class-based exemption logic
class TestShouldSkipLogoCheck:
    """Test suite for should_skip_logo_check function."""

    def test_skip_hero_class(self):
        """Test that hero class triggers exemption."""
        assert should_skip_logo_check(["hero"]) is True

    def test_skip_break_class(self):
        """Test that break class triggers exemption."""
        assert should_skip_logo_check(["break"]) is True

    def test_skip_title_class(self):
        """Test that title class triggers exemption."""
        assert should_skip_logo_check(["title"]) is True

    def test_skip_multiple_classes_with_exemption(self):
        """Test exemption with multiple classes including exempt one."""
        assert should_skip_logo_check(["hero", "blue-bg"]) is True
        assert should_skip_logo_check(["custom", "break", "large"]) is True
        assert should_skip_logo_check(["title", "centered"]) is True

    def test_no_skip_normal_classes(self):
        """Test that normal classes don't trigger exemption."""
        assert should_skip_logo_check(["normal"]) is False
        assert should_skip_logo_check(["blue-bg"]) is False
        assert should_skip_logo_check(["centered", "large"]) is False

    def test_no_skip_empty_classes(self):
        """Test that empty class list doesn't trigger exemption."""
        assert should_skip_logo_check([]) is False

    def test_case_sensitive_exemption(self):
        """Test that class matching is case-sensitive."""
        assert should_skip_logo_check(["Hero"]) is False
        assert should_skip_logo_check(["HERO"]) is False
        assert should_skip_logo_check(["Break"]) is False

    def test_skip_all_exempt_classes_together(self):
        """Test slide with all exempt classes."""
        assert should_skip_logo_check(["hero", "break", "title"]) is True


# T031 Tests: Brand compliance validator
class TestValidateBrandCompliance:
    """Test suite for validate_brand_compliance function."""

    def test_validate_correct_frontmatter_without_files(self):
        """Test validation with correct frontmatter (file check disabled)."""
        frontmatter = {
            'header': '![Capital One](assets/logos/capital-one-logo.svg)',
            'footer': '![Accenture](assets/logos/accenture-logo.svg)'
        }

        # Validate without file existence check
        with tempfile.TemporaryDirectory() as tmpdir:
            result = validate_brand_compliance(frontmatter, tmpdir)

            # Should fail because files don't exist
            assert result.passed is False
            assert any("not found" in issue for issue in result.issues)

    def test_validate_correct_frontmatter_with_files(self):
        """Test validation with correct frontmatter and existing files."""
        frontmatter = {
            'header': '![Capital One](assets/logos/capital-one-logo.svg)',
            'footer': '![Accenture](assets/logos/accenture-logo.svg)'
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            # Create logo files
            logos_dir = os.path.join(tmpdir, "assets", "logos")
            os.makedirs(logos_dir)
            Path(os.path.join(logos_dir, "capital-one-logo.svg")).touch()
            Path(os.path.join(logos_dir, "accenture-logo.svg")).touch()

            result = validate_brand_compliance(frontmatter, tmpdir)

            assert result.passed is True
            assert len(result.issues) == 0

    def test_validate_missing_header_logo(self):
        """Test validation when header logo is missing."""
        frontmatter = {
            'footer': '![Accenture](assets/logos/accenture-logo.svg)'
        }

        result = validate_brand_compliance(frontmatter, ".")

        assert result.passed is False
        assert any("Missing header logo" in issue for issue in result.issues)

    def test_validate_missing_footer_logo(self):
        """Test validation when footer logo is missing."""
        frontmatter = {
            'header': '![Capital One](assets/logos/capital-one-logo.svg)'
        }

        result = validate_brand_compliance(frontmatter, ".")

        assert result.passed is False
        assert any("Missing footer logo" in issue for issue in result.issues)

    def test_validate_wrong_header_logo_name(self):
        """Test validation when header logo has wrong name."""
        frontmatter = {
            'header': '![Wrong Bank](assets/logos/capital-one-logo.svg)',
            'footer': '![Accenture](assets/logos/accenture-logo.svg)'
        }

        result = validate_brand_compliance(frontmatter, ".")

        assert result.passed is False
        assert any("Header logo must be 'Capital One'" in issue for issue in result.issues)

    def test_validate_wrong_footer_logo_name(self):
        """Test validation when footer logo has wrong name."""
        frontmatter = {
            'header': '![Capital One](assets/logos/capital-one-logo.svg)',
            'footer': '![Wrong Company](assets/logos/accenture-logo.svg)'
        }

        result = validate_brand_compliance(frontmatter, ".")

        assert result.passed is False
        assert any("Footer logo must be 'Accenture'" in issue for issue in result.issues)

    def test_validate_wrong_header_logo_path(self):
        """Test validation when header logo path is incorrect."""
        frontmatter = {
            'header': '![Capital One](wrong/path/logo.svg)',
            'footer': '![Accenture](assets/logos/accenture-logo.svg)'
        }

        result = validate_brand_compliance(frontmatter, ".")

        assert result.passed is False
        assert any("Header logo path must be" in issue for issue in result.issues)

    def test_validate_wrong_footer_logo_path(self):
        """Test validation when footer logo path is incorrect."""
        frontmatter = {
            'header': '![Capital One](assets/logos/capital-one-logo.svg)',
            'footer': '![Accenture](wrong/path/logo.svg)'
        }

        result = validate_brand_compliance(frontmatter, ".")

        assert result.passed is False
        assert any("Footer logo path must be" in issue for issue in result.issues)

    def test_validate_with_exempted_slides(self):
        """Test validation tracks exempted slides correctly."""
        frontmatter = {
            'header': '![Capital One](assets/logos/capital-one-logo.svg)',
            'footer': '![Accenture](assets/logos/accenture-logo.svg)'
        }

        slides = [
            MockSlide(1, "Title Slide", ["hero"]),
            MockSlide(2, "Normal Slide", []),
            MockSlide(3, "Break Slide", ["break"]),
            MockSlide(4, "Another Normal", []),
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            # Create logo files
            logos_dir = os.path.join(tmpdir, "assets", "logos")
            os.makedirs(logos_dir)
            Path(os.path.join(logos_dir, "capital-one-logo.svg")).touch()
            Path(os.path.join(logos_dir, "accenture-logo.svg")).touch()

            result = validate_brand_compliance(frontmatter, tmpdir, slides)

            assert result.passed is True
            assert result.exempted_slides == [1, 3]
            assert len(result.warnings) == 2

    def test_validate_multiple_issues(self):
        """Test validation accumulates multiple issues."""
        frontmatter = {
            'header': '![Wrong Bank](wrong/path.svg)',
            'footer': '![Wrong Company](wrong/path2.svg)'
        }

        result = validate_brand_compliance(frontmatter, ".")

        assert result.passed is False
        assert len(result.issues) >= 4  # Wrong names + wrong paths

    def test_validate_empty_frontmatter(self):
        """Test validation with completely empty frontmatter."""
        result = validate_brand_compliance({}, ".")

        assert result.passed is False
        assert any("Missing header logo" in issue for issue in result.issues)
        assert any("Missing footer logo" in issue for issue in result.issues)


# Test report generation
class TestGenerateBrandReport:
    """Test suite for generate_brand_report function."""

    def test_generate_report_for_passing_validation(self):
        """Test report generation for passing validation."""
        result = BrandValidationResult(passed=True, issues=[], warnings=[])
        report = generate_brand_report(result)

        assert "# Brand Compliance Validation Report" in report
        assert "✅ PASSED" in report
        assert "## Issues" not in report

    def test_generate_report_for_failing_validation(self):
        """Test report generation for failing validation."""
        result = BrandValidationResult(
            passed=False,
            issues=["Missing header logo", "Wrong footer logo path"]
        )
        report = generate_brand_report(result)

        assert "# Brand Compliance Validation Report" in report
        assert "❌ FAILED" in report
        assert "## Issues" in report
        assert "Missing header logo" in report
        assert "Wrong footer logo path" in report

    def test_generate_report_with_warnings(self):
        """Test report generation includes warnings."""
        result = BrandValidationResult(
            passed=True,
            warnings=["Slide 1 exempt due to hero class"]
        )
        report = generate_brand_report(result)

        assert "## Warnings" in report
        assert "Slide 1 exempt" in report

    def test_generate_report_with_exempted_slides(self):
        """Test report generation includes exempted slides section."""
        result = BrandValidationResult(
            passed=True,
            exempted_slides=[1, 3, 5]
        )
        report = generate_brand_report(result)

        assert "## Exempted Slides" in report
        assert "1, 3, 5" in report

    def test_generate_report_with_recommendations(self):
        """Test report generation includes recommendations when there are issues."""
        result = BrandValidationResult(
            passed=False,
            issues=["Missing header logo"]
        )
        report = generate_brand_report(result)

        assert "## Recommendations" in report
        assert "frontmatter contains correct logo configuration" in report
        assert "```yaml" in report


# SC-004: Integration test for 100% accuracy
class TestBrandValidationAccuracy:
    """
    Integration tests to verify SC-004:
    Brand validator achieves 100% accuracy in detecting missing/incorrect logo frontmatter.
    """

    @pytest.mark.parametrize("frontmatter,expected_pass,description", [
        # Correct configurations
        (
            {
                'header': '![Capital One](assets/logos/capital-one-logo.svg)',
                'footer': '![Accenture](assets/logos/accenture-logo.svg)'
            },
            True,
            "Perfect frontmatter with existing files"
        ),
        # Missing header
        (
            {
                'footer': '![Accenture](assets/logos/accenture-logo.svg)'
            },
            False,
            "Missing header logo"
        ),
        # Missing footer
        (
            {
                'header': '![Capital One](assets/logos/capital-one-logo.svg)'
            },
            False,
            "Missing footer logo"
        ),
        # Wrong header name
        (
            {
                'header': '![Bank of America](assets/logos/capital-one-logo.svg)',
                'footer': '![Accenture](assets/logos/accenture-logo.svg)'
            },
            False,
            "Wrong header logo name"
        ),
        # Wrong footer name
        (
            {
                'header': '![Capital One](assets/logos/capital-one-logo.svg)',
                'footer': '![Deloitte](assets/logos/accenture-logo.svg)'
            },
            False,
            "Wrong footer logo name"
        ),
        # Wrong header path
        (
            {
                'header': '![Capital One](images/logo.svg)',
                'footer': '![Accenture](assets/logos/accenture-logo.svg)'
            },
            False,
            "Wrong header logo path"
        ),
        # Wrong footer path
        (
            {
                'header': '![Capital One](assets/logos/capital-one-logo.svg)',
                'footer': '![Accenture](images/logo.svg)'
            },
            False,
            "Wrong footer logo path"
        ),
        # Empty frontmatter
        ({}, False, "Empty frontmatter"),
        # Plain text instead of markdown
        (
            {
                'header': 'Capital One',
                'footer': 'Accenture'
            },
            False,
            "Plain text instead of markdown syntax"
        ),
    ])
    def test_validation_accuracy_scenarios(self, frontmatter, expected_pass, description):
        """
        Test validation accuracy across various scenarios.
        Verifies SC-004: 100% accuracy requirement.
        """
        with tempfile.TemporaryDirectory() as tmpdir:
            if expected_pass:
                # Create logo files for passing tests
                logos_dir = os.path.join(tmpdir, "assets", "logos")
                os.makedirs(logos_dir)
                Path(os.path.join(logos_dir, "capital-one-logo.svg")).touch()
                Path(os.path.join(logos_dir, "accenture-logo.svg")).touch()

            result = validate_brand_compliance(frontmatter, tmpdir)

            assert result.passed == expected_pass, (
                f"Test '{description}' failed: "
                f"expected passed={expected_pass}, got passed={result.passed}. "
                f"Issues: {result.issues}"
            )
