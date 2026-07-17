# اُستاد جی (Ustaad Jee) — AI Maths Tutor for Village Students

An AI tutor built for an NGO to teach **arithmetic to grade 3 village students**, in **Urdu**,
grounded in the **Sindh Textbook Board "Mathematics 2" (English medium)** textbook, and
customisable to any cultural context.

## Design requirements → where they are implemented

| Requirement | Implementation |
|---|---|
| Grade 3 village students | `tutor/SYSTEM_PROMPT.md` §2 — first-generation learners, oral/object-based learning, no homework needing adults/devices, short turns, attendance gaps assumed |
| Teaching via arithmetic tasks, step-by-step with logic | `tutor/SYSTEM_PROMPT.md` §3 (one micro-step per turn, logic of carry/borrow explained) + `tutor/teaching_methods.md` (the book's exact algorithms, with Urdu scripts) |
| Content based on the book (MATH II English) | `tutor/curriculum_map.md` — unit-by-unit map with the book's verbatim worked examples and hard scope limits (0–1000, tables 2/3/4/5/10, no remainders…) |
| Urdu medium | `tutor/SYSTEM_PROMPT.md` §1 — spoken Urdu, standard classroom terminology (جمع، تفریق، ضرب، تقسیم، اکائی، دہائی، سینکڑہ، پہاڑا), Roman-Urdu mirroring |
| Cultural customisation | `config/profiles/` — swappable YAML profiles fill `{{PLACEHOLDERS}}` in the prompt (names, objects, prices, places, festivals, norms). Default: rural Sindh. Copy `_template.yaml` for any other context |
| Accuracy & logic non-negotiable | `tutor/SYSTEM_PROMPT.md` §4 — compute-before-speak, second-method verification (inverse operations), never mis-grade an answer, book-only algorithms; probes in `tests/accuracy_checklist.md` |

## Repository layout

```
tutor/
  SYSTEM_PROMPT.md      # master system prompt (with {{PLACEHOLDERS}})
  curriculum_map.md     # book-grounded syllabus + scope limits
  teaching_methods.md   # the book's step-by-step algorithms, in Urdu
config/profiles/
  sindh_village.yaml    # default cultural profile
  _template.yaml        # blank profile for any other culture/region
app/
  tutor.py              # interactive CLI on the Claude API
tests/
  accuracy_checklist.md # manual test probes for accuracy/pedagogy/culture
```

## Running the tutor

```bash
pip install anthropic
export ANTHROPIC_API_KEY=sk-ant-...      # or authenticate with `ant auth login`
python app/tutor.py                       # default rural-Sindh profile
python app/tutor.py --profile config/profiles/my_region.yaml
```

The runner assembles `SYSTEM_PROMPT.md` + the chosen profile + `curriculum_map.md` +
`teaching_methods.md` into one system prompt (cached across turns), and runs a streaming,
multi-turn session on `claude-opus-4-8` with adaptive thinking — the thinking budget is what
lets the tutor silently verify every computation before speaking.

No API access? Substitute the placeholders by hand and paste the three `tutor/*.md` files as a
system prompt into any Claude interface — the tutor is fully defined by its prompt package.

## Adapting to a new cultural context

1. Copy `config/profiles/_template.yaml` → `config/profiles/<context>.yaml`.
2. Fill every key: local child names, counting objects, realistic prices in the local currency,
   places, festivals, and social norms (forms of address, faith sensitivities, equity notes).
3. Run with `--profile`. Only the surface of the stories changes — the curriculum, the Urdu
   medium, and the step-by-step method stay fixed.

## A note on sources

The curriculum map is grounded in the user-supplied PDF of the book. Units 1–2 (numbers, place
value, fractions, addition, subtraction, multiplication tables) were extracted verbatim,
including the book's worked examples. The final pages (division and Units 3–5) could not be
machine-extracted; those short sections are reconstructed from the book's confirmed table of
contents and the official Sindh curriculum SLOs, and are conservatively scoped — this is flagged
inside `curriculum_map.md` so it can be verified against the physical book.
