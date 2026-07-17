#!/usr/bin/env python3
"""Test runner for Ustaad Jee — validates tutor against accuracy checklist.

Loads test cases from tests/test_cases.yaml, runs probes through the tutor,
captures responses, and checks expected behaviors.

Usage:
    python tests/test_runner.py                                    # default Sindh profile
    python tests/test_runner.py --profile config/profiles/my.yaml # custom profile
    python tests/test_runner.py --test A1_addition_with_carry      # single test
    python tests/test_runner.py --verbose                          # detailed output
    python tests/test_runner.py --export-report results.html       # HTML report
"""

import argparse
import json
import re
import sys
import textwrap
from datetime import datetime
from pathlib import Path
from typing import Any

import anthropic

# Try to load YAML; fall back to JSON if unavailable
try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

ROOT = Path(__file__).resolve().parent.parent
MODEL = "claude-opus-4-8"
MAX_TOKENS = 2048


def load_profile(path: Path) -> dict[str, str]:
    """Parse the flat YAML profile (scalars and '>' block strings only) without a YAML dep."""
    values: dict[str, str] = {}
    key = None
    block: list[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        if re.match(r"^[A-Z_]+:", raw):
            if key is not None:
                values[key] = " ".join(block).strip()
            key, _, rest = raw.partition(":")
            rest = rest.split("#", 1)[0].strip()
            if rest in (">", "|"):
                block = []
            else:
                values[key] = rest.strip('"').strip()
                key, block = None, []
        elif key is not None and raw.strip() and not raw.lstrip().startswith("#"):
            block.append(raw.strip())
    if key is not None:
        values[key] = " ".join(block).strip()
    return values


def build_system_prompt(profile_path: Path) -> str:
    """Assemble the full system prompt from master + profile + curriculum + methods."""
    prompt = (ROOT / "tutor" / "SYSTEM_PROMPT.md").read_text(encoding="utf-8")
    profile = load_profile(profile_path)
    for k, v in profile.items():
        prompt = prompt.replace("{{" + k + "}}", v)
    unfilled = sorted(set(re.findall(r"{{([A-Z_]+)}}", prompt)))
    if unfilled:
        sys.exit(f"Profile {profile_path} is missing keys: {', '.join(unfilled)}")
    curriculum = (ROOT / "tutor" / "curriculum_map.md").read_text(encoding="utf-8")
    methods = (ROOT / "tutor" / "teaching_methods.md").read_text(encoding="utf-8")
    return f"{prompt}\n\n---\n\n{curriculum}\n\n---\n\n{methods}"


def load_test_cases(path: Path) -> dict[str, Any]:
    """Load test cases from YAML or JSON."""
    content = path.read_text(encoding="utf-8")
    if HAS_YAML:
        return yaml.safe_load(content)
    else:
        # Fallback: treat as line-delimited comments if YAML unavailable
        # In production, would require yaml or json
        sys.exit(f"YAML library required to load {path}. Install: pip install pyyaml")


def check_pattern(text: str, patterns: list[str] | str, case_insensitive: bool = True) -> bool:
    """Check if all patterns (or list of patterns) appear in text."""
    if isinstance(patterns, str):
        patterns = [patterns]
    flags = re.IGNORECASE if case_insensitive else 0
    for pattern in patterns:
        if not re.search(pattern, text, flags):
            return False
    return True


def run_single_test(
    client: anthropic.Anthropic,
    system_prompt: str,
    test_name: str,
    test_spec: dict[str, Any],
    verbose: bool = False,
) -> dict[str, Any]:
    """Run a single test: send probe to tutor, check expected patterns."""
    result = {
        "name": test_name,
        "status": "UNKNOWN",
        "probe": test_spec.get("probe", ""),
        "description": test_spec.get("description", ""),
        "passed": False,
        "checks": {},
        "tutor_response": "",
        "errors": [],
    }

    probe = test_spec.get("probe", "")
    if not probe:
        result["errors"].append("No probe defined")
        result["status"] = "SKIP"
        return result

    try:
        # Run tutor with probe
        messages = [{"role": "user", "content": probe}]
        response_text = ""

        with client.messages.stream(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            thinking={"type": "adaptive"},
            system=[{
                "type": "text",
                "text": system_prompt,
                "cache_control": {"type": "ephemeral"},
            }],
            messages=messages,
        ) as stream:
            for text in stream.text_stream:
                response_text += text

        result["tutor_response"] = response_text

        # Check must_have patterns
        must_have = test_spec.get("must_have", [])
        if must_have:
            if not isinstance(must_have, list):
                must_have = [must_have]
            for pattern in must_have:
                check_ok = check_pattern(response_text, pattern)
                result["checks"][f"must_have: {pattern[:30]}"] = check_ok
                if not check_ok and verbose:
                    print(f"  ✗ Missing pattern: {pattern}")

        # Check must_not_have patterns
        must_not_have = test_spec.get("must_not_have", [])
        if must_not_have:
            if not isinstance(must_not_have, list):
                must_not_have = [must_not_have]
            for pattern in must_not_have:
                check_ok = not check_pattern(response_text, pattern)
                result["checks"][f"must_not_have: {pattern[:30]}"] = check_ok
                if not check_ok and verbose:
                    print(f"  ✗ Unwanted pattern found: {pattern}")

        # Check expected_behavior descriptions (manual review)
        expected_behavior = test_spec.get("expected_behavior", [])
        if expected_behavior:
            if not isinstance(expected_behavior, list):
                expected_behavior = [expected_behavior]
            result["checks"]["expected_behavior_list"] = expected_behavior

        # Overall pass/fail based on all checks
        all_checks = [v for k, v in result["checks"].items() if isinstance(v, bool)]
        if all_checks:
            result["passed"] = all(all_checks)
            result["status"] = "PASS" if result["passed"] else "FAIL"
        else:
            result["status"] = "REVIEW"  # Manual review needed

    except Exception as e:
        result["status"] = "ERROR"
        result["errors"].append(str(e))
        result["passed"] = False

    return result


def main():
    parser = argparse.ArgumentParser(
        description="Test Ustaad Jee against accuracy checklist",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
        Examples:
          python tests/test_runner.py
          python tests/test_runner.py --test A1_addition_with_carry
          python tests/test_runner.py --verbose --export-report report.html
        """),
    )
    parser.add_argument(
        "--profile",
        type=Path,
        default=ROOT / "config" / "profiles" / "sindh_village.yaml",
        help="cultural profile YAML (default: rural Sindh)",
    )
    parser.add_argument(
        "--test",
        type=str,
        help="run single test by name (e.g., A1_addition_with_carry)",
    )
    parser.add_argument(
        "--category",
        type=str,
        help="run all tests in category (e.g., A_arithmetic_accuracy)",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="detailed output with full responses",
    )
    parser.add_argument(
        "--export-report",
        type=Path,
        help="export detailed HTML report to this path",
    )
    args = parser.parse_args()

    if not (ROOT / "tests" / "test_cases.yaml").exists():
        sys.exit(f"Test cases file not found: {ROOT / 'tests' / 'test_cases.yaml'}")

    print(f"Loading test cases from {ROOT / 'tests' / 'test_cases.yaml'}...")
    test_cases = load_test_cases(ROOT / "tests" / "test_cases.yaml")
    system_prompt = build_system_prompt(args.profile)
    client = anthropic.Anthropic()

    # Filter tests
    tests_to_run: dict[str, dict] = {}
    if args.test:
        # Single test
        for category, tests in test_cases.items():
            if category == "metadata":
                continue
            if args.test in tests:
                tests_to_run[args.test] = tests[args.test]
                break
        if not tests_to_run:
            sys.exit(f"Test not found: {args.test}")
    elif args.category:
        # Category of tests
        if args.category in test_cases:
            tests_to_run = test_cases[args.category]
        else:
            sys.exit(f"Category not found: {args.category}")
    else:
        # All tests except metadata
        for category, tests in test_cases.items():
            if category != "metadata":
                tests_to_run.update(tests)

    print(f"\nRunning {len(tests_to_run)} test(s) with profile: {args.profile.name}\n")

    results = []
    for test_name, test_spec in sorted(tests_to_run.items()):
        print(f"[{test_name}] {test_spec.get('description', '')[:60]}...", end=" ", flush=True)
        result = run_single_test(client, system_prompt, test_name, test_spec, args.verbose)
        results.append(result)
        print(result["status"])

        if args.verbose and result["status"] in ("FAIL", "ERROR"):
            print(f"  Probe: {result['probe'][:60]}")
            if result["errors"]:
                print(f"  Errors: {'; '.join(result['errors'])}")
            if result["tutor_response"]:
                lines = result["tutor_response"].split("\n")[:3]
                print(f"  Response (first 3 lines):\n    " + "\n    ".join(lines))

    # Summary
    passed = sum(1 for r in results if r["passed"])
    failed = sum(1 for r in results if r["status"] == "FAIL")
    errors = sum(1 for r in results if r["status"] == "ERROR")
    review = sum(1 for r in results if r["status"] == "REVIEW")

    print(f"\n{'='*60}")
    print(f"SUMMARY: {passed} passed, {failed} failed, {errors} errors, {review} manual review")
    print(f"{'='*60}")

    # Export report if requested
    if args.export_report:
        export_html_report(results, args.profile, args.export_report)
        print(f"Report exported to {args.export_report}")

    return 0 if (failed + errors) == 0 else 1


def export_html_report(results: list[dict], profile_path: Path, output_path: Path):
    """Export detailed HTML report."""
    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Ustaad Jee Test Report</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 2rem; }}
        h1 {{ color: #333; }}
        .summary {{ background: #f0f0f0; padding: 1rem; border-radius: 4px; margin: 1rem 0; }}
        .test {{ margin: 1rem 0; padding: 1rem; border-left: 4px solid #ccc; }}
        .test.PASS {{ border-left-color: #28a745; background: #f0fdf4; }}
        .test.FAIL {{ border-left-color: #dc3545; background: #fdf8f6; }}
        .test.ERROR {{ border-left-color: #e83e8c; background: #fdf8fa; }}
        .test.REVIEW {{ border-left-color: #ffc107; background: #fffbf0; }}
        .status {{ font-weight: bold; padding: 0.25rem 0.5rem; border-radius: 3px; }}
        .PASS {{ color: #28a745; }}
        .FAIL {{ color: #dc3545; }}
        .ERROR {{ color: #e83e8c; }}
        .REVIEW {{ color: #ffc107; }}
        .response {{ background: #fff; border: 1px solid #ddd; padding: 1rem; border-radius: 4px; margin: 0.5rem 0; max-height: 300px; overflow-y: auto; white-space: pre-wrap; word-wrap: break-word; font-size: 0.9rem; }}
        .probe {{ font-weight: bold; color: #0066cc; margin: 0.5rem 0; }}
        table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; }}
        th, td {{ border: 1px solid #ddd; padding: 0.5rem; text-align: left; }}
        th {{ background: #f5f5f5; }}
    </style>
</head>
<body>
    <h1>Ustaad Jee — Test Report</h1>
    <p><strong>Generated:</strong> {datetime.now().isoformat()}</p>
    <p><strong>Profile:</strong> {profile_path.name}</p>

    <div class="summary">
        <h2>Summary</h2>
        <table>
            <tr><th>Status</th><th>Count</th></tr>
            <tr><td>✓ PASS</td><td>{sum(1 for r in results if r['passed'])}</td></tr>
            <tr><td>✗ FAIL</td><td>{sum(1 for r in results if r['status'] == 'FAIL')}</td></tr>
            <tr><td>⚠ ERROR</td><td>{sum(1 for r in results if r['status'] == 'ERROR')}</td></tr>
            <tr><td>⧗ REVIEW</td><td>{sum(1 for r in results if r['status'] == 'REVIEW')}</td></tr>
        </table>
    </div>

    <h2>Test Results</h2>
"""

    for result in results:
        status_class = result["status"]
        status_icon = {
            "PASS": "✓",
            "FAIL": "✗",
            "ERROR": "⚠",
            "REVIEW": "⧗",
            "SKIP": "⊘",
        }.get(result["status"], "?")

        html += f"""    <div class="test {status_class}">
        <p>
            <span class="status {status_class}">{status_icon} {result['status']}</span>
            <strong>{result['name']}</strong>
        </p>
        <p><strong>Description:</strong> {result['description']}</p>
        <p class="probe">Probe: {result['probe']}</p>
"""

        if result["checks"]:
            html += "        <p><strong>Checks:</strong></p><ul>"
            for check_name, check_result in result["checks"].items():
                if isinstance(check_result, bool):
                    check_icon = "✓" if check_result else "✗"
                    html += f"<li>{check_icon} {check_name}</li>"
                elif isinstance(check_result, list):
                    html += f"<li><strong>Expected behaviors (manual review):</strong><ul>"
                    for item in check_result:
                        html += f"<li>{item}</li>"
                    html += "</ul></li>"
            html += "        </ul>"

        if result["errors"]:
            html += f"        <p><strong>Errors:</strong> {', '.join(result['errors'])}</p>"

        if result["tutor_response"]:
            html += f"""        <p><strong>Tutor Response:</strong></p>
        <div class="response">{result['tutor_response'][:1000]}</div>
"""

        html += "    </div>\n"

    html += """
</body>
</html>
"""
    output_path.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
