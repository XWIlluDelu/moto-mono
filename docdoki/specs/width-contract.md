---
purpose: The active 1.0.0 terminal-font contract assigns every horizontal glyph a Ghostty-pinned 0-, 1-, or 2-cell advance, normalizes covered FE0E/FE0F sequences and Latin combining marks, and preserves Noto coverage and anchored script behavior.
covers:
  - tools/build_terminal_symbols.py
  - tools/symbol_policy.py
  - tools/width_contract.py
  - tools/verify_terminal_symbols.py
  - tools/render_cell_grid.py
  - research/audit_width_mismatches.py
  - research/ghostty-v1.3.1-width-policy/**
  - artifacts/terminal-symbols/**
  - evidence/**
---

# Width contract

## Goal

Produce a horizontal terminal family whose glyph metrics, covered variation
sequences, and combining-mark ink placement agree with Ghostty 1.3.1's pinned
Unicode 17 width policy without damaging existing anchored script combinations.

## Checks

- Every horizontal OpenType `hmtx` advance is exactly 0, 500, or 1000 units
  (CFF1 charstring widths can differ in PostScript contexts); default cmap and
  retained variation mappings resolve to their policy-assigned tier.
- Covered Unicode 17 emoji variation bases (65 total) map `U+FE0E` to one
  500-unit cell (including all 10 default-wide bases via private fitted slots)
  and `U+FE0F` to two 1000-unit cells (including all 55 default-narrow bases),
  while bare bases retain their scalar width and all upstream Noto UVS entries
  remain intact.
- Covered Latin combining diacritical marks (`U+0300`, `U+0301`, `U+0304`,
  `U+0307`, `U+030C`) keep 0 advance and position their ink centered above both
  short lowercase (`m`, `x`) and tall uppercase/ascender cased bases (`M`, `H`,
  `h`, `f`, etc.) without overlapping base strokes, touching the next letter, or
  clipping `hhea.ascent`, while all 257 previously attached Bopomofo pairs
  retain identical positioned ink against untouched Noto source.
- The builder splits source glyphs shared by incompatible target widths into
  slots unreachable from any source cmap, GSUB, GPOS, or GDEF structure.
- `tools/symbol_policy.py` is the sole decision table for reviewed one-cell
  drawings. It records their source and geometry strategy; code points cannot
  enter the patch by appearing in a screening report alone.
- Horizontal width-changing features are no-ops. Ordinary ligatures, mark
  attachment, language behavior, and inherited vertical features remain outside
  that intervention unless they would violate terminal-cell conservation.
- `tools/verify_terminal_symbols.py` independently checks source preservation,
  policy inputs, structure, metrics, FreeType geometry, HarfBuzz shaping,
  positioned and rasterized combining-mark ink (including anchored Bopomofo
  bases), metadata, and output identity for both faces.

## Non-goals

- Vertical `vert`/`vrt2` layout is inherited from Noto and is not normalized.
- The font does not provide unsupported emoji; system fallback owns those.
- General multi-scalar grapheme cluster ligatures (such as uncomposed double
  Hangul Choseong `ᄀᄀ`) are outside this contract; sequence normalization is
  scoped to covered `U+FE0E`/`U+FE0F` variation pairs and existing Noto shaping.
- The contract does not make Maple Mono or a host Unicode implementation an
  authority for terminal cell allocation.
