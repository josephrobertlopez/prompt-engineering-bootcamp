#!/bin/bash
# Verification script for CLI implementation (T043, T045)

set -e

echo "=== CLI Verification Tests ==="
echo

# Test 1: Help output
echo "Test 1: Help output"
python analyzer/src/main.py --help | head -n 5
echo "✓ Help output works"
echo

# Test 2: Version output
echo "Test 2: Version output"
python analyzer/src/main.py --version
echo "✓ Version output works"
echo

# Test 3: Config file loading
echo "Test 3: Config file loading with default path"
python analyzer/src/main.py \
  --input bootcamp-materials/presentations/SESSION-1-industry-standards-ENHANCED.md \
  --output /tmp/test-report-1.md \
  --config analyzer/analyzer-config.yaml \
  --verbose
echo "✓ Config loading works with explicit path"
echo

# Test 4: Stdout output (no --output flag)
echo "Test 4: Stdout output"
python analyzer/src/main.py \
  --input bootcamp-materials/presentations/SESSION-2-advanced-patterns-ENHANCED.md \
  --config analyzer/analyzer-config.yaml | head -n 5
echo "✓ Stdout output works"
echo

# Test 5: Error handling - missing input file
echo "Test 5: Error handling - missing input file"
if python analyzer/src/main.py --input nonexistent.md 2>&1 | grep -q "error: Input file not found"; then
    echo "✓ Missing input file error handled correctly"
else
    echo "✗ Missing input file error NOT handled correctly"
    exit 1
fi
echo

# Test 6: Error handling - missing config file
echo "Test 6: Error handling - missing config file"
if python analyzer/src/main.py \
  --input bootcamp-materials/presentations/SESSION-1-industry-standards-ENHANCED.md \
  --config nonexistent-config.yaml 2>&1 | grep -q "Configuration file not found"; then
    echo "✓ Missing config file error handled correctly"
else
    echo "✗ Missing config file error NOT handled correctly"
    exit 1
fi
echo

# Test 7: Short flags (-i, -o, -c, -v)
echo "Test 7: Short flags"
python analyzer/src/main.py \
  -i bootcamp-materials/presentations/SESSION-1-industry-standards-ENHANCED.md \
  -o /tmp/test-report-2.md \
  -c analyzer/analyzer-config.yaml \
  -v > /dev/null
echo "✓ Short flags work"
echo

# Test 8: Output directory creation
echo "Test 8: Output directory auto-creation"
python analyzer/src/main.py \
  --input bootcamp-materials/presentations/SESSION-2-advanced-patterns-ENHANCED.md \
  --output /tmp/nested/deep/directory/report.md \
  --config analyzer/analyzer-config.yaml > /dev/null
if [ -f /tmp/nested/deep/directory/report.md ]; then
    echo "✓ Output directory auto-creation works"
    rm -rf /tmp/nested
else
    echo "✗ Output directory auto-creation FAILED"
    exit 1
fi
echo

echo "=== All CLI Tests Passed ==="
echo
echo "Summary:"
echo "  ✓ T043: CLI argument parser implemented"
echo "  ✓ T045: Configuration file loader implemented"
echo "  ✓ Stub for T044: Main orchestrator ready for integration"
