# Symbol and whole-font grid evidence

These cell-grid renders were produced from the `.8` release by
`tools/render_cell_grid.py`. Each character starts at the origin of the cell run
assigned by the pinned Ghostty width model; ink outside that run is red.
`SHA256SUMS` identifies the exact images.

| Render | Fork | Comparison |
|---|---|---|
| `symbol-policy-grid.png` | `.8` Regular: 0 overflowing | Maple: 10, Noto source: 66 |
| `terminal-lines.png` | Regular: 0, Bold: 3 | quote-only `.7`: 34, Noto source: 37 |
| `connector-and-logic.png` | `.8`: 0 | Maple: 3 |
| `whole-font-contract.png` | Regular: 0, Bold: 0 | Maple: 12 |

- `symbol-policy-grid.png` covers all 68 reviewed code points. `※` is now a
  reviewed one-cell form rather than the old deliberate deferral. Maple does
  not cover nine entries and allows controlled overhang on arrows and shapes;
  the unpatched Noto source still carries two-cell drawings for most entries.
- `terminal-lines.png` uses mixed Chinese, Latin, punctuation, units, logic, and
  set notation. The three Bold red hits are the inherited 13-unit `”` optical
  overhang twice and Noto's 12-unit Bold `w` overhang once. Both remain within
  the whole-font verifier's small reviewed tolerance and do not alter advance.
- `connector-and-logic.png` confirms that `中——文` forms a continuous rule while
  `a—b`, logical operators, marks, and dot leaders stay on the grid.
- `whole-font-contract.png` exercises Latin-1, accented Latin, Greek, Cyrillic,
  Roman numerals, Hangul, CJK, full-width Latin, `※`, `⋯`, and two-/three-em
  dashes. It is the visual witness for the coverage that moved from proportional
  Noto metrics onto the 0/1/2-cell contract.

The images are visual evidence, not the metric authority. The repeatable
structural, FreeType, HarfBuzz, cmap/UVS, metadata, and language checks live in
`tools/verify_terminal_symbols.py`.
