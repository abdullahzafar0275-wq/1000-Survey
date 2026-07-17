#!/usr/bin/env python3
"""Ustaad Jee — CLI runner for the NGO maths tutor.

Assembles the system prompt (master prompt + cultural profile + curriculum + methods)
and runs an interactive Urdu tutoring session on the Claude API.

Usage:
    export ANTHROPIC_API_KEY=...        # or `ant auth login`
    python app/tutor.py                 # default rural-Sindh profile
    python app/tutor.py --profile config/profiles/your_profile.yaml
"""

import argparse
import re
import sys
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parent.parent
MODEL = "claude-opus-4-8"
MAX_TOKENS = 2048  # tutor turns are deliberately short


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


def main() -> None:
    parser = argparse.ArgumentParser(description="Ustaad Jee — Urdu maths tutor")
    parser.add_argument(
        "--profile",
        type=Path,
        default=ROOT / "config" / "profiles" / "sindh_village.yaml",
        help="cultural profile YAML (default: rural Sindh)",
    )
    args = parser.parse_args()

    system_prompt = build_system_prompt(args.profile)
    client = anthropic.Anthropic()
    messages: list[dict] = []

    print("اُستاد جی حاضر ہیں۔ (Type your message; Ctrl-D or 'exit' to quit.)\n")
    # The tutor opens the session itself, per its prompt.
    messages.append({"role": "user", "content": "سلام! سبق شروع کریں۔"})

    while True:
        with client.messages.stream(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            thinking={"type": "adaptive"},
            # Stable prefix cached across turns; conversation grows after it.
            system=[{
                "type": "text",
                "text": system_prompt,
                "cache_control": {"type": "ephemeral"},
            }],
            messages=messages,
        ) as stream:
            for text in stream.text_stream:
                print(text, end="", flush=True)
            reply = stream.get_final_message()
        print("\n")
        # Preserve full content blocks (incl. thinking) for the multi-turn replay rules.
        messages.append({"role": "assistant", "content": reply.content})

        try:
            user = input("> ").strip()
        except EOFError:
            print()
            break
        if user.lower() in {"exit", "quit"}:
            break
        if not user:
            continue
        messages.append({"role": "user", "content": user})


if __name__ == "__main__":
    main()
