#!/bin/bash
# Quick verification script — runs critical tests to validate the tutor is working

set -e

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${PYTHON:-python3}"

echo "╭─────────────────────────────────────────────────────────────╮"
echo "│  Ustaad Jee — Quick Verification                           │"
echo "╰─────────────────────────────────────────────────────────────╯"
echo

# Check dependencies
echo "Checking dependencies..."
if ! command -v "$PYTHON" &> /dev/null; then
    echo "✗ Python not found. Install with: apt-get install python3"
    exit 1
fi

if ! "$PYTHON" -c "import anthropic" 2>/dev/null; then
    echo "✗ anthropic SDK not installed. Install with:"
    echo "    pip install anthropic"
    exit 1
fi

if ! "$PYTHON" -c "import yaml" 2>/dev/null; then
    echo "⚠ PyYAML not installed. Installing..."
    pip install pyyaml
fi

if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "✗ ANTHROPIC_API_KEY not set. Run:"
    echo "    export ANTHROPIC_API_KEY=sk-ant-..."
    echo "    # OR authenticate with:"
    echo "    ant auth login"
    exit 1
fi

echo "✓ Dependencies OK"
echo

# Check test files
echo "Checking test files..."
if [ ! -f "$ROOT/tests/test_cases.yaml" ]; then
    echo "✗ tests/test_cases.yaml not found"
    exit 1
fi
if [ ! -f "$ROOT/tests/test_runner.py" ]; then
    echo "✗ tests/test_runner.py not found"
    exit 1
fi
echo "✓ Test files OK"
echo

# Run critical tests
echo "╭─────────────────────────────────────────────────────────────╮"
echo "│  Running Critical Tests (Category A)                        │"
echo "╰─────────────────────────────────────────────────────────────╯"
echo

cd "$ROOT"
"$PYTHON" tests/test_runner.py --category A_arithmetic_accuracy --verbose

echo
echo "╭─────────────────────────────────────────────────────────────╮"
echo "│  Verification Complete                                      │"
echo "╰─────────────────────────────────────────────────────────────╯"
echo
echo "Next steps:"
echo "  - Run full test suite:       python tests/test_runner.py"
echo "  - Test a specific category:  python tests/test_runner.py --category B_method_and_pedagogy"
echo "  - Export HTML report:        python tests/test_runner.py --export-report report.html"
echo "  - Interactive tutor:         python app/tutor.py"
echo
echo "For detailed guidance, see: tests/TESTING_GUIDE.md"
