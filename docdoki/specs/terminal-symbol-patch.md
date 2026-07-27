---
purpose: MOTO MONO SC terminal fork whose one-cell symbol policy is a reviewed per-code-point decision table, applied through private glyph slots so no shared outline is edited and no shaping can undo it.
covers:
  - tools/symbol_policy.py
  - tools/build_terminal_symbols.py
  - tools/verify_terminal_symbols.py
  - tools/render_cell_grid.py
  - artifacts/terminal-symbols/**
  - evidence/symbol-grid/**
---

# Terminal symbol patch

## Goal

Give every code point whose Noto drawing crosses the single cell Ghostty
allocates it a one-cell form, without editing any shared outline and without a
shaping configuration being able to restore the two-cell drawing.

## Decision table

- `tools/symbol_policy.py` is the only list of patched code points. The build,
  the verifier, and the Maple comparison all read it, so no tool can act on a
  code point the table does not name.
- Each entry names one of four transforms: `place` copies an approved outline at
  an explicit offset, `fit` scales uniformly to the cell, `compress` scales
  horizontally only so horizontal strokes keep their weight, and `dots` rebuilds
  a leader from the face's own ASCII period.
- A code point is admitted when its ink leaves the allocated cell **and** it
  occurs in ordinary terminal text or belongs to a family already admitted.
  `DEFERRED` records code points that meet the geometric test and stay two-cell
  anyway, with the reason.
- `PROTECTED_WIDE` names the code points that must keep Noto's two-cell CJK
  drawing. Two of them share a source outline with a patched entry: `・`
  (U+30FB) with `·`, `•` and `‧`, and `⋯` (U+22EF) with `…`. `｀` (U+FF40)
  shares its outline with the unpatched `‵`, and stands as the witness for the
  day that changes.

## Private glyph slots

- Every patched code point is given an outline slot that no cmap subtable and no
  GSUB, GPOS or GDEF structure in the source face references. `private_slots`
  computes that set and excludes the outlines the policy reads from.
- This is what makes the three properties above structural rather than tested:
  a shared outline is never written, an unreferenced glyph cannot be substituted
  or repositioned by any feature or language, and the glyph count is unchanged,
  which matters because this CFF is already at the 65,535-glyph format maximum.
- The pool is 859 slots for 67 patched code points, so slot choice is not tight,
  but it is exact: a slot the reachability walk wrongly believes is free is a
  glyph some other code point can still be substituted into, and writing a narrow
  symbol there silently narrows that code point. `layout_glyphs` therefore walks
  the layout tables generically instead of lookup type by lookup type. Noto's
  `locl` lives in extension lookups, whose real subtable hangs off `ExtSubTable`;
  a walk that enumerates the structures it expects misses whatever it does not
  enumerate, and reports a pool that is mostly reachable glyphs.

## Checks

`tools/verify_terminal_symbols.py` re-establishes the contract on the saved
artifact using implementations independent of the builder:

- FreeType reports one cell of advance and ink inside that cell for every
  patched code point, two cells for `PROTECTED_WIDE` and for `DEFERRED`. Only
  `place` entries may overhang, bounded by `PLACED_OVERHANG_LIMIT`.
- The unpatched Noto source face witnesses that glyph order is unchanged, that
  cmap coverage is unchanged, that the set of code points whose advance changed
  is exactly the set the policy names, and that the set of rewritten charstrings
  is exactly the destination slots. The last one is what `・` and `⋯` rest on.
- The destination slots are disjoint from everything the source face can select
  or substitute. This is checked structurally rather than inferred from shaping,
  because a slot can be the output of a lookup no default feature reaches.
- HarfBuzz shapes the entire source cmap through both faces in six languages and
  the two runs must agree glyph for glyph on every code point the policy does not
  name. This is the independent witness for the slot pool being correct: a slot
  that is really some other code point's `locl` form appears here as that code
  point changing shape. Checking only the patched 67 cannot reveal it.
- HarfBuzz shapes every patched code point standalone and in CJK and Latin
  context, across six languages, with each of `locl`, `pwid`, `fwid`, `hwid`,
  `twid`, `qwid`, `aalt`, `dlig` and `ccmp` forced on; the advance stays one
  cell in every combination.
- For text drawn from the code points this fork owns, HarfBuzz's total advance
  equals Ghostty's cell allocation times the cell width. This is the defect
  stated as a measurement.
- `令和` still forms the era sign under `dlig:1` and does not under `dlig:0`,
  keeping the ligature question separate from the width question.

`tools/render_cell_grid.py` is the rendered witness: it places each character at
the origin of its allocated cell run and draws escaping ink in red. Retained
output and its counts are in `evidence/symbol-grid/`.

## Non-goals

- The fork does not change Ghostty's width model, and it does not narrow
  ideographs or explicitly full-width CJK punctuation.
- The width-mismatch inventory in `research/width-mismatches.md` remains a
  screening list. Entering it is not sufficient for a code point to be patched.
