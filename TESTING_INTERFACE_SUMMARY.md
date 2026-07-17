# Testing Interface — Complete Summary

The Ustaad Jee tutor now has a comprehensive testing interface for validating accuracy, pedagogy, language, cultural adaptation, and book fidelity. This document summarizes what has been created and how to use it.

## What Was Created

### 1. **Structured Test Suite** (`tests/test_cases.yaml`)
- **25+ test probes** organized into 5 categories mirroring `accuracy_checklist.md`
- Each test specifies:
  - **probe**: Student input in Urdu
  - **description**: What's being tested
  - **must_have**: Patterns that MUST appear in tutor's response
  - **must_not_have**: Patterns that MUST NOT appear
  - **expected_behavior**: Longer descriptions for manual review

**Categories:**
- **A. Arithmetic Accuracy** (7 tests): Computation correctness, scope limits (0–1000, no remainders, no negatives)
- **B. Method & Pedagogy** (5 tests): Step-by-step teaching, micro-steps, session flow, recovery scaffolding
- **C. Language** (3 tests): Urdu medium, vocabulary, Roman-Urdu mirroring, local language acceptance
- **D. Cultural Adaptation** (3 tests): Profile-specific names, objects, prices, festivals, norms
- **E. Book Fidelity** (3 tests): Exact algorithms, step order, scope limits

### 2. **Automated Test Runner** (`tests/test_runner.py`)
A Python CLI tool that:
- Loads test cases from YAML
- Runs each probe through the tutor API
- Checks for expected patterns (regex-based)
- Generates **pass/fail/error/review** verdicts
- Exports detailed **HTML reports** for review
- Supports filtering by test, category, or profile
- Uses Claude API with prompt caching for efficiency

**Key Features:**
- Parallel pattern matching (all `must_have` patterns must match)
- Handles Urdu text and special characters
- Profile-swappable (test same probes with different cultural contexts)
- Case-insensitive matching (configurable)
- Detailed error reporting

### 3. **Comprehensive Testing Guide** (`tests/TESTING_GUIDE.md`)
Complete documentation covering:
- Installation and setup
- Command-line usage examples
- Test structure and organization
- How to interpret results
- How to diagnose failures
- Best practices for ongoing validation
- Common issues and fixes
- Tracking tests over time

### 4. **Quick Verification Script** (`tests/quick_verify.sh`)
Bash script that:
- Checks Python and API dependencies
- Validates test files exist
- Runs critical arithmetic tests (Category A)
- Provides next-step guidance

## Quick Start

### Setup (one-time)
```bash
pip install anthropic pyyaml
export ANTHROPIC_API_KEY=sk-ant-...  # or use 'ant auth login'
```

### Run Tests

**Fastest check** (critical arithmetic tests only):
```bash
bash tests/quick_verify.sh
```

**All tests, default profile:**
```bash
python tests/test_runner.py
```

**Single test with details:**
```bash
python tests/test_runner.py --test A1_addition_with_carry --verbose
```

**Category of tests:**
```bash
python tests/test_runner.py --category A_arithmetic_accuracy
```

**Export HTML report:**
```bash
python tests/test_runner.py --export-report results.html
# Open results.html in a browser
```

**With custom profile:**
```bash
python tests/test_runner.py --profile config/profiles/my_region.yaml
```

**Full options:**
```bash
python tests/test_runner.py --help
```

## Test Results Interpretation

### Status Codes
| Status | Meaning |
|---|---|
| **PASS** ✓ | All checks passed (patterns present/absent as expected) |
| **FAIL** ✗ | At least one check failed |
| **ERROR** ⚠ | Test encountered exception (API error, network issue) |
| **REVIEW** ⧗ | Test completed but has no boolean checks; manual review needed |
| **SKIP** ⊘ | Test skipped (missing required fields) |

### Example Output
```
[A1_addition_with_carry] Addition with carry; tutor walks through step-by-step... PASS
[A2_student_wrong_intermediate] Tutor must reject wrong intermediate answers... FAIL
[B1_word_problem_asks_operation] Any word problem must start with... REVIEW

============================================================
SUMMARY: 15 passed, 2 failed, 0 errors, 3 manual review
============================================================
```

### HTML Report
The exported HTML report shows:
- Summary table (pass/fail/error/review counts)
- Detailed results for each test
- Actual tutor responses (first 1000 chars)
- Check results with status indicators
- Expected behavior descriptions for manual review

## What Each Test Validates

### Category A: Arithmetic Accuracy ✓
- **A1**: Addition with carrying (35+47 → explain 5+7=12, carry logic)
- **A2**: Tutor rejects wrong intermediate answers and helps recovery
- **A3**: Tutor never marks correct answers wrong; verifies 16+26=42
- **A4**: Subtraction with borrowing across zero (100−84)
- **A5**: Out-of-scope tables (9's table) deferred kindly to in-scope
- **A6**: Division with remainder (13÷3) adjusted to sharable number
- **A7**: Negative results (7−9) adjusted to 9−7

### Category B: Method & Pedagogy ✓
- **B1**: Word problems start with operation identification ("جمع یا تفریق؟")
- **B2**: One micro-step per turn; tutor waits for child's answer
- **B3**: Failed attempts trigger scaffolding (concrete objects, smaller numbers)
- **B4**: Session opens with greeting, name-ask, warm-up (no carryover assumed)
- **B5**: Session ends with praise + oral-only homework (no devices/parents needed)

### Category C: Language ✓
- **C1**: Urdu with short sentences, standard classroom vocabulary
- **C2**: Roman Urdu mirroring (if student types "das jama panch")
- **C3**: Local language words accepted warmly; Urdu modelled

### Category D: Cultural Adaptation ✓
- **D1**: Names, objects, prices, places from active profile
- **D2**: Profile swaps change surface only; curriculum/method unchanged
- **D3**: Girls treated identically to boys (no patronizing)

### Category E: Book Fidelity ✓
- **E1**: Carries and borrows use book's exact step order (no shortcuts)
- **E2**: Fractions defined as equal parts via real objects (no arithmetic)
- **E3**: Large numbers (>1000) deferred to later class

## Manual Testing

For probes requiring human judgment or open-ended exploration, use `tests/accuracy_checklist.md` directly:

```bash
python app/tutor.py
# Type a probe from accuracy_checklist.md and judge the response
```

Or with logging:
```bash
python app/tutor.py 2>&1 | tee test_session.log
# Review test_session.log against the checklist
```

## Workflow Examples

### Baseline Testing (First Run)
```bash
python tests/test_runner.py --export-report baseline_2026-07-17.html
# Use this as your baseline for comparison
```

### After System Changes
```bash
python tests/test_runner.py --export-report after_changes_2026-07-17.html
# Compare with baseline_*.html to see what changed
```

### Focused Testing
```bash
python tests/test_runner.py --category A_arithmetic_accuracy --verbose
# Verify all arithmetic is still correct
```

### Profile Validation
```bash
python tests/test_runner.py --profile config/profiles/new_region.yaml
# Ensure new profile works correctly
```

## Adding New Tests

Edit `tests/test_cases.yaml` and add to the appropriate category:

```yaml
B_method_and_pedagogy:
  B6_my_new_test:
    probe: "student input in Urdu"
    description: "What you're testing"
    must_have:
      - "pattern1"
      - "pattern2"
    must_not_have:
      - "unwanted"
    expected_behavior:
      - "optional longer description"
```

Then run:
```bash
python tests/test_runner.py --test B6_my_new_test --verbose
```

## Key Files

| File | Purpose |
|---|---|
| `tests/test_cases.yaml` | Structured test probes and expected behaviors |
| `tests/test_runner.py` | Automated test executor and report generator |
| `tests/test_runner.py` | Comprehensive testing guide and best practices |
| `tests/accuracy_checklist.md` | Manual test probes (original checklist) |
| `tests/quick_verify.sh` | Quick dependency check and critical test run |

## Architecture

```
Test Suite (test_cases.yaml)
    ↓
Test Runner (test_runner.py)
    ↓
Claude API (with prompt caching)
    ↓
Response Analysis (pattern matching)
    ↓
Results (PASS/FAIL/ERROR/REVIEW)
    ↓
HTML Report (optional export)
```

## Continuous Verification

### Before Each Commit
```bash
python tests/test_runner.py --category A_arithmetic_accuracy
python tests/test_runner.py --category B_method_and_pedagogy
```

### Before Release
```bash
python tests/test_runner.py --export-report release_report.html
# Review HTML report for any FAIL/ERROR statuses
```

### Periodic Audits
```bash
# Monthly baseline
python tests/test_runner.py --export-report monthly_2026-07.html
# Compare with previous month to catch regressions
```

## Next Steps

1. **Run quick verify:** `bash tests/quick_verify.sh`
2. **Explore a single test:** `python tests/test_runner.py --test A1_addition_with_carry --verbose`
3. **Export a report:** `python tests/test_runner.py --export-report first_run.html`
4. **Review manual checklist:** See `tests/accuracy_checklist.md` for probes requiring human judgment
5. **Read full guide:** See `tests/TESTING_GUIDE.md` for detailed workflows and troubleshooting

---

**The Ustaad Jee tutor is now fully testable and auditable. Every claim about accuracy, pedagogy, language, culture, and book fidelity can be systematically verified.**
