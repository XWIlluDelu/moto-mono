# Symbol and whole-font grid evidence

These cell-grid renders were produced by `tools/render_cell_grid.py`. In the
scalar grid renders, each character starts at the origin of the cell run
assigned by the pinned Ghostty width model and ink outside that run is red.
In `marks-and-fe0e.png`, lines are shaped through HarfBuzz (`--shaped`) to
witness combining-mark placement, preserved Bopomofo anchors, and `U+FE0E` /
`U+FE0F` variation widths directly against the Noto source. `SHA256SUMS`
identifies the exact images.

| Render | Fork | Comparison |
|---|---|---|
| `marks-and-fe0e.png` | `1.0.0` Regular & Bold (HarfBuzz shaped) | Noto source |
| `symbol-policy-grid.png` | Regular: 0 overflowing | Maple: 10, Noto source: 66 |
| `terminal-lines.png` | Regular: 0, Bold: 3 | superseded quote-only build: 34, Noto source: 37 |
| `connector-and-logic.png` | Regular: 0 | Maple: 3 |
| `whole-font-contract.png` | Regular: 0, Bold: 0 | Maple: 12 |

- `marks-and-fe0e.png` witnesses the `1.0.0` fixes in both weights: Latin
  combining marks (`U+0300`, `U+0301`, `U+0304`, `U+0307`, `U+030C`) sit
  centered above both lowercase (`m̀ n x́ b`) and tall uppercase/ascender bases
  (`M̀ N H́ B h̀ n f́ b M̄ N Ḣ B M̌ N`) without overlapping letter strokes or
  clipping `hhea.ascent`, existing GPOS-anchored Bopomofo combinations
  (`ㄓ̀ ㄓ́ ㄓ̇ ㄓ̌ ㆴ̇`, all 257 pairs verified) stay invariant against Noto source,
  all 10 covered default-wide `U+FE0E` sequences fit cleanly in one cell, and
  `U+FE0F` keeps two cells.
- `symbol-policy-grid.png` covers all 68 reviewed one-cell code points (carried
  forward unchanged into `1.0.0`). Maple does not cover nine entries and allows
  controlled overhang on arrows and shapes; the unpatched Noto source carries
  two-cell drawings for most entries.
- `terminal-lines.png` uses mixed Chinese, Latin, punctuation, units, logic, and
  set notation. The three Bold red hits are the inherited 13-unit `”` optical
  overhang twice and Noto's 12-unit Bold `w` overhang once. Both remain within
  the verifier's reviewed tolerance and do not alter advance.
- `connector-and-logic.png` confirms that `中——文` forms a continuous rule while
  `a—b`, logical operators, marks, and dot leaders stay on the grid.
- `whole-font-contract.png` exercises Latin-1, accented Latin, Greek, Cyrillic,
  Roman numerals, Hangul, CJK, full-width Latin, `※`, `⋯`, and two-/three-em
  dashes across the 0/1/2-cell contract.

The images are visual evidence, not the metric authority. The repeatable
structural, FreeType, HarfBuzz, combining-mark ink, cmap/UVS, metadata, and
language checks live in `tools/verify_terminal_symbols.py`.
