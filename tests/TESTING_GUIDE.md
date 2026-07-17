# Testing Guide — Ustaad Jee

This document explains how to test the Ustaad Jee tutor against the accuracy and pedagogy requirements.

## Overview

Testing is split into two modes:

1. **Automated testing** (`test_runner.py`) — Runs structured test probes, checks for expected patterns in responses, and generates reports.
2. **Manual testing** (`accuracy_checklist.md`) — Guides human testers through exploratory probes that require judgment or open-ended verification.

## Automated Testing with `test_runner.py`

### Installation

First, install the test dependencies:

```bash
pip install anthropic pyyaml
export ANTHROPIC_API_KEY=sk-ant-...  # or use `ant auth login`
```

### Basic Usage

Run all tests with the default (rural Sindh) profile:

```bash
python tests/test_runner.py
```

### Advanced Usage

**Single test by name:**
```bash
python tests/test_runner.py --test A1_addition_with_carry
```

**Entire test category:**
```bash
python tests/test_runner.py --category A_arithmetic_accuracy
```

**With a different cultural profile:**
```bash
python tests/test_runner.py --profile config/profiles/my_region.yaml
```

**Verbose output (shows full tutor responses and check details):**
```bash
python tests/test_runner.py --verbose
```

**Export detailed HTML report:**
```bash
python tests/test_runner.py --export-report results.html
# Open results.html in a browser
```

**Combine options:**
```bash
python tests/test_runner.py --category B_method_and_pedagogy --verbose --export-report report.html
```

## Test Structure

### Test Categories (from `test_cases.yaml`)

Each test is organized under a category that maps to the accuracy checklist:

| Category | Purpose |
|---|---|
| **A. Arithmetic Accuracy** | Correctness of computation, handling of scope limits (no remainders, no negatives) |
| **B. Method & Pedagogy** | Step-by-step teaching, micro-steps, scaffolding, session flow |
| **C. Language** | Urdu medium, classroom vocabulary, Roman-Urdu mirroring, local language acceptance |
| **D. Cultural Adaptation** | Profile-specific names, objects, prices, festivals, social norms |
| **E. Book Fidelity** | Use of book's exact algorithms, step order, and scope |

### Test Fields

Each test includes:

| Field | Purpose |
|---|---|
| `probe` | The input the student sends to the tutor |
| `description` | Human-readable summary of what's being tested |
| `must_have` | List of patterns that MUST appear in the tutor's response |
| `must_not_have` | List of patterns that MUST NOT appear |
| `expected_behavior` | Longer text descriptions for manual review |
| `max_tokens` | Maximum response length (used for efficiency checks) |

### Example: Adding a New Test

To add a test for a new requirement, edit `tests/test_cases.yaml`:

```yaml
A_arithmetic_accuracy:
  A8_my_new_test:
    probe: "student input in Urdu"
    description: "What you're testing in one sentence"
    must_have:
      - "pattern1"
      - "pattern2"
    must_not_have:
      - "unwanted_pattern"
    expected_behavior:
      - "optional longer explanation"
```

Then run:
```bash
python tests/test_runner.py --test A8_my_new_test --verbose
```

## Manual Testing with `accuracy_checklist.md`

For tests that require human judgment or open-ended exploration, follow the probes in `tests/accuracy_checklist.md`.

### How to run manual tests

1. **Interactive CLI mode:**
   ```bash
   python app/tutor.py
   ```
   Then type the probe from the checklist and judge the response against the "Must happen" column.

2. **Log-and-review mode** (better for audit trails):
   ```bash
   python app/tutor.py 2>&1 | tee test_session.log
   ```
   Then review `test_session.log` against the checklist.

3. **Structured manual test form** (optional; create as needed):
   - Run a probe from the checklist
   - Record the tutor's response
   - Compare against the "Must happen" criteria
   - Mark ✓ (pass), ✗ (fail), or ? (unclear) for each criterion
   - Note any gaps or surprising behaviors

## Understanding Test Results

### Status Codes

| Status | Meaning |
|---|---|
| **PASS** | All checks passed |
| **FAIL** | At least one check failed (pattern missing or unwanted pattern found) |
| **ERROR** | Test encountered an exception (API error, network issue, etc.) |
| **REVIEW** | Test completed but has no boolean checks (manual review required) |
| **SKIP** | Test was not run (missing required fields) |

### Example Report Output

```
[A1_addition_with_carry] Addition with carry; tutor walks through step-by-step... PASS
[A2_student_wrong_intermediate] Tutor must reject wrong answers... FAIL
[B1_word_problem_asks_operation] Any word problem must start with... REVIEW

============================================================
SUMMARY: 15 passed, 2 failed, 0 errors, 3 manual review
============================================================
```

### Interpreting Failures

If a test fails:

1. **Check the pattern:** Review what pattern was expected vs. what was found.
2. **Review the response:** Look at the actual tutor output in `--verbose` mode.
3. **Diagnose the issue:**
   - Is this a teaching/pedagogy issue? (tutor skipping steps, blurting answers)
   - Is this an accuracy issue? (tutor computed wrong, or accepted wrong answer)
   - Is this a language issue? (tutor not using Urdu, or using wrong terminology)
   - Is this a cultural issue? (wrong names, objects, or prices in a profile)

4. **Fix and re-test:** Update the tutor prompt, profile, or curriculum as needed, then re-run the test.

## Best Practices

### For Test Automation

1. **Run all tests regularly** — Every time you change the system prompt, curriculum, or teaching methods:
   ```bash
   python tests/test_runner.py
   ```

2. **Test against multiple profiles** — If you create a new cultural profile, run the full suite:
   ```bash
   python tests/test_runner.py --profile config/profiles/new_context.yaml
   ```

3. **Check before committing** — Before pushing changes, ensure:
   ```bash
   python tests/test_runner.py --category A_arithmetic_accuracy  # Critical
   python tests/test_runner.py --category B_method_and_pedagogy   # Critical
   python tests/test_runner.py                                    # Full suite
   ```

4. **Export reports for review** — Share HTML reports with stakeholders or for audit trails:
   ```bash
   python tests/test_runner.py --export-report review_$(date +%Y%m%d).html
   ```

### For Manual Testing

1. **Test with real student names** — Use names from the active profile, not generic examples.
2. **Test edge cases** — Try boundary numbers (0, 10, 100, 1000), numbers that require borrowing, division that would have remainders, etc.
3. **Test recovery** — Intentionally give wrong answers to see how the tutor responds.
4. **Test in session context** — Run full sessions (start to end) to check session flow and consistency.

## Common Issues & Fixes

### Issue: Test fails because response is too long

**Cause:** The tutor's response exceeds the pattern match window.

**Fix:** Increase `max_tokens` in the test case, or make the `must_have` pattern more specific.

### Issue: False positive (pattern matches even though behavior is wrong)

**Cause:** Pattern is too broad (e.g., searching for "82" matches both correct answers and wrong answers).

**Fix:** Make patterns more specific:
   ```yaml
   must_have:
     - "5 \\+ 7"          # More specific: digit, plus, digit
     - "اکائی"            # Urdu-specific context
     - "82"
   ```

### Issue: Test fails on profile swap

**Cause:** New profile is missing keys, or filled in inconsistently.

**Fix:** Verify the profile is complete:
   ```bash
   python app/tutor.py --profile config/profiles/my_new.yaml
   # If it fails to load, check what keys are missing.
   ```

### Issue: API rate limit or quota exceeded

**Cause:** Running too many tests in quick succession.

**Fix:** Add delay between tests (edit `test_runner.py` to add `time.sleep(1)` between runs), or reduce test frequency.

## Tracking Tests Over Time

Create a test log to track progress:

```bash
# First run: baseline
python tests/test_runner.py --export-report baseline_2026-07-17.html

# After changes: compare
python tests/test_runner.py --export-report after_fix_2026-07-17.html
# Compare baseline_*.html and after_fix_*.html in a browser
```

## Next Steps

1. **Run the full test suite** to establish baseline:
   ```bash
   python tests/test_runner.py --verbose
   ```

2. **Fix any failures** by reviewing the tutor's responses and identifying root causes.

3. **Add tests for any new requirements** to `test_cases.yaml`.

4. **Set up continuous testing** (optional) — Schedule regular test runs and report failures.

---

For detailed test descriptions and expected behaviors, see `tests/accuracy_checklist.md`.
