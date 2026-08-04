#!/usr/bin/env python3
"""Authoritative one-cell terminal policy for the MOTO MONO SC fork.

Every code point listed here has the same defect: Ghostty allocates it one
terminal cell (see `research/width-mismatches.md`) while Noto Sans Mono CJK SC
draws it on a two-cell CJK body. Each entry records the deliberate decision for
one code point: which Noto outline supplies the shape, and how that outline is
brought into one cell.

Nothing is derived automatically from the width-mismatch inventory. Maple Mono
NF CN is the comparison reference recorded in `research/maple-alignment.md`; it
is evidence for a one-cell design, never an instruction. Code points outside
this table keep Noto's two-cell behaviour, including the wide CJK punctuation
that shares an outline with several entries below.

Strategies
----------
`fit`      Scale the source outline uniformly until its ink fits the cell, then
           centre it. Used where horizontal compression would distort a shape
           that must stay proportional.
`compress` Scale the source outline horizontally only, then centre it. Used for
           shapes built from horizontal strokes: compression narrows the drawing
           without thinning those strokes or lowering the symbol's height.
`place`    Copy the source outline verbatim at an explicit offset. Used for the
           approved curly-quote geometry, whose placement is optical rather than
           derived from the ink box.
`dots`     Rebuild the glyph from copies of the face's ASCII period, evenly
           spread across the cell. Noto's dot leaders are midline CJK forms that
           do not survive narrowing; a terminal wants baseline dots.

A `source` of `None` means the code point's own default Noto glyph. `U+XXXX`
means the glyph this face maps that code point to. `cidNNNNN` names a Noto glyph
directly, which is how the unencoded proportional Latin forms Noto already
contains are reached.

Admission
---------
A code point is admitted when its Noto ink leaves the single cell Ghostty
allocates *and* it either occurs in ordinary terminal text -- prose, logs, code,
command output -- or belongs to a family already admitted, so no family is split
across two width policies. Deliberate exclusions are recorded in `DEFERRED`.
"""
from __future__ import annotations

from dataclasses import dataclass

# Clearance kept on each side of the cell when an outline has to be scaled.
# Symbols legitimately fill more of a cell than letters do -- Maple draws
# `⇒` edge to edge -- so this is a guard against touching neighbours, not a
# typographic sidebearing. A connector overrides it to zero; see `—`.
MARGIN = 20

QUOTES = (0x2018, 0x2019, 0x201C, 0x201D)

# The opening single quote is the left component of Noto's narrow opening double
# quote; its matching right component sits 197 units further right. Placing the
# single quote there keeps it optically beside the quoted content.
OPENING_SINGLE_QUOTE_OFFSET = 197

# `place` keeps the approved quote-only optical placement rather than centring
# ink in the cell, so it does not guarantee containment. Bold `”` already
# overhangs its cell by 13 units in the approved quote-only artifact; the fork
# inherits that drawing unchanged. Every other strategy centres measured ink and
# must stay strictly inside the cell.
PLACED_OVERHANG_LIMIT = 13


@dataclass(frozen=True)
class Narrow:
    """One deliberate one-cell decision."""

    codepoint: int
    group: str
    strategy: str
    source: str | None = None
    count: int = 0
    offset: int = 0
    centred: bool = False
    margin: int = MARGIN
    note: str = ""


POLICY: tuple[Narrow, ...] = (
    # -- Curly quotes ----------------------------------------------------
    # Carried over unchanged from the verified quote-only reference build.
    Narrow(0x2018, "Curly quotes", "place", offset=OPENING_SINGLE_QUOTE_OFFSET,
           note="Noto pwid alternate, moved to the right-hand optical position."),
    Narrow(0x2019, "Curly quotes", "place",
           note="Noto pwid alternate at its own placement."),
    Narrow(0x201C, "Curly quotes", "place",
           note="Noto pwid alternate at its own placement."),
    Narrow(0x201D, "Curly quotes", "place",
           note="Noto pwid alternate at its own placement."),

    # -- Frequent punctuation --------------------------------------------
    # `·`, `•` and `‧` share Noto SC's wide middle dot with `・` (U+30FB), which
    # is East Asian Wide and must stay two cells. They are therefore given the
    # proportional Latin dots Noto already carries but leaves unencoded in SC.
    Narrow(0x00B7, "Frequent punctuation", "fit", source="cid00117",
           note="Noto's proportional middle dot; the SC default is shared with 「・」."),
    Narrow(0x2027, "Frequent punctuation", "fit", source="cid00117",
           note="Hyphenation point takes the same dot, as in Maple."),
    Narrow(0x2022, "Frequent punctuation", "fit", source="cid00733",
           note="Noto's proportional bullet, unencoded in the SC cmap."),
    Narrow(0x2010, "Frequent punctuation", "fit", source="U+002D",
           note="The face's own ASCII hyphen is the expected terminal hyphen."),
    Narrow(0x2025, "Frequent punctuation", "dots", count=2,
           note="Baseline two-dot leader; Noto's is a midline CJK form."),
    Narrow(0x2026, "Frequent punctuation", "dots", count=3,
           note="Baseline ellipsis, as in Maple; Noto's is a midline CJK form."),
    # A dash is a connector: spanning the whole cell lets `——` join into the
    # continuous rule Chinese typography expects. Maple overhangs its cell to
    # get the same effect; a full-cell span reaches it without overhang. `–`
    # and `‒` need no entry -- their ink is already inside one cell.
    Narrow(0x2014, "Frequent punctuation", "compress", margin=0,
           note="Full-cell rule so consecutive em dashes join."),

    # -- Signs and units -------------------------------------------------
    Narrow(0x00B1, "Signs and units", "fit", centred=True,
           note="Kept proportional: a compressed plus-minus reads as a different sign."),
    Narrow(0x00D7, "Signs and units", "fit", centred=True,
           note="Multiplication must stay square."),
    Narrow(0x00F7, "Signs and units", "fit", centred=True,
           note="Division must keep its dots round."),
    Narrow(0x2103, "Signs and units", "compress",
           note="Compound letterform; compression keeps it at text height."),
    Narrow(0x2109, "Signs and units", "compress",
           note="Compound letterform; compression keeps it at text height."),

    # -- Text marks ------------------------------------------------------
    Narrow(0x00A7, "Text marks", "fit", note="Ink already near one cell."),
    Narrow(0x00B6, "Text marks", "fit", note="Ink already near one cell."),
    Narrow(0x2016, "Text marks", "fit", note="Ink already well inside one cell."),
    Narrow(0x2020, "Text marks", "fit", note="Ink already near one cell."),
    Narrow(0x2021, "Text marks", "fit", note="Ink already near one cell."),
    Narrow(0x2030, "Text marks", "compress",
           note="Compound digit form; compression keeps it on the baseline."),
    Narrow(0x203B, "Text marks", "fit", centred=True,
           note="Terminal fork prioritizes Ghostty's one-cell allocation; uniform fit preserves the reference mark's symmetry."),
    Narrow(0x2713, "Text marks", "fit",
           note="Ubiquitous in command output; Noto has no `✗` counterpart to match."),

    # -- Arrows ----------------------------------------------------------
    # Horizontal arrows are shafts with heads: compression shortens the shaft
    # and keeps its thickness, which is how Maple draws its one-cell arrows.
    Narrow(0x2190, "Arrows", "compress", note="Shaft thickness is vertical."),
    Narrow(0x2192, "Arrows", "compress", note="Shaft thickness is vertical."),
    Narrow(0x2194, "Arrows", "compress", note="Shaft thickness is vertical."),
    Narrow(0x21D0, "Arrows", "compress", note="Shaft thickness is vertical."),
    Narrow(0x21D2, "Arrows", "compress", note="Shaft thickness is vertical."),
    Narrow(0x21D4, "Arrows", "compress", note="Shaft thickness is vertical."),
    Narrow(0x2191, "Arrows", "fit", note="Vertical arrow ink already fits one cell."),
    Narrow(0x2193, "Arrows", "fit", note="Vertical arrow ink already fits one cell."),
    Narrow(0x2195, "Arrows", "fit", note="Vertical arrow ink already fits one cell."),

    # -- Mathematics -----------------------------------------------------
    # Relational and set operators are stacks of horizontal strokes, so they
    # compress without losing weight. Maple has no `≡`, `≪`, `≫`, `∠` or `∝`;
    # they are included so their families do not split across two width policies.
    Narrow(0x2248, "Mathematics", "compress", note="Relational stroke stack."),
    Narrow(0x2260, "Mathematics", "compress", note="Relational stroke stack."),
    Narrow(0x2261, "Mathematics", "compress",
           note="Maple has no `≡`; kept with its relational family."),
    Narrow(0x2264, "Mathematics", "fit", centred=True,
           note="Compressing an angle bracket steepens it into a chevron."),
    Narrow(0x2265, "Mathematics", "fit", centred=True,
           note="Compressing an angle bracket steepens it into a chevron."),
    Narrow(0x226A, "Mathematics", "fit", centred=True,
           note="Maple has no `≪`; kept proportional with `≤`."),
    Narrow(0x226B, "Mathematics", "fit", centred=True,
           note="Maple has no `≫`; kept proportional with `≥`."),
    Narrow(0x2208, "Mathematics", "compress", note="Set operator."),
    Narrow(0x2282, "Mathematics", "compress", note="Set operator."),
    Narrow(0x2283, "Mathematics", "compress", note="Set operator."),
    Narrow(0x2229, "Mathematics", "compress", note="Set operator."),
    Narrow(0x222A, "Mathematics", "compress", note="Set operator."),
    Narrow(0x2200, "Mathematics", "compress", note="Quantifier letterform."),
    Narrow(0x2203, "Mathematics", "compress", note="Quantifier letterform."),
    Narrow(0x2220, "Mathematics", "compress",
           note="Maple has no `∠`; kept with the operators it appears beside."),
    Narrow(0x2211, "Mathematics", "compress", note="Baseline-sitting operator."),
    Narrow(0x222B, "Mathematics", "compress", note="Ink already fits one cell."),
    Narrow(0x221A, "Mathematics", "compress", note="Baseline-sitting radical."),
    Narrow(0x221E, "Mathematics", "compress",
           note="Uniform fit leaves it below x-height; compression matches Maple's proportions."),
    Narrow(0x2227, "Mathematics", "fit", centred=True,
           note="Compressing a chevron steepens it, as with `≤`."),
    Narrow(0x2228, "Mathematics", "fit", centred=True,
           note="Compressing a chevron steepens it, as with `≥`."),
    Narrow(0x00AC, "Mathematics", "compress",
           note="Logical negation joins `∧` and `∨`; only its centring changes."),
    Narrow(0x2234, "Mathematics", "fit", centred=True,
           note="Uniform fit keeps the three dots round."),
    Narrow(0x2235, "Mathematics", "fit", centred=True,
           note="Uniform fit keeps the three dots round."),
    Narrow(0x221D, "Mathematics", "compress",
           note="Maple has no `∝`; same loop construction as `∞`, so it keeps its height."),

    # -- Geometric shapes ------------------------------------------------
    # East Asian Width Ambiguous like the rest of this table, and Maple gives
    # every one of them a one-cell drawing. They are all shapes whose
    # proportions carry their identity and which sit on an optical centre
    # rather than the baseline, so they scale uniformly about their ink centre.
    Narrow(0x25CF, "Geometric shapes", "fit", centred=True, note="A circle must stay round."),
    Narrow(0x25CB, "Geometric shapes", "fit", centred=True, note="A circle must stay round."),
    Narrow(0x25A0, "Geometric shapes", "fit", centred=True, note="A square must stay square."),
    Narrow(0x25A1, "Geometric shapes", "fit", centred=True, note="A square must stay square."),
    Narrow(0x25B2, "Geometric shapes", "fit", centred=True, note="Triangle proportions carry the shape."),
    Narrow(0x25B3, "Geometric shapes", "fit", centred=True, note="Triangle proportions carry the shape."),
    Narrow(0x25C6, "Geometric shapes", "fit", centred=True, note="Diamond proportions carry the shape."),
    Narrow(0x25C7, "Geometric shapes", "fit", centred=True, note="Diamond proportions carry the shape."),
    Narrow(0x2605, "Geometric shapes", "fit", centred=True,
           note="Maple has no `★`; kept with the block so it does not split."),
    Narrow(0x2606, "Geometric shapes", "fit", centred=True,
           note="Maple has no `☆`; kept with the block so it does not split."),
)

BY_CODEPOINT = {entry.codepoint: entry for entry in POLICY}
assert len(BY_CODEPOINT) == len(POLICY), "duplicate code point in POLICY"

GROUPS = tuple(dict.fromkeys(entry.group for entry in POLICY))

# Every reviewed width conflict is resolved in the terminal default. The empty
# tuple remains part of the policy API so reports can state the absence of known
# deferrals explicitly.
DEFERRED: tuple[tuple[int, str], ...] = ()
assert BY_CODEPOINT.keys().isdisjoint(dict(DEFERRED)), "code point both patched and deferred"

# Code points that must keep Noto's two-cell CJK behaviour. `・` shares a source
# outline with `·`, `•` and `‧`; those three receive private one-cell forms.
# `｀` shares its outline with `‵`, which receives an independent one-cell form
# when the whole-font width contract splits shared mappings.
PROTECTED_WIDE = (0x4E2D, 0x3002, 0xFF0C, 0xFF1A, 0x300C, 0x300D, 0x30FB, 0xFF40)
