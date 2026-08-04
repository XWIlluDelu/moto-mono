---
purpose: Maple Mono NF CN is a direct visual-comparison input for one-cell terminal symbol decisions, never the width-policy authority or an automatic patch list.
---

# Maple comparison method

The recorded Maple Mono NF CN reference is identified in
`research/maple-alignment.md` by SHA-256 and name-table values, without binding
the project to a local font path. `tools/audit_maple_alignment.py` accepts an
explicit `--maple-font` path and writes the comparison report from the same
`tools/symbol_policy.py` decision table used by the builder.

The comparison measures **ink**, not advance. Maple's 600-unit cell is scaled
to Noto's 500-unit cell before its ink can be compared with the unpatched Noto
and resulting MOTO drawings. A one-cell Maple drawing is evidence that a
one-cell terminal form is plausible; it does not choose the width policy, Noto
source outline, transform, or acceptance threshold. Missing Maple coverage and
Maple's own controlled overhangs are likewise not automatic decisions.

Every new form still needs a Ghostty-policy decision, a named source and
gometry strategy in `symbol_policy.py`, structural verification, HarfBuzz
checks, and rendered-grid review.
