---
purpose: The terminal curly-quote mismatch, its settled Noto pwid-based repair, and the evidence preventing a return to full-width quote metrics.
---

# Quote investigation

## Problem

Noto Sans Mono CJK SC uses full-width Simplified-Chinese default glyphs for
U+2018/U+2019/U+201C/U+201D. Ghostty's Unicode terminal policy allocates those
East Asian Width Ambiguous characters one cell. An opening curly quote places
its visible ink toward the right half of its two-cell glyph, so a one-cell
terminal allocation visibly overlaps the following character.

## Settled solution

Noto already includes `pwid` alternates for all four quotes. The quote-only
build maps the default code points to those alternates, makes their advances
exactly one Noto ASCII cell (500 font units), and moves U+2018 by 197 units to
the optical position of the right component of narrow U+201C. This preserves
stock Ghostty's Unicode-width policy while aligning the font metric and ink with
one cell.

## Evidence

- Noto Mono SC: ASCII cell is 500 units; ideographs and explicit CJK punctuation
  use 1000 units.
- Maple Mono NF CN uses a one-cell strategy for curly quotes, confirming this
  is a viable terminal-font policy.
- Browser behavior that contextually compresses a full-width opening quote is a
  separate OpenType/layout issue; it is not the terminal cell mismatch.

## Continuation boundary

Treat quote-only output as the verified reference point. Punctuation and symbol
work should start from a separate one-cell/two-cell decision and only then
propose geometry for a separate preview.
