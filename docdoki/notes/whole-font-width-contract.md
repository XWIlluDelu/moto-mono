---
purpose: "The durable engineering rationale for release 1.0.0: a pinned terminal-width model, unreachable private glyph slots, geometry policy, FE0E/FE0F variation symmetry, combining-mark placement, and independent verification."
---

# Whole-font horizontal width contract

The 500-unit ASCII cell is the authority for MOTO MONO SC 1.0.0. Every
horizontal OpenType `hmtx` glyph advance is exactly 0, 500, or 1000 units,
representing zero, one, or two Ghostty terminal cells (CFF1 charstring widths
can differ in PostScript contexts). The scalar classification reproduces
Ghostty 1.3.1's generated width policy from retained uucode 0.2.0 and Unicode
17 inputs. It includes zero-in-grapheme behavior, emoji modifiers, Prepend,
`Mn`/`Me`, Hangul `V`/`T`, spacing marks, soft hyphen, regional indicators,
U+20E3, and Ghostty's two-cell clamp.

## Structural method

The builder maps each code point to the policy tier and splits source glyphs
when one Noto outline is shared by code points with incompatible widths. New
forms reuse only glyph slots that a generic walk proves unreachable from source
cmap tables (including format-14 UVS), GSUB, GPOS, and GDEF. The generic walk
matters: enumerating lookup types missed Noto's extension lookups in an earlier
approach, so a seemingly free slot could still be selected by language shaping.

`tools/symbol_policy.py` owns the reviewed one-cell forms. A transform is either
an explicit placement, proportional fit, horizontal compression, or a baseline
dot reconstruction. Other one-cell glyphs use conservative centring and are
fitted only when needed. The builder retains all upstream cmap and
variation-sequence coverage, adds symmetric `U+FE0E` (1-cell, including private
fitted clones for all 10 covered default-wide bases) and `U+FE0F` (2-cell,
including private clones for all 55 covered default-narrow bases) mappings for
covered Unicode 17 emoji variation bases, disables horizontal width-changing
features, and removes default ligatures that consume a nonconserving cell count.

Noto Sans Mono CJK SC inherits tall positive-X Bopomofo tone-mark outlines for
`U+0300`, `U+0301`, and `U+030C` (339–422u tall), positive-X `U+0307`, and
X=0-centered `U+0304`. To fix both short (`m`, `x`) and tall (`M`, `H`, `h`,
`f`, ...) Latin bases without clipping `hhea.ascent` (1160u) or altering the 257
attached Bopomofo pairs, the builder keeps Noto's original Bopomofo tone glyphs
untouched, maps `U+0300`, `U+0301`, and `U+030C` to three Latin-proportioned
private zero-advance slots (`0.68x` scale, centered at `-cell/2` above lowercase
x-height), restores the untouched Bopomofo tone glyphs after GPOS Lookup 1
bases via one compact `ccmp` contextual lookup, shifts `U+0304` and `U+0307`
horizontally (compensating `U+0307`'s GPOS Lookup 0 `MarkAnchor.X`), and adds
one shared `GPOS` `mark` lookup anchoring all five above marks over tall 1-cell
cased letters (`Lu`/`Ll`/`Lt`) at actual `base y_max + clearance` capped below
`hhea.ascent`.

## Evidence

The verifier and builder are deliberately independent. The verifier compares the
saved fonts with untouched Noto inputs and pinned policy data, then checks
structure, all `hmtx` metrics, FreeType ink bounds, HarfBuzz
scalar/variation/cluster shaping, HarfBuzz positioned ink across all 208
unprecomposed ASCII letter+mark pairs, 250 ppem FreeType (`alpha >= 128`)
non-overlap and non-clipping checks, exact invariance of all 257 attached
Bopomofo pairs, metadata, feature behavior, and language behavior. The render
tool provides the complementary visual witness in both scalar-grid and
`--shaped` HarfBuzz modes. See `evidence/symbol-grid/` and
`tools/verify_terminal_symbols.py`.

## Boundary

This contract applies to horizontal terminal use. Inherited vertical features,
fallback emoji, and general multi-scalar grapheme cluster ligatures (such as
uncomposed double Hangul Choseong `ᄀᄀ`) are outside this contract. A rare
automatically fitted symbol may be improved only from concrete rendered
evidence; no character joins the reviewed policy solely because an audit lists
a metric mismatch.
