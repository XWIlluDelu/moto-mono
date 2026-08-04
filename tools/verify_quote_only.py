#!/usr/bin/env python3
"""Deterministic structural and shaping checks for the quote-only artifact."""
from __future__ import annotations

from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS = ROOT / "artifacts/quote-only"
QUOTES = (0x2018, 0x2019, 0x201C, 0x201D)
PROTECTED_WIDE = (0x3002, 0xFF0C, 0xFF1A, 0x300C, 0x300D, 0x4E2D)
LANGUAGES = ("und", "en", "zh", "zh-cn", "ja", "ko")


def shape_total(path: Path, text: str, lang: str, features: dict[str, int]) -> int:
    data = path.read_bytes()
    face = hb.Face(data)
    font = hb.Font(face)
    font.scale = (face.upem, face.upem)
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    buffer.language = lang
    hb.shape(font, buffer, features)
    return sum(position.x_advance for position in buffer.glyph_positions)


def check_face(style: str) -> None:
    path = ARTIFACTS / f"MOTOMonoSC-{style}.otf"
    font = TTFont(path, lazy=False)
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    glyph_set = font.getGlyphSet()
    cell = hmtx[cmap[0x20]][0]

    assert font["name"].getDebugName(1) == "MOTO MONO SC"
    assert font["name"].getDebugName(2) == style
    assert "motomono.1" in font["name"].getDebugName(5)

    for cp in QUOTES:
        glyph = cmap[cp]
        assert hmtx[glyph][0] == cell, (style, hex(cp), hmtx[glyph][0], cell)
    for cp in PROTECTED_WIDE:
        glyph = cmap[cp]
        assert hmtx[glyph][0] == 2 * cell, (style, hex(cp), hmtx[glyph][0], cell)

    # The opening single quote is intentionally placed right of the first
    # component of the opening double quote, while its advance stays one cell.
    def bounds(cp: int) -> tuple[int, int, int, int]:
        pen = BoundsPen(glyph_set)
        glyph_set[cmap[cp]].draw(pen)
        assert pen.bounds is not None
        return pen.bounds

    assert bounds(0x2018)[0] > bounds(0x201C)[0], (style, bounds(0x2018), bounds(0x201C))


def main() -> None:
    for style in ("Regular", "Bold"):
        check_face(style)

    regular = ARTIFACTS / "MOTOMonoSC-Regular.otf"
    expected = {
        "“甲”|乙": 3500,
        "‘甲’|乙": 3500,
        "他说：“令和”": 6000,
    }
    for lang in LANGUAGES:
        for text, total in expected.items():
            actual = shape_total(regular, text, lang, {"dlig": 0})
            assert actual == total, (lang, text, actual, total)
        # Prove dlig would make the era-name ligature; Ghostty disables it.
        assert shape_total(regular, "令和", lang, {"dlig": 1}) == 1000

    print("quote-only structural and shaping checks: PASS")


if __name__ == "__main__":
    main()
