# Northstar

## Mission

Maintain a reproducible, terminal-oriented derivative of Noto Sans Mono CJK SC
that keeps CJK wide characters and punctuation intact while making selected
Unicode characters visually and metrically compatible with Ghostty's terminal
cell policy.

## Success criteria

- The active release is reproducible from retained Noto inputs and build code.
- Every changed code point has an explicit width policy, source geometry, and
  rendered-grid acceptance check.
- Curly quotes remain a one-cell terminal solution with the approved optical
  placement for the opening single quote.
- Any future non-quote change follows a documented Maple comparison and does
  not silently broaden into a general symbol redesign.

## Hard constraints

- Do not overwrite package-managed Noto fonts or modify Ghostty to compensate
  for a font metric change.
- Preserve two-cell Chinese ideographs and explicitly full-width/wide Chinese
  punctuation unless a separate documented decision changes that policy.
- Do not bulk-modify audit candidates; a code point enters a patch only after a
  deliberate one-cell/two-cell policy decision and glyph-level review.
- Keep source inputs, licensing, build scripts, generated artifacts, and
  experimental history in this project.
