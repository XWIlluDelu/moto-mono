---
purpose: The durable engineering rationale for release 0.800: a pinned terminal-width model, unreachable private glyph slots, geometry policy, and independent verification make the whole-font contract safe to evolve.
---

# Whole-font horizontal width contract

The 500-unit ASCII cell is the authority for MOTO MONO SC 0.800. Every
horizontal glyph advance is exactly 0, 500, or 1000 units, representing
zero, one, or two Ghostty terminal cells. The scalar classification reproduces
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
fitted only when needed. The builder retains cmap and variation-sequence
coverage, adds text/emoji presentation mappings for covered bases, disables
horizontal width-changing features, and removes default ligatures that consume
a nonconserving cell count.

## Evidence

The verifier and builder are deliberately independent. The verifier compares the
saved fonts with untouched Noto inputs and pinned policy data, then checks
structure, all metrics, FreeType ink bounds, HarfBuzz scalar/variation/cluster
shaping, metadata, feature behavior, and language behavior. The render tool
provides the complementary visual witness: it draws every character at the
policy-assigned cell origin and marks escaping ink in red. See
`evidence/symbol-grid/` and `tools/verify_terminal_symbols.py`.

## Boundary

This contract applies to horizontal terminal use. Inherited vertical features
and fallback emoji are not normalized. A rare automatically fitted symbol may
be improved only from concrete rendered evidence; no character joins the
reviewed policy solely because an audit lists a metric mismatch.
