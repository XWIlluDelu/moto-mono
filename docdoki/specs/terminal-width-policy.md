---
purpose: Decision framework for aligning selected Noto glyph advances and outlines with Ghostty terminal cells, informed by direct Maple Mono NF CN comparison.
covers:
  - tools/audit_maple_alignment.py
  - research/**
  - history/**
---

# Terminal width policy

## Goal

Classify each considered character as a deliberate one-cell or two-cell terminal
form before any Noto glyph transformation is implemented.

## Checks

- A candidate is evaluated against Ghostty's terminal allocation, the active
  Noto glyph's advance and ink bounds, and direct Maple Mono NF CN coverage and
  advance when Maple covers it. The retained audit replays the hashed Ghostty
  v1.3.1/uucode 0.2.0/Unicode 17 inputs under
  `research/ghostty-v1.3.1-width-policy/`.
- Maple one-cell coverage is evidence for considering a narrow terminal form;
  it is not an automatic patch instruction.
- Maple absence or a Maple two-cell form leaves the policy unresolved rather
  than relying on system fallback as an implicit decision.
- A one-cell candidate needs a named source outline and explicit scale/
  translation parameters before it enters a build variant.
- A candidate remains two-cell when its CJK-wide/typographic meaning is chosen
  over strict single-cell terminal compatibility.

## Non-goals

- The width-mismatch inventory is not a bulk transformation list.
- This policy does not require every Unicode character to match Maple.
