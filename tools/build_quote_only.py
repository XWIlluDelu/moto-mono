#!/usr/bin/env python3
"""Build the stable quote-only MOTO MONO SC derivative.

This is the active reference build. It makes only the settled curly-quote
changes; punctuation-width experiments belong under history/ until policy and
per-glyph geometry have been reviewed.
"""
from __future__ import annotations

from pathlib import Path
from fontTools.ttLib import TTCollection, TTFont
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "sources/noto-cjk-2.004"
OUTPUT = ROOT / "artifacts/quote-only"
FAMILY = "MOTO MONO SC"
# Preserve the exact public name/version of the approved quote-only artifact.
VERSION = "2.004+motomono.1"
FACE_INDEX = 7  # Noto Sans Mono CJK SC in the NotoSansCJK TTC.
QUOTES = (0x2018, 0x2019, 0x201C, 0x201D)


def rename(record, text: str) -> None:
    record.string = text.encode(record.getEncoding())


def name_value(font: TTFont, name_id: int) -> str:
    for record in font["name"].names:
        if record.nameID == name_id:
            return record.toUnicode()
    raise AssertionError(f"missing name record {name_id}")


def quote_pwid_alternates(font: TTFont) -> dict[str, str]:
    cmap = font.getBestCmap()
    defaults = {cmap[cp] for cp in QUOTES}
    alternatives: dict[str, str] = {}
    for feature in font["GSUB"].table.FeatureList.FeatureRecord:
        if feature.FeatureTag != "pwid":
            continue
        for lookup_id in feature.Feature.LookupListIndex:
            lookup = font["GSUB"].table.LookupList.Lookup[lookup_id]
            assert lookup.LookupType == 1
            for subtable in lookup.SubTable:
                for source, destination in subtable.mapping.items():
                    if source in defaults:
                        alternatives[source] = destination
    assert set(alternatives) == defaults, (defaults, alternatives)
    return alternatives


def replace_outline(font: TTFont, glyph: str, transform: tuple[int, int, int, int, int, int]) -> None:
    glyph_set = font.getGlyphSet()
    pen = T2CharStringPen(width=None, glyphSet=glyph_set)
    glyph_set[glyph].draw(TransformPen(pen, transform))
    charstrings = font["CFF "].cff.topDictIndex[0].CharStrings
    old = charstrings[glyph]
    charstrings[glyph] = pen.getCharString(private=old.private, globalSubrs=old.globalSubrs)


def patch(source: Path, output: Path) -> None:
    collection = TTCollection(source, lazy=False)
    assert len(collection.fonts) == 10
    font = collection.fonts[FACE_INDEX]
    assert name_value(font, 1) == "Noto Sans Mono CJK SC"
    style = name_value(font, 2)
    assert style in {"Regular", "Bold"}

    cmap = font.getBestCmap()
    defaults = {cp: cmap[cp] for cp in QUOTES}
    alternatives = quote_pwid_alternates(font)
    hmtx = font["hmtx"]
    cell = hmtx[cmap[0x20]][0]

    # Point all Unicode cmaps at Noto's existing proportional quote forms.
    # Their advances are then made exactly one ASCII terminal cell.
    for table in font["cmap"].tables:
        for cp in QUOTES:
            current = table.cmap.get(cp)
            if current is None:
                continue
            target = alternatives[defaults[cp]]
            if current == defaults[cp]:
                table.cmap[cp] = target
            else:
                assert current == target, (cp, current, target)

    # The opening single quote is the left component of Noto's narrow opening
    # double quote. Its matching right component is +197 units; move the
    # single quote there so it sits optically near the quoted content.
    narrow_left_single = alternatives[defaults[0x2018]]
    replace_outline(font, narrow_left_single, (1, 0, 0, 1, 197, 0))

    for cp in QUOTES:
        glyph = alternatives[defaults[cp]]
        _advance, lsb = hmtx[glyph]
        hmtx.metrics[glyph] = (cell, lsb)
        assert hmtx[glyph][0] == cell

    # Explicitly witness the protected two-cell Chinese surface.
    for cp in (0x3002, 0xFF0C, 0xFF1A, 0x300C, 0x300D, 0x4E2D):
        assert hmtx[cmap[cp]][0] == 2 * cell, (cp, hmtx[cmap[cp]][0], cell)

    for record in font["name"].names:
        if record.nameID in (1, 16):
            rename(record, FAMILY)
        elif record.nameID == 4:
            rename(record, f"{FAMILY} {style}")
        elif record.nameID == 6:
            rename(record, f"MOTOMonoSC-{style}")
        elif record.nameID == 3:
            rename(record, f"MOTOMonoSC:{VERSION};MOTOMonoSC-{style}")
        elif record.nameID == 5:
            rename(record, f"Version {VERSION}; Noto Sans Mono CJK SC 2.004 derivative")

    # Preserve source timestamp so retained inputs produce byte-identical output.
    font.recalcTimestamp = False
    font.save(output)


OUTPUT.mkdir(parents=True, exist_ok=True)
for style in ("Regular", "Bold"):
    patch(SOURCES / f"NotoSansCJK-{style}.ttc", OUTPUT / f"MOTOMonoSC-{style}.otf")
