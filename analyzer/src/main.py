"""
CLI Interface for Information-Theory-Based Presentation Optimizer

Command-line tool for analyzing Marp presentations using information theory principles.
Calculates entropy, cognitive load, validates brand compliance, and checks export compatibility.

Usage:
    python analyzer/src/main.py \
      --input bootcamp-materials/presentations/SESSION-1-industry-standards-ENHANCED.md \
      --output specs/003-presentation-info-optimizer/reports/session-1-analysis.md \
      --config analyzer-config.yaml
"""

import argparse
import sys
import yaml
from pathlib import Path
from typing import Dict, Any, Optional


# T043: CLI argument parser
def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments.

    Returns:
        Parsed arguments with input, output, and config paths
    """
    parser = argparse.ArgumentParser(
        description='Analyze Marp presentations using information theory',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze a presentation with default config
  python analyzer/src/main.py --input SESSION-1.md --output report.md

  # Use custom configuration
  python analyzer/src/main.py --input SESSION-1.md --output report.md --config custom-config.yaml

  # Output to stdout
  python analyzer/src/main.py --input SESSION-1.md
        """
    )

    parser.add_argument(
        '--input',
        '-i',
        required=True,
        type=str,
        metavar='FILE',
        help='Path to Marp markdown presentation file (.md)'
    )

    parser.add_argument(
        '--output',
        '-o',
        type=str,
        metavar='FILE',
        default=None,
        help='Path to output analysis report (.md). If not specified, prints to stdout.'
    )

    parser.add_argument(
        '--config',
        '-c',
        type=str,
        metavar='FILE',
        default='analyzer-config.yaml',
        help='Path to configuration file (default: analyzer-config.yaml)'
    )

    parser.add_argument(
        '--verbose',
        '-v',
        action='store_true',
        help='Enable verbose output (progress messages)'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='Presentation Optimizer 0.1.0'
    )

    args = parser.parse_args()

    # Validate input file exists
    if not Path(args.input).exists():
        parser.error(f"Input file not found: {args.input}")

    return args


# T045: Configuration file loader
def load_config(config_path: str) -> Dict[str, Any]:
    """
    Load configuration from YAML file.

    Args:
        config_path: Path to analyzer-config.yaml file

    Returns:
        Dictionary with thresholds, weights, and brand settings

    Raises:
        FileNotFoundError: If config file doesn't exist
        yaml.YAMLError: If config file has invalid YAML syntax
    """
    config_file = Path(config_path)

    if not config_file.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {config_path}\n"
            f"Expected file at: {config_file.absolute()}\n"
            f"Hint: Use --config to specify a different path, or create default config with:\n"
            f"  cp analyzer/analyzer-config.yaml {config_path}"
        )

    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
    except yaml.YAMLError as e:
        raise yaml.YAMLError(
            f"Invalid YAML syntax in config file: {config_path}\n"
            f"Error: {e}"
        )

    # Validate required sections
    required_sections = ['thresholds', 'weights']
    missing = [s for s in required_sections if s not in config]
    if missing:
        raise ValueError(
            f"Config file missing required sections: {missing}\n"
            f"Required: {required_sections}\n"
            f"Found: {list(config.keys())}"
        )

    # Validate thresholds
    required_thresholds = ['cognitive_load', 'entropy_bits', 'gini_coefficient']
    missing_thresholds = [t for t in required_thresholds if t not in config['thresholds']]
    if missing_thresholds:
        raise ValueError(
            f"Config thresholds missing: {missing_thresholds}\n"
            f"Required: {required_thresholds}"
        )

    return config


def get_default_config() -> Dict[str, Any]:
    """
    Return default configuration if no config file specified.

    Returns:
        Default thresholds and weights
    """
    return {
        'thresholds': {
            'cognitive_load': 7,
            'entropy_bits': 2.5,
            'gini_coefficient': 0.4
        },
        'weights': {
            'heading_h2': 1.0,
            'heading_h3': 0.5,
            'bullet': 1.0,
            'sentence': 1.0,
            'mermaid_node': 1.0,
            'table_row': 1.0,
            'code_line': 0.5,
            'image': 1.0
        },
        'brand': {
            'header_logo': 'Capital One',
            'footer_logo': 'Accenture',
            'exemptions': ['hero', 'break', 'title']
        }
    }


# T044: Main analysis orchestrator
def run_analysis(input_path: str, output_path: Optional[str], config: Dict[str, Any], verbose: bool = False) -> int:
    """
    Orchestrate full presentation analysis.

    Workflow:
        1. Parse presentation (frontmatter + slides)
        2. Calculate entropy and cognitive load per slide
        3. Analyze distribution (Gini coefficient, clustering)
        4. Validate brand compliance (logo placement)
        5. Check export compatibility (Excel schema)
        6. Generate markdown report

    Args:
        input_path: Path to presentation .md file
        output_path: Path to output report .md file (or None for stdout)
        config: Configuration dictionary from load_config()
        verbose: Enable progress messages

    Returns:
        Exit code (0 = success, 1 = analysis warnings, 2 = analysis errors)
    """
    # Import analysis modules
    from parser import parse_presentation
    from entropy import analyze_presentation_entropy
    from distribution import analyze_distribution
    from brand import validate_brand_compliance
    from export import validate_export_compatibility
    from report import generate_report

    # Phase 1: Parse presentation
    if verbose:
        print(f"[1/6] Loading presentation: {input_path}")

    frontmatter, slides = parse_presentation(input_path)

    if verbose:
        print(f"      Loaded {len(slides)} slides")

    # Phase 2: Calculate entropy and cognitive load
    if verbose:
        print(f"[2/6] Calculating entropy and cognitive load...")

    entropy_results = analyze_presentation_entropy(slides, config_path=None)

    if verbose:
        overloaded = sum(1 for r in entropy_results if r['is_overloaded'])
        print(f"      {overloaded}/{len(slides)} slides exceed threshold")

    # Phase 3: Analyze distribution
    if verbose:
        print(f"[3/6] Analyzing distribution...")

    # Extract entropies for distribution analysis
    entropies = [r['shannon_entropy'] for r in entropy_results]
    distribution_results = analyze_distribution(slides, entropies, config_path=None)

    if verbose:
        gini = distribution_results['gini_coefficient']
        clusters = len(distribution_results['clusters'])
        print(f"      Gini: {gini:.2f}, Clusters: {clusters}")

    # Phase 4: Validate brand compliance
    if verbose:
        print(f"[4/6] Validating brand compliance...")

    # Get base path for logo files (relative to presentation file)
    base_path = str(Path(input_path).parent)
    brand_status = validate_brand_compliance(frontmatter, base_path, slides)

    if verbose:
        status = "PASS" if brand_status.passed else "FAIL"
        print(f"      Brand compliance: {status}")

    # Phase 5: Check export compatibility
    if verbose:
        print(f"[5/6] Checking export compatibility...")

    export_status = validate_export_compatibility(slides)

    if verbose:
        compat = export_status.compatibility_percentage
        print(f"      Compatibility: {compat:.0f}%")

    # Phase 6: Generate report
    if verbose:
        print(f"[6/6] Generating report...")

    report_markdown = generate_report(
        presentation_path=input_path,
        frontmatter=frontmatter,
        slides=slides,
        entropy_results=entropy_results,
        distribution_results=distribution_results,
        brand_status=brand_status,
        export_status=export_status
    )

    # Write or print report
    if output_path:
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report_markdown)
        if verbose:
            print(f"\n✓ Report written to: {output_path}")
    else:
        print(report_markdown)

    # Determine exit code based on results
    # 0 = success, 1 = warnings (some issues but not critical), 2 = errors (critical issues)
    has_errors = False
    has_warnings = False

    # Check for critical issues
    if not brand_status.passed:
        has_errors = True

    if export_status.status == "FAIL":
        has_errors = True
    elif export_status.status == "WARNING":
        has_warnings = True

    # Check for overloaded slides
    overloaded_count = sum(1 for r in entropy_results if r['is_overloaded'])
    if overloaded_count > len(slides) * 0.3:  # >30% slides overloaded
        has_warnings = True

    # Check distribution
    if distribution_results['fatigue_risk'] == "HIGH":
        has_warnings = True

    # Return appropriate exit code
    if has_errors:
        return 2
    elif has_warnings:
        return 1
    else:
        return 0


def main() -> int:
    """
    Main entry point for CLI.

    Returns:
        Exit code for shell
    """
    try:
        # Parse arguments
        args = parse_arguments()

        # Load configuration
        config = load_config(args.config)

        # Run analysis
        exit_code = run_analysis(
            input_path=args.input,
            output_path=args.output,
            config=config,
            verbose=args.verbose
        )

        return exit_code

    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    except yaml.YAMLError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\nAnalysis interrupted by user", file=sys.stderr)
        return 130  # Standard exit code for SIGINT
    except Exception as e:
        print(f"UNEXPECTED ERROR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 2


if __name__ == '__main__':
    sys.exit(main())
