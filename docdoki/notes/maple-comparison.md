---
purpose: Direct Maple Mono NF CN coverage and advance evidence, plus the method for converting that evidence into deliberate Noto terminal policy.
---

# Maple comparison method

## Direct reference

The inspected Maple reference was `Maple Mono NF CN` version 7.900. Its ASCII
cell advance was 600 font units, against Noto Mono CJK SC's 500, so any width
read from Maple must be scaled by 500/600 before it can be compared. The
generated comparison report records its font SHA-256 and name-table identity
without preserving a local path. Run `tools/audit_maple_alignment.py` with an
explicit `--maple-font` input to regenerate it.

The report compares **ink**, not advance. An advance says only how far the pen
moves; whether a drawing survives being narrowed is a question about its ink,
and the report puts Noto's source ink, the fork's resulting ink, and Maple's
normalized ink in the same row so the three can be read together. Its candidate
list is `tools/symbol_policy.py`, so the comparison and the build can never
describe different sets.

## Observed policy evidence

Maple supplies one-cell drawings for most of the reviewed set, including
`± × ÷`, the arrows, the relational and set operators, `℃ ℉`, `‖ † ‡ ‰`,
`§ ¶`, `✓`, and the whole geometric-shapes block `● ○ ■ □ ▲ △ ◆ ◇`. It does
not cover `‥`, `≡`, `≪`, `≫`, `∠`, `∝`, `★`, `☆` or `※`.

Maple's own drawings are not uniformly inside its cell: `—`, `‰`, `↔`, `⇔`,
`∫` and six of the geometric shapes cross it. Maple treats a dash and a double
arrow as connectors that should touch their neighbours. The fork reaches the
same effect for `—` by scaling its ink to exactly one cell, which makes `——`
join without overhanging.

## How to use this evidence

A Maple one-cell glyph supports considering a corresponding Noto one-cell
terminal form. It does not choose the Noto geometry: inspect Noto's usable
outline sources, choose the desired scale and translation, and test that its
ink remains within the allocated cell.

Maple's absence is not a reason to keep a code point two-cell. Six patched code
points have no Maple counterpart, and each is patched so its family does not
split across two width policies -- `≡` with the other relations, `≪ ≫` with
`≤ ≥`, `∠` and `∝` with the operators they appear beside, `★ ☆` with the
geometric shapes. What Maple's absence does rule out is inheriting whichever
system fallback happens to render first.

## Prior experiment

The earlier v2/v3 punctuation experiments narrowed `· ‐ • ‥ … ‧`. They are
preserved under `history/` as evidence and implementation material, but are not
part of the verified quote-only reference. v3 can be reconstructed and shape-checked
with `tools/verify_experimental_v3.py`; v2 can reconstruct its manifest bytes
but has no retained visual-review evidence. In particular, the ellipsis
experiment showed that cmap/hmtx changes alone are insufficient when OpenType
substitutions can replace a glyph during Latin shaping.
