---
purpose: The active 0.800 terminal-font contract assigns every horizontal glyph a Ghostty-pinned zero-, one-, or two-cell advance while preserving Noto coverage and protected CJK-wide forms.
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

Produce a horizontal terminal family whose glyph metrics and shaping agree with
Ghostty 1.3.1's pinned Unicode 17 scalar-width policy.

## Checks

- Every horizontal advance is exactly 0, 500, or 1000 units; default cmap and
  retained variation mappings resolve to their policy-assigned tier.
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
  metadata, and output identity for both faces.

## Non-goals

- Vertical `vert`/`vrt2` layout is inherited from Noto and is not normalized.
- The font does not provide unsupported emoji; system fallback owns those.
- The contract does not make Maple Mono or a host Unicode implementation an
  authority for terminal cell allocation.
