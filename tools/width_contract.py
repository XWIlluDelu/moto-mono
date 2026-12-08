#!/usr/bin/env python3
"""Whole-font terminal width contract for MOTO MONO SC.

The contract is intentionally narrower than general text layout: it describes
horizontal terminal use under Ghostty's pinned Unicode width policy. Every
Unicode mapping is assigned zero, one, or two cells; every glyph advance is one
of those same tiers. The classification reproduces Ghostty's generated scalar
width, including zero-in-grapheme Mn/Me and Hangul V/T handling, spacing-mark
exceptions, soft hyphen, regional indicators, and the two-cell clamp.
"""
from __future__ import annotations

from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import sys

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
from audit_width_mismatches import (  # noqa: E402
    EMOJI_VARIATION_DATA, load_width_policy,
)

WIDTH_CLASSES = (0, 1, 2)


@lru_cache(maxsize=1)
def width_policy():
    return load_width_policy()


@lru_cache(maxsize=None)
def codepoint_cells(codepoint: int) -> int:
    """Return the horizontal terminal cell class for one encoded code point."""
    cells = width_policy().cells(codepoint)
    assert cells in WIDTH_CLASSES, (hex(codepoint), cells)
    return cells


@lru_cache(maxsize=1)
def emoji_variation_bases() -> frozenset[int]:
    bases: set[int] = set()
    for raw in EMOJI_VARIATION_DATA.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        sequence, _ = (item.strip() for item in line.split(";", 1))
        codepoint, selector = (int(item, 16) for item in sequence.split())
        assert selector in {0xFE0E, 0xFE0F}, (hex(codepoint), hex(selector))
        bases.add(codepoint)
    return frozenset(bases)


def variation_cells(codepoint: int, selector: int) -> int:
    if codepoint in emoji_variation_bases():
        if selector == 0xFE0E:
            return 1
        if selector == 0xFE0F:
            return 2
    return codepoint_cells(codepoint)


def unicode_width_requirements(
    font: TTFont,
) -> dict[str, dict[int, set[int]]]:
    """Map each explicitly encoded glyph to the cell classes that select it.

    Format-14 variation mappings with an explicit glyph participate using the
    variation sequence's assigned width. Default UVS entries (glyph ``None``)
    inherit the ordinary cmap and need no separate requirement.
    """
    requirements: dict[str, dict[int, set[int]]] = defaultdict(
        lambda: defaultdict(set)
    )
    for table in font["cmap"].tables:
        if not table.isUnicode():
            continue
        for codepoint, glyph in table.cmap.items():
            requirements[glyph][codepoint_cells(codepoint)].add(codepoint)
        for selector, entries in (
            getattr(table, "uvsDict", None) or {}
        ).items():
            for codepoint, glyph in entries:
                if glyph is not None:
                    requirements[glyph][variation_cells(codepoint, selector)].add(
                        codepoint
                    )
    return requirements


def quantized_cells(advance: int, cell: int) -> int:
    """Classify an unencoded/layout-only glyph from its inherited advance."""
    if advance == 0:
        return 0
    return min((1, 2), key=lambda cells: abs(advance - cells * cell))


def apply_monospace_metadata(font: TTFont, cell: int) -> None:
    """Describe the verified 0/1/2-cell contract to font consumers."""
    font["post"].isFixedPitch = 1
    font["OS/2"].xAvgCharWidth = cell
    if font["OS/2"].panose.bFamilyType == 2:
        font["OS/2"].panose.bProportion = 9
    font["hhea"].advanceWidthMax = 2 * cell
    font["CFF "].cff.topDictIndex[0].isFixedPitch = 1


def assert_monospace_metadata(font: TTFont, cell: int) -> None:
    assert font["post"].isFixedPitch == 1, font["post"].isFixedPitch
    assert font["OS/2"].xAvgCharWidth == cell, font["OS/2"].xAvgCharWidth
    if font["OS/2"].panose.bFamilyType == 2:
        assert font["OS/2"].panose.bProportion == 9, (
            font["OS/2"].panose.bProportion
        )
    assert font["hhea"].advanceWidthMax == 2 * cell, (
        font["hhea"].advanceWidthMax
    )
    assert font["CFF "].cff.topDictIndex[0].isFixedPitch == 1
